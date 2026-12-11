"""Моделювання каналу IP-телефонії: кодеки (ffmpeg) і втрати RTP-пакетів по 20 мс."""
import subprocess, zlib
import numpy as np
import soundfile as sf

SR, FR = 8000, 160  # 20 мс = 160 відліків
CODECS = {
    "pcmu": ["-c:a", "pcm_mulaw"],
    "pcma": ["-c:a", "pcm_alaw"],
    "g726_32": ["-c:a", "g726", "-b:a", "32k"],
    "gsm": ["-c:a", "libgsm"],
    "opus_12": ["-c:a", "libopus", "-application", "voip", "-b:a", "12k"],
    "opus_6": ["-c:a", "libopus", "-application", "voip", "-b:a", "6k"],
}
IID = [2, 5, 10, 20, 30]
GE = [10, 20]
LOSS_CONDS = ([f"iid{p}_{c}" for p in IID for c in ("none", "rep")] + [f"ge{p}_{c}" for p in GE for c in ("none", "rep")])
ALL_CONDS = ["clean"] + list(CODECS) + LOSS_CONDS  # 21


def read_wav(path):
    x, sr = sf.read(path, dtype="int16")
    assert sr == SR and x.ndim == 1
    return x


def codec_roundtrip(path, codec):
    cont = "gsm" if codec == "gsm" else "matroska"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR)] + CODECS[codec] + ["-f", cont, "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    dec = subprocess.run(["ffmpeg", "-v", "error"] + (["-ar", str(SR), "-ac", "1"] if codec == "gsm" else []) + ["-f", cont, "-i", "-", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"],
                         stdin=enc.stdout, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    enc.stdout.close(); enc.wait()
    return np.frombuffer(dec.stdout, dtype="<i2").copy()


def loss_pattern(n_frames, kind, p, seed):
    rng = np.random.default_rng(seed)
    if kind == "iid":
        return rng.random(n_frames) < p
    # Gilbert-Elliott: у поганому стані втрата 100 %, середня довжина пачки 3
    p_bg = 1.0 / 3.0
    p_gb = p * p_bg / (1.0 - p)
    bad = rng.random() < p
    out = np.empty(n_frames, dtype=bool)
    for i in range(n_frames):
        out[i] = bad
        bad = (rng.random() >= p_bg) if bad else (rng.random() < p_gb)
    return out


def apply_loss(x, lost, conceal):
    n_fr = len(lost)
    y = np.zeros(n_fr * FR, dtype=np.float64)
    xp = np.zeros(n_fr * FR, dtype=np.float64); xp[:len(x)] = x
    last, run = None, 0
    for i in range(n_fr):
        s = slice(i * FR, (i + 1) * FR)
        if not lost[i]:
            y[s] = xp[s]; last, run = xp[s], 0
        else:
            run += 1
            if conceal == "rep" and last is not None:
                g = 1.0 if run == 1 else (0.5 if run == 2 else 0.0)
                y[s] = last * g
    return y[:len(x)]


def seed_for(name, group):
    return zlib.crc32(f"{name}|{group}".encode())


def make_loss_signal(pcmu, name, cond):
    """pcmu — int16 після G.711; повертає float [-1,1]."""
    grp, conceal = cond.rsplit("_", 1)
    kind = "iid" if grp.startswith("iid") else "ge"
    p = int(grp[len(kind):]) / 100.0
    n_fr = -(-len(pcmu) // FR)
    lost = loss_pattern(n_fr, kind, p, seed_for(name, grp))
    return apply_loss(pcmu.astype(np.float64) / 32768.0, lost, conceal)
