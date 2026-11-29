# Quick look at chosen output times without a full render: rebuilds the stage page from the current edl.json and
# reuses the speaker frames baked by the last final render (valid while the cut itself is unchanged).
# usage: preview.py <reel dir> <out.jpg> t1 t2 ...   (output seconds)
import sys, json, io, subprocess
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/reel-editor/scripts"))
import render
from render import plan, stage_data, stage_html, POP_DEFAULTS, W, H
from PIL import Image
from playwright.sync_api import sync_playwright

wd = Path(sys.argv[1]).resolve(); out = sys.argv[2]; ts = [float(x) for x in sys.argv[3:]]
P = plan(wd / "edl.json", log=lambda *a: None)
edl = P.edl
data = stage_data(P)
fdir = wd / "frames"; mdir = fdir / "pop"
ofps = 30
data["bg"] = {"dir": fdir.as_uri() + "/", "n": len(list(fdir.glob("*.jpg"))), "fps": ofps}
if mdir.exists():
    pop = {**POP_DEFAULTS, **(edl.get("pop") or {})}
    if "cut_y" not in (edl.get("pop") or {}):
        tops = []
        for f in sorted(mdir.glob("*.png"))[::ofps]:
            alpha = Image.open(f).getchannel("A").resize((108, 192))
            rows = [y for y in range(192) if sum(1 for x in range(108) if alpha.getpixel((x, y)) > 128) > 4]
            if rows:
                tops.append(rows[0] * 10)
        tops.sort()
        pop["cut_y"] = int(tops[len(tops) // 2] + pop.get("eye_drop", 300))
    data["pop"] = {**pop, "dir": mdir.as_uri() + "/", "n": len(list(mdir.glob("*.png")))}
html = stage_html(data, edl)
stage = wd / "stage_preview.html"
stage.write_text(html)
shots = []
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": W, "height": H})
    page.goto(stage.as_uri()); page.evaluate("window.ready")
    for t in ts:
        page.evaluate("async t => { await window.setBg(t); return window.seek(t); }", t)
        shots.append(Image.open(io.BytesIO(page.screenshot(type="jpeg", quality=80))).convert("RGB").resize((360, 640)))
    b.close()
cols = min(6, len(shots)); rows = (len(shots) + cols - 1) // cols
sheet = Image.new("RGB", (360 * cols, 640 * rows), "black")
for i, s in enumerate(shots):
    sheet.paste(s, (360 * (i % cols), 640 * (i // cols)))
sheet.save(out, quality=85)
print("ok", len(shots))
