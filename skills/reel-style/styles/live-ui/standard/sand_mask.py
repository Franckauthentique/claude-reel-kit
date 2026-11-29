# The split's "sand" fade (his call Nov 6 2026, from Liam Johnston's Higgsfield reel): the panel does not blur into his
# footage, it breaks up into grain. Solid down to A0, then a soft ramp to A1 with a fixed fine grain mixed into it
# (strongest mid-fade), so the edge reads as sand, not a blur and not hard dots.
# Writes the band (A0..A1) as a small repeating PNG and inlines it as a data URI in style.css between the sand markers:
# CSS masks are fetched with CORS, so a file:// image would fail and hide the whole panel.
# usage: sand_mask.py [a0 a1 amp seed]
import base64, io, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

A0, A1, K, SEED = (float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (930, 1220, 0.16, 7)   # Nov 7: subtle (0.55 was "too gross and obvious")
X, TW = 2, 540                                          # drawn at 2x (sharp in the 4K export); a 540 px tile repeated across
W, H = TW * X, int((A1 - A0) * X)
n = np.random.default_rng(SEED).random((H, W))
n = np.asarray(Image.fromarray((n * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.35 * X))).astype(float)
n = (n - n.mean()) / (n.std() * 3.4) + 0.5              # back to a ~0..1 spread after the blur
t = np.clip(np.arange(H)[:, None] / H, 0, 1)
p = 1 - t * t * (3 - 2 * t)                             # smoothstep ramp, 1 at A0, 0 at A1
a = np.clip(p + (n - 0.5) * K * np.minimum(1, 4 * p * (1 - p) * 1.6), 0, 1)
img = Image.fromarray((a * 255).astype("uint8"), "L")
buf = io.BytesIO(); Image.merge("LA", (img.point(lambda v: 0), img)).save(buf, "PNG", optimize=True)
uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
css = (f"#lu-panel {{ -webkit-mask-image: linear-gradient(#000, #000), url('{uri}'); mask-image: linear-gradient(#000, #000), url('{uri}');\n"
       f"  -webkit-mask-size: 1080px {A0:.0f}px, {TW}px {A1 - A0:.0f}px; mask-size: 1080px {A0:.0f}px, {TW}px {A1 - A0:.0f}px;\n"
       f"  -webkit-mask-position: 0 0, 0 {A0:.0f}px; mask-position: 0 0, 0 {A0:.0f}px;\n"
       f"  -webkit-mask-repeat: no-repeat, repeat-x; mask-repeat: no-repeat, repeat-x; height: {A1:.0f}px; }}")
sp = Path(__file__).resolve().parent.parent / "style.css"
s = sp.read_text()
s2, k = re.subn(r"/\* sand:begin \*/.*?/\* sand:end \*/", lambda m: "/* sand:begin */\n" + css + "\n/* sand:end */", s, flags=re.S)
assert k == 1, "sand markers not found in style.css"
sp.write_text(s2)
print(f"sand band {W}x{H} px, {len(buf.getvalue()) // 1024} KB, inlined in style.css")
