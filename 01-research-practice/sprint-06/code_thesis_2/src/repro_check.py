"""Крок 5: незалежна повторна перевірка. (1) перерахунок ознак і розпізнавання R2 для вибірки записів;
(2) повторне навчання одного прогону R1; (3) точність за прогнозами, порахована іншим способом."""
import json, glob, os, numpy as np, pandas as pd
import channel as C
from features import utterance_vector
from sphinx_asr import make_decoder, recognize
import train_eval as T

RAW = T.RAW; res = {}
files = sorted(glob.glob("/home/thesis2/data/fsdd/recordings/*.wav")); names = [os.path.basename(f)[:-4] for f in files]
rs = np.random.default_rng(7); pick = np.sort(rs.choice(len(files), 60, replace=False))
dec = make_decoder(); worst = 0.0; sph_mismatch = 0; checked = 0
for cond in ["clean", "pcmu", "gsm", "opus_6", "iid10_rep", "ge20_none"]:
    Xs = np.load(f"{RAW}/X_{cond}.npy"); S = np.load(f"{RAW}/sphinx_{cond}.npy")
    for i in pick:
        if cond == "clean": x = C.read_wav(files[i]).astype(float) / 32768
        elif cond in C.CODECS: x = C.codec_roundtrip(files[i], cond).astype(float) / 32768
        else: x = C.make_loss_signal(C.codec_roundtrip(files[i], "pcmu"), names[i], cond)
        worst = max(worst, float(np.abs(utterance_vector(x) - Xs[i]).max())); sph_mismatch += int(recognize(dec, x) != S[i]); checked += 1
res["features_max_abs_diff"] = worst; res["sphinx_mismatches"] = sph_mismatch; res["recordings_x_conditions_checked"] = checked
pred = np.load(RAW + "/pred_R1.npy"); y = T.y
mism = 0
for (fold, tt, seed) in [(0, 0, 0), (3, 1, 2)]:
    _, _, _, out = T.fit_predict(fold, tt, seed); te = T.sp == T.SPK[fold]
    mism += int((out[:, te] != pred[tt, seed][:, te]).sum())
res["retrain_prediction_mismatches"] = mism
a = pd.read_csv("/home/thesis2/results/acc_by_condition.csv").set_index(["model", "condition"])["acc"]
d = 0.0
for ci, c in enumerate(C.ALL_CONDS):
    d = max(d, abs(((pred[0, :, ci, :] == y).mean()) - a[("R1_T0", c)]), abs(((pred[1, :, ci, :] == y).mean()) - a[("R1_T1", c)]))
    d = max(d, abs((np.load(f"{RAW}/sphinx_{c}.npy") == y).mean() - a[("R2", c)]))
res["table_max_abs_diff"] = float(d)
json.dump(res, open("/home/thesis2/results/repro_check.json", "w"), indent=1); print(res)
