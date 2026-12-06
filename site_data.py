#!/usr/bin/env python3
"""Give Zola what the results site shows, from the files that already hold it.

    site_data.py            the newest results in results/
    site_data.py RESULTS    the results given

Writes site/data.json, and a page in site/content for the overview, the
methodology and each problem. None of it is committed."""

import json
import math
import re
import shutil
import statistics
import sys
from pathlib import Path

from bench import LANGUAGES, PROBLEMS, ROOT, count, seconds, size
from highlight import highlighted

SITE = ROOT / "site"
REPOSITORY = "https://github.com/faun-lang/benchmarks"

# The language set against each of the others.
FEATURED = "faun"

# The problem that does nothing. It says nothing of how a language runs a
# program, so the overview leaves it out.
EMPTY = "hello"

# What the site can show: its name, what it means, how to write a value, and
# where an entry keeps it.
METRICS = [
    ("time", "Run time", "Elapsed time.", seconds, ("run", "wall_ns")),
    ("memory", "Run memory", "Peak resident memory.", size, ("run", "rss_bytes")),
    (
        "compile-time",
        "Compile time",
        "Elapsed time to build the program from source, linking included.",
        seconds,
        ("compile", "wall_ns"),
    ),
    (
        "compile-memory",
        "Compile memory",
        "Peak memory of the compiler and every process it starts.",
        size,
        ("compile", "cgroup_bytes"),
    ),
    (
        "binary",
        "Binary size",
        "The stripped program. C and Rust also load the system's C library, which is "
        "not counted.",
        size,
        ("binary_bytes",),
    ),
    (
        "source",
        "Source size",
        "The source without comments, compressed by gzip. It stands for how long and "
        "intricate a program is.",
        size,
        ("source_bytes",),
    ),
    (
        "instructions",
        "Instructions",
        "Instructions run. They follow one language well over time, but they are not "
        "seconds.",
        count,
        ("run", "instructions"),
    ),
]


def samples_of(entry, where):
    """Every sample an entry has of a metric, or its one value."""
    if len(where) == 1:
        return [entry[where[0]]]
    kind, metric = where
    return [sample[metric] for sample in entry[kind] if sample[metric] is not None]


def times(ratio):
    """A multiple to read: two figures, or a third to tell it from one."""
    if ratio < 1.095:
        return f"{ratio:.2f}×"
    return f"{ratio:.1f}×" if ratio < 10 else f"{ratio:,.0f}×"


def rows(found):
    """Languages from the least value to the most, each as a multiple of the
    least, and as a share of the most for its bar."""
    least, most = min(found.values()), max(found.values())
    return [
        {
            "language": language,
            "name": LANGUAGES[language]["name"],
            "times": times(value / least) if value > least else "",
            "width": round(100 * value / most, 2),
        }
        for language, value in sorted(found.items(), key=lambda item: item[1])
    ]


def chart(metric, entries):
    """One metric of one problem: each language's median, and its samples."""
    _, label, meaning, written, where = metric
    samples = {
        language: found
        for language, entry in entries.items()
        if (found := samples_of(entry, where))
    }
    if not samples:
        return None
    medians = {name: statistics.median(found) for name, found in samples.items()}
    # A bar ends at its median, so the highest sample sets the scale.
    most = max(max(found) for found in samples.values())
    shown = rows(medians)
    for row in shown:
        found, median = sorted(samples[row["language"]]), medians[row["language"]]
        places = [round(100 * sample / most, 2) for sample in found]
        row["value"] = written(median)
        row["median"] = round(100 * median / most, 2)
        # Sizes have one value, and no spread to draw.
        row["samples"] = places if len(places) > 1 else []
        row["highest"] = places[-1]
        row["range"] = f"{written(found[0])} to {written(found[-1])}"
    return {"label": label, "meaning": meaning, "rows": shown, "medians": medians}


def overview(metric, by_problem):
    """One metric of every problem, and how each language does over them all."""
    name, label, meaning, _, _ = metric
    charts = {
        problem: found
        for problem, entries in by_problem.items()
        if problem != EMPTY and (found := chart(metric, entries))
    }
    ratios = {}
    for found in charts.values():
        least = min(found["medians"].values())
        for language, median in found["medians"].items():
            ratios.setdefault(language, []).append(median / least)
    means = {
        language: statistics.geometric_mean(found) for language, found in ratios.items()
    }
    summary = rows(means) if means else []
    for row in summary:
        # Its value is a multiple already.
        row["value"], row["times"] = times(means[row["language"]]), ""

    def distance(problem):
        medians = charts[problem]["medians"]
        return medians.get(FEATURED, math.inf) / min(medians.values())

    return {
        "id": name,
        "label": label,
        "meaning": meaning,
        "summary": summary,
        "problems": [
            {"problem": problem, "rows": charts[problem]["rows"]}
            for problem in sorted(charts, key=distance)
        ],
    }


def source(problem, language, entry):
    spec = LANGUAGES[language]
    text = (PROBLEMS / problem / spec["source"]).read_text()
    return {
        "language": language,
        "name": spec["name"],
        "lines": len(text.splitlines()),
        "gzipped": size(entry["source_bytes"]),
        "url": f"{REPOSITORY}/blob/main/problems/{problem}/{spec['source']}",
        "html": highlighted(text, language),
    }


def cache(written):
    """The kernel's `1024K` as `1 MiB`."""
    kibibytes = int(written.rstrip("K"))
    return f"{kibibytes // 1024} MiB" if kibibytes >= 1024 else f"{kibibytes} KiB"


def hardware(results):
    """The machine and compilers, leaving out what was not recorded."""
    machine = results["machine"]
    boost = {True: ", boost on", False: ", boost off"}.get(machine.get("boost"), "")
    caches = [
        f"{cache(machine[level])} {level.upper()}"
        for level in ("l2", "l3")
        if machine.get(level)
    ]
    facts = [
        ("CPU", machine["cpu"]),
        ("Cores", machine.get("cores") and f"{machine['cores']}"),
        ("Threads", f"{machine['threads']}"),
        ("Cache", ", ".join(caches)),
        ("Memory", machine.get("memory_gib") and f"{machine['memory_gib']} GiB usable"),
        ("System", machine.get("system")),
        ("Kernel", f"Linux {machine['kernel']}"),
        ("Clock", machine.get("governor") and f"{machine['governor']} governor{boost}"),
    ]
    facts += [
        (LANGUAGES[language]["name"], version)
        for language, version in results["versions"].items()
    ]
    return [{"name": name, "fact": fact} for name, fact in facts if fact]


def data(results):
    by_problem = {}
    for entry in results["programs"]:
        by_problem.setdefault(entry["problem"], {})[entry["language"]] = entry
    return {
        "repository": REPOSITORY,
        "date": results["date"][:10],
        "preview": not results["guarded"] or results["sizes"] != "full",
        "languages": [
            {"id": language, "name": LANGUAGES[language]["name"]}
            for language in results["versions"]
        ],
        "hardware": hardware(results),
        "metrics": [overview(metric, by_problem) for metric in METRICS],
        "problems": {
            problem: {
                "size": next(iter(entries.values()))["size"],
                "samples": len(next(iter(entries.values()))["run"]),
                "charts": [
                    found for metric in METRICS if (found := chart(metric, entries))
                ],
                "sources": [source(problem, *item) for item in entries.items()],
            }
            for problem, entries in by_problem.items()
        },
    }


def page(markdown, folder, template, weight=0):
    """A repository's Markdown file as a page of the site: its heading becomes
    the title, and its links to files lead to the repository."""
    heading, _, body = markdown.read_text().partition("\n")
    title = heading.removeprefix("# ")
    at = markdown.parent.relative_to(ROOT).as_posix()
    base = f"{REPOSITORY}/blob/main/" + ("" if at == "." else f"{at}/")
    body = re.sub(r"\]\((?!https?:|#)([^)]+)\)", rf"]({base}\1)", body)
    front = f"title = {json.dumps(title)}\ntemplate = {json.dumps(template)}\n"
    front += f"weight = {weight}\n"
    output = folder / f"{title.lower()}.md"
    output.write_text(f"+++\n{front}+++\n{body}")


def main():
    if len(sys.argv) > 1:
        source_file = Path(sys.argv[1])
    else:
        published = sorted((ROOT / "results").glob("*.json"))
        if not published:
            raise SystemExit("results/ has nothing to show: run just bench first")
        source_file = published[-1]
    shown = data(json.loads(source_file.read_text()))
    (SITE / "data.json").write_text(json.dumps(shown))

    content = SITE / "content"
    shutil.rmtree(content, ignore_errors=True)
    content.mkdir()
    (content / "_index.md").write_text('+++\nsort_by = "weight"\n+++\n')
    page(ROOT / "METHODOLOGY.md", content, "methodology.html", 1000)
    for weight, problem in enumerate(shown["problems"]):
        page(PROBLEMS / problem / "README.md", content, "problem.html", weight + 1)


if __name__ == "__main__":
    main()
