import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "scripts")]
import todflow_rank as tr


def test_f1_matches_hand_count():
    gt = np.array([[1, 0, 1], [0, 1, 0]], bool)
    pred = np.array([[1, 1, 0], [0, 1, 0]], bool)
    assert tr.f1(gt, pred) == pytest.approx(2 * 2 / (2 * 2 + 1 + 1))


def test_pick_largest_breaks_ties_to_lowest_index():
    s = np.array([[[1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 1, 1]]], bool)
    assert tr.pick_largest(s)[0].tolist() == [True, True, False]


def test_satisfied_needs_every_literal():
    terms = np.array([[1, -1, 0]])
    comp = np.array([[1, 0, 1], [1, 1, 0], [0, 0, 0]])
    assert tr.satisfied(terms, comp).tolist() == [True, False, False]
    assert tr.satisfied(True, comp).tolist() == [True, True, True]


def test_cohort_is_disjoint_from_dev_slice_and_fixed_size():
    names = [f"D{i}" for i in range(24)]
    dev, cohort = tr.dev_slice(names), tr.eval_cohort(names)
    assert len(dev) == 4 and len(cohort) == 13 and not set(dev) & set(cohort)


def test_runner_verdicts():
    import run_extension as rx
    assert rx.analyse([0.05] * 6 + [0.06] * 7)["verdict"] == "graph-dependent ranking"
    assert rx.analyse([0.001, -0.001] * 6 + [0.0])["verdict"].startswith("size prior")


def test_runner_refuses_existing_output(tmp_path):
    out = tmp_path / "run"
    out.mkdir()
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), str(out)],
                       capture_output=True, text=True)
    assert r.returncode != 0
