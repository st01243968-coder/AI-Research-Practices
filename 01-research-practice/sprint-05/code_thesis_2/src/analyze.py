"""Крок 4: таблиці, інтервали, вердикти H1–H3 і рисунки. Усі числа беруться з results/raw."""
import json, sys, numpy as np, pandas as pd
import channel as C

RAW = "/home/claude/thesis2/results/raw"; OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/thesis2/results"
y = np.load(RAW + "/labels.npy").astype(int); sp = np.load(RAW + "/speakers.npy"); SPK = sorted(set(sp)); N = len(y)
pred = np.load(RAW + "/pred_R1.npy")                    # (2, 5, 21, N)
corr1 = (pred == y[None, None, None, :]).mean(axis=1)    # (2, 21, N)
sph = np.stack([np.load(f"{RAW}/sphinx_{c}.npy") for c in C.ALL_CONDS])
corr2 = (sph == y[None, :]).astype(float)                # (21, N)
CI = {c: i for i, c in enumerate(C.ALL_CONDS)}
B, SEED = 10000, 20261209
rng = np.random.default_rng(SEED)
IDX = rng.integers(0, N, size=(B, N))                    # одні й ті самі вибірки для всіх порівнянь


def boot_mean(v):
    m = np.array([v[IDX[i:i + 500]].mean(axis=1) for i in range(0, B, 500)]).reshape(-1)
    return float(v.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def spk_means(v):
    return np.array([v[sp == s].mean() for s in SPK])


def stat(d, direction=None, thr=0.0):
    mean, lo, hi = boot_mean(d)
    sm = spk_means(d)
    n_neg, n_pos = int((sm < 0).sum()), int((sm > 0).sum())
    det = None
    if direction == "drop":
        det = bool(mean <= -thr and hi < 0 and n_neg >= 5)
    elif direction == "gain":
        det = bool(mean >= thr and lo > 0 and n_pos >= 5)
    return {"mean": mean, "ci_lo": lo, "ci_hi": hi, "n_spk_neg": n_neg, "n_spk_pos": n_pos, "detected": det}


# ---- таблиця точності ----
rows = []
for name, arr in [("R1_T0", corr1[0]), ("R1_T1", corr1[1]), ("R2", corr2)]:
    for c in C.ALL_CONDS:
        v = arr[CI[c]]; m, lo, hi = boot_mean(v); sm = spk_means(v)
        rows.append({"model": name, "condition": c, "acc": m, "ci_lo": lo, "ci_hi": hi, "spk_min": sm.min(), "spk_max": sm.max()})
acc = pd.DataFrame(rows); acc.to_csv(OUT + "/acc_by_condition.csv", index=False)
ps = pd.DataFrame([{"model": n, "condition": c, **{s: spk_means(a[CI[c]])[i] for i, s in enumerate(SPK)}}
                   for n, a in [("R1_T0", corr1[0]), ("R1_T1", corr1[1]), ("R2", corr2)] for c in ("clean", "pcmu", "iid10_none", "iid10_rep")])
ps.to_csv(OUT + "/acc_by_speaker.csv", index=False)

# ---- парні порівняння ----
comps = []


def add(model, label, d, direction=None, thr=0.0):
    comps.append({"model": model, "comparison": label, **stat(d, direction, thr)})


for model, arr in [("R1_T0", corr1[0]), ("R2", corr2)]:
    for c in C.ALL_CONDS[1:]:
        add(model, f"{c} - clean", arr[CI[c]] - arr[CI["clean"]], "drop", 0.02)
    for g, ps_ in (("iid", C.IID), ("ge", C.GE)):
        for p in ps_:
            add(model, f"{g}{p}_rep - {g}{p}_none", arr[CI[f"{g}{p}_rep"]] - arr[CI[f"{g}{p}_none"]], "gain", 0.02)
loss_ix = [CI[c] for c in C.LOSS_CONDS]
add("R1_T1_vs_T0", "mean over 14 loss conditions", corr1[1][loss_ix].mean(0) - corr1[0][loss_ix].mean(0), "gain", 0.05)
add("R1_T1_vs_T0", "clean", corr1[1][CI["clean"]] - corr1[0][CI["clean"]])
for c in C.ALL_CONDS[1:]:
    add("R1_T1_vs_T0", c, corr1[1][CI[c]] - corr1[0][CI[c]])
cmp_df = pd.DataFrame(comps); cmp_df.to_csv(OUT + "/comparisons.csv", index=False)
get = lambda model, label: cmp_df[(cmp_df.model == model) & (cmp_df.comparison == label)].iloc[0]


def h1(model):
    a_ok = [not bool(get(model, f"{c} - clean").detected) for c in ("pcmu", "pcma")]
    b_ok = [bool(get(model, f"{c} - clean").detected) for c in ("g726_32", "gsm", "opus_12", "opus_6")]
    a, b = all(a_ok), any(b_ok)
    return {"a_G711_no_detected_drop": a, "b_some_other_codec_detected_drop": b, "detected_codecs": [c for c, o in zip(("g726_32", "gsm", "opus_12", "opus_6"), b_ok) if o],
            "verdict": "SUPPORTED" if a and b else ("PARTIAL" if a or b else "NOT_SUPPORTED")}


def h2(model, arr):
    chain = ["pcmu", "iid2_none", "iid5_none", "iid10_none", "iid20_none", "iid30_none"]
    m = [float(arr[CI[c]].mean()) for c in chain]
    steps = np.diff(m)
    a = bool(get(model, "iid10_none - clean").detected)
    b = bool((steps <= 0.01).all())
    c = bool(get(model, "iid10_rep - iid10_none").detected)
    return {"a_iid10_drop_ge_10pp": None, "chain_acc": dict(zip(chain, m)), "max_step_increase": float(steps.max()), "a": a, "b": b, "c": c,
            "verdict": "SUPPORTED" if a and b and c else ("NOT_SUPPORTED" if not (a or b or c) else "PARTIAL")}


# a): падіння на iid10_none >= 10 п. п. (інший поріг, ніж 2 п. п. у таблиці)
def drop10(arr):
    return stat(arr[CI["iid10_none"]] - arr[CI["clean"]], "drop", 0.10)


v = {"H1_R1": h1("R1_T0"), "H1_R2": h1("R2")}
for model, arr in [("R1_T0", corr1[0]), ("R2", corr2)]:
    r = h2(model, arr); d10 = drop10(arr); r["a"] = bool(d10["detected"]); r["iid10_none_minus_clean"] = d10
    r.pop("a_iid10_drop_ge_10pp"); r["verdict"] = "SUPPORTED" if r["a"] and r["b"] and r["c"] else ("NOT_SUPPORTED" if not (r["a"] or r["b"] or r["c"]) else "PARTIAL")
    v["H2_" + model.split("_")[0]] = r
ga = get("R1_T1_vs_T0", "mean over 14 loss conditions"); gb = get("R1_T1_vs_T0", "clean")
h3a = bool(ga.detected); h3b = bool(gb["mean"] >= -0.01)
v["H3_R1"] = {"a_gain_ge_5pp_detected": h3a, "b_clean_loss_le_1pp": h3b, "gain_mean_loss_conditions": float(ga["mean"]), "clean_diff": float(gb["mean"]),
              "verdict": "SUPPORTED" if h3a and h3b else ("NOT_SUPPORTED" if not (h3a or h3b) else "PARTIAL")}
v["secondary_check"] = {"H1_consistent": v["H1_R1"]["verdict"] == v["H1_R2"]["verdict"], "H2_consistent": v["H2_R1"]["verdict"] == v["H2_R2"]["verdict"]}
json.dump(v, open(OUT + "/verdicts.json", "w"), indent=1, default=float)
print(json.dumps({k: (x if k == "secondary_check" else x["verdict"]) for k, x in v.items()}, indent=1))

# ---- рисунки ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": .3})
A = acc.set_index(["model", "condition"])
# Fig 1: кодеки
fig, ax = plt.subplots(1, 2, figsize=(8.5, 3.0), sharey=False)
cod = ["clean"] + list(C.CODECS)
for a, (mn, ttl) in zip(ax, [("R1_T0", "R1 (trained on clean speech)"), ("R2", "R2 (pretrained, pocketsphinx)")]):
    m = [A.loc[(mn, c), "acc"] for c in cod]; lo = [A.loc[(mn, c), "acc"] - A.loc[(mn, c), "ci_lo"] for c in cod]; hi = [A.loc[(mn, c), "ci_hi"] - A.loc[(mn, c), "acc"] for c in cod]
    a.bar(range(len(cod)), m, yerr=[lo, hi], color="#4c72b0", capsize=3); a.set_xticks(range(len(cod))); a.set_xticklabels(cod, rotation=30, ha="right")
    a.set_ylabel("Accuracy"); a.set_title(ttl); a.set_ylim(0, 1)
plt.tight_layout(); plt.savefig(OUT + "/fig_codecs.png", dpi=200); plt.close()
# Fig 2: втрати
fig, ax = plt.subplots(1, 3, figsize=(10, 3.0), sharey=True)
xs = [0] + C.IID
for a, (mn, ttl) in zip(ax, [("R1_T0", "R1, trained on clean"), ("R1_T1", "R1, trained with impaired speech"), ("R2", "R2, pocketsphinx")]):
    for cc, st, lab in [("none", "o-", "no concealment"), ("rep", "s--", "frame repetition")]:
        a.plot(xs, [A.loc[(mn, "pcmu"), "acc"]] + [A.loc[(mn, f"iid{p}_{cc}"), "acc"] for p in C.IID], st, label=lab)
    a.set_title(ttl); a.set_xlabel("i.i.d. packet loss, %"); a.set_ylim(0, 1)
ax[0].set_ylabel("Accuracy"); ax[0].legend(loc="lower left")
plt.tight_layout(); plt.savefig(OUT + "/fig_loss.png", dpi=200); plt.close()
# Fig 3: T0 vs T1 по умовах
fig, ax = plt.subplots(figsize=(9, 3.0)); w = .4
for k, (mn, col) in enumerate([("R1_T0", "#4c72b0"), ("R1_T1", "#dd8452")]):
    ax.bar(np.arange(21) + (k - .5) * w, [A.loc[(mn, c), "acc"] for c in C.ALL_CONDS], w, color=col, label=mn.replace("R1_", "R1 "))
ax.set_xticks(range(21)); ax.set_xticklabels(C.ALL_CONDS, rotation=60, ha="right", fontsize=7); ax.set_ylabel("Accuracy"); ax.legend(); ax.set_ylim(0, 1)
plt.tight_layout(); plt.savefig(OUT + "/fig_training.png", dpi=200); plt.close()
print("figures saved")
