"""Криві навчання E01 (Design A) для перших 5 seed: повторний запуск з тими самими seed, зі збереженням history.
Використовує код Sprint 4 (../sprint-04/code_thesis_1/src). Запуск: python -m src.curves --out results"""
import argparse
import csv
import json
import os
import sys

import importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S4 = os.path.join(os.path.dirname(HERE), "sprint-04")


def _load(name, rel):  # пакет `src` Sprint 4 має те саме ім'я, тому завантажуємо модулі за шляхом
    spec = importlib.util.spec_from_file_location(name, os.path.join(S4, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras

s4_data = _load("s4_data", "src/data.py")
s4_models = _load("s4_models", "src/models.py")
load_dataset, split_data = s4_data.load_dataset, s4_data.split_data
build_mlp, set_determinism = s4_models.build_mlp, s4_models.set_determinism


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--lang", default="uk")
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2, 3, 4])
    a = ap.parse_args(argv)
    tf.config.experimental.enable_op_determinism()
    cfg = json.load(open(os.path.join(S4, "configs", "main.json"), encoding="utf-8"))
    fx, p = cfg["fixed"], cfg["base"]
    X, y, _ = load_dataset(os.path.join(S4, cfg["data_zip"]), p["size"])
    tr, te = split_data(X, y, 42, fx["test_size"])
    rows, hists = [], {}
    for s in a.seeds:
        set_determinism(s)
        m = build_mlp(p["size"], p["hidden"], p["second_layer"], p["sigma"], fx["lr"], fx["n_classes"])
        h = m.fit(X[tr], y[tr], batch_size=fx["batch_size"], epochs=fx["epochs"],
                  validation_split=fx["validation_split"], verbose=0).history
        loss, acc = m.evaluate(X[te], y[te], verbose=0)
        hists[s] = h
        for e in range(fx["epochs"]):
            rows.append({"seed": s, "epoch": e + 1, "loss": h["loss"][e], "accuracy": h["accuracy"][e],
                         "val_loss": h["val_loss"][e], "val_accuracy": h["val_accuracy"][e]})
        rows.append({"seed": s, "epoch": "test", "loss": loss, "accuracy": acc, "val_loss": "", "val_accuracy": ""})
        keras.backend.clear_session()
    with open(os.path.join(a.out, "curves_E01_A.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    lab = {"uk": ("Епоха", "Втрати (loss)", "Точність (accuracy)", "навчання", "валідація"),
           "en": ("Epoch", "Loss", "Accuracy", "train", "validation")}[a.lang]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for s, h in hists.items():
        ax[0].plot(h["loss"], color="#1f77b4", alpha=0.6, lw=1)
        ax[0].plot(h["val_loss"], color="#ff7f0e", alpha=0.6, lw=1)
        ax[1].plot(h["accuracy"], color="#1f77b4", alpha=0.6, lw=1)
        ax[1].plot(h["val_accuracy"], color="#ff7f0e", alpha=0.6, lw=1)
    for k, t in enumerate(lab[1:3]):
        ax[k].set_xlabel(lab[0]); ax[k].set_ylabel(t); ax[k].grid(alpha=0.3)
    ax[0].plot([], [], color="#1f77b4", label=lab[3]); ax[0].plot([], [], color="#ff7f0e", label=lab[4]); ax[0].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "figures", f"fig_curves_E01_{a.lang}.png"), dpi=200)


if __name__ == "__main__":
    main()
