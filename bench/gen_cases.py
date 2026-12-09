import argparse
import random
import sys


def encode_cases(cases):
    lines = [str(len(cases)).encode("ascii")]
    for rows in cases:
        lines.append(f"{len(rows)} {len(rows[0])}".encode("ascii"))
        lines.extend(rows)
    return b"\n".join(lines) + b"\n"


def generate_cases(count=2000, seed=64120):
    rng = random.Random(seed)
    extremes = [(2, 2), (120, 120), (2, 120), (120, 2)]
    for case_index in range(count):
        if case_index % 32 < len(extremes):
            rows, columns = extremes[case_index % 32]
        else:
            rows = rng.randint(2, 120)
            columns = rng.randint(2, 120)
        density = (0.0, 0.5, rng.uniform(0.0, 0.5))[case_index % 3]
        kind = case_index % 5
        if kind == 0:
            grid = [bytearray(b"." * columns) for _ in range(rows)]
            for row_index in range(1, rows - 1, 2):
                grid[row_index][:] = b"#" * columns
                gap = columns - 1 if row_index % 4 == 1 else 0
                grid[row_index][gap] = 46
        elif kind == 1:
            grid = [bytearray(b"." * columns) for _ in range(rows)]
            for row_index in range(5, rows - 1, 6):
                grid[row_index][:] = b"#" * columns
                for left in range(0, columns, 7):
                    grid[row_index][rng.randrange(left, min(left + 7, columns))] = 46
            for column_index in range(6, columns - 1, 7):
                for row_index in range(rows):
                    grid[row_index][column_index] = 35
                for top in range(0, rows, 6):
                    grid[rng.randrange(top, min(top + 6, rows))][column_index] = 46
        else:
            grid = [
                bytearray(35 if rng.random() < density else 46 for _ in range(columns))
                for _ in range(rows)
            ]
        if kind < 2 or case_index % 7 == 0:
            start = 0
            end = rows * columns - 1
        else:
            start = rng.randrange(rows * columns)
            end = rng.randrange(rows * columns - 1)
            if end >= start:
                end += 1
        grid[start // columns][start % columns] = 83
        grid[end // columns][end % columns] = 69
        yield [bytes(row) for row in grid]


def adversarial_cases():
    return [
        ("adjacent", [b"SE", b"##"], 1),
        ("boxed start", [b"S##", b"###", b"..E"], -1),
        ("diagonal only", [b"S#", b"#E"], -1),
        ("2x120 corridor", [b"S" + b"." * 118 + b"E", b"#" * 120], 119),
        ("120x2 corridor", [b"S#"] + [b".#"] * 118 + [b"E#"], 119),
        (
            "120x120 open",
            [b"S" + b"." * 119] + [b"." * 120] * 118 + [b"." * 119 + b"E"],
            238,
        ),
    ]


def batches(cases):
    batch = []
    cells = 0
    for rows in cases:
        size = len(rows) * len(rows[0])
        if batch and (len(batch) == 64 or cells + size > 250000):
            yield batch
            batch = []
            cells = 0
        batch.append(rows)
        cells += size
    if batch:
        yield batch


def main():
    parser = argparse.ArgumentParser(description="Generate one reproducible legal maze batch.")
    parser.add_argument("--count", type=int, default=64, choices=range(1, 65))
    parser.add_argument("--seed", type=int, default=64120)
    arguments = parser.parse_args()
    cases = list(generate_cases(arguments.count, arguments.seed))
    if sum(len(rows) * len(rows[0]) for rows in cases) > 250000:
        parser.error("batch exceeds 250,000 cells; request fewer cases or another seed")
    sys.stdout.buffer.write(encode_cases(cases))


if __name__ == "__main__":
    main()
