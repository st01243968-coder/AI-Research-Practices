"""Крок 1: обробка всіх записів у 21 умові; зберігає ознаки R1 і розпізнані цифри R2."""
import glob, os, sys, numpy as np
from multiprocessing import Pool
import channel as C
from features import utterance_vector
from sphinx_asr import make_decoder, recognize

DATA = "/home/claude/thesis2/data/fsdd/recordings"
OUT = "/home/claude/thesis2/results/raw"
FILES = sorted(glob.glob(DATA + "/*.wav"))
NAMES = [os.path.basename(f)[:-4] for f in FILES]


def job_codec(args):
    codec, f = args
    return C.codec_roundtrip(f, codec)


def main():
    os.makedirs(OUT, exist_ok=True)
    np.save(OUT + "/labels.npy", np.array([int(n.split("_")[0]) for n in NAMES], dtype=np.int8))
    np.save(OUT + "/speakers.npy", np.array([n.split("_")[1] for n in NAMES]))
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(FILES)
    sig = {"clean": [C.read_wav(f) for f in FILES[:limit]]}
    with Pool() as pool:
        for codec in C.CODECS:
            sig[codec] = pool.map(job_codec, [(codec, f) for f in FILES[:limit]], chunksize=20)
            print("codec", codec, flush=True)
    dec = make_decoder()
    for cond in C.ALL_CONDS:
        xs = []
        for i in range(limit):
            if cond in sig:
                x = sig[cond][i].astype(np.float64) / 32768.0
            else:
                x = C.make_loss_signal(sig["pcmu"][i], NAMES[i], cond)
            xs.append(x)
        np.save(f"{OUT}/X_{cond}.npy", np.array([utterance_vector(x) for x in xs]))
        np.save(f"{OUT}/sphinx_{cond}.npy", np.array([recognize(dec, x) for x in xs], dtype=np.int8))
        print("cond", cond, flush=True)


if __name__ == "__main__":
    main()
