"""style preview <name> [--bg image] [--at 1.6]

Renders every sample beat in styles/<name>/samples.json through the real reel stage (liquid glass on,
captions on) over a background frame, and tiles them into styles/<name>/preview.jpg. This is the
approval sheet: the creator says yes / change X before the style is used on a real reel.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITOR = ROOT.parent / "reel-editor"
sys.path.insert(0, str(EDITOR / "scripts"))
from playwright.sync_api import sync_playwright  # noqa: E402

from common import TEMPLATES  # noqa: E402
from render import pack_assets  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--bg", default=str(ROOT / "assets" / "sample_bg.jpg"))
    ap.add_argument("--at", type=float, default=1.6, help="seconds into each beat to capture (after entrances)")
    a = ap.parse_args()
    sd = ROOT / "styles" / a.name
    samples = json.loads((sd / "samples.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "bg").mkdir()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.bg, "-vf",
                        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", str(td / "bg" / "00001.jpg")],
                       check=True)
        beats, caps, t = [], [], 0.0
        for i, s in enumerate(samples):
            d = s.get("dur", 3.0)
            beats.append({"id": f"b{i}", "s": t, "e": t + d, "layout": s.get("layout", "full"), "html": s["html"],
                          "caption": s.get("caption", "auto"), "note": s.get("note", ""), "bg_filter": s.get("bg_filter"),
                          "tin": s.get("in"), "tout": s.get("out")})
            if s.get("say"):
                ws = s["say"].split()
                # *word* marks an emphasis word (packs with two-tier captions show it big)
                caps.append({"s": t, "e": t + d, "words": [{"w": w.strip("*"), "s": t + 0.2 + k * 0.25, "e": t + 0.45 + k * 0.25,
                                                            "emph": w.startswith("*") and w.endswith("*") and len(w) > 2}
                                                           for k, w in enumerate(ws)]})
            t += d
        layouts = [{"s": b["s"], "e": b["e"], "type": b["layout"], "caption": b["caption"]} for b in beats]
        data = {"duration": t, "beats": beats, "layouts": layouts, "captions": caps, "badge": None,
                "caption_style": "glass", "caption_y": 1400, "bg": {"dir": (td / "bg").as_uri() + "/", "n": 1, "fps": 1}}
        html = (TEMPLATES / "stage.html").read_text()
        html = html.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False)).replace("/*__CSS__*/", "")
        html = html.replace("__FONTS__", (EDITOR / "fonts").as_uri())
        html = html.replace("/*__ICONS__*/", (TEMPLATES / "icons.js").read_text())
        css, js = pack_assets(sd)   # with the packs it extends
        html = html.replace("/*__STYLECSS__*/", css)
        if js:
            html = html.replace("/*__STYLEJS__*/", js)
        html = html.replace("<body>", f'<body class="style-{a.name}">', 1)
        page_p = td / "stage.html"
        page_p.write_text(html)
        shots = []
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome")
            pg = b.new_page(viewport={"width": 1080, "height": 1920})
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(page_p.as_uri())
            pg.evaluate("window.ready")
            for i, bt in enumerate(beats):
                tt = bt["s"] + min(a.at, bt["e"] - bt["s"] - 0.05)
                pg.evaluate("async t => { await window.setBg(t); return window.seek(t); }", tt)
                f = td / f"s{i:02d}.jpg"
                pg.screenshot(path=str(f), type="jpeg", quality=88)
                shots.append(f)
            b.close()
        if errors:
            print("page errors:\n  " + "\n  ".join(errors))
        cols = min(4, len(shots))
        rows = -(-len(shots) // cols)
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{f}'\n" for f in shots))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                        f"scale=360:640,tile={cols}x{rows}:padding=8:color=white", "-frames:v", "1",
                        str(sd / "preview.jpg")], check=True)
    for i, s in enumerate(samples):
        print(f"{i + 1}. {s.get('layout', 'full'):<6} {s.get('note', '')}")
    print(f"preview: {sd / 'preview.jpg'}")


if __name__ == "__main__":
    main()
