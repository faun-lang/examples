#!/usr/bin/env python3
"""Give Zola what the results site shows, from the files that already hold it.

    site_data.py            the newest results in results/
    site_data.py RESULTS    the results given

Writes site/data.json, and a page in site/content for the overview, the
benchmarks, the methodology and each example. None of it is committed."""

import json
import re
import shutil
import statistics
import sys
from pathlib import Path

from bench import (
    CONFIG,
    COUNT,
    EXAMPLES,
    LANGUAGES,
    ROOT,
    SIZE,
    TIME,
    Column,
    newest_results,
)
from highlight import highlighted
from history_data import history

SITE = ROOT / "site"
REPOSITORY = "https://github.com/faun-lang/examples"

# The language set against each of the others.
FEATURED = "faun"

# What is set under an example's source, of METRICS, by names short enough for
# the five to fit beside each other.
COSTS = {
    "time": "run time",
    "memory": "memory",
    "compile-time": "compile time",
    "binary": "binary",
    "source": "gzipped source",
}


def does_work(example):
    """Whether an example has a size to work at. One without says nothing of how
    a language runs a program, so the overview leaves it out."""
    return "full" in CONFIG["examples"][example]


# What the site can show: its name, what it means, the units it can be in, and
# where an entry keeps it.
METRICS = [
    ("time", "Run time", "Elapsed time.", TIME, ("run", "wall_ns")),
    ("memory", "Run memory", "Peak resident memory.", SIZE, ("run", "rss_bytes")),
    (
        "compile-time",
        "Compile time",
        "Elapsed time to build the program from source, linking included.",
        TIME,
        ("compile", "wall_ns"),
    ),
    (
        "compile-memory",
        "Compile memory",
        "Peak memory of the compiler and every process it starts.",
        SIZE,
        ("compile", "cgroup_bytes"),
    ),
    (
        "binary",
        "Binary size",
        "The stripped program. C and Rust also load the system's C library, which is "
        "not counted.",
        SIZE,
        ("binary_bytes",),
    ),
    (
        "source",
        "Gzipped source",
        "The source without comments, compressed by gzip, as the benchmarks game does "
        "it. It stands for how long and intricate a program is.",
        SIZE[:1],
        ("source_bytes",),
    ),
    (
        "instructions",
        "Instructions",
        "Instructions run. They follow one language well over time, but they are not "
        "seconds.",
        COUNT,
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
    least = min(found.values(), default=0)
    most = max(found.values(), default=0)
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
    """One metric of one example: each language's median, and its samples."""
    _, label, meaning, units, where = metric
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
    column = Column(units, medians.values())
    shown = rows(medians)
    for row in shown:
        found, median = sorted(samples[row["language"]]), medians[row["language"]]
        places = [round(100 * sample / most, 2) for sample in found]
        row["value"] = column.write(median)
        row["median"] = round(100 * median / most, 2)
        # Sizes have one value, and no spread to draw.
        row["samples"] = places if len(places) > 1 else []
        row["highest"] = places[-1]
        row["range"] = f"{column.write(found[0])} to {column.write(found[-1])}"
    return {
        "label": column.headed(label),
        "meaning": meaning,
        "rows": shown,
        "medians": medians,
    }


def geometric(ratios):
    """The geometric mean of each language's ratios."""
    return {
        language: statistics.geometric_mean(found) for language, found in ratios.items()
    }


def gathered(tables):
    """Several examples' or topics' ratios, as a list for each language."""
    lists = {}
    for table in tables:
        for language, ratio in table.items():
            lists.setdefault(language, []).append(ratio)
    return lists


def cells(ratios, languages):
    """A row of the benchmarks' table: a cell a language, in a fixed order."""
    best = min(ratios.values())

    def multiple(ratio):
        if ratio is None:
            return "-"
        # One figure after the point, so that a column can be run down.
        return (
            "1×"
            if ratio == 1
            else f"{ratio:,.1f}×"
            if ratio < 100
            else f"{ratio:,.0f}×"
        )

    return [
        {
            "language": language,
            "times": multiple(ratios.get(language)),
            "best": ratios.get(language) == best,
        }
        for language in languages
    ]


def overview(metric, entries, topics, languages):
    """One metric of every example: a row each, in its topic, and how each
    language does in a topic and over them all."""
    name, label, meaning, _, _ = metric
    groups, means = [], []
    widest = 1
    for topic, examples in topics.items():
        rows_shown, tables = [], []
        for example in examples:
            found = does_work(example) and chart(metric, entries[example])
            if not found:
                continue
            least = min(found["medians"].values())
            ratios = {name: median / least for name, median in found["medians"].items()}
            tables.append(ratios)
            widest = max(widest, ratios.get(FEATURED, 1))
            rows_shown.append(
                {
                    "example": example,
                    "title": title_of(example),
                    "cells": cells(ratios, languages),
                    "featured": ratios.get(FEATURED, 0),
                }
            )
        if tables:
            mean = geometric(gathered(tables))
            means.append(mean)
            groups.append(
                {"topic": topic, "cells": cells(mean, languages), "rows": rows_shown}
            )
    for group in groups:
        for row in group["rows"]:
            row["width"] = round(100 * row.pop("featured") / widest, 2)
    # A mean of the topics' means, so that a topic with many examples counts
    # for no more than one with few.
    overall = geometric(gathered(means))
    summary = rows(overall)
    for row in summary:
        # Its value is a multiple already.
        row["value"], row["times"] = times(overall[row["language"]]), ""
    return {
        "id": name,
        "label": label,
        "meaning": meaning,
        "summary": summary,
        "groups": groups,
    }


def title_of(example):
    heading = (EXAMPLES / example / "README.md").read_text().partition("\n")[0]
    return heading.removeprefix("# ")


def without_heading(text, comment):
    """`text` without the comment it opens with, which says what the page has
    already said. One that credits an author stays."""
    if "Benchmarks Game" in text:
        return text
    lines = text.splitlines(keepends=True)
    start = 0
    while start < len(lines) and lines[start].startswith(comment):
        start += 1
    return "".join(lines[start:]).lstrip("\n")


def source(example, language):
    spec = LANGUAGES[language]
    text = (EXAMPLES / example / spec["source"]).read_text()
    text = without_heading(text, spec["comment"])
    return {
        "language": language,
        "name": spec["name"],
        "lines": len(text.splitlines()),
        "url": f"{REPOSITORY}/blob/main/examples/{example}/{spec['source']}",
        "html": highlighted(text, language),
    }


def costs(entries, languages):
    """What each language's program takes: a row a language, the best of each
    column marked."""
    columns = []
    for name, _, meaning, units, where in METRICS:
        medians = {
            language: statistics.median(found)
            for language, entry in entries.items()
            if name in COSTS and (found := samples_of(entry, where))
        }
        if medians:
            column = Column(units, medians.values())
            columns.append((column, column.headed(COSTS[name]), meaning, medians))
    if not columns:
        return None
    return {
        "columns": [
            {"label": label, "meaning": meaning} for _, label, meaning, _ in columns
        ],
        "rows": [
            {
                "language": language,
                "name": LANGUAGES[language]["name"],
                "cells": [
                    {
                        "value": column.write(medians.get(language)),
                        "best": medians.get(language) == min(medians.values()),
                    }
                    for column, _, _, medians in columns
                ],
            }
            # The language the page is about comes first.
            for language in sorted(languages, key=lambda language: language != FEATURED)
        ],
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
    # An example yet to be measured has no entries, and is shown all the same.
    entries = {example: {} for example in CONFIG["examples"]}
    for entry in results["programs"]:
        if entry["example"] in entries:
            entries[entry["example"]][entry["language"]] = entry
    topics = {}
    for example, spec in CONFIG["examples"].items():
        topics.setdefault(spec["topic"], []).append(example)
    languages = list(results["versions"])
    return {
        "repository": REPOSITORY,
        "date": results["date"][:10],
        "preview": not results["guarded"] or results["sizes"] != "full",
        "languages": [
            {"id": language, "name": LANGUAGES[language]["name"]}
            for language in languages
        ],
        "hardware": hardware(results),
        "history": history({example: title_of(example) for example in entries}),
        "topics": [
            {"name": topic, "id": slug(topic), "examples": examples}
            for topic, examples in topics.items()
        ],
        "metrics": [overview(metric, entries, topics, languages) for metric in METRICS],
        "examples": {
            example: {
                "title": title_of(example),
                "lead": lead(example),
                "search": " ".join(
                    [example, title_of(example), topic, lead(example)]
                    + CONFIG["examples"][example]["tags"]
                ).lower(),
                "size": CONFIG["examples"][example].get(results["sizes"]),
                "charts": [
                    found
                    for metric in METRICS
                    if (found := chart(metric, entries[example]))
                ],
                "costs": costs(entries[example], languages),
                "sources": [source(example, language) for language in languages],
            }
            for topic, examples in topics.items()
            for example in examples
        },
    }


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower())


def lead(example):
    """The first paragraph of an example's README."""
    return (EXAMPLES / example / "README.md").read_text().split("\n\n")[1].strip()


def page(markdown, output, template, weight=0):
    """A repository's Markdown file as a page of the site: its heading becomes
    the title, and its links to files lead to the repository."""
    heading, _, body = markdown.read_text().partition("\n")
    at = markdown.parent.relative_to(ROOT).as_posix()
    base = f"{REPOSITORY}/blob/main/" + ("" if at == "." else f"{at}/")
    body = re.sub(r"\]\((?!https?:|#)([^)]+)\)", rf"]({base}\1)", body)
    front = f"title = {json.dumps(heading.removeprefix('# '))}\n"
    front += f"template = {json.dumps(template)}\nweight = {weight}\n"
    front += f"[extra]\nexample = {json.dumps(output.stem)}\n"
    output.write_text(f"+++\n{front}+++\n{body}")


def main():
    if len(sys.argv) > 1:
        results = json.loads(Path(sys.argv[1]).read_text())
    else:
        results = newest_results()
        if not results:
            raise SystemExit("results/ has nothing to show: run just bench first")
    shown = data(results)
    (SITE / "data.json").write_text(json.dumps(shown))

    content = SITE / "content"
    shutil.rmtree(content, ignore_errors=True)
    content.mkdir()
    (content / "_index.md").write_text('+++\nsort_by = "weight"\n+++\n')
    (content / "benchmarks.md").write_text(
        '+++\ntitle = "Benchmarks"\ntemplate = "benchmarks.html"\nweight = 1000\n+++\n'
    )
    (content / "history.md").write_text(
        '+++\ntitle = "History"\ntemplate = "history.html"\nweight = 1002\n+++\n'
    )
    page(ROOT / "METHODOLOGY.md", content / "methodology.md", "methodology.html", 1001)
    for weight, example in enumerate(shown["examples"]):
        markdown = EXAMPLES / example / "README.md"
        page(markdown, content / f"{example}.md", "example.html", weight + 1)


if __name__ == "__main__":
    main()
