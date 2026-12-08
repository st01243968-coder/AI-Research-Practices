import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import analysis as an


def make_df(effect, noise=0.0, seed=0):
    """Синтетична таблиця: E01 і E02..E11 з заданим ефектом (лише для перевірки коду аналізу)."""
    rng = np.random.default_rng(seed)
    rows = []
    for d in ("A", "B"):
        for s in range(30):
            base = 0.9 + noise * rng.standard_normal()
            for c in [f"E{i:02d}" for i in range(1, 12)]:
                acc = base + (effect.get(c, 0.0)) + noise * rng.standard_normal() * 0.5
                acc = np.clip(round(acc * 60) / 60, 0, 1)
                rows.append(dict(condition=c, design=d, seed=s, split_seed=s, hidden=32, size=32, second_layer=0,
                                 sigma=0.1, acc_test=acc, loss_test=0.1, macro_f1_test=acc,
                                 n_errors=int(round((1 - acc) * 60)), acc_train_last=1.0, loss_train_last=0.1,
                                 acc_val_last=1.0, loss_val_last=0.1, gap=1 - acc, time_s=1.0, n_params=1,
                                 status="ok"))
    return pd.DataFrame(rows)


def test_boot_ci_contains_mean_and_is_reproducible():
    x = np.random.default_rng(1).normal(0.9, 0.02, 30)
    lo, hi = an.boot_ci(x)
    assert lo < x.mean() < hi
    assert (lo, hi) == an.boot_ci(x)


def test_completeness_detects_problems():
    df = make_df({})
    conds = [f"E{i:02d}" for i in range(1, 12)]
    assert an.completeness(df, conds)["complete"]
    bad = pd.concat([df.iloc[:-5], df.iloc[:1]])
    r = an.completeness(bad, conds)
    assert not r["complete"] and r["n_missing"] == 5 and r["duplicates"] == 1


def test_large_effect_detected_and_single_run_reliable():
    df = make_df({"E02": -0.5, "E03": -0.3}, noise=0.0)
    ct = an.contrasts(df, "A")
    c1 = ct[ct.contrast == "C1"].iloc[0]
    assert c1.detected and c1.direction == -1 and c1.P_ok_paired_strict == 1.0


def test_no_effect_not_detected_and_ties():
    df = make_df({}, noise=0.0)
    c = an.contrasts(df, "A")
    assert (~c.detected).all() and (c.P_ok_paired_strict == 1.0).all() and (c.frac_ties_paired == 1.0).all()


def test_noisy_no_effect_gives_lower_reliability():
    df = make_df({}, noise=0.05, seed=3)
    c = an.contrasts(df, "A")
    assert (c.P_ok_paired_strict < 1.0).all()
    assert (c.P_ok_paired_tolerant >= c.P_ok_paired_strict - 1e-12).all()


def test_verdict_rule_branches():
    base = pd.DataFrame({"contrast": [f"C{i}" for i in range(1, 10)],
                         "class": ["L", "L", "mid", "mid", "S", "S", "S", "S", "S"],
                         "detected": [True, True, True, True] + [False] * 5,
                         "P_ok": [0.95, 0.92, 0.9, 0.9, 0.5, 0.6, 0.7, 0.8, 0.9]})
    assert an.verdict_h1(base, "P_ok")["verdict"] == "SUPPORTED"      # k = 3
    b2 = base.copy(); b2.loc[6, "P_ok"] = 0.75
    assert an.verdict_h1(b2, "P_ok")["verdict"] == "AMBIGUOUS"        # k = 2
    b3 = base.copy(); b3.loc[[4, 5], "P_ok"] = 0.9
    assert an.verdict_h1(b3, "P_ok")["verdict"] == "NOT_SUPPORTED"    # k = 1
    b4 = base.copy(); b4.loc[0, "P_ok"] = 0.85
    assert an.verdict_h1(b4, "P_ok")["verdict"] == "NOT_SUPPORTED"    # (a) не виконано


def test_rq3_verdict_logic():
    rows = []
    means = {0: 0.5, 1: 0.55, 2: 0.7, 3: 0.8, 4: 0.95, 8: 0.97}
    rng = np.random.default_rng(0)
    for h, m in means.items():
        for s in range(30):
            rows.append(dict(hidden=h, seed=s, acc_test=float(np.clip(m + 0.02 * rng.standard_normal(), 0, 1)),
                             n_params=1, time_s=1.0))
    d3 = pd.DataFrame(rows)
    v = an.rq3_verdict(d3, an.rq3_summary(d3))
    assert v["verdict"] == "REPRODUCED"
