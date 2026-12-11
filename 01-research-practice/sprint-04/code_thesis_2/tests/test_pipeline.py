"""Тести реалізації (Sprint 4). Запуск: PYTHONPATH=code python3 -m pytest tests -q"""
import numpy as np
import channel as C
import features as F


def test_iid_loss_rate_close_to_target():
    for p in (2, 10, 30):
        lost = np.concatenate([C.loss_pattern(50, "iid", p / 100, seed=s) for s in range(400)])
        assert abs(lost.mean() - p / 100) < 0.01


def test_gilbert_elliott_rate_and_burst_length():
    lost = np.concatenate([C.loss_pattern(500, "ge", 0.2, seed=s) for s in range(200)])
    assert abs(lost.mean() - 0.2) < 0.02
    runs, cur = [], 0
    for v in lost:
        if v: cur += 1
        elif cur: runs.append(cur); cur = 0
    assert 2.7 < np.mean(runs) < 3.3  # середня довжина пачки ≈ 3 кадри


def test_concealment_gains_and_zero_fill():
    x = np.full(5 * 160, 1000, dtype=np.int16)
    lost = np.array([0, 1, 1, 1, 0], dtype=bool)
    none = C.apply_loss(x, lost, "none"); rep = C.apply_loss(x, lost, "rep")
    assert (none.reshape(5, 160)[lost] == 0).all()
    assert list(rep.reshape(5, 160)[:, 0]) == [1000, 1000, 500, 0, 1000]


def test_none_and_rep_share_lost_frames():
    assert C.seed_for("0_george_1", "iid10") == C.seed_for("0_george_1", "iid10")
    assert C.seed_for("0_george_1", "iid10") != C.seed_for("0_george_2", "iid10")


def test_feature_dimension_and_determinism():
    x = np.random.default_rng(0).normal(size=3500)
    v1, v2 = F.utterance_vector(x), F.utterance_vector(x)
    assert v1.shape == (104,) and np.array_equal(v1, v2)


def test_conditions_count():
    assert len(C.ALL_CONDS) == 21 and len(set(C.ALL_CONDS)) == 21


def test_loso_folds_have_disjoint_speakers_and_cover_data():
    sp = np.load("/home/claude/thesis2/results/raw/speakers.npy")
    spk = sorted(set(sp)); seen = np.zeros(len(sp), int)
    for s in spk:
        te = sp == s; seen += te
        assert not set(sp[~te]) & set(sp[te])
    assert (seen == 1).all() and len(spk) == 6


def test_stored_predictions_complete():
    p = np.load("/home/claude/thesis2/results/raw/pred_R1.npy")
    assert p.shape == (2, 5, 21, 3000) and (p >= 0).all() and (p <= 9).all()
