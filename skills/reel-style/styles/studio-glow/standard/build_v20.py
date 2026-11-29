"""v20: the Nov 5 2026 Fed recording (v19) in studio-glow. Same cut and facts as v19 (live-ui/standard/build_v19.py has the sources).
Every claim gets its real page as proof, in a glass frame behind his head (federalreserve.gov Oct 28 and Sept 16, bls.gov CPI, FRED
national savings rate, SwitchWize high-yield rates). Him full frame, his mono captions on his chest, keyword moments, no black and
white, no titles repeating his words (his calls Nov 4). No music."""
import json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v20_20261105_glow_reel"
SRC = Path.home() / "Documents/Claude Records/v19_20261105_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path.home() / ".claude/skills/reel-style/styles/live-ui/standard/lu_helpers.py").read())   # finish(), sounds
CUT = json.loads((SRC / "cut.json").read_text())
CSS = """
/* the subtle letter shadow from v18 (letters only, no pool or band behind the caption: his call Nov 5) */
.style-studio-glow #cap .w:not(.emph){text-shadow:0 1px 3px rgba(0,0,0,.8),0 0 12px rgba(0,0,0,.5),0 0 24px rgba(0,0,0,.25)}
.sg-page{position:absolute;left:90px;right:90px;border-radius:26px;overflow:hidden;border:1.5px solid var(--sg-acc);background:#fff;
  box-shadow:0 24px 70px rgba(0,0,0,.55),0 0 34px var(--sg-glow);animation:sg-in .5s ease both}
.sg-page .url{height:56px;display:flex;align-items:center;gap:12px;padding:0 24px;background:#0b0b0a;color:rgba(255,255,255,.75);font:500 24px 'SGMono',monospace}
.sg-page .url::before{content:'';width:12px;height:12px;border-radius:50%;background:var(--sg-acc);box-shadow:0 0 10px var(--sg-acc)}
.sg-page .pg{position:relative;overflow:hidden}
.sg-page img{display:block;width:100%}
.sg-page .hl{position:absolute;background:color-mix(in srgb,var(--sg-acc) 70%,transparent);mix-blend-mode:multiply;border-radius:4px;
  transform-origin:left;animation:pg-hl .45s ease both}
@keyframes pg-hl{from{transform:scaleX(0)}}
.two{display:flex;align-items:center;justify-content:space-around;height:300px}
.two .ar{width:170px;height:240px;animation:sg-pop .4s cubic-bezier(.2,.9,.3,1.35) both}
.two .ar svg{width:100%;height:100%}
.two .ar .fill{animation:ar-fill .6s ease both}
@keyframes ar-fill{from{clip-path:inset(100% 0 0 0)}to{clip-path:inset(0 0 0 0)}}
.two .ar.dn .fill{animation-name:ar-filld}
@keyframes ar-filld{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 0 0)}}
.two .mid{width:150px;height:150px;border-radius:36px;background:rgba(255,255,255,.06);border:1px solid var(--sg-line);display:flex;align-items:center;justify-content:center;
  font-size:80px;line-height:0;color:#fff;animation:sg-pop .4s ease both}
.bill{position:relative;margin:30px auto 10px;width:520px;height:250px;border-radius:24px;background:linear-gradient(135deg,#e6dc9a,var(--sg-acc));
  box-shadow:0 0 50px var(--sg-glow);display:flex;align-items:center;justify-content:center;font:900 130px var(--sg-sans);color:#2a2710;animation:sg-pop .4s ease both}
.bill .in2{position:absolute;inset:16px;border-radius:14px;border:3px solid rgba(42,39,16,.35)}
.bite{position:absolute;width:130px;height:130px;border-radius:50%;background:#141412;animation:bite .18s ease-out both}
@keyframes bite{from{transform:scale(0)}}
.sg-bar span b{color:#fff}
.sg-bar span{font-size:34px;color:#fff}
.sg-bar span em{font-style:normal;color:var(--sg-dim);font-size:28px;margin-left:12px}
.sg-bar i{height:16px;border-radius:8px}
.sg-bar i::after{border-radius:8px}
.sg-bar.st i::after{animation:none}
.shield{width:260px;margin:10px auto}
.shield svg{display:block;width:100%;filter:drop-shadow(0 0 30px var(--sg-glow))}
.vs2{display:flex;gap:26px;margin-top:6px}
.vs2 .t{flex:1;padding:30px 24px;border-radius:22px;background:rgba(255,255,255,.05);border:1px solid var(--sg-line);text-align:center;animation:sg-pop .4s ease both}
.vs2 .t b{display:block;font:800 110px/1 var(--sg-sans);letter-spacing:-.05em}
.vs2 .t span{display:block;margin-top:14px;font:500 30px 'SGMono',monospace;color:var(--sg-dim)}
.form{width:330px;padding:26px;border-radius:16px;background:#f4f4f2;color:#111;transform:rotate(4deg);margin:0 0 0 auto;animation:sg-pop .45s ease both}
.form b{display:block;font:800 40px var(--sg-sans)}.form span{display:block;font:600 22px var(--sg-sans);color:#555;margin-top:6px}
.form i{display:block;height:12px;border-radius:6px;background:#d9d9d5;margin-top:14px}
.stack{display:flex;align-items:flex-end;gap:12px}
.stack i{width:90px;border-radius:12px;background:linear-gradient(#e6dc9a,var(--sg-acc));box-shadow:0 0 24px var(--sg-glow);transform-origin:bottom;animation:st-up .5s ease both}
@keyframes st-up{from{transform:scaleY(0)}}
"""
beats = []


def beat(note, s, e, html="", front=False, caption=None):
    b = {"note": note, "start": s, "end": e, "layout": "full", "html": html}
    if front:
        b["front"] = True   # his head in front of the window's bottom edge
    if caption:
        b["caption"] = caption
    beats.append(b)


def page(url, img, marks=(), cw=760, h=524, top=250, w=900):
    k = w / cw
    inner = f"<img src='{img}'>" + "".join(
        f"<i class='hl' data-at='{t}' style='left:{l * k - 3:.0f}px;top:{tp * k - 2:.0f}px;width:{ww * k + 6:.0f}px;height:{hh * k + 4:.0f}px'></i>"
        for t, rects in marks for l, tp, ww, hh in rects)
    return f"<div class='sg-page' style='top:{top}px'><div class='url'>{url}</div><div class='pg' style='height:{h}px'>{inner}</div></div>"


ARU = ("<svg viewBox='0 0 100 140'><path d='M50 6 92 60H66v74H34V60H8z' fill='none' stroke='{c}' stroke-width='5' stroke-linejoin='round'/>"
       "<path class='fill' data-at='{t}' d='M50 6 92 60H66v74H34V60H8z' fill='{c}' opacity='.9'/></svg>")
ARD = ARU.replace("M50 6 92 60H66v74H34V60H8z", "M50 134 92 80H66V6H34v74H8z")
SHIELD = ("<svg viewBox='0 0 24 24' fill='none' stroke='#c9bd74' stroke-width='1.5' stroke-linejoin='round'><path d='M12 2.5 4 5.5v6c0 5 3.4 8.6 8 10 4.6-1.4 8-5 8-10v-6z' fill='rgba(201,189,116,.14)'/>"
          "<path d='M8.5 12.2l2.4 2.4 4.6-4.8' stroke-linecap='round'/></svg>")
FED_OCT, FED_SEP, BLS, FRED, SW = (f"{A}/{n}_c.png" for n in ("fed_oct", "fed_sep", "bls", "fred", "sw"))
S = lambda v: f"{(v - 9900) / 550 * 100:.0f}%"   # bar width: 9 900 -> 10 450 $

beat("hook: the Fed decision that touches your money", 0.98, 8.22,
     "<div class='sg-kin' style='top:280px'><small>La décision de la Fed</small><b class='acc' style='font-size:118px;line-height:1.02'>qui touche<br>ton argent</b></div>")
beat("the Fed held its rate (federalreserve.gov, Oct 28)", 8.22, 16.05,
     page("federalreserve.gov · 28 octobre 2026", FED_OCT, [(11.10, [[222.1, 276.8, 446.5, 17], [30, 299.6, 53.4, 17]])]), front=True)
beat("two ways: one against you, one for you", 16.05, 27.54,
     "<div class='sg-card' style='top:250px'><div class='two'>"
     f"<div class='ar dn' data-at='18.90'>{ARD.format(c='#ff5a4e', t=20.34)}</div><div class='mid' data-at='16.48'><i data-icon='wallet'></i></div>"
     f"<div class='ar' data-at='18.90'>{ARU.format(c='#c9bd74', t=22.84)}</div></div></div>")
beat("inflation 3,7 % over the year to September (bls.gov)", 27.54, 41.16,
     page("bls.gov · CPI, 14 octobre 2026", BLS, [(31.04, [[13.9, 84.9, 596.5, 16]])], cw=640, h=225))
beat("inflation bites the money you keep", 41.16, 45.39,
     "<div class='sg-card plain' style='top:250px'><div class='bill' data-at='41.66'><div class='in2'></div>$"
     "<i class='bite' data-at='43.36' style='right:-50px;top:-40px'></i><i class='bite' data-at='43.62' style='right:-60px;top:80px'></i>"
     "<i class='bite' data-at='43.92' style='right:40px;top:-70px'></i></div>"
     "<div style='text-align:center;margin-top:16px'><span class='sg-pill red' data-at='43.36'>-3,7 % / an</span></div></div>")
beat("to slow it, the Fed raises its rate (a step up)", 45.39, 62.78,
     "<div class='sg-card' style='top:250px'><div class='sg-row' style='justify-content:flex-end'><span class='sg-pill' data-at='51.41'>3,75 à 4 %</span></div>"
     "<div class='sg-graph' data-pts='0,85 24,85 24,65 50,65 50,45 76,45 76,15 100,15' data-w='780' data-h='300' data-x='||' data-at='51.41' style='margin-top:10px'></div></div>")
beat("as in September (federalreserve.gov, Sept 16)", 62.78, 67.98,
     page("federalreserve.gov · 16 septembre 2026", FED_SEP, [(65.13, [[143.8, 276.8, 580.8, 17]])]), front=True)
beat("credit card rate up: you pay the bank more", 67.98, 87.01,
     "<div class='sg-card' style='top:250px'><div class='sg-row' style='gap:30px'>"
     "<div class='sg-pop' data-at='68.18' style='width:330px;height:208px;border-radius:22px;background:linear-gradient(135deg,#2c2c2a,#161614);border:1.5px solid var(--sg-acc);"
     "box-shadow:0 20px 50px rgba(0,0,0,.55),0 0 34px var(--sg-glow);position:relative'><div style='position:absolute;left:24px;top:84px;width:50px;height:38px;border-radius:8px;"
     "background:linear-gradient(135deg,#dcc78d,#9a8350)'></div><div style='position:absolute;left:24px;bottom:20px;font:500 20px var(--sg-sans);letter-spacing:.12em;color:rgba(255,255,255,.6)'>•••• ••••</div></div>"
     "<div><div class='sg-sub' style='font-size:30px'>APR</div><div class='sg-num sg-pop' data-at='68.98' style='color:#ff5a4e;text-shadow:0 0 30px rgba(255,90,78,.5)'>+0,25</div>"
     "<div class='sg-sub' style='font-size:28px'>point, septembre</div></div></div></div>")
beat("high-yield rate up: the bank pays you more", 87.01, 117.94,
     "<div class='sg-card' style='top:250px'><div class='sg-row' style='justify-content:space-between'><div class='sg-sub' style='font-size:30px'>APY</div>"
     "<span class='sg-pill' data-at='93.28'>↑</span></div>"
     "<div class='sg-graph' data-pts='0,80 35,74 60,52 100,20' data-w='780' data-h='260' data-x='||' data-at='93.28' style='margin-top:10px'></div></div>")
beat("10 000 $ today costs 10 370 $ in a year", 117.94, 125.19,
     "<div class='sg-card' style='top:250px;text-align:center'><div class='sg-num' style='font-size:150px'>"
     "<span data-count='10000:10370' data-dur='1.2' data-delay='3.4' data-loc='fr-FR' data-suf=' $'>10 000 $</span></div>"
     "<div style='margin-top:18px'><span class='sg-pill red' data-at='119.16'>+3,7 %</span></div></div>")
beat("the average savings rate: 0,38 % (FRED, Oct 2026)", 125.19, 131.91,
     page("fred.stlouisfed.org · SNDR", FRED, [(127.60, [[16, 96, 200, 24]])]), front=True)
BARS = lambda hy_t=None: (
    "<div class='sg-card' style='top:250px'><div class='sg-bars' style='margin-top:0'>"
    f"<div class='sg-bar' data-at='132.20'><span><b>10 370 $</b><em>le prix dans 1 an</em></span><i style='--w:{S(10370)};--c:#f2f2ee'></i></div>"
    f"<div class='sg-bar' data-at='143.34'><span><b>10 038 $</b><em>compte épargne · 0,38 %</em></span><i style='--w:{S(10038)};--c:#ff5a4e'></i></div>"
    + (f"<div class='sg-bar' data-at='{hy_t}'><span><b>10 400 $</b><em>high-yield · ~4 %</em></span><i style='--w:{S(10400)}'></i></div>" if hy_t else "")
    + "</div></div>")
beat("10 038 $ vs a 10 370 $ price", 131.91, 157.57, BARS())
beat("you can't buy what you could a year ago", 157.57, 162.10)
beat("high-yield rates up to 4.40% APY (switchwize.com, Nov 1)", 162.10, 172.22,
     page("switchwize.com · 1er novembre 2026", SW, [(165.16, [[114.5, 140.6, 264.4, 40]])]), front=True)
beat("10 400 $: over the price (+30 $)", 172.22, 186.16,
     BARS(175.94).replace("</div></div>", "</div><div style='text-align:right;margin-top:14px'><span class='sg-pill' data-at='176.51'>+30 $</span></div></div>", 1)
     .replace("class='sg-bar' data-at='132.20'", "class='sg-bar st'").replace("class='sg-bar' data-at='143.34'", "class='sg-bar st'"))
beat("not rich, but not poorer: a shield", 186.16, 197.66,
     f"<div class='sg-card plain sg-pop' data-at='188.92' style='top:250px'><div class='shield sg-pop' data-at='190.35'>{SHIELD}</div></div>")
beat("inflation 3,7 % vs your account ? %", 197.66, 203.40,
     "<div class='sg-card' style='top:250px'><div class='vs2'><div class='t' data-at='197.92'><b style='color:#ff5a4e'>3,7 %</b><span>inflation</span></div>"
     "<div class='t' data-at='199.24'><b style='color:var(--sg-acc)'>? %</b><span>APY</span></div></div></div>")
beat("next: what the IRS takes on the 400 $ (Form 1099-INT)", 203.40, 211.36,
     "<div class='sg-card plain' style='top:250px'><div class='sg-row' style='gap:40px'><div class='stack'>"
     "<i data-at='206.77' style='height:120px'></i><i data-at='206.87' style='height:170px'></i><i data-at='206.97' style='height:220px'></i></div>"
     "<div class='form' data-at='205.14'><b>1099-INT</b><span>Interest Income</span><i></i><i style='width:70%'></i><i style='width:85%'></i></div></div></div>")
beat("hope that helps", 211.36, 212.4)

edl = base_edl("v20_20261105_glow_reel.mp4", 0.98, 212.4)
edl.update({
    "style": "studio-glow", "caption_style": "plain", "caption_y": 1330,
    "emph_at": [11.10, 31.04, 191.96, 199.24],
    "keep": CUT["keep"], "fix": CUT["fix"],
    "sfx": [
        {"at": 0.98, "file": "pop", "gain_db": -22}, {"at": 2.0, "file": PING, "gain_db": -25},
        {"at": 8.22, "file": "whoosh2", "gain_db": -22}, {"at": 11.10, "file": "tap", "gain_db": -21}, {"at": 11.10, "file": PING, "gain_db": -26},
        {"at": 16.48, "file": "pop", "gain_db": -22}, {"at": 20.34, "file": "stop", "gain_db": -22}, {"at": 22.84, "file": "tone", "gain_db": -23},
        {"at": 27.54, "file": "whoosh2", "gain_db": -22}, {"at": 31.04, "file": "tap", "gain_db": -21}, {"at": 31.04, "file": PING, "gain_db": -26},
        {"at": 41.66, "file": "pop", "gain_db": -21}, {"at": 43.36, "file": "stop", "gain_db": -21}, {"at": 43.92, "file": "stop", "gain_db": -23},
        {"at": 51.41, "file": FILL, "gain_db": -22}, {"at": 62.78, "file": "whoosh2", "gain_db": -22}, {"at": 65.13, "file": "tap", "gain_db": -21},
        {"at": 68.18, "file": "pop", "gain_db": -21}, {"at": 68.98, "file": "tap2", "gain_db": -21}, {"at": 79.32, "file": "stop", "gain_db": -22},
        {"at": 93.28, "file": FILL, "gain_db": -23}, {"at": 93.28 - 0.3, "file": REGISTER, "gain_db": -24},
        {"at": 118.20, "file": "pop", "gain_db": -21}, {"at": 122.69, "file": FILL, "gain_db": -23},
        {"at": 125.19, "file": "whoosh2", "gain_db": -22}, {"at": 127.60, "file": "tap", "gain_db": -21},
        {"at": 132.20, "file": FILL, "gain_db": -23}, {"at": 143.34, "file": FILL, "gain_db": -23}, {"at": 143.34, "file": "stop", "gain_db": -22},
        {"at": 162.10, "file": "whoosh2", "gain_db": -22}, {"at": 165.16, "file": "tap", "gain_db": -21},
        {"at": 175.94, "file": FILL_LONG, "gain_db": -22}, {"at": 176.51 - 0.3, "file": REGISTER, "gain_db": -24},
        {"at": 190.35, "file": "pop", "gain_db": -22}, {"at": 191.96, "file": PING, "gain_db": -25},
        {"at": 197.92, "file": "tap", "gain_db": -21}, {"at": 199.24, "file": "tap2", "gain_db": -21},
        {"at": 205.14, "file": "whoosh2", "gain_db": -22}, {"at": 206.77, "file": BUBBLE, "gain_db": -27},
    ],
    "css": CSS, "beats": beats,
})
edl.pop("pop", None)
edl["overlays"] = []
finish(edl, tail=0.35)
