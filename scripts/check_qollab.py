"""Reproduce the single-file Qollab benchmark or check a saved result."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "assets/results/qollab_reference.json"


def read_benchmark(path):
    return json.loads(path.read_text(encoding="utf-8"))["benchmark"]


def run_benchmark():
    # The demo writes its JSON and plots to the current working directory.
    env = dict(os.environ, MPLBACKEND="Agg", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [sys.executable, str(ROOT / "scripts/run_qollab.py")],
            cwd=tmp,
            env=env,
            check=True,
        )
        return read_benchmark(Path(tmp) / "qscope_results.json")


def compare(actual, reference):
    errors = []
    for key in ("type", "truth_deltas", "grid_spacing", "scenarios", "seeds"):
        if actual[key] != reference[key]:
            errors.append(f"{key}: got {actual[key]}, expected {reference[key]}")
    for policy in ("active", "fixed", "random"):
        row = actual["summary"][policy]
        expected = reference["summary"][policy]
        print(f"{policy:7}  {row['success_rate']*row['n']:.0f}/{row['n']}  "
              f"mean absolute drift error {row['mean_error']:.8f}")
        for key in ("n", "success_rate", "mean_error"):
            tolerance = 1e-9 if key == "mean_error" else 0
            if not math.isclose(row[key], expected[key], rel_tol=0, abs_tol=tolerance):
                errors.append(f"{policy}.{key}: got {row[key]}, expected {expected[key]}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, help="Check an existing JSON file without running the simulation")
    args = parser.parse_args()
    try:
        actual = read_benchmark(args.results) if args.results else run_benchmark()
        errors = compare(actual, read_benchmark(REFERENCE))
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(f"Cannot check benchmark: {exc}")
    if errors:
        print("Benchmark differs from the reference run.", file=sys.stderr)
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("Benchmark matches the reference counts and mean absolute drift errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
