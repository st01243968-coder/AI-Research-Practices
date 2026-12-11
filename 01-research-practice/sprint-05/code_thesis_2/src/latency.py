"""Крок 3: затримка обробки одного висловлювання (R1, R2), один потік."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import glob, json, platform, time, numpy as np, soundfile as sf
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from features import utterance_vector
from sphinx_asr import make_decoder, recognize

RAW = "/home/thesis2/results/raw"
FILES = sorted(glob.glob("/home/thesis2/data/fsdd/recordings/*.wav"))
y = np.load(RAW + "/labels.npy").astype(int); sp = np.load(RAW + "/speakers.npy")
X = np.load(RAW + "/X_clean.npy"); tr = sp != "george"
sc = StandardScaler().fit(X[tr])
m = MLPClassifier((128, 64), alpha=1e-3, max_iter=300, random_state=0).fit(sc.transform(X[tr]), y[tr])
sigs = [sf.read(f)[0] for f in FILES]
dur = np.array([len(s) / 8000 for s in sigs])
dec = make_decoder()
for s in sigs[:50]:  # прогрів
    m.predict(sc.transform(utterance_vector(s)[None])); recognize(dec, s)
t1, t2 = [], []
for s in sigs:
    a = time.perf_counter(); m.predict(sc.transform(utterance_vector(s)[None])); b = time.perf_counter()
    recognize(dec, s); c = time.perf_counter()
    t1.append((b - a) * 1000); t2.append((c - b) * 1000)
q = lambda v: {"median_ms": float(np.median(v)), "p95_ms": float(np.percentile(v, 95)), "max_ms": float(np.max(v)), "mean_ms": float(np.mean(v))}
cpu = [l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][:1]
res = {"n": len(sigs), "R1": q(t1), "R2": q(t2), "utterance_duration_s": {"mean": float(dur.mean()), "min": float(dur.min()), "max": float(dur.max())},
       "cpu": cpu, "platform": platform.platform(), "threads": 1}
json.dump(res, open("/home/thesis2/results/latency.json", "w"), indent=1); print(json.dumps(res, indent=1))
