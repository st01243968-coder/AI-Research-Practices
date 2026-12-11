"""Крок 2: LOSO-навчання R1 (T0 і T1), прогноз у всіх 21 умовах."""
import os, numpy as np, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
from joblib import Parallel, delayed
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
import channel as C

RAW = "/home/claude/thesis2/results/raw"
y = np.load(RAW + "/labels.npy").astype(int)
sp = np.load(RAW + "/speakers.npy")
SPK = sorted(set(sp))
XA = np.stack([np.load(f"{RAW}/X_{c}.npy") for c in C.ALL_CONDS])  # (21, N, 104)
NON_CLEAN = [i for i, c in enumerate(C.ALL_CONDS) if c != "clean"]
rng = np.random.default_rng(20261209)
AUG = np.stack([rng.choice(NON_CLEAN, size=2, replace=True) for _ in range(len(y))])  # (N, 2)
N = len(y)


def fit_predict(fold, ttype, seed):
    te = sp == SPK[fold]; tr = ~te
    idx = np.where(tr)[0]
    X = [XA[0][idx]]; Y = [y[idx]]
    if ttype == 1:
        for k in range(2):
            X.append(XA[AUG[idx, k], idx]); Y.append(y[idx])
    X = np.concatenate(X); Y = np.concatenate(Y)
    sc = StandardScaler().fit(X)
    m = MLPClassifier((128, 64), alpha=1e-3, max_iter=300, random_state=seed).fit(sc.transform(X), Y)
    out = np.full((len(C.ALL_CONDS), N), -1, dtype=np.int8)
    for ci in range(len(C.ALL_CONDS)):
        out[ci, te] = m.predict(sc.transform(XA[ci][te]))
    return fold, ttype, seed, out


if __name__ == "__main__":
    jobs = [(f, t, s) for f in range(len(SPK)) for t in (0, 1) for s in range(5)]
    res = Parallel(n_jobs=2, verbose=5)(delayed(fit_predict)(*j) for j in jobs)
    pred = np.full((2, 5, len(C.ALL_CONDS), N), -1, dtype=np.int8)
    for fold, t, s, out in res:
        te = sp == SPK[fold]
        pred[t, s][:, te] = out[:, te]
    assert (pred >= 0).all()
    np.save(RAW + "/pred_R1.npy", pred)
    json.dump({"conditions": C.ALL_CONDS, "speakers": SPK, "aug_conditions_example": [[C.ALL_CONDS[j] for j in a] for a in AUG[:5]]},
              open(RAW + "/pred_R1_meta.json", "w"), indent=1)
    print("done", pred.shape)
