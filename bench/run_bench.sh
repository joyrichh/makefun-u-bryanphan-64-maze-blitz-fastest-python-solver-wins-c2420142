#!/usr/bin/env bash
set -euo pipefail

entry_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
input_path="${1:-$entry_dir/../kit/examples/input/p1-practice.in}"
python_bin="${PYTHON:-python3}"

"$python_bin" - "$entry_dir" "$input_path" "${RUNS:-5}" <<'PY'
import statistics
import subprocess
import sys
import time
from pathlib import Path

entry = Path(sys.argv[1])
source = Path(sys.argv[2]).resolve()
runs = int(sys.argv[3])
if runs < 5:
    raise SystemExit("Use at least five runs per program.")
if Path("/input").is_dir() and any(path.is_file() for path in Path("/input").iterdir()):
    raise SystemExit("Remove the file-mode test fixture from /input before benchmarking stdin.")
programs = [entry / "main.py", entry / "bench" / "ref_bfs.py"]
timings = {program.name: [] for program in programs}
expected = None
for iteration in range(runs):
    for program in programs if iteration % 2 == 0 else reversed(programs):
        with source.open("rb") as source_file:
            started = time.perf_counter()
            result = subprocess.run(
                [sys.executable, "-B", str(program)],
                stdin=source_file,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True,
            )
            elapsed = time.perf_counter() - started
        timings[program.name].append(elapsed)
        if expected is None:
            expected = result.stdout
        elif result.stdout != expected:
            raise SystemExit(f"Output mismatch in {program.name}, run {iteration + 1}")
main_median = statistics.median(timings["main.py"])
reference_median = statistics.median(timings["ref_bfs.py"])
speedup = reference_median / main_median
print("# Practice Benchmark\n")
print(f"- Runtime: CPython {sys.version.split()[0]} ({sys.executable}).")
print(f"- Input: `{source.name}`, {source.stat().st_size:,} bytes.")
print(f"- {runs} fresh processes per program; alternating order; wall time includes startup and I/O.")
print("- Both programs use the same bulk parser, padded bytes grid, and stdin/stdout mode.")
print("- Reference: independent, plain one-directional flat-grid BFS with a deque.")
print("- All measured outputs are byte-identical.\n")
print("| Program | Wall seconds per run | Median seconds |")
print("| --- | --- | ---: |")
for name, values in timings.items():
    formatted = ", ".join(f"{value:.6f}" for value in values)
    print(f"| `{name}` | {formatted} | {statistics.median(values):.6f} |")
print(f"\nMedian speedup: **{speedup:.2f}x**; target >= 2x: **{'PASS' if speedup >= 2 else 'NOT MET'}**.")
PY
