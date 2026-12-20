"""Fast checks for the two published Qollab runs. No simulator required."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "assets/results"


def check(path):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_qollab.py"), "--results", str(path)],
        text=True,
        capture_output=True,
    )


def test_reference_counts():
    result = check(RESULTS / "qollab_reference.json")
    assert result.returncode == 0, result.stderr
    counts = dict(line.split()[:2] for line in result.stdout.splitlines()[:3])
    assert counts == {"active": "12/12", "fixed": "2/12", "random": "0/12"}


def test_archive_is_a_distinct_run():
    result = check(RESULTS / "qscope_results.json")
    assert result.returncode == 1
    assert "11/12" in result.stdout
    assert "active.success_rate" in result.stderr
    assert "active.mean_error" in result.stderr


def test_changed_baseline_and_scenarios(tmp_path):
    data = json.loads((RESULTS / "qollab_reference.json").read_text(encoding="utf-8"))
    data["benchmark"]["scenarios"] = 3
    data["benchmark"]["summary"]["fixed"]["mean_error"] = 0.0
    path = tmp_path / "changed.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    result = check(path)
    assert result.returncode == 1
    assert "scenarios" in result.stderr
    assert "fixed.mean_error" in result.stderr
