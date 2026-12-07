# Results

2026-12-06, AMD Ryzen 9 9950X 16-Core Processor, Linux 6.12.118, full sizes. [README.md](README.md) says what is measured. Each figure is the median of its samples, and `Times` is the time as a multiple of the fastest.

- gcc (GCC) 15.3.0
- rustc 1.95.0 (59807616e 2026-04-14) (built from a source tarball)
- go version go1.26.10 linux/amd64
- faun 0.1.0 (a8d519b)

## hello

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 288 µs | 3.10  | 198 k        | 2.09 MB | 14.4 kB | 90 B   |
| Rust | 373 µs | 4.01  | 359 k        | 2.21 MB | 394 kB  | 60 B   |
| Go   | 725 µs | 7.79  | 469 k        | 1.51 MB | 1.6 MB  | 85 B   |
| Faun | 93 µs  | 1.00  | 40           | 24.6 kB | 225 B   | 115 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 28.7 ms | 33.6 ms  | 236 M        | 10.6 MB |
| Rust | 89.5 ms | 92.4 ms  | 320 M        | 37.1 MB |
| Go   | 66.5 ms | 126 ms   | 575 M        | 38.5 MB |
| Faun | 13.5 ms | 13.5 ms  | 88.9 M       | 9.13 MB |

## shapes, 5,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 362 ms | 1.45  | 10.4 G       | 2.46 MB | 14.5 kB | 554 B  |
| Rust | 250 ms | 1.00  | 5.88 G       | 2.24 MB | 406 kB  | 539 B  |
| Go   | 338 ms | 1.35  | 7.81 G       | 6.95 MB | 1.7 MB  | 619 B  |
| Faun | 941 ms | 3.77  | 18.8 G       | 685 MB  | 18.8 kB | 476 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 44.4 ms | 50.2 ms  | 316 M        | 10.9 MB |
| Rust | 212 ms  | 214 ms   | 1.1 G        | 46.5 MB |
| Go   | 76.5 ms | 144 ms   | 656 M        | 42.9 MB |
| Faun | 33.3 ms | 33.2 ms  | 303 M        | 14.7 MB |

## quicksort, 3,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 251 ms | 1.06  | 3.76 G       | 26.1 MB | 14.5 kB | 419 B  |
| Rust | 236 ms | 1.00  | 2.95 G       | 25.9 MB | 406 kB  | 355 B  |
| Go   | 264 ms | 1.12  | 3.15 G       | 65.3 MB | 1.68 MB | 395 B  |
| Faun | 1.51 s | 6.40  | 28.4 G       | 772 MB  | 18.8 kB | 321 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 75.5 ms | 82 ms    | 721 M        | 10.5 MB |
| Rust | 179 ms  | 182 ms   | 814 M        | 45.3 MB |
| Go   | 74.9 ms | 144 ms   | 637 M        | 42.5 MB |
| Faun | 34.2 ms | 34.1 ms  | 310 M        | 14.5 MB |

## binary-search-tree, 2,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 833 ms | 1.03  | 3.47 G       | 66.3 MB | 18.6 kB | 440 B  |
| Rust | 850 ms | 1.05  | 2.71 G       | 66.2 MB | 406 kB  | 433 B  |
| Go   | 812 ms | 1.00  | 4.86 G       | 53.6 MB | 1.68 MB | 438 B  |
| Faun | 1.67 s | 2.06  | 15.9 G       | 368 MB  | 17.8 kB | 398 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 117 ms  | 123 ms   | 1.26 G       | 13 MB   |
| Rust | 170 ms  | 173 ms   | 755 M        | 44.2 MB |
| Go   | 76.5 ms | 144 ms   | 640 M        | 41.4 MB |
| Faun | 33.2 ms | 33.3 ms  | 291 M        | 13.9 MB |

## binary-trees, 21

Running:

|      | Time    | Times | Instructions | Memory | Binary  | Source |
| ---- | ------- | ----- | ------------ | ------ | ------- | ------ |
| C    | 7.08 s  | 1.49  | 118 G        | 271 MB | 18.6 kB | 650 B  |
| Rust | 4.98 s  | 1.05  | 140 G        | 271 MB | 402 kB  | 519 B  |
| Go   | 13.66 s | 2.87  | 298 G        | 288 MB | 1.68 MB | 476 B  |
| Faun | 4.76 s  | 1.00  | 97.2 G       | 201 MB | 16.4 kB | 503 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 152 ms  | 158 ms   | 1.98 G       | 20 MB   |
| Rust | 154 ms  | 156 ms   | 653 M        | 43.5 MB |
| Go   | 72.1 ms | 135 ms   | 610 M        | 39.1 MB |
| Faun | 25.8 ms | 25.7 ms  | 218 M        | 12 MB   |

## k-nucleotide, 2,500,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 316 ms | 1.00  | 6.37 G       | 18.7 MB | 18.6 kB | 1484 B |
| Rust | 700 ms | 2.21  | 14.1 G       | 23.3 MB | 451 kB  | 931 B  |
| Go   | 643 ms | 2.03  | 11.6 G       | 31.7 MB | 1.7 MB  | 910 B  |
| Faun | 997 ms | 3.15  | 19.6 G       | 533 MB  | 33.5 kB | 808 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 150 ms  | 155 ms   | 1.64 G       | 15 MB   |
| Rust | 226 ms  | 494 ms   | 3.57 G       | 59.8 MB |
| Go   | 74 ms   | 166 ms   | 788 M        | 43.4 MB |
| Faun | 71.4 ms | 71.2 ms  | 975 M        | 22.4 MB |

## fannkuch-redux, 11

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 1.80 s | 1.00  | 16.3 G       | 2.32 MB | 14.5 kB | 504 B  |
| Rust | 1.94 s | 1.07  | 13.7 G       | 2.21 MB | 398 kB  | 512 B  |
| Go   | 1.86 s | 1.03  | 20.9 G       | 1.53 MB | 1.68 MB | 503 B  |
| Faun | 2.58 s | 1.43  | 50.8 G       | 61.4 kB | 21.4 kB | 640 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 62.8 ms | 68.5 ms  | 476 M        | 10.2 MB |
| Rust | 191 ms  | 193 ms   | 888 M        | 45.5 MB |
| Go   | 73.7 ms | 138 ms   | 628 M        | 39.8 MB |
| Faun | 36 ms   | 35.9 ms  | 334 M        | 14.7 MB |

## run-length, 2,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 918 ms | 1.89  | 22.3 G       | 2.36 MB | 14.5 kB | 251 B  |
| Rust | 869 ms | 1.79  | 14.3 G       | 2.37 MB | 406 kB  | 287 B  |
| Go   | 486 ms | 1.00  | 6.31 G       | 6.99 MB | 1.68 MB | 355 B  |
| Faun | 2.23 s | 4.58  | 45.4 G       | 700 MB  | 11.4 kB | 292 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 43.1 ms | 49.1 ms  | 293 M        | 10.4 MB |
| Rust | 171 ms  | 232 ms   | 1.08 G       | 47.3 MB |
| Go   | 77 ms   | 144 ms   | 629 M        | 42.1 MB |
| Faun | 26.9 ms | 26.9 ms  | 228 M        | 12.5 MB |

## word-frequency, 10,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 544 ms | 1.35  | 5.47 G       | 5.39 MB | 14.5 kB | 719 B  |
| Rust | 403 ms | 1.00  | 6.07 G       | 82.3 MB | 427 kB  | 402 B  |
| Go   | 492 ms | 1.22  | 7.68 G       | 198 MB  | 1.71 MB | 450 B  |
| Faun | 904 ms | 2.24  | 13.3 G       | 175 MB  | 23.1 kB | 439 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 116 ms  | 121 ms   | 1.01 G       | 13.9 MB |
| Rust | 233 ms  | 486 ms   | 2.7 G        | 57.9 MB |
| Go   | 82 ms   | 174 ms   | 788 M        | 43.9 MB |
| Faun | 42.3 ms | 42.3 ms  | 396 M        | 16 MB   |

## calculator, 5,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 657 ms | 1.00  | 8.39 G       | 2.4 MB  | 14.5 kB | 529 B  |
| Rust | 747 ms | 1.14  | 9.34 G       | 2.27 MB | 406 kB  | 606 B  |
| Go   | 1.32 s | 2.01  | 22.4 G       | 6.92 MB | 1.68 MB | 699 B  |
| Faun | 2.01 s | 3.06  | 37.1 G       | 871 MB  | 22.3 kB | 575 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 65.8 ms | 71.9 ms  | 500 M        | 10.8 MB |
| Rust | 213 ms  | 216 ms   | 1.03 G       | 45 MB   |
| Go   | 76.3 ms | 148 ms   | 654 M        | 42.5 MB |
| Faun | 37.4 ms | 37.3 ms  | 327 M        | 15.7 MB |

## json, 500,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 1.45 s | 1.09  | 14.4 G       | 1260 MB | 18.6 kB | 1920 B |
| Rust | 1.58 s | 1.18  | 15.8 G       | 1337 MB | 419 kB  | 1908 B |
| Go   | 1.34 s | 1.00  | 20.5 G       | 1079 MB | 1.69 MB | 1661 B |
| Faun | 3.78 s | 2.83  | 41.5 G       | 2786 MB | 64 kB   | 1704 B |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 143 ms  | 144 ms   | 1.16 G       | 13.4 MB |
| Rust | 321 ms  | 421 ms   | 2.19 G       | 52.8 MB |
| Go   | 80.5 ms | 164 ms   | 791 M        | 43.1 MB |
| Faun | 93 ms   | 92.6 ms  | 1.08 G       | 29.7 MB |

## interpreter, 4,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 1.40 s | 1.07  | 23.4 G       | 2.83 MB | 14.5 kB | 1567 B |
| Rust | 1.84 s | 1.40  | 44.1 G       | 3.14 MB | 423 kB  | 1499 B |
| Go   | 1.31 s | 1.00  | 28.9 G       | 5.55 MB | 1.72 MB | 1297 B |
| Faun | 2.44 s | 1.86  | 62.4 G       | 954 kB  | 35.8 kB | 1404 B |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 102 ms  | 107 ms   | 764 M        | 11.4 MB |
| Rust | 313 ms  | 427 ms   | 2.22 G       | 53.3 MB |
| Go   | 77.7 ms | 161 ms   | 704 M        | 38.7 MB |
| Faun | 54.1 ms | 53 ms    | 489 M        | 19.7 MB |

## n-body, 50,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 1.70 s | 1.40  | 27.5 G       | 2.32 MB | 14.8 kB | 1166 B |
| Rust | 1.21 s | 1.00  | 17.3 G       | 2.24 MB | 427 kB  | 1493 B |
| Go   | 2.57 s | 2.12  | 37.6 G       | 1.55 MB | 1.68 MB | 1213 B |
| Faun | 2.21 s | 1.82  | 53.7 G       | 53.2 kB | 15.8 kB | 1557 B |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 92.2 ms | 97.8 ms  | 764 M        | 14.4 MB |
| Rust | 176 ms  | 178 ms   | 913 M        | 44.7 MB |
| Go   | 73.3 ms | 138 ms   | 623 M        | 38.5 MB |
| Faun | 63.9 ms | 63.6 ms  | 737 M        | 15.8 MB |

## spectral-norm, 5,500

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 622 ms | 1.00  | 11 G         | 2.45 MB | 18.6 kB | 378 B  |
| Rust | 913 ms | 1.47  | 20.3 G       | 2.36 MB | 427 kB  | 417 B  |
| Go   | 934 ms | 1.50  | 23.3 G       | 3.4 MB  | 1.68 MB | 427 B  |
| Faun | 1.39 s | 2.23  | 49.6 G       | 430 kB  | 21.4 kB | 535 B  |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 120 ms  | 126 ms   | 1.06 G       | 16.9 MB |
| Rust | 218 ms  | 220 ms   | 1.01 G       | 45.1 MB |
| Go   | 73.2 ms | 137 ms   | 629 M        | 39.1 MB |
| Faun | 65.3 ms | 65 ms    | 712 M        | 17.5 MB |

## sha256, 500,000,000

Running:

|      | Time   | Times | Instructions | Memory  | Binary  | Source |
| ---- | ------ | ----- | ------------ | ------- | ------- | ------ |
| C    | 1.20 s | 1.00  | 32.1 G       | 2.36 MB | 14.5 kB | 1230 B |
| Rust | 1.20 s | 1.00  | 31 G         | 2.29 MB | 406 kB  | 1390 B |
| Go   | 1.45 s | 1.21  | 37.5 G       | 1.62 MB | 1.68 MB | 1281 B |
| Faun | 2.06 s | 1.72  | 72.6 G       | 180 kB  | 12.8 kB | 1629 B |

Compiling:

|      | Time    | CPU time | Instructions | Memory  |
| ---- | ------- | -------- | ------------ | ------- |
| C    | 73 ms   | 79.1 ms  | 622 M        | 10.4 MB |
| Rust | 166 ms  | 210 ms   | 1 G          | 48.8 MB |
| Go   | 75.5 ms | 143 ms   | 653 M        | 42.2 MB |
| Faun | 30.1 ms | 30.1 ms  | 263 M        | 13.8 MB |

Geometric mean of running time as a multiple of the fastest, hello aside: C 1.18, Rust 1.20, Go 1.37, Faun 2.44. It is over 14 programs, and says less than any one of them.
