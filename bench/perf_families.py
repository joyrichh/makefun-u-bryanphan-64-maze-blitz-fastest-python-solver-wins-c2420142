"""Near-cap, family-by-family performance through the real entrypoint.

Generates one ~240,000-cell batch per hidden-test family named in the kit
rules (open grid, serpentine corridor, braided maze, rooms-and-doors, dense
random walls, unreachable pocket) and times main.py vs ref_bfs.py as fresh
subprocesses (stdin mode, wall time including startup), 3 runs each.
Prints a table with medians and speedups. Maze families are synthetic
approximations of the hidden families, not the hidden tests themselves.
"""

import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True

RUNS = 3
TARGET_CELLS = 240000


def encode(cases):
    lines = [str(len(cases)).encode("ascii")]
    for rows in cases:
        lines.append(f"{len(rows)} {len(rows[0])}".encode("ascii"))
        lines.extend(rows)
    return b"\n".join(lines) + b"\n"


def open_grid(rng, rows, cols):
    g = [bytearray(b"." * cols) for _ in range(rows)]
    for _ in range(rows * cols // 50):
        g[rng.randrange(rows)][rng.randrange(cols)] = 35
    return g


def serpentine(rng, rows, cols):
    # One-cell-wide snake winding row by row; S top-left, E bottom-right.
    g = [bytearray(b"#" * cols) for _ in range(rows)]
    for r in range(0, rows, 2):
        g[r][:] = b"." * cols
        if r + 1 < rows:
            g[r + 1][0 if (r // 2) % 2 == 0 else cols - 1] = 46
    return g


def braided(rng, rows, cols):
    # Perfect-maze-like corridors via randomized DFS carving + loop openings.
    g = [bytearray(b"#" * cols) for _ in range(rows)]
    stack = [(1, 1)]
    g[1][1] = 46
    seen = {(1, 1)}
    while stack:
        r, c = stack[-1]
        opts = []
        for dr, dc in ((0, 2), (0, -2), (2, 0), (-2, 0)):
            nr, nc = r + dr, c + dc
            if 0 < nr < rows - 1 and 0 < nc < cols - 1 and (nr, nc) not in seen:
                opts.append((nr, nc, dr, dc))
        if not opts:
            stack.pop()
            continue
        nr, nc, dr, dc = rng.choice(opts)
        g[r + dr // 2][c + dc // 2] = 46
        g[nr][nc] = 46
        seen.add((nr, nc))
        stack.append((nr, nc))
    for _ in range(rows * cols // 40):  # braid: open some loops
        r, c = rng.randrange(1, rows - 1), rng.randrange(1, cols - 1)
        g[r][c] = 46
    return g


def rooms(rng, rows, cols):
    g = [bytearray(b"#" * cols) for _ in range(rows)]
    for top in range(1, rows - 8, 9):
        for left in range(1, cols - 8, 9):
            for r in range(top, min(top + 8, rows - 1)):
                g[r][left:min(left + 8, cols - 1)] = b"." * (min(left + 8, cols - 1) - left)
            # one door per room wall (bottom + right)
            g[min(top + 8, rows - 1)][left + 4] = 46
            if left + 8 < cols - 1:
                g[top + 4][left + 8] = 46
    return g


def dense(rng, rows, cols):
    return [bytearray(35 if rng.random() < 0.42 else 46 for _ in range(cols))
            for _ in range(rows)]


def pocket(rng, rows, cols):
    # E shut in a small walled pocket; the rest is open.
    g = [bytearray(b"." * cols) for _ in range(rows)]
    pr, pc = rows // 2, cols // 2
    for r in range(pr - 2, pr + 3):
        for c in range(pc - 2, pc + 3):
            if r in (pr - 2, pr + 2) or c in (pc - 2, pc + 2):
                g[r][c] = 35
    return g


FAMILIES = (
    ("open", open_grid),
    ("serpentine", serpentine),
    ("braided", braided),
    ("rooms", rooms),
    ("dense", dense),
    ("pocket", pocket),
)


def build_family(kind, make, rng):
    # One batch of mazes of this family totalling ~TARGET_CELLS cells.
    # S/E are placed on the first/last open cells in row-major order so they
    # always sit on open cells connected to the carved region.
    cases = []
    cells = 0
    while cells < TARGET_CELLS:
        rows = rng.randint(60, 120)
        cols = rng.randint(60, 120)
        if kind == "pocket":
            rows, cols = 120, 120
        if kind == "serpentine":
            rows |= 1  # last row must be a corridor row for E
        g = make(rng, rows, cols)
        if kind == "pocket":
            g[1][1] = 83  # S open corner
            g[rows // 2][cols // 2] = 69  # E inside the pocket
        else:
            start = end = None
            for r in range(rows):
                for c in range(cols):
                    if g[r][c] == 46:
                        if start is None:
                            start = (r, c)
                        end = (r, c)
            g[start[0]][start[1]] = 83
            g[end[0]][end[1]] = 69
        cases.append([bytes(r) for r in g])
        cells += rows * cols
        if len(cases) >= 64:
            break
    return cases


def time_program(program, data):
    values = []
    out = None
    for _ in range(RUNS):
        started = time.perf_counter()
        res = subprocess.run([sys.executable, "-B", str(program)],
                             input=data, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, check=True)
        values.append(time.perf_counter() - started)
        if out is None:
            out = res.stdout
        elif res.stdout != out:
            raise SystemExit(f"Output mismatch in {program}")
    return statistics.median(values), values


def main():
    entry = Path(__file__).resolve().parents[1]
    rng = random.Random(20261209)
    print("# Near-cap family performance (subprocess, wall incl. startup)\n")
    print("| Family | Cells | main.py median | ref_bfs.py median | Speedup |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for kind, make in FAMILIES:
        cases = build_family(kind, make, rng)
        data = encode(cases)
        cells = sum(len(r) * len(r[0]) for r in cases)
        m_med, _ = time_program(entry / "main.py", data)
        r_med, _ = time_program(entry / "bench" / "ref_bfs.py", data)
        print(f"| {kind} | {cells:,} | {m_med:.4f} | {r_med:.4f} | {r_med / m_med:.2f}x |")
    print("\nFamilies are synthetic approximations of the hidden-test families,")
    print("generated with seed 20261209; each batch holds ~240,000 cells.")


if __name__ == "__main__":
    main()
