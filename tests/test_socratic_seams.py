"""Offline regression for the frozen Socratic-seams follow-up."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments" / "socratic-seams-2026-12-10"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_script(folder, *args):
    return subprocess.run(
        [sys.executable, *args], cwd=folder, check=True, capture_output=True, text=True
    )


def test_reference_and_four_mutant_witnesses():
    result = run_script(EXPERIMENT, "oracle.py")
    assert "4/4 mutants have witnesses" in result.stdout


def test_frozen_sources_and_synthetic_output_matrix():
    for line in (EXPERIMENT / "frozen.sha").read_text().splitlines():
        expected, filename = line.split()
        if filename == "b5.md":
            continue  # private prompt is provenance-pinned but not distributed
        assert hashlib.sha256((EXPERIMENT / filename).read_bytes()).hexdigest() == expected
    cases = load(EXPERIMENT / "cases.json")
    assert {case["id"] for case in cases} == {"calendar_clean", "calendar_seam", "export_clean", "export_seam"}
    expected = {(case["id"], arm, repeat) for case in cases for arm in "BNX" for repeat in (1, 2, 3)}
    schedule = load(EXPERIMENT / "schedule.json")
    assert len(schedule) == len(expected) == 36
    assert {tuple(row) for row in schedule} == expected
    assert set((EXPERIMENT / "out").iterdir()) == {
        EXPERIMENT / "out" / f"{case}-{arm}-{repeat}.json" for case, arm, repeat in expected
    }
    for case, arm, repeat in expected:
        output = load(EXPERIMENT / "out" / f"{case}-{arm}-{repeat}.json")
        assert set(output) == {"status", "structured_output", "usage", "duration_seconds", "num_turns", "attempt"}
        assert output["status"] == "SUCCESS"
        assert set(output["structured_output"]) == {"requirements", "tests"}
        assert len(output["structured_output"]["tests"]) == 2


def test_offline_replay_exactly_matches_frozen_result(tmp_path):
    replay = tmp_path / "replay"
    shutil.copytree(EXPERIMENT, replay)
    frozen = load(EXPERIMENT / "results.json")
    (replay / "results.json").unlink()
    run_script(replay, "run.py", "score")
    assert load(replay / "results.json") == frozen
    assert len(frozen["runs"]) == 36
    for arm, sort_hits in {"B": 2, "N": 3, "X": 0}.items():
        result = frozen["summary"][arm]
        assert result["transport"] == 0
        assert result["clean"] == 6
        assert result["counts"]["export_seam"] == {"position_hide": 3, "position_sort": sort_hits}
        assert result["counts"]["calendar_seam"] == {"stale_view": 3, "resurrect_both": 3}
