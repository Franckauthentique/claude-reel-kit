"""v18: the Nov 4 2026 electricity-bill recording (v17) in studio-glow. Same cut, same facts and same screen clips as v17
(live-ui/standard/build_v17.py has the sources and what was cut for accuracy). Him full frame, glass cards above his head, his mono
captions on his chest, keyword moments, his whole 31% phrase big and word by word (no black and white, his call Nov 4),
him in front of the big windows (their bottom edge behind his head, the caption above them). His screen recording (zip blurred) as two cutaways. No music."""
import json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v18_20261104_glow_reel"
SRC = Path.home() / "Documents/Claude Records/v17_20261104_live_reel"
A = (SRC / "assets").as_uri()
exec(open(Path.home() / ".claude/skills/reel-style/styles/live-ui/standard/lu_helpers.py").read())   # finish(), sounds
CSS = """
/* a real page in a glass frame, scrolling, lines highlighted in the accent on his words */
.sg-page{position:absolute;left:90px;right:90px;border-radius:26px;overflow:hidden;border:1.5px solid var(--sg-acc);background:#fff;
  box-shadow:0 24px 70px rgba(0,0,0,.55),0 0 34px var(--sg-glow);animation:sg-in .5s ease both}
.sg-page .url{height:56px;display:flex;align-items:center;gap:12px;padding:0 24px;background:#0b0b0a;color:rgba(255,255,255,.75);font:500 24px 'SGMono',monospace}
.sg-page .url::before{content:'';width:12px;height:12px;border-radius:50%;background:var(--sg-acc);box-shadow:0 0 10px var(--sg-acc)}
.sg-page .pg{position:relative;overflow:hidden}
.sg-page .sc{position:absolute;left:0;top:0;width:100%;animation:pg-sc .9s cubic-bezier(.5,0,.2,1) both}
@keyframes pg-sc{from{transform:translateY(0)}to{transform:translateY(var(--y1))}}
.sg-page img{display:block;width:100%}
.sg-page .hl{position:absolute;background:color-mix(in srgb,var(--sg-acc) 70%,transparent);mix-blend-mode:multiply;border-radius:4px;
  transform-origin:left;animation:pg-hl .45s ease both}
@keyframes pg-hl{from{transform:scaleX(0)}}
/* his screen recording, framed (cutaway) */
.sg-scrn{position:absolute;border-radius:58px;overflow:hidden;border:2px solid var(--sg-acc);box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 40px var(--sg-glow)}
.sg-scrn img{display:block;width:100%}
.sg-cap{position:absolute;left:0;right:0;text-align:center;font:500 30px var(--sg-sans);color:var(--sg-dim);letter-spacing:-.01em}
.sg-list div small{float:right;font:500 30px 'SGMono',monospace;color:#555;margin-top:6px}
.sg-list div.on small{color:#2a2a10}
/* captions sit on his light wall in this framing: a firmer soft shadow, letters only (never a patch) */
.style-studio-glow #cap .w:not(.emph){text-shadow:0 1px 3px rgba(0,0,0,.8),0 0 12px rgba(0,0,0,.5),0 0 24px rgba(0,0,0,.25)}
.sg-bar span{font-size:34px;color:#fff}
.kw{position:absolute;left:90px;right:90px;top:280px;text-align:left;font:800 88px/1.12 var(--sg-sans);letter-spacing:-.045em;color:#fff;z-index:4}
.kw span{display:inline-block;animation:sg-kw .4s cubic-bezier(.2,.9,.3,1.2) both}
.kw span.a{color:var(--sg-acc);text-shadow:0 0 30px var(--sg-glow),0 0 70px var(--sg-glow)}
@keyframes sg-kw{from{opacity:0;transform:translateY(14px) scale(1.06);filter:blur(8px)}}
.sg-bar span em{font-style:normal;color:var(--sg-dim);font-size:28px;margin-left:12px}
"""
beats = []


def beat(note, s, e, html="", bg_filter=None, front=False, layout="full", caption=None):
    b = {"note": note, "start": s, "end": e, "layout": layout, "html": html}
    if caption:
        b["caption"] = caption
    if front:
        b["front"] = True   # him in front of this beat's window (his cutout over it)
    if bg_filter:
        b["bg_filter"] = bg_filter
    beats.append(b)


def page(top, h, url, img, scroll=None, marks=(), w=900):
    k = w / 760
    inner = f"<img src='{img}'>" + "".join(
        f"<i class='hl' data-at='{t}' style='left:{l * k - 3:.0f}px;top:{tp * k - 2:.0f}px;width:{ww * k + 6:.0f}px;height:{hh * k + 4:.0f}px'></i>"
        for t, rects in marks for l, tp, ww, hh in rects)
    if scroll:
        inner = f"<div class='sc' data-at='{scroll[0]}' style='--y1:{-scroll[1] * k:.0f}px'>{inner}</div>"
    return f"<div class='sg-page' style='top:{top}px'><div class='url'>{url}</div><div class='pg' style='height:{h}px'>{inner}</div></div>"


def screen(src, x=290, y=240, w=500):
    return f"<div class='sg-scrn sg-in' style='left:{x}px;top:{y}px;width:{w}px'><video class='shot' src='{src.as_uri()}' data-from='0'></video></div>"


EC, YH, PA, MD = f"{A}/ec_page.png", f"{A}/yh_page.png", f"{A}/pa.png", f"{A}/md.png"
S_TX, S_ZIP = SRC / "screen/clip_tx.mp4", SRC / "screen/clip_zip.mp4"

# ---- hook: half of the crowd lights up on "51%" ----
beat("hook: 51% saw their electricity bill go up (half the dots light)", 0.54, 3.80,
     "<div class='sg-card' style='top:250px'><div class='sg-sub' style='font-size:30px'>Smart Energy Consumer Collaborative · 4 000+ consommateurs</div>"
     "<div class='sg-swarm' data-n='30' data-on='15' data-on-at='1.0' data-hollow='.5' style='position:relative;width:780px;height:300px;margin-top:10px'></div></div>")
# ---- the page: the headline, then the 51% line (energycentral.com) ----
beat("51% (energycentral.com): the headline, then the line", 3.80, 9.05,
     page(330, 700, "energycentral.com", EC, (4.88, 300),
          [(6.22, [[547.8, 631, 146.3, 23], [25, 655, 429.4, 23]])]), front=True, caption="top")
# ---- 31% struggled to pay: his whole phrase, big, word by word on his voice (his call Nov 4: no B&W, no pill) ----
PHRASE = [("31 %", 9.32, 1), ("ont", 9.96, 0), ("eu", 10.86, 0), ("du", 10.98, 1), ("mal", 11.08, 1), ("à", 11.30, 1), ("payer", 11.46, 1),
          ("leur", 11.64, 0), ("facture", 11.80, 0), ("d'électricité", 12.10, 0), ("au", 12.72, 0), ("moins", 12.92, 0), ("une", 13.10, 0), ("fois", 13.42, 0)]
beat("31% struggled to pay their electricity bill at least once: his phrase, big", 9.05, 13.97,
     "<div class='kw'>" + " ".join(f"<span class='{'a' if a else ''}' data-at='{t}'>{w}</span>" for w, t, a in PHRASE) + "</div>",
     caption="hide")
beat("and that's not all", 13.97, 15.26)
# ---- 54% think it's too high (finance.yahoo.com) ----
beat("54% don't think their electricity bill is reasonable (finance.yahoo.com)", 15.26, 21.80,
     page(330, 700, "finance.yahoo.com", YH, (16.50, 1000),
          [(19.60, [[676.1, 1280.5, 55.1, 23], [16, 1308.5, 602.5, 23]])]), front=True, caption="top")
beat("but here's what's interesting", 21.80, 24.96)
# ---- one agency per state (real names) ----
beat("every state has a government agency regulating electric utilities", 24.96, 37.01,
     "<div class='sg-card' style='top:250px'><div class='sg-list' style='margin-top:0'><div class='sg-in' data-at='25.92'><em>TX</em>Public Utility Commission</div>"
     "<div class='sg-in' data-at='26.36'><em>PA</em>Public Utility Commission</div>"
     "<div class='sg-in' data-at='27.42'><em>MD</em>Public Service Commission</div></div></div>")
# ---- Texas: his screen recording (typing the address) ----
beat("Texas: powertochoose.org (his screen recording)", 37.01, 41.18, screen(S_TX), layout="broll")
# ---- Pennsylvania (him in front of its window), Maryland ----
beat("Pennsylvania: papowerswitch.com (him in front)", 41.18, 52.38, page(330, 700, "papowerswitch.com", PA), front=True, caption="top")
beat("Maryland: mdelectricchoice.com", 52.38, 63.04, page(330, 700, "mdelectricchoice.com", MD), front=True, caption="top")
# ---- zip code in, every supplier and price (his recording, zip blurred) ----
beat("zip code in, every supplier and price (his recording, zip blurred)", 63.04, 72.90, screen(S_ZIP), layout="broll")
# ---- a better rate: the bars, the cheapest lit ----
beat("most people find a better rate (rates from his recording)", 72.90, 77.38,
     "<div class='sg-card' style='top:250px'><div class='sg-bars' style='margin-top:0'><div class='sg-bar' data-at='73.19'><span>12,4 ¢<em>/ kWh</em></span><i style='--w:100%;--c:#8a8a84'></i></div>"
     "<div class='sg-bar' data-at='73.54'><span>11,2 ¢<em>/ kWh</em></span><i style='--w:90%;--c:#8a8a84'></i></div>"
     "<div class='sg-bar' data-at='75.44'><span>10,1 ¢<em>/ kWh</em></span><i style='--w:81%'></i></div></div>"
     "<div class='sg-cap' style='position:relative;margin-top:22px;text-align:left'>powertochoose.org · à 1 000 kWh</div></div>")
beat("when they search on that site", 77.38, 79.92)
# ---- an official site, made by the government ----
beat("an official site in each state, made by the government", 79.92, 84.92,
     "<div class='sg-card plain' style='top:250px'><div class='sg-list' style='margin-top:0'><div class='sg-in on' data-at='80.32'><em>TX</em>powertochoose.org</div>"
     "<div class='sg-in' data-at='80.50'><em>PA</em>papowerswitch.com</div>"
     "<div class='sg-in' data-at='80.70'><em>MD</em>mdelectricchoice.com</div></div></div>")
beat("hope that helps", 84.92, 85.9)

edl = base_edl("v18_20261104_glow_reel.mp4", 0.54, 85.9)
edl.update({
    "style": "studio-glow", "caption_style": "plain", "caption_y": 895,
    "emph_at": [1.56, 16.50, 22.52, 75.44],
    "keep": [[0.54, 13.75], [14.00, 14.90], [15.27, 29.98], [34.28, 36.70], [37.00, 40.96], [41.18, 44.78], [52.38, 56.10],
             [63.00, 72.90], [72.90, 79.95], [79.92, 84.64], [84.93, 85.6]],
    "fix": [{"at": 37.26, "w": "le"}, {"at": 39.18, "w": "powertochoose.org."}],
    "sfx": [
        {"at": 1.56, "file": BUBBLE, "gain_db": -25}, {"at": 1.56, "file": PING, "gain_db": -25},
        {"at": 3.80, "file": "pop", "gain_db": -21}, {"at": 4.88, "file": "whoosh2", "gain_db": -23}, {"at": 6.22, "file": "tap", "gain_db": -21},
        {"at": 9.32, "file": "pop", "gain_db": -22}, {"at": 11.08, "file": "tap", "gain_db": -22},
        {"at": 15.26, "file": "pop", "gain_db": -21}, {"at": 16.50, "file": "whoosh2", "gain_db": -23}, {"at": 16.50, "file": PING, "gain_db": -25},
        {"at": 19.60, "file": "tap", "gain_db": -21}, {"at": 22.52, "file": PING, "gain_db": -25},
        {"at": 25.92, "file": "tap", "gain_db": -21}, {"at": 26.36, "file": "tap", "gain_db": -21}, {"at": 27.42, "file": "tap2", "gain_db": -21},
        {"at": 35.06, "file": "pop", "gain_db": -22},
        {"at": 37.20, "file": "typing", "gain_db": -19}, {"at": 41.18, "file": "whoosh2", "gain_db": -22}, {"at": 52.38, "file": "whoosh2", "gain_db": -22},
        {"at": 63.30, "file": "typing", "gain_db": -20},
        {"at": 73.19, "file": FILL, "gain_db": -23}, {"at": 75.44, "file": PING, "gain_db": -24}, {"at": 75.44, "file": "pop", "gain_db": -22},
        {"at": 80.32, "file": "tap", "gain_db": -21}, {"at": 80.50, "file": "tap", "gain_db": -21}, {"at": 80.70, "file": "tap2", "gain_db": -21},
    ],
    "css": CSS, "beats": beats,
})
edl.pop("pop", None)
edl["overlays"] = []   # no film grain in this look
finish(edl, tail=0.35)
