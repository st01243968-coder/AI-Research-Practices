"""MFCC-признаки і розпізнавач цифр (MLP). Усі параметри зафіксовано."""
import numpy as np
from scipy.fft import dct, rfft

SR = 8000
FRAME, HOP, NFFT, NMEL, NCEP, NSEG = 200, 80, 256, 26, 13, 8


def _mel(f):
    return 2595.0 * np.log10(1.0 + f / 700.0)


def _imel(m):
    return 700.0 * (10 ** (m / 2595.0) - 1.0)


def _fb():
    pts = _imel(np.linspace(_mel(100.0), _mel(SR / 2 - 1), NMEL + 2))
    bins = np.floor((NFFT + 1) * pts / SR).astype(int)
    fb = np.zeros((NMEL, NFFT // 2 + 1))
    for i in range(NMEL):
        a, b, c = bins[i], bins[i + 1], bins[i + 2]
        for k in range(a, b):
            fb[i, k] = (k - a) / max(b - a, 1)
        for k in range(b, c):
            fb[i, k] = (c - k) / max(c - b, 1)
    return fb


FB = _fb()
WIN = np.hamming(FRAME)


def mfcc_matrix(x):
    """x: float сигнал у [-1, 1], 8 кГц -> (кадри, NCEP) після CMVN по висловлюванню."""
    x = np.asarray(x, dtype=np.float64)
    if len(x) < FRAME:
        x = np.pad(x, (0, FRAME - len(x)))
    x = np.append(x[0], x[1:] - 0.97 * x[:-1])
    n = 1 + (len(x) - FRAME) // HOP
    idx = np.arange(FRAME)[None, :] + HOP * np.arange(n)[:, None]
    sp = np.abs(rfft(x[idx] * WIN, NFFT)) ** 2
    mel = np.log(sp @ FB.T + 1e-10)
    c = dct(mel, type=2, axis=1, norm="ortho")[:, :NCEP]
    return (c - c.mean(0)) / (c.std(0) + 1e-8)


def utterance_vector(x):
    """Часове усереднення MFCC у NSEG рівних сегментів -> вектор NSEG*NCEP."""
    c = mfcc_matrix(x)
    edges = np.linspace(0, len(c), NSEG + 1).astype(int)
    out = [c[edges[i]:max(edges[i + 1], edges[i] + 1)].mean(0) for i in range(NSEG)]
    return np.concatenate(out)
