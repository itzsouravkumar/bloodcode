# Bloodcode performance report

*31 December 2026 · Bloodcode 0.0.1 preview · Zed 1.33.0 · VS Code 1.151.1 · Blood 0.0.28*

Bloodcode led on **8 of 14 metrics** in this sample. Six describe startup and resource use. Two describe the slow end of insertion times and gaps between scroll updates. Each metric counts once, including correlated measurements. Ties do not count as wins. Only the scroll rate favors higher values. Installation size and internal optimization trials are separate.

The editors start different services. A visible window can precede an editable file. Directory reads measure discovery, not language-server readiness.

[Launch data](benchmarks/results/v3/stdlib.csv) · [Optimization data](benchmarks/results/v3/changes.csv) · [Report datasets](benchmarks/results/v3/)

## Launch and memory

![Launch and memory comparison on the Blood standard library](benchmarks/results/v3/launch.svg)

| Metric | Bloodcode | Zed | VS Code |
|---|---:|---:|---:|
| First launch, single run (ms) | 293.82 | 983.20 | 1,017.33 |
| Returning launch, median (ms) | 312.00 | 580.14 | 640.05 |
| Returning launch, range (ms) | 302.77–341.01 | 515.81–807.30 | 630.87–666.84 |
| Footprint at 8 s (MiB) | 82.14 | 159.85 | 1,408.20 |
| Resident set at 8 s (MiB) | 91.97 | 197.03 | 1,514.19 |
| CPU time through 8 s (s) | 0.38 | 1.83 | 12.74 |
| Idle wakeups through 8 s | 7 | 371 | 86 |

Tested on an Apple M4 with 16 GiB RAM running macOS 27.3.1. Each editor opened the same folder of 681 Blood standard library files in rotating order across 12 launches, with fresh profiles for Zed and VS Code and extensions disabled in VS Code. Timing stops when the first window of at least 500 × 300 points becomes visible.

Resource figures are medians of the three returning launches sampled at eight seconds, summing live processes in each editor's tree. RSS counts shared pages per process, and CPU sums across cores. All 12 runs completed with full process accounting — see [launch.csv](benchmarks/results/v3/launch.csv) for full ranges and [resamples.csv](benchmarks/results/v3/resamples.csv) for the empty retry log.

## Typing, scrolling and discovery

![Typing and scrolling tail latency on Linux](benchmarks/results/v3/interaction.svg)

| Metric | Bloodcode | Zed | VS Code |
|---|---:|---:|---:|
| Insertion median (ms) | 18.93 | 16.87 | 15.96 |
| Backspace median (ms) | 18.56 | 17.18 | 14.89 |
| Backspace p95 (ms) | 20.15 | 40.01 | 18.43 |
| Visible updates per second | 59.31 | 48.98 | 59.64 |
| First directory read (ms) | 175.57 | 114.03 | 3,889.77 |
| All 20 directories read (ms) | 175.57 | 132.56 | 3,894.69 |
| Insertion p95 (ms) | 20.79 | 34.97 | 21.22 |
| Frame gap p95 (ms) | 18.63 | 35.97 | 19.42 |

VS Code had the lowest median insertion and deletion latency. Zed finished directory discovery first. Bloodcode recorded the lowest insertion p95 and frame gap p95. The observed scroll rates for Bloodcode and VS Code were within 0.33 updates per second.

One VS Code tree run had no reads before Quick Open at six seconds. The other two reads finished before the cutoff, so the larger of those times determines the three-run median. See the [session logs](https://github.com/itzsouravkumar/bloodcode/tree/main/benchmarks/results/v3/linux).

Input and scrolling ran inside an offline Ubuntu 26.04 ARM64 VM (4 vCPUs, 3,500 MiB RAM) using Xvfb at 1,400 × 900 with Mesa 26.2.4 software rendering. Each editor received the same 6,000-line fixture over three launches in rotating order, pooling 60 insertions and nine three-second scroll runs. Timing runs from event dispatch to a visible pixel change, so it includes observer overhead and leaves out physical display latency.

All 18 scored sessions finished cleanly. The full methodology is in the [virtual display protocol](benchmarks/x11/README.md), and the reported summary is in [interaction.csv](benchmarks/results/v3/interaction.csv).

## Installation size

![Installed disk footprint of Bloodcode, Zed and VS Code](benchmarks/results/v3/install_size.svg)

| Platform | Bloodcode | Zed | VS Code |
|---|---:|---:|---:|
| macOS ARM64 | 2.6 MiB (7 files) | 191.4 MiB (8 files) | 939.5 MiB (3,607 files) |
| Linux ARM64 | 11.3 MiB (7 files) | 203.0 MiB (15 files) | 893.4 MiB (2,773 files) |

Measured as allocated disk blocks via `du -sk` divided by 1,024; raw file counts and byte totals are in [install_size.csv](benchmarks/results/v3/install_size.csv). On macOS, Bloodcode leans on the system graphics frameworks. On Linux, it bundles the 9.1 MiB `libwgpu_native.so` renderer.

Download sizes are similarly lean ([artifact_size.csv](benchmarks/results/v3/artifact_size.csv)): **1.72 MiB** for the macOS DMG and **4.31 MiB** for the Linux ARM64 tarball, compared with 88.90 MiB and 324.06 MiB for the matched Linux Zed and VS Code archives. See the [platform guide](PLATFORMS.md) for install notes.

## Optimization trials

![Bloodcode before and after optimization](benchmarks/results/v3/changes.svg)

To verify where our work paid off, we ran four alternating AB/BA pairs per host comparing revision `7027340` against the current build on identical workloads ([changes.csv](benchmarks/results/v3/changes.csv) · [Mac hashes](benchmarks/results/v3/mac.sha256) · [Linux hashes](benchmarks/results/v3/linux.sha256) · [session log](benchmarks/results/v3/status.txt)).

| Workload | Before | After | Change |
|---|---:|---:|---:|
| Quick Open, 10,000 paths | 756.21 µs | 381.56 µs | 49.5% faster |
| Document miss, 200,000 lines | 9.103 ms | 8.522 ms | 6.4% faster |
| Scroll preparation (CPU) | 88.58 µs | 17.88 µs | 79.8% faster |
| Typing preparation (CPU) | 88.29 µs | 19.79 µs | 77.6% faster |
| Single-line edit and undo (100 KB line) | 21.67 µs | 10.08 µs | 53.5% faster |
| Visible insertion on Xvfb | 23.27 ms | 18.25 ms | 21.6% faster |
| Scroll updates on Xvfb | 40.66/s | 59.31/s | 45.9% higher |

Four changes drove most of the jump:

- **Quick Open** filters paths directly without allocating and lowercasing every candidate.
- **Single-line edits** copy surviving bytes in a single allocation instead of churning intermediate strings.
- **Viewport rendering** reuses cached token spans once text and lexer context match.
- **Linux drawing** emits solid surfaces as two triangles and skips occluded background fills.

The Mac CPU harness ([paired.blood](src/tools/paired.blood)) stops before GPU submission; the Xvfb runs reuse the same X11 protocol in a dedicated session (80 insertions, 80 deletions, and 12 three-second scroll runs per build). Because the changes shipped together, this measures their combined effect rather than each commit in isolation.

## Search and compiler trade-offs

![Workspace search and compiler worker count](benchmarks/results/v2/performance.svg)

When a folder opens, a background worker indexes paths and compact content filters between jobs ([index.blood](src/workspace/index.blood)). Across 16 fresh runs over the 684-file Blood standard library (26 MB total), listing paths took **2.37 ms** and building filters took **41.90 ms**, using **1.03 MiB** of filter data. Queries arriving before the index finishes simply scan files directly.

| Query (median, 16 pairs) | Direct scan | With index |
|---|---:|---:|
| Absent string | 25.58 ms | 4.03 ms |
| 32 matches | 25.64 ms | 4.66 ms |
| Common (200 results) | 2.57 ms | 2.79 ms |
| Short query (200 results) | 2.35 ms | 2.27 ms |

Queries shorter than eight bytes bypass the negative filter.

On the compiler side, bounding worker concurrency trades wall time for noticeably lower peak RAM during a full check (four fresh source copies per setting, shared system caches):

| Workers | Peak footprint | Wall time |
|---|---:|---:|
| Auto | 892.20 MiB | 4.12 s |
| 4 workers | 727.40 MiB | 4.55 s |
| 2 workers | 685.23 MiB | 6.21 s |
| 1 worker | 693.52 MiB | 12.37 s |

You can override the default with `BLOOD_JOBS` (for example `make run-low-memory` uses two workers).

## Scope and notes

- Each panel uses its own zero-based linear scale. No combined score is calculated, and macOS and Linux timings are never divided by one another.
- Hardware display latency, full semantic indexing across large repositories, and broad language-server benchmarks are not yet covered here.
- See [SECURITY.md](SECURITY.md) for the editor’s safeguards and limitations.

## Reproduce

Run `make charts website` to validate the saved performance samples and regenerate the site. The following commands collect fresh measurements on a configured Mac. Keep new results separate from the published data.

```sh
make sources deps package driver workloads reporter
./build/compare --stdlib >build/resamples.csv 2>build/stdlib.csv
make paired-bench
make index-bench memory-bench
```

For the before/after comparison, build [paired.blood](src/tools/paired.blood) and [workloads.blood](src/tools/workloads.blood) against a clean checkout of `7027340` and run `./build/workloads --paired` on both checkouts. See [SHA256SUMS.txt](docs/downloads/SHA256SUMS.txt) for release hashes, the [virtual display protocol](benchmarks/x11/README.md) for the Linux harness, and the [report datasets](benchmarks/results/v3/) for the published CSVs and charts.
