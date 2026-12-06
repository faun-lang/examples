# Faun benchmarks

The same small programs in C, Rust, Go and [Faun](https://github.com/faun-lang/faun), each written as its language is usually written. For each, this measures what the compiler takes to build the program, and what the program takes to run.

[The results](https://faun-lang.github.io/benchmarks/) are charted on a page that `just site` builds. [RESULTS.md](RESULTS.md) has them as tables, and [`results`](results) every published run's samples.

Whether a change to the compiler made its programs better is a different question, which `just eval` answers in Faun's own repo.

## Running

```console
$ nix develop
$ just test          # build every program and check what it prints
$ just quick         # measure at small sizes and print the report
$ just bench         # measure at full size, and write RESULTS.md
$ just site          # build the page of the latest results
$ just update-faun   # move to the newest Faun
```

`just quick` and `just bench` take `--only NAME`, `--languages c,faun`, `--cpu N` and `--runs N`. `just bench` can be left running on a machine in use: see [Quiet](#quiet).

## Problems

| Problem        | What it stresses                            |
| -------------- | ------------------------------------------- |
| hello          | nothing: what a language costs at the least |
| binary-trees   | making and freeing millions of small nodes  |
| n-body         | floating-point arithmetic on small records  |
| k-nucleotide   | a hash map under load                       |
| fannkuch-redux | short arrays changed in place               |
| spectral-norm  | floating-point arithmetic over long arrays  |
| sha256         | 32-bit arithmetic and bit operations        |
| word-frequency | strings, a string-keyed map and a sort      |
| json           | parsing, nested values and building text    |
| interpreter    | branches, pattern matching and calls        |

binary-trees, n-body, k-nucleotide, fannkuch-redux and spectral-norm are from the [benchmarks game](https://benchmarksgame-team.pages.debian.net/benchmarksgame/), as are their C programs. The rest are this repo's own. Inputs are made from fixed seeds by [`inputs.py`](inputs.py) and [`tools/fasta.c`](tools/fasta.c). Each folder in [`problems`](problems) holds one program per language and the output all must print. [`bench.toml`](bench.toml) holds the sizes and each language's build command.

## Rules for programs

- One program per language, written plainly, as one would in code others will read. Where one is slow, the compiler is what should change.
- The same algorithm and the same work. In binary-trees every node is a heap allocation, the leaves among them; in k-nucleotide each length of run is counted in a pass of its own, into a hash map keyed by the bases packed into a 64-bit word.
- One thread. Go's garbage collector may start others, which share the one CPU.
- No intrinsics, no `unsafe`, no hints to the compiler.
- The standard library only, except where a language has nothing for the job. C has no hash map, so its k-nucleotide and word-frequency use klib's `khash.h`. Its k-nucleotide also brings its own cheap hash function, where Rust, Go and Faun use their default.

- What a problem is about is written out, even where a standard library has it: SHA-256, whose Go version is hand-written assembly, and JSON.

## What is measured

**Running**, pinned to one CPU with the languages taking turns:

- **Time:** elapsed, from the program's start to its exit.
- **Instructions:** run in user space. They hold still on a busy machine, so they are good for following one language over time. They are not seconds, so compare languages by time.
- **Memory:** peak resident memory. The kernel's count can be off by about a quarter of a megabyte. C and Rust load the C library, which is most of what hello shows; Faun has none.
- **Binary:** the stripped program's size. C and Rust link the C library dynamically, so it is not counted; Go's and Faun's programs stand alone.
- **Source:** comments removed, white space collapsed, and the rest compressed by gzip at its lowest level, as the benchmarks game scores it. It stands for how long and intricate a program is, since long names and repeated lines compress to little.

**Compiling**, on every CPU, as compilers are used:

- **Time**, **CPU time** and **instructions:** of the compiler and every process it starts, the assembler and linker among them.
- **Memory:** the peak of all those processes together, from a cgroup of their own. It leaves out files already in the page cache, so a compiler's own code is mostly not counted.

Every build starts from a fresh copy of the source that no cache has seen. Standard libraries are compiled already: C's and Rust's come that way, and Go's is built once before anything is measured. Faun has no such library and compiles what a program uses of its own each time.

Every compiler builds for baseline x86-64 at its usual release setting. Nixpkgs' hardening flags are turned off, since C alone would pay for them.

Each figure reported is the least of its samples, as the benchmarks game does, since other work only ever adds. The page also draws the range up to the highest. The JSON keeps them all, and describes the machine.

## Quiet

`just bench` measures only while the rest of the machine is quiet. It waits for ten quiet seconds, then watches how much processor time goes to anything else while each sample runs. A sample is thrown away, and taken again after the next quiet spell, when other work kept busy:

- more than one and a half threads, anywhere on the machine, or
- more than a twentieth of a thread on the core the program is pinned to, its other thread included.

A run waits up to 12 hours in all, or `--wait HOURS`, then gives up and publishes nothing. Its samples are kept after each one, so running it again goes on from where it stopped, even after a reboot. A sample is used again only while the program, its compiler, its size and the machine are the same; `--restart` forgets them all. `--noisy` measures regardless, and the report says so; `just quick` does this. The limits are in [`quiet.py`](quiet.py).

CI builds and checks every program but times nothing, since a shared machine's times say little.

## Licenses

The benchmarks game's programs are under its [revised BSD license](LICENSE-benchmarks-game), and `khash.h` is under the MIT license it carries. The rest is under [this one](LICENSE).
