"""RQ3: числовий аналог демонстрації інтерактивної платформи (концентричні кола, 2D)."""
import argparse
import csv
import json
import time

import numpy as np
import tensorflow as tf
from sklearn.datasets import make_circles
from sklearn.model_selection import train_test_split
from tensorflow import keras

from .models import set_determinism


def make_data(cfg):
    d = cfg["data"]
    X, y = make_circles(n_samples=d["n_samples"], noise=d["noise"], factor=d["factor"],
                        random_state=d["random_state"])
    idx = np.arange(len(y))
    tr, te = train_test_split(idx, test_size=0.2, random_state=d["random_state"], stratify=y)
    return X.astype("float32"), y, tr, te


def build(hidden, lr):
    layers = [keras.Input(shape=(2,))]
    if hidden > 0:
        layers.append(keras.layers.Dense(hidden, activation="relu"))
    layers.append(keras.layers.Dense(1, activation="sigmoid"))
    m = keras.Sequential(layers)
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=lr), loss="binary_crossentropy",
              metrics=["accuracy"])
    return m


def run(cfg, hidden, seed, data):
    X, y, tr, te = data
    set_determinism(seed)
    m = build(hidden, cfg["fixed"]["lr"])
    t0 = time.perf_counter()
    m.fit(X[tr], y[tr], epochs=cfg["fixed"]["epochs"], batch_size=cfg["fixed"]["batch_size"], verbose=0)
    t = time.perf_counter() - t0
    loss, acc = m.evaluate(X[te], y[te], verbose=0)
    n = int(m.count_params())
    keras.backend.clear_session()
    return {"condition": f"T{hidden}", "hidden": hidden, "seed": seed, "acc_test": float(acc),
            "loss_test": float(loss), "time_s": float(t), "n_params": n}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", nargs="*", type=int)
    a = ap.parse_args(argv)
    tf.config.experimental.enable_op_determinism()
    cfg = json.load(open(a.config, encoding="utf-8"))
    data = make_data(cfg)
    seeds = a.seeds if a.seeds else cfg["seeds"]
    rows = [run(cfg, h, s, data) for h in cfg["hidden_values"] for s in seeds]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
