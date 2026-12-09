import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import solve
from ref_bfs import solve as reference_solve
from gen_cases import adversarial_cases, batches, encode_cases, generate_cases


def compare(cases, label, expected=None):
    data = encode_cases(cases)
    actual = solve(data)
    reference = reference_solve(data)
    if actual != reference or (expected is not None and actual != expected):
        sys.stderr.write(f"FAIL: {label}\n")
        sys.stderr.write(f"main={actual!r}\nreference={reference!r}\nexpected={expected!r}\n")
        sys.stderr.buffer.write(data)
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description="Differential-test the exact maze solver.")
    parser.add_argument("--count", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=64120)
    arguments = parser.parse_args()
    if arguments.count < 2000:
        parser.error("at least 2000 random mazes are required")

    adversarial = adversarial_cases()
    for label, rows, answer in adversarial:
        compare([rows], f"T=1: {label}", f"{answer}\n".encode("ascii"))
    batch64 = [adversarial[index % len(adversarial)] for index in range(64)]
    expected = "".join(f"{answer}\n" for _, _, answer in batch64).encode("ascii")
    compare([rows for _, rows, _ in batch64], "T=64", expected)

    checked = 0
    batch_count = 0
    for batch in batches(generate_cases(arguments.count, arguments.seed)):
        compare(batch, f"random cases {checked + 1}..{checked + len(batch)}")
        checked += len(batch)
        batch_count += 1
    print(f"PASS: {checked} random mazes in {batch_count} legal batches (seed={arguments.seed}).")
    print(f"PASS: {len(adversarial)} named adversarial T=1 cases and one T=64 batch (70 mazes).")
    print("PASS: all answers match the independent one-directional BFS byte for byte.")


if __name__ == "__main__":
    main()
