# Whisper ends "24%" / "1,5%" right after the number, so "pour cent" falls outside the word and gets cut.
# For every word with % (or $), extend its end while the audio stays loud, up to the next word's start.
# usage: pct_fix.py <reel dir>   (backs up words.json once as words.json.bak_pctfix)
import json, subprocess, sys, shutil
from pathlib import Path
import numpy as np

wd = Path(sys.argv[1])
p = wd / "words.json"
if not (wd / "words.json.bak_pctfix").exists():
    shutil.copy(p, wd / "words.json.bak_pctfix")
d = json.loads(p.read_text())
W = d["words"]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", d["video"], "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float)
hop = 800   # 50 ms
db = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same")[::hop]) + 1)
floor = np.percentile(db, 15)
for i, w in enumerate(W):
    if not any(c in w["w"] for c in "%$"):
        continue
    nxt = W[i + 1]["s"] if i + 1 < len(W) else w["e"] + 1.5
    e = w["e"]
    k = int(e / 0.05)
    while k < len(db) and (k + 1) * 0.05 < nxt - 0.02 and db[k] > floor + 12:
        k += 1
    new = round(min(max(e, k * 0.05), nxt - 0.02), 2)
    if new > e + 0.04:
        print(f"{w['w']:>8} {w['s']:.2f}  e {e:.2f} -> {new:.2f}   (next {nxt:.2f})")
        w["e"] = new
p.write_text(json.dumps(d, ensure_ascii=False, indent=1))
