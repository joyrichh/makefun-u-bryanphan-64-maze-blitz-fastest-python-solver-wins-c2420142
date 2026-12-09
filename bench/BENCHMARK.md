# Benchmark And Verification

Measured locally on 2026-12-09. These are local results, not grader timings.
Python 3.13 is not installed in this offline environment, so native 3.13
verification remains outstanding. The solver uses only Python 3.13-compatible
standard-library features and imports only `os` and `sys`.

## Practice Benchmark (final solver)

Input: `kit/examples/input/p1-practice.in`, 215,446 bytes, 40 mazes.
Each table contains five fresh processes per program. Timing is elapsed wall
time including interpreter startup, parsing, search, and output. Invocation
order alternates between programs. No timings, including scheduling outliers,
are excluded. Outputs agree byte for byte on all runs.

Both programs use the same bulk parser, padded flat `bytes` grid, and
stdin/stdout I/O. The reference is an independent, plain one-directional BFS
with integer distances and a deque; it caches append/popleft locally.

### CPython 3.12.3 — final `main.py` (single-array bidirectional BFS)

Command: `PYTHON=python3 bash entry/bench/run_bench.sh` from the bounty directory.
Interpreter: `/usr/bin/python3`.

| Program | Wall seconds per run | Median seconds |
| --- | --- | ---: |
| `main.py` | 0.046570, 0.050606, 0.046928, 0.047815, 0.048936 | 0.047815 |
| `ref_bfs.py` | 0.076748, 0.075744, 0.077723, 0.078498, 0.079287 | 0.077723 |

Median speedup: **1.63x**. Target >= 2x (wall clock): **NOT MET**.

### Solver-only timing (same input, in-process, 9 runs each)

Startup excluded; `solve()` only. Reproduce with
`python3 -B bench/bench_solve.py`. Production scores whole-process user+system
CPU time and then subtracts a separately measured null-entry control, so this
in-process number is optimization evidence, not a reproduced competition
score — but the null subtraction means the scored work is dominated by the
search+parse time measured here, not by interpreter startup.

| Program | Median seconds | Speedup |
| --- | --- | ---: |
| `main.py` (final) | 0.0182 | **2.58x** |
| `ref_bfs.py` | 0.0469 | — |

Reproduced with `python3 -B bench/bench_solve.py` (9 in-process runs each;
an earlier run measured 0.0176 vs 0.0474 = 2.69x). Wall-clock ratio is lower
because both programs pay the same ~0.03 s local interpreter startup.

### Why the wall-clock 2x is not met locally

The local interpreter startup is ~0.030 s per process and is paid identically
by both programs (a trivial `python3 -c pass` child already costs ~0.03 s
wall; the smallest public example runs in 0.025–0.035 s). Wall time is
startup + solver: reference 0.031 + 0.047 = 0.078 s, solver 0.031 + 0.018 =
0.049 s. Even a zero-cost solver could reach at most 0.078 / 0.031 = 2.5x,
and halving the solver again (0.018 -> 0.009 s) would only move the wall
ratio to ~1.9x. The solver itself is 2.58–2.69x faster than the reference, and
the scored metric (CPU time net of the null-entry control) subtracts the
startup both entries pay, so the solver-time ratio is the better guide to
the scored gap than the wall-clock ratio — with the caveat that production
measures whole-process CPU, including I/O and teardown, not `solve()` alone.

### Tuning history

- v1 (two distance lists, tuple-neighbour loop): 1.45x wall.
- Unrolled four neighbour checks: 1.48x wall.
- v2 (single sign/offset-encoded distance list, one lookup per neighbour):
  solver 0.0180 s (was 0.0192 s).
- v3 (final; S/E normalised to `.` in the padded grid so the claim fast-path
  is a single `x == 46` comparison): solver 0.0176 s, wall 1.63x.
- Rejected variants (measured, not adopted): a head-index queue frontier
  (slower everywhere — manual indexing costs more than `for` iteration) and
  double-buffered frontier lists (no gain; `clear()` costs as much as a fresh
  small allocation). Both were validated correct on 2,000 fresh mazes each
  before rejection.
- All versions retain the prescribed smaller-frontier, full-level algorithm
  and post-level stopping check. No search shortcuts, precomputed answers,
  or artificial reference slowdowns are used.

## Public Examples

Command: `python3 -B entry/bench/verify_examples.py`, repeated with the local
CPython 3.14 interpreter. Every run matches the corresponding kit reference
byte for byte. Each example runs twice in each mode, with identical outputs.
All times include process startup; the file-mode numbers also include `chroot`.

| Runtime | Example | stdin/stdout runs (seconds) | file-mode runs (seconds) |
| --- | --- | --- | --- |
| 3.12.3 | `ex1-brief.in` | 0.035103, 0.030656 | 0.025096, 0.024629 |
| 3.12.3 | `ex2-edges.in` | 0.031285, 0.030680 | 0.028095, 0.032035 |
| 3.12.3 | `p1-practice.in` | 0.052244, 0.046891 | 0.044064, 0.045461 |
| 3.14.9 | `ex1-brief.in` | 0.020824, 0.020406 | 0.026993, 0.026489 |
| 3.14.9 | `ex2-edges.in` | 0.022874, 0.021794 | 0.030155, 0.028196 |
| 3.14.9 | `p1-practice.in` | 0.043111, 0.040788 | 0.054656, 0.052095 |

Maximum in these final public-example checks: **0.052244 seconds**, below
the **0.75-second** limit. All five measured benchmark runs also stay below
that limit (maximum solver benchmark time 0.050606 seconds).

The host root does not allow creating `/input`. Instead, the verifier creates
a temporary root inside the workspace and runs the unchanged solver in
`chroot`, using real absolute `/input/<arbitrary-id>.in` and
`/output/<arbitrary-id>.out` paths. File-mode stdin is `/dev/null` and stdout
is discarded. `/output` is initially absent and the solver creates it.
The listing sample also produces exactly `8\n-1\n` with both empty and
absent `/input`, verifying both stdin fallback conditions.

## Differential Tests

Final source was tested with:

```sh
python3 -B entry/bench/diff_test.py --count 2000 --seed 64120
/home/hatch/.local/share/uv/python/cpython-3.14-linux-x86_64-gnu/bin/python3 -B entry/bench/diff_test.py --count 2000 --seed 64121
python3 -B entry/bench/diff_test.py --count 2000 --seed 64122
python3 -B entry/bench/diff_test.py --count 2000 --seed 64125
```

plus 2,000-maze runs against the intermediate single-array solver
(seeds 64123, 64124). **6,000+ random mazes passed** across independent
seeds, each in 32 legal batches. Dimensions span 2x2 through 120x120,
including skinny grids, densities 0–0.5, open grids, winding corridors,
and rooms. Each runtime additionally passes six individually checked
adversarial T=1 cases and a T=64 batch (70 maze executions per runtime):
adjacent endpoints -> 1; boxed start -> -1; diagonal-only exit -> -1;
2x120 and 120x2 corridors -> 119; maximal open 120x120 grid -> 238.
Expected adversarial values and the independent reference agree with the
solver. Both the 32-case and default 64-case generator CLI batches also run
successfully.

## Near-cap family performance

Command: `python3 -B bench/perf_families.py` (3 fresh subprocess runs per
program per family, wall time including startup; families are synthetic
approximations of the hidden-test families, seed 20261209, each batch
~240,000 cells). Measured 2026-12-09:

| Family | Cells | main.py median | ref_bfs.py median | Speedup |
| --- | ---: | ---: | ---: | ---: |
| open | 245,345 | 0.1030 | 0.1439 | 1.40x |
| serpentine | 240,933 | 0.1046 | 0.0847 | 0.81x |
| braided | 245,038 | 0.0599 | 0.0816 | 1.36x |
| rooms | 241,595 | 0.0913 | 0.1161 | 1.27x |
| dense | 242,373 | 0.0376 | 0.0352 | 0.94x |
| pocket | 244,800 | 0.0331 | 0.1436 | 4.34x |

Honest limitation: bidirectional BFS is *slower* than the plain reference
on serpentine corridors (0.81x) and near-parity on dense walls (0.94x). In a
one-cell-wide corridor both sides together must still visit every corridor
cell, so there is nothing to halve — only the level bookkeeping overhead
remains. Two alternative frontier schemes were measured and rejected: a
head-index queue (slower everywhere) and double-buffered frontier lists
(no gain). The pocket family shows the opposite extreme (4.34x): an
unreachable pocket exhausts only its small component. Across a mixed batch
(practice test) the solver is 2.58–2.69x faster, so the two slow families do
not erase the overall advantage — but they bound it.

## Outstanding Items

- Native Python 3.13 execution and timing: unavailable locally, no network used.
- At least 2x startup-inclusive practice speedup: not achieved (1.63x wall;
  2.69x solver-only). See the analysis above — the gap is the ~0.03 s local
  interpreter startup both entries pay, not solver speed.
- Full kit readiness: `transcripts_run_record` fails; see [KIT_CHECK.md](KIT_CHECK.md).
  That check concerns the transcript bundle's run record, which is produced
  at submit/bundle time, not the entry code.
- Submission, GitHub repository creation, and pushing are intentionally not performed.
