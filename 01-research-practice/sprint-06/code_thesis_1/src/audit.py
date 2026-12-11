"""Аудит відтворюваності Sprint 5 (Reproducibility_Report). Запуск: python -m src.audit --out results"""
import argparse
import importlib
import importlib.util
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.dirname(HERE)
S4, S5 = os.path.join(RP, "sprint-04"), os.path.join(RP, "sprint-05")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_manifest(root, name):
    man = json.load(open(os.path.join(root, "results", "manifest.json"), encoding="utf-8"))
    bad = [f["path"] for f in man["files"]
           if not os.path.isfile(os.path.join(root, f["path"])) or sha256(os.path.join(root, f["path"])) != f["sha256"]]
    return {"check": f"SHA-256 manifest {name}", "files": len(man["files"]), "mismatch": bad,
            "status": "PASS" if not bad else "FAIL"}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tmp", required=True)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.tmp, exist_ok=True)
    report = []
    report.append(check_manifest(S4, "sprint-04"))
    report.append(check_manifest(S5, "sprint-05"))

    an = load("s5_analysis", os.path.join(S5, "src", "analysis.py"))
    fg = load("s5_figures", os.path.join(S5, "src", "figures.py"))
    res = os.path.join(S5, "results")
    df = pd.read_csv(os.path.join(res, "measurements_main.csv"))
    df3 = pd.read_csv(os.path.join(res, "measurements_rq3.csv"))

    # 1. Повнота
    comp = an.completeness(df, [f"E{i:02d}" for i in range(1, 12)])
    ok3 = len(df3) == 180 and not df3.duplicated(["hidden", "seed"]).any()
    report.append({"check": "Повнота таблиць", "E_rows": comp["rows"], "E_missing": comp["n_missing"],
                   "duplicates": comp["duplicates"], "nan_cells": comp["nan_cells"], "rq3_rows": len(df3),
                   "status": "PASS" if comp["complete"] and ok3 else "FAIL"})

    # 2. Повторне обчислення з сирих таблиць
    diffs = {}
    new = {
        "summary_conditions.csv": an.summary_by_condition(df),
        "rq1_base_spread.csv": an.rq1_base(df),
        "contrasts.csv": pd.concat([an.contrasts(df, "A"), an.contrasts(df, "B")]),
        "rq3_summary.csv": an.rq3_summary(df3),
    }
    for fn, t in new.items():
        old = pd.read_csv(os.path.join(res, fn))
        t = t.reset_index(drop=True)
        num = old.select_dtypes("number").columns
        diffs[fn] = float(np.nanmax(np.abs(old[num].values - t[num].values.astype(float)))) if len(num) else 0.0
        diffs[fn + "_text_equal"] = bool(old.select_dtypes(exclude="number").astype(str).equals(
            t[old.select_dtypes(exclude="number").columns].astype(str)))
    ctA, ctB = an.contrasts(df, "A"), an.contrasts(df, "B")
    v_new = {"primary_design_A_paired_strict": an.verdict_h1(ctA, "P_ok_paired_strict")["verdict"],
             "sensitivity_design_B_paired_strict": an.verdict_h1(ctB, "P_ok_paired_strict")["verdict"],
             "rq3": an.rq3_verdict(df3, an.rq3_summary(df3))["verdict"]}
    v_old = json.load(open(os.path.join(res, "verdicts.json"), encoding="utf-8"))
    v_same = all(v_old[k]["verdict"] == v for k, v in v_new.items())
    maxd = max(v for k, v in diffs.items() if not k.endswith("_text_equal"))
    report.append({"check": "Повторне обчислення таблиць і вердиктів", "max_abs_diff": maxd,
                   "text_columns_equal": all(v for k, v in diffs.items() if k.endswith("_text_equal")),
                   "verdicts_equal": v_same, "tolerance": 1e-9,
                   "status": "PASS" if maxd < 1e-9 and v_same else "FAIL"})

    # 3. Відтворення графіків (піксельне порівняння)
    import matplotlib.image as mpimg
    summ = new["summary_conditions.csv"]
    s3 = new["rq3_summary.csv"]
    out_f = {
        "fig_rq1_spread_uk.png": lambda p: fg.fig_rq1(df, p, "uk"),
        "fig_conditions_uk.png": lambda p: fg.fig_conditions(summ, p, "uk"),
        "fig_pok_designA_uk.png": lambda p: fg.fig_pok(ctA, p, "uk"),
        "fig_rq3_uk.png": lambda p: fg.fig_rq3(df3, s3, p, "uk"),
    }
    fig_res = {}
    for fn, f in out_f.items():
        p = os.path.join(a.tmp, fn)
        f(p)
        fig_res[fn] = bool(np.array_equal(mpimg.imread(p), mpimg.imread(os.path.join(res, "figures", fn))))
    report.append({"check": "Відтворення графіків (піксельний збіг)", "figures": fig_res,
                   "status": "PASS" if all(fig_res.values()) else "FAIL"})

    # 4. Контрольне перенавчання вибірки запусків
    import tensorflow as tf
    tf.config.experimental.enable_op_determinism()
    spec = importlib.util.spec_from_file_location("s4src", os.path.join(S4, "src", "__init__.py"),
                                                  submodule_search_locations=[os.path.join(S4, "src")])
    pkg = importlib.util.module_from_spec(spec)
    sys.modules["s4src"] = pkg
    spec.loader.exec_module(pkg)
    run_one = importlib.import_module("s4src.run_experiments").run_one   # код Sprint 4
    rq3_toy = importlib.import_module("s4src.rq3_toy")
    cfg = json.load(open(os.path.join(S4, "configs", "main.json"), encoding="utf-8"))
    cfg3 = json.load(open(os.path.join(S4, "configs", "rq3.json"), encoding="utf-8"))
    jobs = [("E01", "A", s) for s in range(5)] + [("E04", "A", 7), ("E06", "A", 0), ("E06", "A", 1),
            ("E08", "B", 0), ("E08", "B", 1), ("E10", "B", 3), ("E02", "A", 0), ("E05", "B", 2)]
    cache, rows, worst = {}, [], 0.0
    keys = ["acc_test", "loss_test", "macro_f1_test", "n_errors", "acc_train_last", "loss_train_last",
            "acc_val_last", "loss_val_last", "gap", "n_params"]
    for c, d, s in jobs:
        r = run_one(cfg, c, d, s, cache, S4)
        o = df[(df.condition == c) & (df.design == d) & (df.seed == s)].iloc[0]
        dd = max(abs(float(r[k]) - float(o[k])) for k in keys)
        worst = max(worst, dd)
        rows.append({"run": f"{c}/{d}/{s}", "max_abs_diff": dd})
    data3 = rq3_toy.make_data(cfg3)
    for h, s in [(0, 0), (3, 0), (3, 1), (4, 2), (8, 0), (8, 5)]:
        r = rq3_toy.run(cfg3, h, s, data3)
        o = df3[(df3.hidden == h) & (df3.seed == s)].iloc[0]
        dd = max(abs(float(r[k]) - float(o[k])) for k in ("acc_test", "loss_test", "n_params"))
        worst = max(worst, dd)
        rows.append({"run": f"T{h}/{s}", "max_abs_diff": dd})
    report.append({"check": "Контрольне перенавчання вибірки запусків", "n_runs": len(rows),
                   "max_abs_diff": worst, "tolerance": 1e-9, "bitwise_identical": worst == 0.0,
                   "runs": rows, "status": "PASS" if worst < 1e-9 else "FAIL"})
    json.dump(report, open(os.path.join(a.out, "audit_report.json"), "w"), indent=1)
    for r in report:
        print(r["status"], "|", r["check"], "|", {k: v for k, v in r.items() if k in ("max_abs_diff", "files", "mismatch", "n_runs")})


if __name__ == "__main__":
    main()
