"""R2 без залежності від порядку: перед кожним записом скидається стан ознак декодера."""
import glob, os, numpy as np
from multiprocessing import Pool
import channel as C
from sphinx_asr import make_decoder, recognize

DATA = "/home/claude/thesis2/data/fsdd/recordings"; OUT = "/home/claude/thesis2/results/raw"
FILES = sorted(glob.glob(DATA + "/*.wav")); NAMES = [os.path.basename(f)[:-4] for f in FILES]


def rt(args):
    codec, f = args
    return C.codec_roundtrip(f, codec)


def main():
    sig = {"clean": [C.read_wav(f) for f in FILES]}
    with Pool() as pool:
        for codec in C.CODECS:
            sig[codec] = pool.map(rt, [(codec, f) for f in FILES], chunksize=20); print("codec", codec, flush=True)
    dec = make_decoder()
    for cond in C.ALL_CONDS:
        xs = [sig[cond][i].astype(np.float64) / 32768.0 if cond in sig else C.make_loss_signal(sig["pcmu"][i], NAMES[i], cond) for i in range(len(FILES))]
        np.save(f"{OUT}/sphinx_{cond}.npy", np.array([recognize(dec, x) for x in xs], dtype=np.int8)); print("cond", cond, flush=True)


if __name__ == "__main__":
    main()
