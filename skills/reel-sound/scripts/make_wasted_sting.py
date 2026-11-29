"""B&W turn sting (Nov 3 2026, original): a whoosh that slows down like a tape stop, a deep boom, a dark low ring-out."""
import sys, subprocess, numpy as np
SR = 48000
K = str(__import__("pathlib").Path(__file__).resolve().parent.parent / "sfx") + "/"
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
out_path = sys.argv[1]; tape = float(sys.argv[2]) if len(sys.argv) > 2 else 0.75
N = int(SR * 3.0); out = np.zeros(N)
# 1. tape stop: the real whoosh played at a rate falling from 1 to ~0.12
w = load(K + "custom/cinematic-whoosh.wav"); w = w[int(.35 * SR):]
n = int(tape * SR); t = np.arange(n) / n
rate = 1 - .88 * t ** 1.4
pos = np.cumsum(rate); pos = pos[pos < len(w) - 1]
ts = np.interp(pos, np.arange(len(w)), w) * np.linspace(1, .55, len(pos))
out[:len(ts)] += ts / (np.abs(ts).max() + 1e-9) * .5
hit = len(ts) - int(.03 * SR)
# 2. the boom: the kit impact an octave and a bit down + a sub sweep 72 -> 36 Hz
im = load(K + "impact.wav"); im = np.interp(np.arange(0, len(im) - 1, .6), np.arange(len(im)), im)
out[hit:hit + len(im)] += im / (np.abs(im).max() + 1e-9) * .8
tt = np.arange(int(1.4 * SR)) / SR
f = 36 + 36 * np.exp(-tt / .18); sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / .45)
out[hit:hit + len(sub)] += sub * .75
# 3. dark ring-out: low A minor (A1, C2, E2) warmed by soft saturation, slow fade
tt = np.arange(int(2.1 * SR)) / SR
ring = sum(a * np.sin(2 * np.pi * fr * tt + ph) for a, fr, ph in [(1, 55, 0), (.6, 65.4, 1), (.45, 82.4, 2), (.25, 110, .5), (.12, 164.8, 1.3)])
ring = np.tanh(ring * 1.6) * np.minimum(1, tt / .06) * np.exp(-tt / .75)
out[hit:hit + len(ring)] += ring * .32
# room: a short dark reverb
ir_t = np.arange(int(1.1 * SR)) / SR
ir = np.random.default_rng(7).standard_normal(len(ir_t)) * np.exp(-ir_t / .28)
ir = np.convolve(ir, np.ones(24) / 24, "same"); ir[0] = 6
wet = np.fft.irfft(np.fft.rfft(out, 2 * N) * np.fft.rfft(ir, 2 * N))[:N]
out = out + wet / (np.abs(wet).max() + 1e-9) * np.abs(out).max() * .35
end = np.nonzero(np.abs(out) > 1e-3 * np.abs(out).max())[0][-1]
out = out[:end] * np.r_[np.ones(max(0, end - int(.3 * SR))), np.linspace(1, 0, min(end, int(.3 * SR)))]
out = out / np.abs(out).max() * 10 ** (-3 / 20)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", out_path], input=out.astype(np.float64).tobytes())
print(f"{out_path}: {len(out) / SR:.2f}s, boom at {hit / SR:.2f}s")
