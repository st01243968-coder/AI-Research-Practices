import copy
import os

import numpy as np
import pytest
import tensorflow as tf

from src.data import list_images, load_dataset, sha256_array, sha256_file, split_data
from src.models import build_mlp, set_determinism, train_and_evaluate
from src.run_experiments import run_one


def test_data_integrity(zip_path):
    items = list_images(zip_path)
    assert len(items) == 300
    for cls in ("green", "red", "yellow"):
        assert sum(1 for c, _, _ in items if c == cls) == 100
    expected = open(os.path.join(os.path.dirname(zip_path), "SHA256SUMS")).read().split()[0]
    assert sha256_file(zip_path) == expected


def test_load_shapes_range_and_archive_unchanged(zip_path):
    before = sha256_file(zip_path)
    X, y, names = load_dataset(zip_path, 32)
    assert X.shape == (300, 32, 32, 3) and X.dtype == np.float32
    assert 0.0 <= X.min() and X.max() <= 1.0
    assert names == ["green", "red", "yellow"] and set(y) == {0, 1, 2}
    assert sha256_file(zip_path) == before


def test_split_stratified_disjoint_reproducible(zip_path):
    _, y, _ = load_dataset(zip_path, 16)
    tr, te = split_data(None, y, 42)
    assert len(tr) == 240 and len(te) == 60
    assert not set(tr) & set(te)
    assert np.bincount(y[te]).tolist() == [20, 20, 20]
    tr2, te2 = split_data(None, y, 42)
    assert (te == te2).all() and (tr == tr2).all()
    _, te3 = split_data(None, y, 7)
    assert not (te == te3).all()  # Design B: інший поділ


def test_split_same_across_conditions(zip_path):
    # однаковий поділ для різних розмірів зображень (Design A): індекси залежать лише від y
    _, y16, _ = load_dataset(zip_path, 16)
    _, y32, _ = load_dataset(zip_path, 32)
    assert (split_data(None, y16, 42)[1] == split_data(None, y32, 42)[1]).all()


@pytest.mark.parametrize("size,hidden,second,expected", [
    (32, 32, False, 98435),
    (16, 32, False, 16 * 16 * 3 * 32 + 32 + 99),
    (32, 1, False, 3072 * 1 + 1 + 1 * 3 + 3),
    (32, 32, True, 98336 + 32 * 32 + 32 + 99),
])
def test_param_counts(size, hidden, second, expected):
    assert build_mlp(size, hidden, second, 0.1, 0.001).count_params() == expected


def test_noise_only_in_training():
    set_determinism(0)
    x = np.random.RandomState(0).rand(4, 32, 32, 3).astype("float32")
    m = build_mlp(32, 8, False, 0.3, 0.001)
    a = m(x, training=False).numpy()
    b = m(x, training=False).numpy()
    assert np.array_equal(a, b)  # вивід без шуму детермінований
    noise_layer = m.layers[0]
    assert noise_layer.stddev == pytest.approx(0.3)
    t1 = m(x, training=True).numpy()
    assert not np.allclose(t1, a)  # шум у навчанні змінює вихід
    m0 = build_mlp(32, 8, False, 0.0, 0.001)
    assert np.array_equal(m0(x, training=True).numpy(), m0(x, training=False).numpy())


def test_training_does_not_modify_test_data(zip_path):
    X, y, _ = load_dataset(zip_path, 16)
    tr, te = split_data(X, y, 42)
    h_before = sha256_array(X[te])
    set_determinism(1)
    m = build_mlp(16, 4, False, 0.1, 0.001)
    train_and_evaluate(m, X[tr], y[tr], X[te], y[te], 2, 16, 0.2, 1)
    assert sha256_array(X[te]) == h_before


def test_seed_reproducibility(cfg):
    c = copy.deepcopy(cfg)
    c["fixed"]["epochs"] = 2
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r1 = run_one(c, "E01", "A", 5, {}, base)
    r2 = run_one(c, "E01", "A", 5, {}, base)
    for k in ("acc_test", "loss_test", "acc_train_last", "loss_train_last", "n_errors"):
        assert r1[k] == r2[k]
    r3 = run_one(c, "E01", "A", 6, {}, base)
    assert r3["loss_test"] != r1["loss_test"]  # інший seed -> інша ініціалізація


def test_metric_consistency(cfg):
    c = copy.deepcopy(cfg)
    c["fixed"]["epochs"] = 2
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = run_one(c, "E02", "B", 3, {}, base)
    assert r["acc_test"] == pytest.approx(1 - r["n_errors"] / 60)
    assert r["split_seed"] == 3 and r["n_params"] == 3079
    assert abs(r["gap"] - (r["acc_train_last"] - r["acc_test"])) < 1e-9


def test_conditions_change_one_factor(cfg):
    base = cfg["base"]
    for cid, ch in cfg["conditions"].items():
        if cid in ("E01",):
            continue
        assert len(ch) == 1 and list(ch)[0] in base, cid


def test_rq3_models():
    from src.rq3_toy import build
    assert build(0, 0.01).count_params() == 3
    assert build(4, 0.01).count_params() == 4 * 2 + 4 + 4 + 1
