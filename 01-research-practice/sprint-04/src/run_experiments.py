"""Запуск експериментів E01–E11 (Design A/B) за конфігурацією.

Приклад: python -m src.run_experiments --config configs/main.json --out results/measurements_main.csv
Підтримує відновлення: пари (condition, design, seed), що вже є в CSV, пропускаються.
"""
import argparse
import csv
import json
import os
import sys

import tensorflow as tf
from tensorflow import keras

from .data import load_dataset, split_data
from .models import build_mlp, set_determinism, train_and_evaluate

FIELDS = [
    "condition", "design", "seed", "split_seed", "hidden", "size", "second_layer", "sigma",
    "acc_test", "loss_test", "macro_f1_test", "n_errors", "acc_train_last", "loss_train_last",
    "acc_val_last", "loss_val_last", "gap", "time_s", "n_params", "status",
]


def condition_params(cfg, cond_id):
    p = dict(cfg["base"])
    p.update(cfg["conditions"][cond_id])
    return p


def run_one(cfg, cond_id, design, seed, cache, base_dir="."):
    p = condition_params(cfg, cond_id)
    fx = cfg["fixed"]
    size = p["size"]
    if size not in cache:
        cache[size] = load_dataset(os.path.join(base_dir, cfg["data_zip"]), size)
    X, y, _ = cache[size]
    split_seed = cfg["designs"][design]["split_seed"]
    split_seed = seed if split_seed == "seed" else split_seed
    idx_tr, idx_te = split_data(X, y, split_seed, fx["test_size"])
    set_determinism(seed)
    model = build_mlp(size, p["hidden"], p["second_layer"], p["sigma"], fx["lr"], fx["n_classes"])
    res = train_and_evaluate(
        model, X[idx_tr], y[idx_tr], X[idx_te], y[idx_te],
        fx["epochs"], fx["batch_size"], fx["validation_split"], seed,
    )
    keras.backend.clear_session()
    row = {"condition": cond_id, "design": design, "seed": seed, "split_seed": split_seed,
           "hidden": p["hidden"], "size": size, "second_layer": int(p["second_layer"]),
           "sigma": p["sigma"], "status": "ok"}
    row.update(res)
    return row


def done_keys(path):
    if not os.path.exists(path):
        return set()
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["condition"], r["design"], int(r["seed"])) for r in csv.DictReader(f)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pilot", action="store_true", help="лише пілотна умова з конфігурації")
    ap.add_argument("--conditions", nargs="*")
    ap.add_argument("--base-dir", default=".")
    args = ap.parse_args(argv)
    tf.config.experimental.enable_op_determinism()
    cfg = json.load(open(args.config, encoding="utf-8"))
    if args.pilot:
        pl = cfg["pilot"]
        jobs = [(pl["condition"], pl["design"], pl["seed"])]
    else:
        conds = args.conditions or list(cfg["conditions"])
        jobs = [(c, d, s) for c in conds for d in cfg["designs"] for s in cfg["seeds"]]
    finished = done_keys(args.out)
    cache = {}
    new = not os.path.exists(args.out)
    with open(args.out, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for k, (c, d, s) in enumerate(jobs):
            if (c, d, s) in finished:
                continue
            try:
                row = run_one(cfg, c, d, s, cache, args.base_dir)
            except Exception as e:  # збій: одна повторна спроба, обидві фіксуються в stderr
                print(f"FAIL {c} {d} {s}: {e!r}; retry", file=sys.stderr)
                row = run_one(cfg, c, d, s, cache, args.base_dir)
                row["status"] = "retried"
            w.writerow(row)
            f.flush()
            if k % 20 == 0:
                print(f"{k + 1}/{len(jobs)} {c} {d} {s} acc={row['acc_test']:.4f}", flush=True)


if __name__ == "__main__":
    main()
