"""Reproduce the solver-only timing table in bench/BENCHMARK.md.

Runs solve() in-process (startup excluded) on p1-practice.in, 9 runs per
program, and prints medians plus the solver-only speedup. This measures the
search+parse work only; the wall-clock comparison including interpreter
startup is bench/run_bench.sh. Both programs must print byte-identical
output on every run.
"""

import statistics
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import solve as main_solve
from ref_bfs import solve as ref_solve

RUNS = 9


def main():
    entry = Path(__file__).resolve().parents[1]
    data = (entry.parent / "kit/examples/input/p1-practice.in").read_bytes()
    timings = {}
    expected = None
    for name, fn in (("main.py", main_solve), ("ref_bfs.py", ref_solve)):
        values = []
        for _ in range(RUNS):
            started = time.perf_counter()
            out = fn(data)
            values.append(time.perf_counter() - started)
        timings[name] = values
        if expected is None:
            expected = out
        elif out != expected:
            raise SystemExit(f"Output mismatch in {name}")
    main_med = statistics.median(timings["main.py"])
    ref_med = statistics.median(timings["ref_bfs.py"])
    print("# Solver-only Benchmark (in-process, startup excluded)\n")
    print(f"- Input: `p1-practice.in`, {len(data):,} bytes, 40 mazes.")
    print(f"- {RUNS} runs per program; all outputs byte-identical.\n")
    print("| Program | Solve seconds per run | Median seconds |")
    print("| --- | --- | ---: |")
    for name, values in timings.items():
        formatted = ", ".join(f"{v:.4f}" for v in values)
        print(f"| `{name}` | {formatted} | {statistics.median(values):.4f} |")
    print(f"\nSolver-only speedup: **{ref_med / main_med:.2f}x**.")
    print("Wall-clock comparison (startup included) is bench/run_bench.sh.")


if __name__ == "__main__":
    main()
