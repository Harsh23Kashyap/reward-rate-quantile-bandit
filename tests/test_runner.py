import importlib.util
import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


runner = _load("private/runners/run_extension.py", "run_extension")
analyze = _load("scripts/analyze.py", "analyze")


class FakeNIW:
    def update(self, r, d):
        return {"p95": 0.9, "mean": 0.7}


def test_estimate_key_swaps_only_the_read_value():
    assert runner.EstimateKey(FakeNIW(), "mean").update([1], [1])["p95"] == 0.7
    assert runner.EstimateKey(FakeNIW(), "p95").update([1], [1])["p95"] == 0.9


def test_runner_refuses_on_broken_seal(tmp_path):
    os.makedirs(tmp_path / "results")
    (tmp_path / "PROTOCOL.md").write_text("a")
    json.dump({"files": {"PROTOCOL.md": "0" * 64}}, open(tmp_path / "results" / "freeze.json", "w"))
    with pytest.raises(SystemExit, match="seal check failed"):
        runner.main(str(tmp_path), "run1", 1)


def test_runner_refuses_to_overwrite(tmp_path):
    sys.path.insert(0, runner.TOOLKIT)
    from prt import integrity
    (tmp_path / "PROTOCOL.md").write_text("a")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    os.makedirs(tmp_path / "results" / "extension" / "run1")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        runner.main(str(tmp_path), "run1", 1)


def test_cohort_disjoint_from_development_and_tuning_seeds():
    assert not set(runner.COHORT) & (set(range(0, 20)) | set(range(900, 905)))


def test_paired_difference_and_calls():
    trials = [{"seed": s, "arm": a, "final_regret": v}
              for s in range(4) for a, v in (("control_p95", 100.0), ("treatment_mean", 100.0 + (s % 2)))]
    seeds, diff = analyze.paired(trials)
    assert seeds == list(range(4)) and diff.tolist() == [0.0, 1.0, 0.0, 1.0]
    assert analyze.verdict(np.array([-1.0] * 30))["call"] == "treatment lower regret"
    assert analyze.verdict(np.array([1.0] * 30))["call"] == "treatment higher regret"
    assert analyze.verdict(np.array([-1.0, 1.0] * 50))["call"] == "tie"
    assert analyze.verdict(np.array([-1.0] * 18 + [1.0] * 12))["call"] == "inconclusive"
    assert analyze.verdict(np.array([-1.0] * 20))["call"] == "inconclusive (too few pairs)"


def test_cohort_is_thirty_seeds():
    assert runner.COHORT == list(range(1000, 1030))
