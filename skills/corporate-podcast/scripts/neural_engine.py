"""Supertonic 3 on Apple silicon: the small stages on the CPU, the flow-matching stage on the Neural Engine.
Measured on an Apple M4: 52.7 minutes of speech in 172 seconds, one process. Six CPU processes together gave about a quarter of that rate.
Same voice, same weights: Core ML package by Orvena (OpenRAIL-M), fixed lengths of 32, 64, 128 and 256 frames. Longer sentences go back to the CPU engine."""
import json
import os
import platform
import re
import subprocess
import sys
from unicodedata import normalize

HF = "https://huggingface.co/{}/resolve/main/{}"
P = "VectorEstimator.mlpackage/"
FILES = [("Orvena/Supertonic-3-ANE", P + "Manifest.json", "ane/"), ("Orvena/Supertonic-3-ANE", P + "Data/com.apple.CoreML/model.mlmodel", "ane/"),
       ("Orvena/Supertonic-3-ANE", P + "Data/com.apple.CoreML/weights/weight.bin", "ane/"), ("Supertone/supertonic-3", "onnx/unicode_indexer.json", "ane/"),
       *[("Supertone/supertonic-3", f"voice_styles/{x}{n}.json", "ane/") for x in "FM" for n in range(1, 6)]]
SPEAKERS = [f"F{n}" for n in range(1, 6)] + [f"M{n}" for n in range(1, 6)]  # speaker 3 of the packed voices is F4: checked number by number


def available():
    return sys.platform == "darwin" and platform.machine() == "arm64"


def download(cache):
    for rep, f, d in FILES:
        q = os.path.join(cache, d, f)
        if not os.path.exists(q):
            os.makedirs(os.path.dirname(q), exist_ok=True)
            subprocess.check_call(["curl", "-fsSL", "--retry", "5", "--retry-delay", "20", "-o", q + ".part", HF.format(rep, f)])
            os.replace(q + ".part", q)


class TooLong(Exception):
    pass


class Voice:
    def __init__(self, cache, steps=24):
        import coremltools as ct
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = 4
        s = lambda n: ort.InferenceSession(os.path.join(cache, "supertonic", n + ".onnx"), o, providers=["CPUExecutionProvider"])
        self.dp, self.te, self.vo = s("duration_predictor"), s("text_encoder"), s("vocoder")
        cfg = json.load(open(os.path.join(cache, "supertonic", "tts.json")))
        self.hz, self.frame = cfg["ae"]["sample_rate"], cfg["ae"]["base_chunk_size"] * cfg["ttl"]["chunk_compress_factor"]
        self.idx = json.load(open(os.path.join(cache, "ane", "onnx", "unicode_indexer.json")))
        self.cache, self.steps, self.ct, self.fn, self.styles = cache, steps, ct, {}, {}

    def style(self, n):
        import numpy as np
        if n not in self.styles:
            e = json.load(open(os.path.join(self.cache, "ane", "voice_styles", SPEAKERS[n] + ".json")))
            self.styles[n] = [np.array(e[k]["data"], "f4").reshape(e[k]["dims"]) for k in ("style_ttl", "style_dp")]
        return self.styles[n]

    def bucket(self, n):
        if n not in self.fn:
            self.fn[n] = self.ct.models.MLModel(os.path.join(self.cache, "ane", "VectorEstimator.mlpackage"), function_name=f"latent_{n}", compute_units=self.ct.ComputeUnit.CPU_AND_NE)
        return self.fn[n]

    def ids(self, t, l):
        import numpy as np
        t = normalize("NFKD", t)
        for a, b in (("–", "-"), ("‑", "-"), ("—", "-"), ("_", " "), ("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"), ("´", "'"), ("`", "'"), ("[", " "), ("]", " "), ("|", " "), ("/", " "), ("#", " "), ("→", " "), ("←", " ")):
            t = t.replace(a, b)
        t = re.sub(r"\s+", " ", re.sub(r" ([,.!?;:'])", r"\1", t)).strip()
        t += "" if re.search(r"[.!?;:,'\"\)\]}…]$", t) else "."
        return np.array([[self.idx[ord(c)] if ord(c) < len(self.idx) else 0 for c in f"<{l}>{t}</{l}>"]], "i8")

    def say(self, t, speaker=3, l="pt", speed=1.0):
        import numpy as np
        ttl, sdp = self.style(speaker)
        x = self.ids(t, l)
        T = x.shape[1]
        m = np.ones((1, 1, T), "f4")
        d = float(self.dp.run(None, {"text_ids": x, "style_dp": sdp, "text_mask": m})[0][0]) / speed
        L = int(np.ceil(d * self.hz / self.frame))
        n = next((b for b in (32, 64, 128, 256) if b >= max(L, T)), None)
        if n is None:
            raise TooLong(t[:60])
        emb = self.te.run(None, {"text_ids": x, "style_ttl": ttl, "text_mask": m})[0]
        z, lm, tm, e = np.zeros((1, 144, n), "f4"), np.zeros((1, 1, n), "f4"), np.zeros((1, 1, n), "f4"), np.zeros((1, 256, n), "f4")
        z[:, :, :L] = np.random.default_rng(0).standard_normal((1, 144, L), "f4")
        lm[:, :, :L], tm[:, :, :T], e[:, :, :T] = 1, 1, emb
        q = self.bucket(n)
        for p in range(self.steps):
            z = np.asarray(next(iter(q.predict({"noisy_latent": z, "text_emb": e, "style_ttl": ttl, "text_mask": tm, "latent_mask": lm,
                                                "current_step": np.array([p], "f4"), "total_step": np.array([self.steps], "f4")}).values())), "f4")
        return self.vo.run(None, {"latent": z[:, :, :L]})[0][0][:int(d * self.hz)]
