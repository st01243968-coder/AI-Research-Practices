"""Аналіз вимірювань за Experimental_Protocol_v1 (Sprint 3). Критерії задано протоколом до запуску."""
import json
import os

import numpy as np
import pandas as pd

N_TEST = 60
STEP = 1.0 / N_TEST
EPS = 1e-9
BOOT_N = 10_000
BOOT_SEED = 20261208
P_HIGH, P_LOW = 0.90, 0.70
STUCK = 0.40
CONTRASTS = [  # (ID, умова, клас) — клас заданий у протоколі наперед
    ("C1", "E02", "L"), ("C2", "E03", "L"), ("C3", "E04", "mid"), ("C4", "E05", "mid"),
    ("C5", "E06", "S"), ("C6", "E07", "S"), ("C7", "E08", "S"), ("C8", "E09", "S"),
    ("C9", "E10", "S"), ("C10", "E11", "explor"),
]


def boot_ci(x, stat=np.mean, n=BOOT_N, seed=BOOT_SEED):
    """Перцентильний 95 % інтервал бутстрепу (перевибірка за seed)."""
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    vals = stat(x[idx], axis=1)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def completeness(df, cfg_conditions, designs=("A", "B"), seeds=range(30)):
    expected = {(c, d, s) for c in cfg_conditions for d in designs for s in seeds}
    got = list(zip(df.condition, df.design, df.seed))
    rep = {
        "expected": len(expected), "rows": len(df), "unique": len(set(got)),
        "missing": sorted(expected - set(got))[:10], "n_missing": len(expected - set(got)),
        "duplicates": int(len(got) - len(set(got))),
        "nan_cells": int(df[["acc_test", "loss_test", "macro_f1_test"]].isna().sum().sum()),
        "status_counts": df.status.value_counts().to_dict(),
        "acc_vs_errors_max_abs_diff": float((df.acc_test - (1 - df.n_errors / N_TEST)).abs().max()),
        "n_stuck_runs": int((df.acc_test <= STUCK).sum()),
    }
    rep["complete"] = bool(rep["n_missing"] == 0 and rep["duplicates"] == 0 and rep["nan_cells"] == 0
                           and rep["acc_vs_errors_max_abs_diff"] < 1e-6)
    return rep


def summary_by_condition(df):
    rows = []
    for (d, c), g in df.groupby(["design", "condition"]):
        lo, hi = boot_ci(g.acc_test)
        rows.append({
            "design": d, "condition": c, "n": len(g), "hidden": g.hidden.iloc[0], "size": g["size"].iloc[0],
            "second_layer": g.second_layer.iloc[0], "sigma": g.sigma.iloc[0],
            "acc_mean": g.acc_test.mean(), "acc_median": g.acc_test.median(), "acc_sd": g.acc_test.std(ddof=1),
            "n_ge_090": int((g.acc_test >= 0.90 - EPS).sum()), "acc_min": g.acc_test.min(),
            "acc_max": g.acc_test.max(), "acc_ci_lo": lo, "acc_ci_hi": hi,
            "f1_mean": g.macro_f1_test.mean(), "loss_test_mean": g.loss_test.mean(),
            "acc_train_mean": g.acc_train_last.mean(), "acc_val_mean": g.acc_val_last.mean(),
            "gap_mean": g.gap.mean(), "time_mean_s": g.time_s.mean(), "n_params": g.n_params.iloc[0],
            "n_stuck": int((g.acc_test <= STUCK).sum()),
        })
    return pd.DataFrame(rows)


def rq1_base(df, cond="E01"):
    rows = []
    for d in ("A", "B"):
        g = df[(df.condition == cond) & (df.design == d)].sort_values("seed")
        lo, hi = boot_ci(g.acc_test, stat=lambda a, axis: a.std(axis=axis, ddof=1))
        rows.append({
            "design": d, "n": len(g), "acc_mean": g.acc_test.mean(), "acc_sd": g.acc_test.std(ddof=1),
            "acc_sd_ci_lo": lo, "acc_sd_ci_hi": hi, "acc_min": g.acc_test.min(), "acc_max": g.acc_test.max(),
            "range_images": int(round((g.acc_test.max() - g.acc_test.min()) * N_TEST)),
            "sd_ge_step": bool(g.acc_test.std(ddof=1) >= STEP - EPS),
            "errors_distribution": json.dumps({int(k): int(v) for k, v in
                                               g.n_errors.value_counts().sort_index().items()}),
            "val_minus_test_mean": float((g.acc_val_last - g.acc_test).mean()),
        })
    return pd.DataFrame(rows)


def _reference(d):
    lo, hi = boot_ci(d)
    m = float(np.mean(d))
    detected = (lo > 0 or hi < 0) and abs(m) >= STEP - EPS
    return m, lo, hi, bool(detected)


def _correct_strict(diffs, detected, sign):
    d = np.asarray(diffs)
    if detected:
        return (d * sign > EPS)
    return np.abs(d) < EPS


def _correct_tolerant(diffs, detected, sign):
    d = np.asarray(diffs)
    if detected:
        return (d * sign > STEP + EPS)
    return np.abs(d) <= STEP + EPS


def contrasts(df, design):
    base = df[(df.condition == "E01") & (df.design == design)].sort_values("seed")
    rows = []
    for cid, cond, cls in CONTRASTS:
        g = df[(df.condition == cond) & (df.design == design)].sort_values("seed")
        assert (g.seed.values == base.seed.values).all()
        d = g.acc_test.values - base.acc_test.values  # парні різниці за seed
        m, lo, hi, det = _reference(d)
        sign = 1 if m > 0 else -1
        p_strict = float(_correct_strict(d, det, sign).mean())
        p_tol = float(_correct_tolerant(d, det, sign).mean())
        du = (g.acc_test.values[:, None] - base.acc_test.values[None, :]).ravel()  # непарні 30 x 30
        p_unp = float(_correct_strict(du, det, sign).mean())
        rows.append({
            "design": design, "contrast": cid, "condition": cond, "class": cls, "n_pairs": len(d),
            "mean_diff": m, "ci_lo": lo, "ci_hi": hi, "detected": det, "direction": sign if det else 0,
            "P_ok_paired_strict": p_strict, "P_ok_paired_tolerant": p_tol, "P_ok_unpaired_strict": p_unp,
            "frac_ties_paired": float((np.abs(d) < EPS).mean()),
            "frac_wrong_sign_paired": float((d * sign < -EPS).mean()) if det else float("nan"),
        })
    return pd.DataFrame(rows)


def verdict_h1(ct, col="P_ok_paired_strict"):
    """Правило з протоколу (п. 6): (а) L: «виявлена» і P_ok ≥ 0,90; (b) k із 5 контрастів S мають P_ok ≤ 0,70."""
    L = ct[ct["class"] == "L"]
    S = ct[ct["class"] == "S"]
    a = bool(L.detected.all() and (L[col] >= P_HIGH - EPS).all())
    k = int((S[col] <= P_LOW + EPS).sum())
    if a and k >= 3:
        v = "SUPPORTED"
    elif a and k == 2:
        v = "AMBIGUOUS"
    else:
        v = "NOT_SUPPORTED"
    return {"rule_column": col, "condition_a": a, "k_small_contrasts_p_le_0.70": k, "n_S": int(len(S)),
            "L_P_ok": L[col].round(4).tolist(), "S_P_ok": S[col].round(4).tolist(), "verdict": v}


def rq3_summary(df3):
    rows = []
    for h, g in df3.groupby("hidden"):
        lo, hi = boot_ci(g.acc_test)
        rows.append({"hidden": int(h), "n": len(g), "acc_mean": g.acc_test.mean(), "acc_sd": g.acc_test.std(ddof=1),
                     "acc_min": g.acc_test.min(), "acc_max": g.acc_test.max(), "ci_lo": lo, "ci_hi": hi,
                     "n_params": int(g.n_params.iloc[0]), "time_mean_s": g.time_s.mean()})
    return pd.DataFrame(rows).sort_values("hidden").reset_index(drop=True)


def rq3_verdict(df3, summ):
    m = dict(zip(summ.hidden, summ.acc_mean))
    cond1 = bool(m[0] <= 0.70 and m[1] <= 0.70)
    cond2 = bool(m[8] >= 0.90)
    hs = [1, 2, 3, 4, 8]
    steps = []
    for lo_h, hi_h in zip(hs[:-1], hs[1:]):
        a = df3[df3.hidden == lo_h].acc_test.values
        b = df3[df3.hidden == hi_h].acc_test.values
        rng = np.random.default_rng(BOOT_SEED)
        ia = rng.integers(0, len(a), (BOOT_N, len(a)))
        ib = rng.integers(0, len(b), (BOOT_N, len(b)))
        diff = b[ib].mean(1) - a[ia].mean(1)
        lo, hi = np.percentile(diff, [2.5, 97.5])
        steps.append({"from": lo_h, "to": hi_h, "mean_diff": float(b.mean() - a.mean()),
                      "ci_lo": float(lo), "ci_hi": float(hi), "not_decreasing": bool(hi >= 0)})
    cond3 = all(s["not_decreasing"] for s in steps)
    return {"mean_acc_by_H": {int(k): float(v) for k, v in m.items()}, "cond_H0_H1_le_0.70": cond1,
            "cond_H8_ge_0.90": cond2, "cond_not_decreasing": cond3, "steps": steps,
            "verdict": "REPRODUCED" if (cond1 and cond2 and cond3) else "NOT_REPRODUCED"}
