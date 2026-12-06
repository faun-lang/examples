# Faun benchmarks

The same small programs in C, Rust, Go and [Faun](https://github.com/faun-lang/faun), each written as its language is usually written. For each, this measures what the compiler takes to build the program, and what the program takes to run.

[The results](https://faun-lang.github.io/benchmarks/) are charted on a site. [RESULTS.md](RESULTS.md) has them as tables, and [`results`](results) every published run's samples.

Whether a change to the compiler made its programs better is a different question, which `just eval` answers in Faun's own repo.

## Running

```console
$ nix develop
$ just test          # build every program and check what it prints
$ just quick         # measure at small sizes and print the report
$ just bench         # measure at full size, and write RESULTS.md
$ just serve         # show the results site
$ just update-faun   # move to the newest Faun
```

`just quick` and `just bench` take `--only NAME`, `--languages c,faun`, `--cpu N` and `--runs N`. `just bench` can be left running on a machine in use: see [Methodology](METHODOLOGY.md#quiet).

## What is here

- [`problems`](problems) has a folder for each problem: a README saying what it does, one program per language, and the output all must print.
- [`bench.toml`](bench.toml) holds the sizes and each language's build command.
- [`METHODOLOGY.md`](METHODOLOGY.md) has the rules for programs, what each number counts, and how `just bench` waits for a quiet machine.
- [`site`](site) is the results site, built by [Zola](https://www.getzola.org/). It keeps no copies: [`site_data.py`](site_data.py) gives it the numbers from `results`, the programs and READMEs from `problems`, and `METHODOLOGY.md`. `just serve` shows it, and GitHub Pages publishes it when any of them changes on main.

## Licenses

The benchmarks game's programs are under its [revised BSD license](LICENSE-benchmarks-game), and `khash.h` is under the MIT license it carries. The rest is under [this one](LICENSE).
