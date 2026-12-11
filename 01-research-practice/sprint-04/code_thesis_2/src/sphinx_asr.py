"""Сторонній розпізнавач: pocketsphinx (en-us) з JSGF-граматикою цифр."""
import os, tempfile, numpy as np
from scipy.signal import resample_poly
from pocketsphinx import Decoder, get_model_path

WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
_G = os.path.join(tempfile.gettempdir(), "digits_t2.gram")
with open(_G, "w") as f:
    f.write("#JSGF V1.0;\ngrammar digits;\npublic <digit> = " + " | ".join(WORDS) + ";\n")


def make_decoder():
    mp = os.path.join(get_model_path(), "en-us")
    return Decoder(hmm=mp + "/en-us", dict=mp + "/cmudict-en-us.dict", jsgf=_G, samprate=16000,
                   loglevel="FATAL", logfn=os.devnull)


def recognize(dec, x8k):
    x16 = resample_poly(np.asarray(x8k, dtype=np.float64), 2, 1)
    pcm = (np.clip(x16, -1, 1) * 32767).astype("<i2").tobytes()
    dec.reinit_feat(dec.config)  # скидання стану ознак (CMN), щоб результат не залежав від порядку записів
    dec.start_utt(); dec.process_raw(pcm, no_search=False, full_utt=True); dec.end_utt()
    h = dec.hyp()
    if h is None:
        return -1
    t = h.hypstr.strip().split()
    return WORDS.index(t[0]) if t and t[0] in WORDS else -1
