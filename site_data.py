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

from bench import BASELINE, LANGUAGES, PROBLEMS, ROOT, count, seconds, size
from highlight import highlighted

SITE = ROOT / "site"
REPOSITORY = "https://github.com/faun-lang/benchmarks"

# The language set against each of the others.
FEATURED = "faun"

# The problem that does nothing. Its ratios are so far from the rest that
# they would squeeze the overview's chart, so only the table has it.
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


def medians_of(entries, where):
    found = {name: samples_of(entry, where) for name, entry in entries.items()}
    return {name: statistics.median(values) for name, values in found.items() if values}


def times(ratio):
    """A ratio to read: two figures, and no more."""
    return f"{ratio:.2g}×" if ratio < 10 else f"{ratio:,.0f}×"


class Scale:
    """A logarithmic axis that holds every ratio given, and 1."""

    def __init__(self, ratios):
        low, high = min([1, *ratios]), max([1, *ratios])
        # Doublings where the ratios are close together, and tenfolds where not.
        self.base = 2 if high / low < 100 else 10
        # A little room past the outermost dots, which are wider than a point.
        room = (high / low) ** 0.05
        self.first = math.log(low / room, self.base)
        self.last = math.log(high * room, self.base)

    def at(self, ratio):
        """How far along the axis a ratio is, in hundredths."""
        along = math.log(ratio, self.base) - self.first
        return round(100 * along / (self.last - self.first), 2)

    def ticks(self):
        powers = range(math.ceil(self.first), math.floor(self.last) + 1)
        ratios = [self.base**power for power in powers]
        return [{"at": self.at(ratio), "label": f"{ratio:g}×"} for ratio in ratios]


def overview(metric, by_problem):
    """One metric of every problem: the dots of the chart, and the table."""
    name, label, meaning, written, where = metric
    medians = {
        problem: medians_of(entries, where) for problem, entries in by_problem.items()
    }
    ratios = {
        problem: {
            language: value / found[BASELINE] for language, value in found.items()
        }
        for problem, found in medians.items()
        if found.get(BASELINE)
    }
    charted = {problem: found for problem, found in ratios.items() if problem != EMPTY}
    scale = Scale([ratio for found in charted.values() for ratio in found.values()])
    return {
        "id": name,
        "label": label,
        "meaning": meaning,
        "ticks": scale.ticks(),
        "base": scale.at(1),
        "chart": [
            {
                "problem": problem,
                "featured": FEATURED in found and times(found[FEATURED]),
                "dots": [
                    {
                        "language": language,
                        "name": LANGUAGES[language]["name"],
                        "at": scale.at(ratio),
                        "ratio": times(ratio),
                    }
                    for language, ratio in found.items()
                    if language != BASELINE
                ],
            }
            for problem, found in charted.items()
        ],
        "table": [
            {
                "problem": problem,
                "cells": [
                    {
                        "language": language,
                        "value": written(found.get(language)),
                        "best": language in found
                        and found[language] == min(found.values()),
                    }
                    for language in by_problem[problem]
                ],
            }
            for problem, found in medians.items()
        ],
    }


def bars(metric, entries):
    """One metric of one problem, as bars from zero with the range of samples."""
    name, label, meaning, written, where = metric
    samples = {
        language: found
        for language, entry in entries.items()
        if (found := samples_of(entry, where))
    }
    medians = medians_of(entries, where)
    most = max((max(found) for found in samples.values()), default=1)
    base = medians.get(BASELINE)
    return {
        "id": name,
        "label": label,
        "meaning": meaning,
        "bars": [
            {
                "language": language,
                "name": LANGUAGES[language]["name"],
                "value": written(medians[language]),
                "ratio": base
                and language != BASELINE
                and times(medians[language] / base),
                "width": round(100 * medians[language] / most, 2),
                "low": round(100 * min(found) / most, 2),
                "range": round(100 * (max(found) - min(found)) / most, 2),
                "lowest": written(min(found)),
                "highest": written(max(found)),
            }
            for language, found in samples.items()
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
                "charts": [bars(metric, entries) for metric in METRICS],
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
