import os
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import time
from pathlib import Path


def run(command, expected, source=None, output=None, environment=None):
    with open(source or os.devnull, "rb") as stdin:
        started = time.perf_counter()
        result = subprocess.run(
            command,
            stdin=stdin,
            stdout=subprocess.DEVNULL if output else subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=environment,
            check=True,
            timeout=5,
        )
        elapsed = time.perf_counter() - started
    actual = output.read_bytes() if output else result.stdout
    if actual != expected:
        raise SystemExit(f"Output mismatch: {command!r}, {source}")
    if elapsed >= 0.75:
        raise SystemExit(f"Wall-time limit exceeded: {elapsed:.6f}s")
    return elapsed


def prepare_root(root, program):
    interpreter = root / "usr/bin/python3"
    interpreter.parent.mkdir(parents=True)
    shutil.copy2(sys.executable, interpreter)
    dependencies = subprocess.check_output(["ldd", sys.executable], text=True)
    for line in dependencies.splitlines():
        fields = line.split()
        library = fields[2] if "=>" in fields else fields[0]
        if not library.startswith("/"):
            continue
        target = root / library.lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(library, target)
    version = f"python{sys.version_info.major}.{sys.version_info.minor}"
    target = root / "usr/lib" / version / "encodings"
    shutil.copytree(
        Path(sysconfig.get_path("stdlib")) / "encodings",
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    shutil.copy2(program, root / "main.py")
    (root / "input").mkdir()


def main():
    entry = Path(__file__).resolve().parents[1]
    examples = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else entry.parent / "kit/examples"
    inputs = sorted((examples / "input").glob("*.in"))
    if len(inputs) != 3:
        raise SystemExit(f"Expected exactly three public inputs under {examples}")
    if Path("/input").is_dir() and any(path.is_file() for path in Path("/input").iterdir()):
        raise SystemExit("Host /input must not contain files while checking stdin fallback.")
    print(f"Runtime: CPython {sys.version.split()[0]}; two fresh processes per example and mode.")
    references = {}
    for source in inputs:
        expected = (examples / "reference" / f"{source.stem}.out").read_bytes()
        references[source.name] = expected
        timings = [run([sys.executable, "-B", str(entry / "main.py")], expected, source) for _ in range(2)]
        print(f"PASS stdin {source.name}: " + ", ".join(f"{value:.6f}s" for value in timings))

    with tempfile.TemporaryDirectory(prefix="maze-verify-", dir=entry.parent) as directory:
        root = Path(directory)
        prepare_root(root, entry / "main.py")
        command = ["chroot", str(root), "/usr/bin/python3", "-B", "/main.py"]
        environment = dict(os.environ, PYTHONHOME="/usr", PYTHONDONTWRITEBYTECODE="1")
        sample = b"2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n"
        sample_path = root / "listing.in"
        sample_path.write_bytes(sample)
        run(command, b"8\n-1\n", sample_path, environment=environment)
        (root / "input").rmdir()
        run(command, b"8\n-1\n", sample_path, environment=environment)
        (root / "input").mkdir()
        print("PASS listing sample: 8, -1 with both empty and absent /input.")

        for source in inputs:
            filename = f"arbitrary-id-{source.stem}.in"
            fixture = root / "input" / filename
            shutil.copy2(source, fixture)
            output = root / "output" / f"{Path(filename).stem}.out"
            timings = []
            for _ in range(2):
                if output.exists():
                    output.unlink()
                timings.append(run(command, references[source.name], output=output, environment=environment))
            fixture.unlink()
            print(f"PASS file {source.name}: " + ", ".join(f"{value:.6f}s" for value in timings))
        if not (root / "output").is_dir():
            raise SystemExit("Solver did not create /output")
    print("PASS: exact bytes, deterministic reruns, all public runs below 0.75s including startup.")
    print("File mode uses real /input and /output in a workspace chroot; stdin=/dev/null, stdout discarded.")


if __name__ == "__main__":
    main()
