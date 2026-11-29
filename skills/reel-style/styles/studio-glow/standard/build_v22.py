"""v22: the Nov 6 2026 high-yield banks clip (14 s, 720x1280) in studio-glow, his "second style". No cuts at all (his call):
the whole clip plays. Only the banks' official logos (from each bank's own site, saved in assets/logos) when he names them:
a glass card fills one tile per bank, on its name; on "Mon choix, SoFi Bank" SoFi lights up and the others dim.
Captions on his dark shirt (he sits low in the frame), his exact words (lines 1 and 7 confirmed by him). No music."""
import json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v22_20261106_glow_reel"
A = (WD / "assets").as_uri()
exec(open(Path.home() / ".claude/skills/reel-style/styles/live-ui/standard/lu_helpers.py").read())   # base_edl, sounds

CSS = """
/* the subtle letter shadow from v18 (letters only, never a pool or band behind the caption) */
.style-studio-glow #cap .w:not(.emph){text-shadow:0 1px 3px rgba(0,0,0,.8),0 0 12px rgba(0,0,0,.5),0 0 24px rgba(0,0,0,.25)}
/* the banks: a glass card, one tile per bank */
.banks{display:grid;grid-template-columns:1fr 1fr;gap:26px}
.bk{height:176px;border-radius:24px;display:flex;align-items:center;justify-content:center;background:#fff;
  box-shadow:0 18px 40px rgba(0,0,0,.45);animation:sg-pop .42s cubic-bezier(.2,.9,.3,1.35) both;transition:none}
.bk img{display:block;max-width:78%;max-height:58%}
.bk.dark{background:#0b0b0b;border:1.5px solid rgba(255,255,255,.18)}
.bk.ax{background:#fff}
.bk.ax img{max-height:84%}
/* "Mon choix": SoFi lights up in his khaki, the others step back */
.pick{position:absolute;inset:-10px;border-radius:32px;border:4px solid var(--sg-acc);box-shadow:0 0 40px var(--sg-glow),0 0 90px var(--sg-glow);
  animation:sg-pop .4s cubic-bezier(.2,.9,.3,1.35) both;pointer-events:none}
.bk{position:relative}
.crown{position:absolute;right:-18px;top:-22px;width:64px;height:64px;border-radius:50%;background:var(--sg-acc);color:#14140f;
  display:flex;align-items:center;justify-content:center;box-shadow:0 0 30px var(--sg-glow);animation:sg-pop .4s cubic-bezier(.2,.9,.3,1.4) both}
.crown svg{width:36px;height:36px}
"""

L = lambda n: f"{A}/logos/{n}.svg"
CHECK = "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'><path d='M5 12.5l4.5 4.5L19 7.5'/></svg>"

beats = [
    {"note": "the four banks fill a glass card on their names; SoFi is his pick", "start": 0.0, "end": 11.70, "layout": "full",
     "html": "<div class='sg-card bkcard' data-at='2.85' style='top:300px'><div class='banks'>"
             f"<div class='bk' data-at='3.10'><img src='{L('sofi')}' alt='SoFi' style='height:58%;width:auto;max-width:none'><i class='pick' data-at='8.94'></i>"
             f"<span class='crown' data-at='10.38'>{CHECK}</span></div>"
             f"<div class='bk dark' data-at='4.14'><img src='{L('robinhood')}' alt='Robinhood' style='width:76%;height:auto;max-height:none'></div>"
             f"<div class='bk' data-at='5.28'><img src='{L('capitalone')}' alt='Capital One' style='width:74%;height:auto;max-height:none'></div>"
             f"<div class='bk ax' data-at='6.42'><img src='{L('amex')}' alt='American Express' style='height:84%;width:auto;max-height:none;border-radius:6px'></div>"
             "</div></div>"},
    {"note": "him only: sorry it's cold, hope that helps", "start": 11.70, "end": 13.953, "layout": "full", "html": ""},
]
# the other three step back on "SoFi Bank" (a second animation on the same tile, delayed to that word)
h = beats[0]["html"]
h = (h.replace("<div class='bk dark' data-at='4.14'>", "<div class='bk dark' data-at='4.14'><i class='dimw' data-at='8.94'></i>")
      .replace("<div class='bk' data-at='5.28'>", "<div class='bk' data-at='5.28'><i class='dimw' data-at='8.94'></i>")
      .replace("<div class='bk ax' data-at='6.42'>", "<div class='bk ax' data-at='6.42'><i class='dimw' data-at='8.94'></i>"))
beats[0]["html"] = h
CSS += """
/* the dimming veil: a dark layer that fades in over a tile (keeps the tile's own pop animation untouched) */
.dimw{position:absolute;inset:0;border-radius:24px;background:rgba(10,12,12,.72);z-index:2;animation:bk-fd .45s ease both}
@keyframes bk-fd{from{opacity:0}}
.bkcard{animation:bk-in .45s cubic-bezier(.2,.9,.3,1.1) both}
@keyframes bk-in{from{opacity:0;transform:translateY(-40px)}}
"""

edl = base_edl("v22_20261106_glow_reel.mp4", 0.0, 13.953)
edl.update({
    "style": "studio-glow", "caption_style": "plain", "caption_y": 1435, "max_pause": 99,
    "keep": [[0.0, 13.953]], "locks": [0.0, 13.953],
    "sfx": [
        {"at": 3.10, "file": "pop", "gain_db": -22}, {"at": 4.14, "file": "pop", "gain_db": -22},
        {"at": 5.28, "file": "pop", "gain_db": -22}, {"at": 6.42, "file": "pop", "gain_db": -22},
        {"at": 8.94, "file": "tap", "gain_db": -21}, {"at": 10.38, "file": PING, "gain_db": -25},
    ],
    "css": CSS, "beats": beats,
})
edl.pop("pop", None)
edl["overlays"] = []
(WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
print("beats", len(beats), "keep", edl["keep"])
