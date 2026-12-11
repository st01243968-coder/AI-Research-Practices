"""Повний аналіз: python -m src.run_analysis --main M.csv --rq3 R.csv --out results [--lang uk]"""
import argparse
import json
import os

import pandas as pd

from . import analysis as an
from . import figures as fg


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", required=True)
    ap.add_argument("--rq3", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lang", default="uk")
    a = ap.parse_args(argv)
    os.makedirs(os.path.join(a.out, "figures"), exist_ok=True)
    df = pd.read_csv(a.main)
    df3 = pd.read_csv(a.rq3)
    conds = [f"E{i:02d}" for i in range(1, 12)]
    comp = an.completeness(df, conds)
    comp["rq3_rows"] = int(len(df3))
    comp["rq3_expected"] = 180
    comp["rq3_complete"] = bool(len(df3) == 180 and not df3.duplicated(["hidden", "seed"]).any())
    json.dump(comp, open(os.path.join(a.out, "completeness_report.json"), "w"), indent=1, default=str)
    summ = an.summary_by_condition(df)
    summ.to_csv(os.path.join(a.out, "summary_conditions.csv"), index=False)
    rq1 = an.rq1_base(df)
    rq1.to_csv(os.path.join(a.out, "rq1_base_spread.csv"), index=False)
    ctA, ctB = an.contrasts(df, "A"), an.contrasts(df, "B")
    pd.concat([ctA, ctB]).to_csv(os.path.join(a.out, "contrasts.csv"), index=False)
    verdicts = {
        "primary_design_A_paired_strict": an.verdict_h1(ctA, "P_ok_paired_strict"),
        "sensitivity_design_A_paired_tolerant": an.verdict_h1(ctA, "P_ok_paired_tolerant"),
        "sensitivity_design_A_unpaired_strict": an.verdict_h1(ctA, "P_ok_unpaired_strict"),
        "sensitivity_design_B_paired_strict": an.verdict_h1(ctB, "P_ok_paired_strict"),
        "sensitivity_design_B_paired_tolerant": an.verdict_h1(ctB, "P_ok_paired_tolerant"),
    }
    s3 = an.rq3_summary(df3)
    s3.to_csv(os.path.join(a.out, "rq3_summary.csv"), index=False)
    verdicts["rq3"] = an.rq3_verdict(df3, s3)
    json.dump(verdicts, open(os.path.join(a.out, "verdicts.json"), "w"), indent=1)
    f = os.path.join(a.out, "figures")
    fg.fig_rq1(df, os.path.join(f, f"fig_rq1_spread_{a.lang}.png"), a.lang)
    fg.fig_conditions(summ, os.path.join(f, f"fig_conditions_{a.lang}.png"), a.lang)
    fg.fig_pok(ctA, os.path.join(f, f"fig_pok_designA_{a.lang}.png"), a.lang)
    fg.fig_rq3(df3, s3, os.path.join(f, f"fig_rq3_{a.lang}.png"), a.lang)
    print(json.dumps({k: (v["verdict"] if "verdict" in v else v) for k, v in verdicts.items()}, indent=1))
    print("complete:", comp["complete"], comp["rq3_complete"])


if __name__ == "__main__":
    main()
