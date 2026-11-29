"""capcut storyboard <_reel folder> [--styles windows,lab,story,review,franck] [--hook "title"] [--emph word] [--at 0.4]

One image to choose a style before any full edit (the creator's rule, Oct 21 2026: storyboard first, then he picks).
For each style, one row of three frames over a real frame of his footage:
  1. the style's opener (its first sample, with his hook typed in when the opener types a title)
  2. a typical graphic beat of that style (a middle sample)
  3. a plain moment: just him and that style's captions, with his real first words
Each frame carries a label (style + what it shows). Writes <_reel>/storyboard.jpg and prints its path.
Nothing is rendered as video; this costs a few seconds, not a full edit.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

SKILLS = Path.home() / ".claude" / "skills"
STYLES = SKILLS / "reel-style" / "styles"
EDITOR = SKILLS / "reel-editor"
sys.path.insert(0, str(EDITOR / "scripts"))
from playwright.sync_api import sync_playwright  # noqa: E402

from common import TEMPLATES  # noqa: E402

MENU = SKILLS / "reel-style" / "menu.json"
# the rows: every look in his style menu (packs and recipes), in menu order
ENTRIES = {e["id"]: e for e in json.loads(MENU.read_text())["entries"]} if MENU.exists() else {}
DEFAULT = list(ENTRIES) or ["windows", "lab", "story", "review", "franck"]
# the graphic shown per style (sample index): the most telling beat that is fully drawn at 2.4 s
GRAPHIC = {"windows": 4, "lab": 2, "story": 6, "review": 2, "franck": 2}
# openers that show a title: his hook goes in (styles whose first sample types a data-text title get it too)
HOOK = {
    "lab": ("split", "<div class='lb-cam'><div class='lb-head'><div class='lb-title'>{h}</div><span class='lb-rule' style='--delay:.4s'></span></div></div>"),
    "review": ("full", "<div class='rv-scrim'></div><div class='rv-hook'><div class='l1'>{h}</div></div>"),
    "franck": ("full", "<div class='at-top'><div class='glass dark glass-pill a-blob' style='font-weight:700;font-size:46px;max-width:960px;text-align:center'>{h}</div></div>"),
}
LABEL_CSS = ("#sb-label{position:absolute;left:28px;top:28px;z-index:999;padding:12px 24px;border-radius:999px;"
             "background:rgba(0,0,0,.78);color:#fff;font:700 34px Montserrat,sans-serif;letter-spacing:.01em}"
             "#sb-label b{color:#ffd23f;font-weight:800;margin-right:12px;text-transform:uppercase}")


def first_words(words, n=6):
    out, t0 = [], None
    for w in words:
        if t0 is None:
            t0 = w["s"]
        out.append(w)
        if len(out) >= n or w["w"][-1:] in ".?!":
            break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    ap.add_argument("--styles", default=",".join(DEFAULT))
    ap.add_argument("--hook", help="the hook title; replaces the opener's typed title where the style types one")
    ap.add_argument("--emph", help="a word in the first line to show as the style's emphasis word")
    ap.add_argument("--at", type=float, default=0.4, help="where in the video to grab the background frame (0-1)")
    a = ap.parse_args()
    wd = Path(a.reel).expanduser().resolve()
    if wd.suffix == ".json":
        wd = wd.parent
    info = json.loads((wd / "words.json").read_text())
    def pack_of(i):
        return ENTRIES.get(i, {}).get("pack", i)
    styles = [s.strip() for s in a.styles.split(",") if (STYLES / pack_of(s.strip()) / "samples.json").exists()]
    if not styles:
        sys.exit("no known styles given")
    fw = first_words(info["words"])
    emph = (a.emph or max((w["w"].strip(".,!?") for w in fw), key=len)).lower()
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "bg").mkdir()
        # background: a real frame of his footage, cropped to 9:16 the way the renderer does
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{info['duration'] * a.at:.2f}", "-i", info["video"],
                        "-frames:v", "1", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                        str(td / "bg" / "00001.jpg")], check=True)
        shots = []
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome")
            for st in styles:
                sd = STYLES / pack_of(st)
                samples = json.loads((sd / "samples.json").read_text())
                opener = dict(samples[0])
                recipe = None
                if ENTRIES.get(st, {}).get("kind") == "recipe":
                    rp = SKILLS / "reel-style" / "recipes" / f"{st}.json"
                    recipe = json.loads(rp.read_text()) if rp.exists() else {}
                if recipe is not None and recipe.get("beats"):
                    h = escape(a.hook or "Ton titre ici")
                    opener = {"layout": recipe["beats"][0].get("layout", "full"),
                              "html": recipe["beats"][0]["html"].replace("{hook}", h).replace("<div class='sub'>[ {sub} ]</div>", "")}
                elif a.hook and st in HOOK:
                    opener = {"layout": HOOK[st][0], "html": HOOK[st][1].format(h=escape(a.hook))}
                elif a.hook and "data-text=" in opener.get("html", ""):
                    import re
                    opener["html"] = re.sub(r"data-text=(['\"]).*?\1", lambda m: f"data-text={m.group(1)}{escape(a.hook)}{m.group(1)}",
                                            opener["html"], count=1)
                    opener["html"] = re.sub(r"<div class='sub'>.*?</div>", "", opener["html"])  # the sample's sub-line isn't his
                # a typical graphic: prefer a sample that doesn't wait for a spoken word (data-at) to draw
                pool = [s for s in samples[1:] if s.get("html")]
                if st in GRAPHIC and GRAPHIC[st] < len(samples):
                    pool = [samples[GRAPHIC[st]]] + pool
                mid = next((s for s in pool if "data-at" not in s["html"]), pool[0] if pool else samples[0])
                plain = {"layout": "full", "html": ""}
                tiles = [(opener, "ouverture"), (plain if recipe is not None else mid, "pas de graphique" if recipe is not None else "graphique"),
                         (plain, "sous-titres")]
                beats, caps, t = [], [], 0.0
                for i, (s, _) in enumerate(tiles):
                    d = 3.0
                    beats.append({"id": f"b{i}", "s": t, "e": t + d, "layout": s.get("layout", "full"), "html": s.get("html", ""),
                                  "caption": s.get("caption", "auto"), "note": "", "bg_filter": s.get("bg_filter"),
                                  "tin": None, "tout": None})
                    words = fw if i != 1 else [{"w": w} for w in (s.get("say") or "").split()]
                    if words:
                        caps.append({"s": t, "e": t + d, "words": [
                            {"w": w["w"], "s": t + .1 + k * .38, "e": t + .45 + k * .38, "emph": w["w"].strip(".,!?").lower() == emph}
                            for k, w in enumerate(words)]})
                    t += d
                layouts = [{"s": b["s"], "e": b["e"], "type": b["layout"], "caption": b["caption"]} for b in beats]
                data = {"duration": t, "beats": beats, "layouts": layouts, "captions": caps, "badge": None,
                        "caption_style": "glass", "caption_y": 1400, "bg": {"dir": (td / "bg").as_uri() + "/", "n": 1, "fps": 1}}
                html = (TEMPLATES / "stage.html").read_text()
                html = html.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False)).replace("/*__CSS__*/", LABEL_CSS)
                html = html.replace("__FONTS__", (EDITOR / "fonts").as_uri())
                html = html.replace("/*__ICONS__*/", (TEMPLATES / "icons.js").read_text())
                html = html.replace("/*__STYLECSS__*/", (sd / "style.css").read_text().replace("__STYLE__", sd.as_uri()))
                if (sd / "style.js").exists():
                    html = html.replace("/*__STYLEJS__*/", (sd / "style.js").read_text())
                html = html.replace("<body>", f'<body class="style-{pack_of(st)}"><div id="sb-label"></div>', 1)
                page_p = td / f"{st}.html"
                page_p.write_text(html)
                pg = browser.new_page(viewport={"width": 1080, "height": 1920})
                pg.goto(page_p.as_uri())
                pg.evaluate("window.ready")
                for i, (s, kind) in enumerate(tiles):
                    tt = beats[i]["s"] + 2.4
                    pg.evaluate("async t => { await window.setBg(t); return window.seek(t); }", tt)
                    pg.evaluate("h => document.getElementById('sb-label').innerHTML = h", f"<b>{st}</b>{kind}")
                    f = td / f"{st}_{i}.jpg"
                    pg.screenshot(path=str(f), type="jpeg", quality=86)
                    shots.append(f)
                pg.close()
            browser.close()
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{f}'\n" for f in shots))
        out = wd / "storyboard.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                        f"scale=300:533,tile=3x{len(styles)}:padding=8:color=white", "-frames:v", "1", "-q:v", "3", str(out)],
                       check=True)
    print(f"storyboard: {out}")
    print("rows: " + " · ".join(styles))


if __name__ == "__main__":
    main()
