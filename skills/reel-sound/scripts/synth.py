"""sound synth <recipe.json> [--out file.wav]      (also used by the Reel Studio's "describe a sound")

A small local sound designer: a recipe (JSON) of layered sources, envelopes, filters and repeats becomes a wav,
peak-normalized to -6 dBFS like the rest of the kit. Original, free, nothing downloaded. Claude writes recipes from
the creator's descriptions ("soft keyboard typing", "cash register", "coin drop"); the kit's typing sound is one too.

Recipe:
{"name": "typing", "duration": 1.2,
 "layers": [{"type": "noise" | "pink" | "sine" | "square" | "saw" | "triangle",
             "freq": 180, "freq_end": 120,        # tones: start and end pitch (Hz), glides exponentially
             "start": 0.0, "dur": 0.06,            # seconds
             "attack": 0.002, "decay": 60,          # attack time (s); exponential decay rate (1/s), 0 = hold
             "gain": 0.8,
             "lowpass": 6000, "highpass": 1500,     # optional filters (Hz)
             "repeat": 9, "every": 0.11,            # optional: play it N times, every X s
             "jitter": 0.03, "vary": 0.15, "gain_vary": 0.3}]}   # optional: random timing / pitch / level spread
"""
import argparse
import json
import re
import wave
from pathlib import Path

import numpy as np

SR = 48000


def _filter(x, lowpass=None, highpass=None):
    if not lowpass and not highpass:
        return x
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X = np.fft.rfft(x)
    g = np.ones_like(f)
    if lowpass:   # smooth 2nd-order-like rolloffs, no ringing brick walls
        g *= 1 / np.sqrt(1 + (f / float(lowpass)) ** 4)
    if highpass:
        g *= 1 / np.sqrt(1 + (float(highpass) / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X * g, n)


def _source(kind, n, f0, f1, rng):
    t = np.arange(n) / SR
    if kind in ("noise", "pink"):
        w = rng.standard_normal(n)
        if kind == "pink":
            spec = np.fft.rfft(w)
            spec /= np.sqrt(np.maximum(np.fft.rfftfreq(n, 1 / SR), 20))
            w = np.fft.irfft(spec, n)
            w /= np.max(np.abs(w)) or 1
        return w * 0.5
    f0 = float(f0 or 440)
    f1 = float(f1 or f0)
    dur = max(n / SR, 1e-3)
    freq = f0 * (f1 / f0) ** (t / dur) if f1 != f0 else np.full(n, f0)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    if kind == "square":
        return np.sign(np.sin(ph)) * 0.6
    if kind == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if kind == "triangle":
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1) - 1) - 1
    return np.sin(ph)


def render(recipe, seed=7):
    rng = np.random.default_rng(seed)
    total = float(recipe.get("duration") or 1.0)
    total = min(max(total, 0.05), 8.0)
    out = np.zeros(int(total * SR) + 1)
    for L in recipe.get("layers", [])[:12]:
        reps = int(L.get("repeat", 1) or 1)
        for k in range(min(reps, 64)):
            start = float(L.get("start", 0)) + k * float(L.get("every", 0) or 0)
            start += rng.uniform(-1, 1) * float(L.get("jitter", 0) or 0) if k else 0
            dur = float(L.get("dur", 0.2))
            if start >= total or dur <= 0:
                continue
            n = max(1, int(min(dur, total - max(0, start)) * SR))
            vary = 1 + rng.uniform(-1, 1) * float(L.get("vary", 0) or 0)
            f0 = L.get("freq") and float(L["freq"]) * vary
            f1 = L.get("freq_end") and float(L["freq_end"]) * vary
            x = _source(L.get("type", "sine"), n, f0, f1, rng)
            t = np.arange(n) / SR
            att = max(float(L.get("attack", 0.002) or 0.0005), 0.0005)
            env = np.minimum(1, t / att)
            dec = float(L.get("decay", 0) or 0)
            if dec > 0:
                env *= np.exp(-dec * np.maximum(0, t - att))
            env *= np.minimum(1, (n - np.arange(n)) / (0.004 * SR))   # no click at the tail
            x = _filter(x * env, L.get("lowpass"), L.get("highpass"))
            g = float(L.get("gain", 0.8)) * (1 + rng.uniform(-1, 1) * float(L.get("gain_vary", 0) or 0))
            i0 = int(max(0, start) * SR)
            out[i0:i0 + n] += x[: len(out) - i0] * g
    peak = np.max(np.abs(out)) or 1
    out = out / peak * 10 ** (-6 / 20)   # -6 dBFS peak, like the kit
    return out


def write(samples, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2")
    st = np.repeat(pcm[:, None], 2, axis=1).reshape(-1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())
    return path


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "sound"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe")
    ap.add_argument("--out")
    a = ap.parse_args()
    r = json.loads(Path(a.recipe).read_text())
    out = a.out or str(Path(__file__).resolve().parent.parent / "sfx" / f"{slug(r.get('name', 'sound'))}.wav")
    print(write(render(r), out))


if __name__ == "__main__":
    main()
