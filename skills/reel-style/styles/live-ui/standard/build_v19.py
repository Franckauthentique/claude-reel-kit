"""v19: "la décision de la Fed qui touche ton argent" in live-ui (Nov 5 2026 recording, 3:32 cut to ~98 s).
Real lines read Nov 5 2026: federalreserve.gov (Oct 28: "maintain the target range for the federal funds rate at 3-3/4 to 4 percent";
Sept 16: "raise ... by 1/4 percentage point"), bls.gov CPI (all items +3.7 percent over the 12 months ending September),
FRED SNDR (national savings rate, Oct 2026: 0.38), SwitchWize Nov 1 snapshot (best high-yield up to 4.40% APY, variable).
The 10 000 $ math: x1.037 = 10 370, x1.0038 = 10 038, x1.04 = 10 400 (gaps -332 $ / +30 $). The cut (shared by v20, v21) is
v19_20261105_live_reel/cut.json; cut for accuracy: "durant le mois dernier" for the 3,7 % (it's September's), "à la fin du mois".
No music (his rule)."""
import json as _json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v19_20261105_live_reel"
A = (WD / "assets").as_uri()
PG = (Path.home() / "Documents/Claude Records/v20_20261105_glow_reel/assets").as_uri()   # the proof pages
exec(open(Path(__file__).with_name("lu_helpers.py")).read())
CUT = _json.loads((WD / "cut.json").read_text())

CSS += """
/* the chart, a little smaller so its labels clear the split caption (y 952) */
.chart{transform:scale(.9);transform-origin:50% 0}
/* a wallet: a bill or coins drop into its pocket */
.wl{position:absolute;width:360px;height:300px;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.wl .bk{position:absolute;left:0;right:0;top:70px;bottom:0;border-radius:34px;background:linear-gradient(#2b2b30,#1a1a1e);border:1px solid rgba(255,255,255,.12)}
.wl .it{position:absolute;z-index:1;animation:wl-drop .7s cubic-bezier(.3,.7,.3,1) both}
@keyframes wl-drop{from{transform:translateY(-380px);opacity:0}25%{opacity:1}72%{transform:translateY(14px)}to{transform:none}}
.wl .fr{position:absolute;z-index:2;left:0;right:0;top:140px;bottom:0;border-radius:18px 18px 34px 34px;background:linear-gradient(#3b3b42,#222226);
  border-top:1px solid rgba(255,255,255,.2);box-shadow:0 -10px 26px rgba(0,0,0,.5)}
.wl .cl{position:absolute;z-index:3;right:-12px;top:186px;width:74px;height:64px;border-radius:18px;background:linear-gradient(#55555e,#3a3a41);
  box-shadow:0 6px 16px rgba(0,0,0,.5)}
.wl .cl::after{content:'';position:absolute;left:24px;top:22px;width:20px;height:20px;border-radius:50%;background:#8a8a94}
.wl .bl2{width:250px;height:126px;border-radius:14px;background:linear-gradient(135deg,#3BE08A,#1c9e5c);display:flex;align-items:center;justify-content:center;
  font:900 76px var(--ui);color:#0b4a2a;transform:rotate(-7deg);box-shadow:0 10px 30px rgba(0,0,0,.4)}
.wl .cn2{width:74px;height:74px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fff3b0,#f5c518 50%,#b98a00);
  box-shadow:inset 0 0 0 5px rgba(185,138,0,.55),0 8px 20px rgba(0,0,0,.4)}
.wl .ok{position:absolute;left:-14px;right:-14px;top:56px;bottom:-14px;border-radius:44px;border:3px solid rgba(59,224,138,.75);
  box-shadow:0 0 60px rgba(59,224,138,.45);animation:lu-fd .4s ease both}
/* the 1099-INT window, as in v20 (studio-glow): a glass card, three khaki bars rise, the form pops in */
@font-face{font-family:'SGSans';src:url('file://~/.claude/skills/reel-style/styles/studio-glow/assets/Inter-var.woff2') format('woff2');font-weight:100 900}
.irw{position:absolute;left:110px;right:110px;padding:30px 34px;border-radius:28px;background:rgba(14,18,18,.58);
  backdrop-filter:blur(22px) saturate(1.2);-webkit-backdrop-filter:blur(22px) saturate(1.2);border:1.5px solid rgba(255,255,255,.14);
  box-shadow:0 24px 70px rgba(0,0,0,.5);font-family:'SGSans',var(--ui);color:#fff}
.irw .row{display:flex;align-items:center;gap:40px}
.irw .stack{position:static;display:flex;flex-direction:row;align-items:flex-end;gap:12px}
.irw .stack i{width:90px;border-radius:12px;background:linear-gradient(#e6dc9a,#c9bd74);box-shadow:0 0 24px rgba(201,189,116,.5);transform-origin:bottom;animation:st-up .5s ease both}
.irw .form{position:relative;left:auto;top:auto;width:330px;padding:26px;border-radius:16px;background:#f4f4f2;color:#111;box-shadow:none;
  transform:rotate(4deg);margin:0 0 0 auto;animation:ir-pop .45s ease both}
@keyframes ir-pop{from{opacity:0;transform:scale(.4)}}
.irw .form b{display:block;font:800 40px 'SGSans',var(--ui)}.irw .form span{display:block;font:600 22px 'SGSans',var(--ui);color:#555;margin-top:6px}
.irw .form i{display:block;height:12px;border-radius:6px;background:#d9d9d5;margin-top:14px}
.pg{position:relative;overflow:hidden;background:#fff}
.pg img{display:block;width:100%}
.pg .hl{position:absolute;background:rgba(255,227,26,.62);mix-blend-mode:multiply;border-radius:4px;transform-origin:left;animation:pg-hl .45s ease both}
@keyframes pg-hl{from{transform:scaleX(0)}}
.win.light .body.pgb{padding:0}
/* two ways: his money in the middle, a red arrow down (against him), a green arrow up (for him) */
.two{position:absolute;left:110px;right:110px;height:420px;display:flex;align-items:center;justify-content:space-between}
.two .mid{width:200px;height:200px;border-radius:44px;background:#1e1e1e;border:1px solid var(--line);display:flex;align-items:center;justify-content:center;
  animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.two .ar{width:220px;height:300px;position:relative;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.two .ar svg{width:100%;height:100%}
.two .ar .fill{animation:ar-fill .6s ease both}
@keyframes ar-fill{from{clip-path:inset(100% 0 0 0)}to{clip-path:inset(0 0 0 0)}}
.two .ar.dn .fill{animation-name:ar-filld}
@keyframes ar-filld{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 0 0)}}
/* the bill the inflation bites */
.bill{position:absolute;left:240px;top:330px;width:600px;height:300px;border-radius:26px;background:linear-gradient(135deg,#3BE08A,#1c9e5c);
  box-shadow:0 30px 70px rgba(0,0,0,.5),0 0 60px rgba(59,224,138,.3);display:flex;align-items:center;justify-content:center;
  font:900 150px var(--ui);color:#0b4a2a;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.bill .in2{position:absolute;inset:18px;border-radius:16px;border:3px solid rgba(11,74,42,.45)}
.bite{position:absolute;width:150px;height:150px;border-radius:50%;background:var(--bgk);animation:bite .18s ease-out both}
@keyframes bite{from{transform:scale(0)}}
.btag{position:absolute;padding:10px 22px;border-radius:999px;background:rgba(255,90,78,.16);border:1px solid rgba(255,90,78,.6);
  font:800 44px var(--ui);color:var(--red);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
/* the Fed's rate as a staircase, the last step lights */
.stairs{position:absolute;left:150px;width:780px;height:420px}
.stairs i{position:absolute;bottom:0;width:180px;border-radius:14px 14px 0 0;background:#3a3a3a;border:1px solid rgba(255,255,255,.22);border-bottom:none;
  animation:st-up .5s cubic-bezier(.2,.8,.2,1) both;transform-origin:bottom}
@keyframes st-up{from{transform:scaleY(0)}}
.stairs i.hot{background:linear-gradient(#ffe31a,#e0b800);border-color:#ffe31a;box-shadow:0 0 40px rgba(255,227,26,.45)}
.stairs b{position:absolute;white-space:nowrap;font:800 46px var(--ui);color:#ffe31a;text-shadow:0 0 24px rgba(255,227,26,.5);animation:lu-x .35s ease both}
/* rate meters (APR, APY) */
.meter{position:absolute;left:110px;right:110px;display:flex;align-items:center;gap:30px;padding:30px 36px;border-radius:26px;background:#1e1e1e;
  border:1px solid var(--line);animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.meter .lb{font:700 30px 'JB';letter-spacing:.12em;color:var(--grey)}
.meter .up{margin-left:auto;display:flex;align-items:center;gap:14px;font:800 64px var(--ui);animation:lu-x .4s cubic-bezier(.2,.9,.3,1.35) both}
.meter.r .up{color:var(--red);text-shadow:0 0 26px rgba(255,90,78,.45)}
.meter.g .up{color:var(--acc);text-shadow:0 0 26px rgba(59,224,138,.45)}
.meter .up svg{width:70px;height:70px}
/* the 10 000 $ chart: a dotted price line, a grey bar (average savings), a green bar (high-yield) */
.chart{position:absolute;left:110px;width:860px;height:600px}
.chart .line{position:absolute;left:0;right:0;border-top:4px dashed rgba(255,255,255,.8);animation:ch-draw .7s ease both}
@keyframes ch-draw{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
.chart .ll{position:absolute;left:330px;font:700 34px 'JB';color:#fff;animation:lu-fd .3s ease both}
.chart .bar{position:absolute;bottom:0;width:250px;border-radius:18px 18px 0 0;transform-origin:bottom;animation:st-up .9s cubic-bezier(.2,.8,.2,1) both}
.chart .bar.gr{background:#6a6a6a}
.chart .bar.gn{background:linear-gradient(#3BE08A,#1c9e5c);box-shadow:0 0 50px rgba(59,224,138,.35)}
.chart .bv{position:absolute;width:250px;text-align:center;font:800 46px var(--ui);animation:lu-fd .3s ease both}
.chart .bl{position:absolute;bottom:-56px;width:250px;text-align:center;font:600 28px 'JB';color:var(--grey)}
.chart .gap{position:absolute;width:14px;border-radius:7px;background:var(--red);box-shadow:0 0 22px rgba(255,90,78,.7);transform-origin:bottom;animation:st-up .4s ease both}
.chart .gl{position:absolute;font:900 52px var(--ui);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.4) both}
.chart .src{position:absolute;left:0;top:0;font:500 22px 'JB';color:var(--grey)}
.chart .base{position:absolute;left:0;right:0;bottom:0;height:2px;background:rgba(255,255,255,.28)}
.tagp{position:absolute;left:250px;top:330px;width:580px;height:250px;border-radius:30px 30px 30px 30px;background:#1e1e1e;border:1px solid var(--line);
  display:flex;align-items:center;justify-content:center;font:900 120px var(--ui);letter-spacing:-.03em;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.tagp::before{content:'';position:absolute;left:-40px;top:85px;width:80px;height:80px;border-radius:50%;background:var(--bgk);box-shadow:inset 0 0 0 1px var(--line)}
/* a shield the bite bounces off */
.shield{position:absolute;left:390px;top:300px;width:300px;animation:lu-x .45s cubic-bezier(.2,.9,.3,1.35) both}
.shield svg{display:block;width:100%;filter:drop-shadow(0 0 30px rgba(59,224,138,.6))}
.vs2{position:absolute;left:110px;right:110px;display:flex;gap:30px}
.vs2 .t{flex:1;padding:40px 30px;border-radius:28px;background:#1e1e1e;border:1px solid var(--line);text-align:center;animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.vs2 .t b{display:block;font:900 120px/1 var(--ui);letter-spacing:-.03em}
.vs2 .t span{display:block;margin-top:18px;font:600 28px 'JB';color:var(--grey)}
.form{position:absolute;left:520px;top:300px;width:360px;padding:28px;border-radius:18px;background:#f4f4f2;color:#111;box-shadow:0 30px 70px rgba(0,0,0,.55);
  transform:rotate(4deg);animation:lu-x .45s cubic-bezier(.2,.9,.3,1.3) both}
.form b{display:block;font:900 40px var(--ui)}.form span{display:block;font:600 22px var(--ui);color:#555;margin-top:6px}
.form i{display:block;height:12px;border-radius:6px;background:#d9d9d5;margin-top:14px}
"""

FED_OCT, FED_SEP, BLS, FRED, SW = (f"{PG}/{n}_c.png" for n in ("fed_oct", "fed_sep", "bls", "fred", "sw"))


def page(x, y, w, h, url, img, marks=(), cw=760, cls="in light"):
    """a real page crop (cw css px wide) in a light window, lines highlighted on his words; marks = [(t, [(l, t, w, h) css])]"""
    k = w / cw
    body = f"<img src='{img}'>" + "".join(
        f"<i class='hl' data-at='{t}' style='left:{l * k - 3:.0f}px;top:{tp * k - 2:.0f}px;width:{ww * k + 6:.0f}px;height:{hh * k + 4:.0f}px'></i>"
        for t, rects in marks for l, tp, ww, hh in rects)
    return win(x, y, w, url, f"<div class='pg' style='height:{h}px'>{body}</div>", cls).replace("<div class='body'>", "<div class='body pgb'>")


ARU = ("<svg viewBox='0 0 100 140'><path d='M50 6 92 60H66v74H34V60H8z' fill='none' stroke='{c}' stroke-width='5' stroke-linejoin='round'/>"
       "<path class='fill' style='animation-delay:inherit' d='M50 6 92 60H66v74H34V60H8z' fill='{c}' opacity='.9'/></svg>")
ARD = ARU.replace("M50 6 92 60H66v74H34V60H8z", "M50 134 92 80H66V6H34v74H8z")
UP = "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'><path d='M12 20V5M5 12l7-7 7 7'/></svg>"
SHIELD = ("<svg viewBox='0 0 24 24' fill='none' stroke='#3BE08A' stroke-width='1.6' stroke-linejoin='round'><path d='M12 2.5 4 5.5v6c0 5 3.4 8.6 8 10 4.6-1.4 8-5 8-10v-6z' fill='rgba(59,224,138,.12)'/>"
          "<path d='M8.5 12.2l2.4 2.4 4.6-4.8' stroke-linecap='round'/></svg>")


def chart(top, grey_t=None, gap_t=None, green_t=None, plus_t=None, line_t=None, grey_static=False):
    """the price line at 10 370 $, the average-savings bar (10 038 $), the high-yield bar (10 400 $); scale 9 900 -> 10 450 $ = 0 -> 520 px"""
    y = lambda v: (v - 9900) / 550 * 520
    g, n, l = y(10038), y(10400), y(10370)
    gs = "animation:none;" if grey_static else ""
    h = (f"<div class='chart' style='top:{top}px'><div class='base'></div>"
         f"<div class='line'{at(line_t)} style='bottom:{l:.0f}px'></div><div class='ll'{at(line_t)} style='bottom:{l + 12:.0f}px'>10 370 $</div>")
    if grey_t or grey_static:
        h += (f"<div class='bar gr'{'' if grey_static else at(grey_t)}{''} style='{gs}left:60px;height:{g:.0f}px'></div>"
              f"<div class='bv'{'' if grey_static else at(gap_t)}{''} style='{gs}left:60px;bottom:{g + 14:.0f}px'>10 038 $</div>"
              f"<div class='bl' style='left:60px'>0,38 %</div>")
        if gap_t and not grey_static:
            h += (f"<div class='gap'{at(gap_t)} style='left:330px;bottom:{g:.0f}px;height:{l - g:.0f}px'></div>"
                  f"<div class='gl'{at(gap_t)} style='left:360px;bottom:{(g + l) / 2 - 30:.0f}px;color:var(--red)'>-332 $</div>")
    if green_t:
        h += (f"<div class='bar gn'{at(green_t)} style='left:550px;height:{n:.0f}px'></div>"
              f"<div class='bv'{at(plus_t)} style='left:550px;bottom:{n + 14:.0f}px;color:var(--acc)'>10 400 $</div>"
              f"<div class='bl' style='left:550px'>~4 %</div>"
              f"<div class='gl'{at(plus_t)} style='left:550px;width:250px;text-align:center;bottom:{n - 80:.0f}px;color:#06351c;font-size:44px'>+30 $</div>")
    return h + "<div class='src'>fred.stlouisfed.org · switchwize.com · taux variables</div></div>"


# ---- hook ----
HOOK = "LA DÉCISION DE LA FED QUI TOUCHE TON ARGENT"
beat("hook: the Fed decision that touches your money", 0.98, 8.22, "A", hook(HOOK, "et comment ça t'affecte"))
# ---- the Fed held its rate (federalreserve.gov, Oct 28) ----
beat("the Fed held its rate (federalreserve.gov, Oct 28)", 8.22, 16.05, "B",
     page(90, 250, 900, 760, "federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm", FED_OCT,
          [(11.10, [[222.1, 276.8, 446.5, 17], [30, 299.6, 53.4, 17]])]))
# ---- two ways: against you, for you ----
beat("two ways: one against you, one for you", 16.05, 27.54, "A",
     "<div class='two' style='top:300px'>"
     f"<div class='ar dn' data-at='18.90'>{ARD.format(c='#FF5A4E')}</div>"
     f"<div class='mid' data-at='16.48'>{WALLET.replace('<svg ', '<svg width=120 height=120 ', 1)}</div>"
     f"<div class='ar' data-at='18.90'>{ARU.format(c='#3BE08A')}</div></div>")
# fill the arrows on "contre" / "faveur"
beats[-1]["html"] = beats[-1]["html"].replace(f"{ARD.format(c='#FF5A4E')}", ARD.format(c='#FF5A4E').replace("class='fill' style='animation-delay:inherit'", "class='fill' data-at='20.34'"), 1)
beats[-1]["html"] = beats[-1]["html"].replace(f"{ARU.format(c='#3BE08A')}", ARU.format(c='#3BE08A').replace("class='fill' style='animation-delay:inherit'", "class='fill' data-at='22.84'"), 1)
# ---- inflation: 3,7 % (bls.gov) ----
beat("inflation 3,7 % in September (bls.gov)", 27.54, 41.22, "B",
     page(90, 250, 900, 260, "bls.gov/news.release/cpi.nr0.htm", BLS, [(31.04, [[13.9, 84.9, 596.5, 16]])], cw=640))
# ---- it bites your money ----
beat("inflation bites the money you keep", 41.22, 45.39, "A",
     "<div class='bill' data-at='41.66'><div class='in2'></div>$"
     "<i class='bite' data-at='43.36' style='right:-60px;top:-50px'></i><i class='bite' data-at='43.62' style='right:-70px;top:90px'></i>"
     "<i class='bite' data-at='43.92' style='right:40px;top:-80px'></i></div>"
     "<div class='btag' data-at='43.36' style='left:220px;top:690px'>-3,7 % / an</div>")
# ---- to slow it, the Fed raises its rate (a staircase) ----
beat("to slow it, the Fed raises its rate (a step up)", 45.39, 62.78, "A",
     "<div class='stairs' style='top:340px'>"
     "<i data-at='45.60' style='left:0;height:120px'></i><i data-at='45.80' style='left:200px;height:200px'></i>"
     "<i data-at='46.00' style='left:400px;height:280px'></i><i class='hot' data-at='51.41' style='left:600px;height:380px'></i>"
     "<b data-at='51.41' style='left:470px;top:-90px'>3,75 à 4 %</b></div>")
# ---- your credit card costs more ----
beat("credit card rate up: you pay the bank more", 62.78, 87.07, "A",
     gcard(340, 250, "cr", 63.20)
     + f"<div class='meter r' data-at='68.18' style='top:530px'><span class='lb'>APR</span><span class='up' data-at='68.98'>{UP}+0,25 pt</span></div>"
     + "<div class='flow r' data-at='79.32' style='top:670px;height:100px'><div class='end'><i data-icon='bank'></i></div>"
       "<div class='lane'><i></i><i style='animation-delay:.4s'></i><i style='animation-delay:.8s'></i></div><div class='end'><i data-icon='user'></i></div></div>")
# ---- your high-yield pays more ----
beat("high-yield rate up: the bank pays you more", 87.07, 118.00, "A",
     f"<div class='meter g' data-at='87.66' style='top:300px'><span class='lb'>HIGH-YIELD · APY</span><span class='up' data-at='93.28'>{UP}</span></div>"
     + "<div class='flow g' data-at='93.68' style='top:560px;height:120px'><div class='end'><i data-icon='bank'></i></div>"
       "<div class='lane'><i></i><i style='animation-delay:.4s'></i><i style='animation-delay:.8s'></i></div><div class='end'><i data-icon='user'></i></div></div>")
# ---- 10 000 $ today = 10 370 $ in a year ----
beat("10 000 $ today costs 10 370 $ in a year", 118.00, 125.25, "A",
     "<div class='tagp'><span data-count='10000:10370' data-dur='1.2' data-delay='3.4' data-loc='fr-FR' data-suf=' $'>10 000 $</span></div>"
     "<div class='btag' data-at='119.16' style='left:410px;top:640px'>+3,7 %</div>")
# ---- the average savings account: 0,38 % -> 10 038 $, under the line ----
beat("average savings 0,38 %: 10 038 $, under the line (-332 $)", 125.25, 157.63, "A",
     chart(230, grey_t=125.94, gap_t=143.34, line_t=125.40))
beat("you can't buy what you could a year ago", 157.63, 162.16, "C")
# ---- a high-yield ~4 %: 10 400 $, over the line (+30 $) ----
beat("high-yield ~4 %: 10 400 $, over the line (+30 $)", 162.16, 186.22, "A",
     chart(230, green_t=165.16, plus_t=176.51, grey_static=True))
# ---- not rich, but not poorer: a shield ----
beat("it won't make you rich (a bill in, crossed out), it keeps you from getting poorer (coins in)", 186.22, 197.72, "A",
     "<div class='wl' data-at='186.40' style='left:120px;top:330px'><div class='bk'></div>"
     "<div class='it' data-at='187.20' style='left:55px;top:26px'><div class='bl2'>$</div></div><div class='fr'></div><div class='cl'></div></div>"
     + x_mark(188.92, 235, 445, 150)
     + "<div class='wl' data-at='189.50' style='left:600px;top:330px'><div class='bk'></div>"
     "<div class='it' data-at='190.40' style='left:62px;top:86px'><div class='cn2'></div></div>"
     "<div class='it' data-at='190.70' style='left:143px;top:80px'><div class='cn2'></div></div>"
     "<div class='it' data-at='191.08' style='left:224px;top:86px'><div class='cn2'></div></div>"
     "<div class='fr'></div><div class='cl'></div><i class='ok' data-at='191.96'></i></div>")
# ---- your account pays how much? ----
beat("inflation 3,7 % vs your account ? %", 197.72, 203.46, "A",
     "<div class='vs2' style='top:300px'><div class='t' data-at='197.92'><b style='color:var(--red)'>3,7 %</b><span>inflation</span></div>"
     "<div class='t' data-at='199.24'><b style='color:#ffe31a'>? %</b><span>APY</span></div></div>")
# ---- next: what the IRS takes on the 400 $ ----
beat("next: what the IRS takes on the 400 $ (Form 1099-INT), the v20 window", 203.46, 211.54, "A",
     "<div class='irw' style='top:300px'><div class='row'><div class='stack'>"
     "<i data-at='206.77' style='height:120px'></i><i data-at='206.87' style='height:170px'></i><i data-at='206.97' style='height:220px'></i></div>"
     "<div class='form' data-at='205.14'><b>1099-INT</b><span>Interest Income</span><i></i><i style='width:70%'></i><i style='width:85%'></i></div></div></div>")
beat("hope that helps", 211.54, 212.4, "C")

CAPS = {"1.52": "y", "10.25": "y", "11.10": "y", "20.34": "r", "22.84": "g", "31.04": "r", "43.36": "r", "46.84": "y", "51.41": "y",
        "70.44": "y", "79.63": "r", "87.66": "g", "93.28": "g", "123.04": "r", "127.60": "y", "143.34": "r", "158.34": "r", "166.54": "g",
        "176.51": "g", "188.92": "y", "191.96": "r", "199.24": "y", "205.14": "y"}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + _json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.504' data-y='0.554'></i>")

edl = base_edl("v19_20261105_live_reel.mp4", 0.98, 212.4)
edl.update({
    "keep": CUT["keep"], "fix": CUT["fix"],
    "sfx": [
        {"at": 0.98, "file": "typing", "gain_db": -17}, {"at": 2.0, "file": RING, "gain_db": -26},
        {"at": 8.22, "file": "pop", "gain_db": -21}, {"at": 11.10, "file": "tap", "gain_db": -21},
        {"at": 16.48, "file": "pop", "gain_db": -22}, {"at": 20.34, "file": "stop", "gain_db": -22}, {"at": 22.84, "file": "tone", "gain_db": -23},
        {"at": 27.54, "file": "pop", "gain_db": -21}, {"at": 31.04, "file": "tap", "gain_db": -21},
        {"at": 41.66, "file": "pop", "gain_db": -21}, {"at": 43.36, "file": "stop", "gain_db": -21}, {"at": 43.92, "file": "stop", "gain_db": -23},
        {"at": 45.60, "file": "tap", "gain_db": -22}, {"at": 51.41, "file": FILL, "gain_db": -22},
        {"at": 63.20, "file": "pop", "gain_db": -21}, {"at": 68.98, "file": "tap2", "gain_db": -21}, {"at": 79.32, "file": "stop", "gain_db": -22},
        {"at": 87.66, "file": "pop", "gain_db": -21}, {"at": 93.28, "file": "tap2", "gain_db": -21}, {"at": 93.68 - 0.3, "file": REGISTER, "gain_db": -24},
        {"at": 118.20, "file": "pop", "gain_db": -21}, {"at": 122.69, "file": FILL, "gain_db": -23},
        {"at": 125.94, "file": FILL_LONG, "gain_db": -22}, {"at": 143.34, "file": "stop", "gain_db": -21},
        {"at": 165.16, "file": FILL_LONG, "gain_db": -22}, {"at": 176.51 - 0.3, "file": REGISTER, "gain_db": -24},
        {"at": 186.40, "file": "pop", "gain_db": -22}, {"at": 187.40, "file": "tap", "gain_db": -22}, {"at": 188.92, "file": "stop", "gain_db": -22},
        {"at": 189.50, "file": "pop", "gain_db": -22}, {"at": 190.55, "file": BUBBLE, "gain_db": -26}, {"at": 191.96, "file": PING, "gain_db": -24},
        {"at": 197.92, "file": "tap", "gain_db": -21}, {"at": 199.24, "file": "tap2", "gain_db": -21},
        {"at": 205.14, "file": "whoosh2", "gain_db": -22}, {"at": 206.77, "file": BUBBLE, "gain_db": -27},
    ],
    "css": CSS, "beats": beats,
})
finish(edl, tail=0.35)
