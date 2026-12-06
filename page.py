#!/usr/bin/env python3
"""Write the results as one page of HTML, build/site/index.html.

    page.py            the newest results in results/
    page.py RESULTS    the results given

The page needs no script: its charts are tables with bars in them, and the
choice of what they show is a set of radio buttons."""

import json
import statistics
import sys
from html import escape
from pathlib import Path

from bench import BASELINE, CONFIG, LANGUAGES, PROBLEMS, ROOT, count, seconds, size
from highlight import highlighted

# The language set against each of the others.
FEATURED = "faun"

REPOSITORY = "https://github.com/faun-lang/benchmarks"

# Each chart the page can show: its button, what it means, how to write a
# value, and where an entry keeps it.
METRICS = [
    ("Run time", "Elapsed time.", seconds, ("run", "wall_ns")),
    ("Run memory", "Peak resident memory.", size, ("run", "rss_bytes")),
    (
        "Instructions",
        "Instructions run in user space. They are not time: use them to follow one "
        "language, not to rank several.",
        count,
        ("run", "instructions"),
    ),
    (
        "Compile time",
        "Elapsed time to build the program from source, linking included.",
        seconds,
        ("compile", "wall_ns"),
    ),
    (
        "Compile memory",
        "Peak memory of the compiler and every process it starts.",
        size,
        ("compile", "cgroup_bytes"),
    ),
    (
        "Binary size",
        "The stripped program. C and Rust also load the system's C library, which is "
        "not counted.",
        size,
        ("binary_bytes",),
    ),
    (
        "Source, gzipped",
        "How long and intricate the program is: its source without comments or extra "
        "space, compressed by gzip. The benchmarks game scores source this way, since "
        "long names and repeated lines count for little.",
        size,
        ("source_bytes",),
    ),
]

METHODOLOGY = """
<ul>
<li><strong>Programs.</strong> Each language has one program per problem, written
plainly with the same algorithm, on one thread, without intrinsics or unsafe code.
Only the standard library is used, except for a hash map in C, which has none.</li>
<li><strong>Correctness.</strong> Every program must print exactly the expected
output before it is timed, and all the languages must agree at the size measured.</li>
<li><strong>Running.</strong> Programs run pinned to one CPU core, the languages
taking turns so that a change in the machine falls on them all.</li>
<li><strong>Compiling.</strong> Each build starts from source no cache has seen, at
the compiler's usual release setting for baseline x86-64, on every core. Standard
libraries are compiled beforehand where the language has them compiled.</li>
<li><strong>A quiet machine.</strong> A sample is thrown away and taken again when
other work kept more than one and a half threads busy while it ran, or touched the
core it ran on. A preview skips this.</li>
<li><strong>The numbers.</strong> A bar and its number are the median sample. The
thin line runs from the lowest sample to the highest. It is the range of what was
seen, not a confidence interval. Where two lines overlap, don't read much into the
difference.</li>
<li><strong>Memory.</strong> C and Rust load the system's C library, about two
megabytes, which Faun has none of. Small programs' memory is mostly that.</li>
</ul>
"""

STYLE = """
:root {
  color-scheme: light dark;
  --page: light-dark(#f9f9f7, #0d0d0d);
  --surface: light-dark(#fcfcfb, #1a1a19);
  --ink: light-dark(#0b0b0b, #f0efec);
  --secondary: light-dark(#52514e, #c3c2b7);
  --line: light-dark(#e1e0d9, #2c2c2a);
  --faun: light-dark(#2a78d6, #3987e5);
  --other: light-dark(#b5b3aa, #5f5e59);
  --comment: light-dark(#6b6a65, #98968e);
  --string: light-dark(#0a6640, #7cc99a);
  --constant: light-dark(#9a3c00, #f0a070);
  --keyword: light-dark(#8a2386, #d99ae0);
  --function: light-dark(#1f5fb0, #7db4f0);
  --type: light-dark(#755000, #d9bd6a);
}
* { box-sizing: border-box; }
body {
  margin: 0 auto;
  max-width: 72rem;
  padding: 2.5rem 1rem 4rem;
  background: var(--page);
  color: var(--ink);
  font: 1rem/1.5 system-ui, -apple-system, "Segoe UI", sans-serif;
}
h1 { margin: 0; font-size: 1.75rem; line-height: 1.2; }
h2 { margin: 0; font-size: 1.125rem; }
p { margin: 0.5rem 0; max-width: 42rem; }
a { color: inherit; text-underline-offset: 0.15em; }
.secondary, caption { color: var(--secondary); }
.preview {
  margin: 1.25rem 0;
  padding: 0.75rem 1rem;
  border: 1px solid var(--secondary);
  border-radius: 0.5rem;
}
fieldset {
  position: sticky;
  top: 0;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 0.375rem;
  margin: 1.5rem 0 0;
  padding: 0.75rem 0;
  border: 0;
  background: var(--page);
}
legend, .hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
label {
  position: relative;
  padding: 0.25rem 0.75rem;
  border: 1px solid var(--line);
  border-radius: 1rem;
  background: var(--surface);
  font-size: 0.875rem;
  cursor: pointer;
}
label:has(:checked) { background: var(--ink); color: var(--page); }
label:has(:focus-visible) { outline: 2px solid var(--faun); outline-offset: 2px; }
input { position: absolute; opacity: 0; }
.metric { display: none; }
section {
  margin: 1rem 0;
  padding: 1.25rem;
  border: 1px solid var(--line);
  border-radius: 0.5rem;
  background: var(--surface);
}
.chart { width: 100%; margin: 0.75rem 0; border-collapse: collapse; font-variant-numeric: tabular-nums; }
.chart th { width: 3.5rem; font-weight: 400; text-align: left; }
.chart td { padding: 0.25rem 0; }
.chart .value { width: 6.5rem; text-align: right; white-space: nowrap; }
.chart .ratio { width: 5rem; text-align: right; white-space: nowrap; color: var(--secondary); }
.chart .faun th, .chart .faun .value { font-weight: 600; }
.bar { height: 1rem; min-width: 2px; border-radius: 0 4px 4px 0; background: var(--other); }
.faun .bar { background: var(--faun); }
.plot { position: relative; margin-right: 0.5rem; }
.range { position: absolute; top: 0.25rem; height: 0.5rem; min-width: 1px; border: solid var(--ink); border-width: 0 1px; }
.range::before { content: ""; position: absolute; top: calc(50% - 0.5px); width: 100%; height: 1px; background: var(--ink); }
details { border-top: 1px solid var(--line); padding-top: 0.5rem; margin-top: 0.5rem; }
summary { cursor: pointer; font-size: 0.875rem; }
.scroll { overflow-x: auto; }
.samples { border-collapse: collapse; margin: 0.75rem 0; font-size: 0.875rem; font-variant-numeric: tabular-nums; }
.samples caption { text-align: left; }
.samples th, .samples td { padding: 0.25rem 1.5rem 0.25rem 0; text-align: right; font-weight: 400; white-space: nowrap; }
.samples th:first-child { text-align: left; }
.samples thead { color: var(--secondary); }
.sources { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin-top: 0.75rem; }
.sources h3, .buttons { display: flex; align-items: center; gap: 0.375rem; min-height: 2.25rem; margin: 0; font-size: 1rem; }
.buttons span { margin-right: 0.25rem; color: var(--secondary); }
.sources p { margin: 0.25rem 0 0.375rem; font-size: 0.875rem; }
.pane { display: none; }
@media (max-width: 48rem) { .sources { grid-template-columns: minmax(0, 1fr); } }
pre {
  max-height: 32rem;
  margin: 0;
  padding: 0.75rem;
  overflow: auto;
  border: 1px solid var(--line);
  border-radius: 0.25rem;
  background: var(--page);
  font: 0.75rem/1.5 ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  tab-size: 4;
  font-variant-ligatures: none;
}
code { font: inherit; }
pre .comment { color: var(--comment); }
pre .string { color: var(--string); }
pre .constant { color: var(--constant); }
pre .keyword { color: var(--keyword); }
pre .function { color: var(--function); }
pre .type { color: var(--type); }
footer ul { max-width: 42rem; padding-left: 1.25rem; }
footer li { margin: 0.5rem 0; }
dl { display: grid; grid-template-columns: max-content 1fr; gap: 0.375rem 1.5rem; }
dt { color: var(--secondary); }
dd { margin: 0; }
@media print { fieldset { position: static; } }
"""


def samples_of(entry, where):
    """Every sample an entry has of a metric, or its one value."""
    if len(where) == 1:
        return [entry[where[0]]]
    kind, metric = where
    return [sample[metric] for sample in entry[kind] if sample[metric] is not None]


def chart(entries, number):
    """One metric of one problem: a row a language, its bar from zero to the
    median, and a line across its end from the lowest sample to the highest."""
    label, _, written, where = METRICS[number]
    samples = {
        language: found
        for language, entry in entries.items()
        if (found := samples_of(entry, where))
    }
    if not samples:
        return f'<p class="metric m{number} secondary">Not measured.</p>'
    medians = {
        language: statistics.median(found) for language, found in samples.items()
    }
    most = max(max(found) for found in samples.values())
    base = medians.get(BASELINE)
    rows = []
    for language, found in samples.items():
        median, lowest, highest = medians[language], min(found), max(found)
        ratio = f"{median / base:.2f}× C" if base and language != BASELINE else ""
        error = ""
        if highest > lowest:
            start, width = 100 * lowest / most, 100 * (highest - lowest) / most
            error = f'<div class="range" style="left:{start:.2f}%;width:{width:.2f}%"></div>'
        rows.append(
            f'<tr class="{escape(language)}" '
            f'title="{escape(written(lowest))} to {escape(written(highest))}">'
            f'<th scope="row">{escape(LANGUAGES[language]["name"])}</th>'
            f'<td><div class="plot"><div class="bar" style="width:{100 * median / most:.2f}%">'
            f"</div>{error}</div></td>"
            f'<td class="value">{escape(written(median))}</td>'
            f'<td class="ratio">{ratio}</td></tr>'
        )
    return (
        f'<table class="chart metric m{number}">'
        f'<caption class="hidden">{escape(label)}, lower is better</caption>'
        f"{''.join(rows)}</table>"
    )


def spread(entries):
    """The least, middle and most of each problem's times, which say how far
    to trust a small difference."""
    tables = []
    for title, kind in (("Run time", "run"), ("Compile time", "compile")):
        rows = []
        for language, entry in entries.items():
            times = samples_of(entry, (kind, "wall_ns"))
            figures = [min(times), statistics.median(times), max(times)]
            cells = "".join(f"<td>{seconds(figure)}</td>" for figure in figures)
            name = escape(LANGUAGES[language]["name"])
            rows.append(
                f'<tr><th scope="row">{name}</th>{cells}<td>{len(times)}</td></tr>'
            )
        tables.append(
            f'<table class="samples"><caption>{title}</caption><thead><tr>'
            '<th scope="col">Language</th><th scope="col">Lowest</th>'
            '<th scope="col">Median</th><th scope="col">Highest</th>'
            f'<th scope="col">Samples</th></tr></thead>{"".join(rows)}</table>'
        )
    return f'<div class="scroll">{"".join(tables)}</div>'


def sources(problem, entries):
    """Faun's program beside one other, chosen by buttons."""
    ours = FEATURED if FEATURED in entries else next(iter(entries))
    others = [language for language in entries if language != ours]
    buttons = "".join(
        f'<label><input type="radio" name="vs-{escape(problem)}" '
        f'class="vs-{escape(language)}"{" checked" if i == 0 else ""}>'
        f"{escape(LANGUAGES[language]['name'])}</label>"
        for i, language in enumerate(others)
    )
    panes = "".join(
        f'<div class="pane pane-{escape(language)}">'
        f"{source(problem, language, entries[language])}</div>"
        for language in others
    )
    return (
        f'<div class="sources"><div><h3>{escape(LANGUAGES[ours]["name"])}</h3>'
        f"{source(problem, ours, entries[ours])}</div>"
        '<div><div class="buttons" role="radiogroup" aria-label="Compare with">'
        f"<span>vs.</span>{buttons}</div>{panes}</div></div>"
    )


def source(problem, language, entry):
    spec = LANGUAGES[language]
    text = (PROBLEMS / problem / spec["source"]).read_text()
    return (
        f'<p class="secondary">{entry["source_bytes"]:,} bytes gzipped, '
        f"{len(text.splitlines()):,} lines</p>"
        f'<pre tabindex="0" aria-label="{escape(spec["name"])} source"><code>'
        f"{highlighted(text, language)}</code></pre>"
    )


def hardware(results):
    """The machine and compilers, leaving out what was not recorded."""
    machine = results["machine"]
    cores, l2, l3 = (machine.get(key) for key in ("cores", "l2", "l3"))
    threads = f"{machine['threads']} threads"
    facts = {
        "Measured on": results["date"][:10],
        "CPU": machine["cpu"],
        "Cores": f"{cores}, with {threads}" if cores else threads,
        "Cache": l3
        and f"{cache(l2)} L2 per core, {cache(l3)} L3 shared by the core's group",
        "Memory": machine.get("memory_gib") and f"{machine['memory_gib']} GiB usable",
        "System": machine.get("system"),
        "Kernel": f"Linux {machine['kernel']}",
        "Clock": machine.get("governor") and clock(machine),
        "Core used": f"CPU {results['cpu']}",
    }
    for language, version in results["versions"].items():
        facts[LANGUAGES[language]["name"]] = version
    items = "".join(
        f"<dt>{escape(name)}</dt><dd>{escape(fact)}</dd>"
        for name, fact in facts.items()
        if fact
    )
    return f"<dl>{items}</dl>"


def cache(written):
    """The kernel's `1024K` as `1 MiB`."""
    kibibytes = int((written or "0K").rstrip("K"))
    return f"{kibibytes // 1024} MiB" if kibibytes >= 1024 else f"{kibibytes} KiB"


def clock(machine):
    boost = {True: ", boost on", False: ", boost off"}.get(machine.get("boost"), "")
    return f"{machine['governor']} governor{boost}"


def section(problem, entries):
    measured_at = next(iter(entries.values()))["size"]
    at = f" Size {measured_at:,}." if measured_at else ""
    about = CONFIG["problems"][problem]["about"]
    charts = "".join(chart(entries, number) for number in range(len(METRICS)))
    return (
        f'<section id="{escape(problem)}"><h2>{escape(problem)}</h2>'
        f'<p class="secondary">{escape(about)}{at}</p>{charts}'
        f"<details><summary>How much the times varied</summary>{spread(entries)}"
        "</details><details><summary>Source code</summary>"
        f"{sources(problem, entries)}</details></section>"
    )


def page(results):
    by_problem = {}
    for entry in results["programs"]:
        by_problem.setdefault(entry["problem"], {})[entry["language"]] = entry
    buttons, descriptions, shown = [], [], []
    for number, (label, meaning, _, _) in enumerate(METRICS):
        checked = " checked" if number == 0 else ""
        buttons.append(
            f'<label><input type="radio" name="metric" id="m{number}"{checked}>'
            f"{escape(label)}</label>"
        )
        descriptions.append(
            f'<p class="metric m{number} secondary">{escape(meaning)} Lower is better.</p>'
        )
        shown.append(f"body:has(#m{number}:checked) .m{number}")
    chosen = ", ".join(
        f".sources:has(.vs-{language}:checked) .pane-{language}"
        for language in results["versions"]
    )
    tables = ", ".join(f"{rule}:is(table)" for rule in shown)
    style = f"{STYLE}{', '.join(shown)} {{ display: block; }}\n{tables} {{ display: table; }}\n{chosen} {{ display: block; }}\n"
    preview = ""
    if not results["guarded"] or results["sizes"] != "full":
        preview = (
            '<p class="preview"><strong>Preview.</strong> These numbers are from small '
            "sizes or a busy machine, so don't quote them.</p>"
        )
    names = [LANGUAGES[language]["name"] for language in results["versions"]]
    listed = escape(", ".join(names[:-1]) + " and " + names[-1])
    sections = "".join(section(*item) for item in by_problem.items())
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Faun benchmarks</title>
<meta name="description" content="The same programs in {listed}, compared.">
<style>{style}</style>
</head>
<body>
<header>
<h1>Faun benchmarks</h1>
<p>The same small programs in {listed}, each written as its language is usually
written, on one thread. Bars show the median of several samples, and the thin
line on each runs from the lowest to the highest. <a href="#methodology">How it is measured</a> and
<a href="#machine">on what machine</a>.</p>
{preview}
</header>
<main>
<fieldset><legend>What to compare</legend>{"".join(buttons)}</fieldset>
{"".join(descriptions)}
{sections}
</main>
<footer>
<section id="methodology"><h2>Methodology</h2>
{METHODOLOGY}
<p><a href="{REPOSITORY}#readme">The README</a> has the full rules, and
<a href="{REPOSITORY}/tree/main/results">the repository</a> has every sample.</p>
</section>
<section id="machine"><h2>Machine and compilers</h2>
{hardware(results)}
</section>
</footer>
</body>
</html>
"""


def main():
    if len(sys.argv) > 1:
        source = Path(sys.argv[1])
    else:
        published = sorted((ROOT / "results").glob("*.json"))
        if not published:
            raise SystemExit("results/ has nothing to show: run just bench first")
        source = published[-1]
    output = ROOT / "build/site/index.html"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page(json.loads(source.read_text())))
    print(output)


if __name__ == "__main__":
    main()
