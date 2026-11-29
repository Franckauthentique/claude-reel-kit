# His head top over time (his call Nov 6 2026: the caption always sits just above his head, under the graphics).
# Reads the reel's cutout (cutout/mask_*.mp4 or slice_*.mp4, made by the render for the current cut, white = him), finds the
# top of his silhouette 10 times a second, smooths it and writes head.json: {"fps": 10, "keep": [...], "top": [y in his
# 1080 x 1920 frame, ...]}. lu_helpers.finish() embeds it while the keep still matches; style.js turns it into the caption y.
# usage: head_track.py <reel dir>   (render once first so the cutout exists)
import json, subprocess, sys
from pathlib import Path
import numpy as np

wd = Path(sys.argv[1])
masks = sorted(list((wd / "cutout").glob("mask_*.mp4")) + list((wd / "cutout").glob("slice_*.mp4")), key=lambda p: p.stat().st_mtime)
if not masks:
    sys.exit("no cutout yet: render the reel once (a --draft is enough), then run this")
FPS, W, H = 10, 108, 192
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(masks[-1]), "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
rows = (fr > 128).sum(axis=2) > 4                     # a row that holds a bit of him (same rule as the render's box)
top = np.array([np.argmax(r) * 10.0 if r.any() else np.nan for r in rows])
# fill gaps (out of frame), then a 7-sample median and a gentle two-way ease so the caption glides instead of shaking
idx = np.arange(len(top)); ok = ~np.isnan(top)
top = np.interp(idx, idx[ok], top[ok]) if ok.any() else np.full(len(top), 700.0)
top = np.array([np.median(top[max(0, i - 3):i + 4]) for i in idx])
for rng in (range(1, len(top)), range(len(top) - 2, -1, -1)):
    for i in rng:
        j = i - 1 if rng.step == 1 else i + 1
        top[i] = top[j] + 0.3 * (top[i] - top[j])
keep = json.loads((wd / "edl.json").read_text())["keep"]
(wd / "head.json").write_text(json.dumps({"fps": FPS, "keep": keep, "top": [round(float(v)) for v in top]}))
print(f"head.json: {len(top)} samples from {masks[-1].name}, head top {np.percentile(top, 10):.0f}-{np.percentile(top, 90):.0f} (10-90%)")
