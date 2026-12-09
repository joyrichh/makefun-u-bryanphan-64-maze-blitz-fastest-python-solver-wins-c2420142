# Single-array bidirectional BFS — file-first deterministic maze solver

[![Make.Fun competition](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Live rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/joyrichh/makefun-u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Live reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/joyrichh/makefun-u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).
Python 3.13, standard library only, deterministic, no dependencies or network.

## Run

```sh
python3.13 main.py
```

**File mode takes precedence:** when `/input` contains a regular file, the solver
reads that single `<id>.in` and writes `/output/<id>.out`, creating `/output` if
needed. It does not need stdin and does not print answers to stdout in this mode.
With no input file (including an absent or empty `/input`), use stdin/stdout:

```sh
python3.13 main.py < ../kit/examples/input/ex1-brief.in
```

Input is `T`, then `R C` and `R` rows per maze. `#` is a wall, `.` is open,
and `S`/`E` mark distinct endpoints. Each output line is the shortest four-way
path length, or `-1` if unreachable; the output ends with one newline.

## Algorithm

The bulk byte parser builds a flat `bytes` grid with an all-wall border and
records both endpoint indices during parsing (with `S`/`E` normalised to `.`
in the grid). The search is a level-synchronous bidirectional BFS that always
expands the smaller frontier (start side on ties). Distances live in a single
sign/offset-encoded integer list built from the grid bytes: `35` is a wall,
`46` an unvisited open cell, negative values are start-side distances and
values `>= 100000` are end-side distances — so each neighbour costs one list
lookup instead of a grid lookup plus two distance lookups. A meeting updates
the best candidate; the depth-sum stop check runs only after the entire level.
Neighbour indices are `-1`, `+1`, `-W`, `+W`, without bounds checks, and the
four neighbour checks are unrolled. Frontiers are plain lists, not deques:
level-by-level lists keep the hot loop to list append/iteration. Both time and
memory are O(RC) per maze. The runtime imports only `os` and `sys`; benchmark
utilities are not imported by the solver.

The edge is topology-dependent, not a uniform halving: the two frontiers meet
in the middle on long serpentine/spiral corridors, and an unreachable pocket
exhausts only its small component instead of the whole grid, while open grids
gain more modestly (see `bench/BENCHMARK.md` for per-family measurements).

## Verify And Benchmark

```sh
python3.13 -B bench/diff_test.py --count 2000
python3.13 -B bench/verify_examples.py
python3.13 -B bench/gen_cases.py --count 32 > /tmp/mazes.in
PYTHON=python3.13 bash bench/run_bench.sh
python3.13 -B bench/bench_solve.py
python3.13 -B bench/perf_families.py
```

The seeded differential test covers random walls at densities 0–0.5, open grids,
corridors, and rooms, with dimensions 2–120. Batches respect T <= 64 and the
250,000-cell limit. It also checks explicit adjacent, boxed, diagonal-only,
skinny-corridor, and maximal-open cases, including T=1 and T=64.
The benchmark launches both solvers five times each and includes Python startup.
See [bench/BENCHMARK.md](bench/BENCHMARK.md) for measured results and limitations.
The example verifier requires Linux `ldd` and permission to run `chroot`; its
temporary workspace root tests actual `/input` and `/output` paths without
modifying the host root, with stdin closed and stdout discarded in file mode.

Local kit check, from the sibling kit directory, without network:

```sh
cd ../kit
MAKEFUN_OFFLINE=1 node cli/makefun.mjs check --kit . --repo ../entry
```

See [bench/KIT_CHECK.md](bench/KIT_CHECK.md) for the exact local checker
results. The unmodified CLI now runs (an earlier sandbox `spawnSync` EPERM
error is historical — the checker reaches the checks and reports them). The
code gates pass; the one remaining failure is `transcripts_run_record`,
which concerns the transcript bundle's run record produced at submit/bundle
time, not the entry code. The entry is not yet fully kit-ready.

This entry is built locally only: no submission, remote repository, or push.

## License

MIT; see [LICENSE](LICENSE).
