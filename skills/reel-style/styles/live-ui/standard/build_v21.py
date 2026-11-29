"""v21: the Nov 5 2026 Fed recording (v19's cut and facts) as the third look, built from the script's own cues
(fed_20261105_script/SCRIPT.md, the [montrer : ...] lines): a paper explainer. Cream paper, ink-black type, flat red / green,
him in the box at the bottom with his head breaking out over the drawings (the live-ui engine, re-skinned for this reel only).
Cue by cue: LA FED + 3,75 % a 4 % + the OCTOBRE : INCHANGE stamp; two empty arrows; the inflation curve March to September above 3 %
(3,3 / 3,8 / 4,2 / 3,5 / 3,4 / 3,4 / 3,7, bls.gov) with the gas chip (+34,2 % over the year, same release); the sleeping bill the
3,7 % mouth bites; the Fed's staircase (a step in September, flat in October); the card's APR up (CONTRE TOI); the APY up (POUR TOI);
the 10 000 $ tag and the dotted 10 370 $ line; the grey 0,38 % bar stalling at 10 038 $ (-332 $); the green ~4 % bar clearing it
at 10 400 $ (+30 $, taux variables); RICHE crossed out; 3,7 % vs ? % on a bank app. No music."""
import json as _json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v21_20261105_cue_reel"
SRC = Path.home() / "Documents/Claude Records/v19_20261105_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())
CUT = _json.loads((SRC / "cut.json").read_text())

INK, PAPER, RED, GRN = "#161512", "#efe9dc", "#d8392b", "#17914f"
CSS += f"""
/* the paper skin (this reel only) */
:root{{--bgk:{PAPER} !important;--card:#fffdf8;--line:rgba(0,0,0,.14);--grey:rgba(22,21,18,.55);--acc:{GRN};--red:{RED}}}
#cap.mono .w,#cap.mono .w.now{{color:{INK}}}
#cap.mono .w.lu-y{{color:{INK} !important;text-shadow:none !important;background:linear-gradient(transparent 58%,#ffe31a 58%,#ffe31a 92%,transparent 92%)}}
body:has(.beat[style*="display: block"] .fmtC) #cap.mono .w{{color:#fff}}
body:has(.beat[style*="display: block"] .fmtC) #cap.mono .w.lu-y{{color:#ffe31a !important;background:none}}
#cap.mono .w.lu-r{{color:{RED} !important;text-shadow:none !important}} #cap.mono .w.lu-g{{color:{GRN} !important;text-shadow:none !important}}
body:has(.beat[style*="display: block"] .fmtC) #cap.mono .w.lu-r{{color:#ff6a5c !important}}
body:has(.beat[style*="display: block"] .fmtC) #cap.mono .w.lu-g{{color:#5be89a !important}}
.lu-hook .t{{color:{INK} !important}} .lu-hook .sub.y{{color:{RED} !important}}
.ui,.ui *{{color:{INK}}}
.ink{{position:absolute;font:900 120px/1 var(--ui);letter-spacing:-.04em;color:{INK}}}
.ink small{{display:block;font:600 34px var(--ui);letter-spacing:0;color:var(--grey);margin-top:10px}}
.pin{{animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}}
/* the stamp */
.stamp{{position:absolute;padding:18px 34px;border:8px solid {RED};border-radius:18px;font:900 64px var(--ui);color:{RED} !important;letter-spacing:.02em;
  transform:rotate(-8deg);opacity:.92;mix-blend-mode:multiply;animation:stamp .35s cubic-bezier(.2,.9,.3,1.2) both}}
@keyframes stamp{{from{{transform:rotate(-8deg) scale(2.4);opacity:0}}70%{{opacity:1}}to{{transform:rotate(-8deg) scale(1)}}}}
/* arrows */
.two{{position:absolute;left:150px;right:150px;display:flex;justify-content:space-between;align-items:center}}
.two .ar{{width:250px;height:360px;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}} .two .ar svg{{width:100%;height:100%}}
.two .ar .fill{{animation:ar-fill .6s ease both}} .two .ar.dn .fill{{animation-name:ar-filld}}
@keyframes ar-fill{{from{{clip-path:inset(100% 0 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes ar-filld{{from{{clip-path:inset(0 0 100% 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.two .lab{{display:block;text-align:center;margin-top:16px;font:900 40px var(--ui);animation:lu-fd .3s ease both}}
/* the inflation curve */
.curve *{{white-space:nowrap}}
.curve{{position:absolute;left:100px;width:880px;height:520px}}
.curve svg{{position:absolute;inset:0;overflow:visible}}
.curve .ln{{stroke-dasharray:1400;stroke-dashoffset:1400;animation:cv-draw 1.1s ease forwards}}
@keyframes cv-draw{{to{{stroke-dashoffset:0}}}}
.curve .pt{{animation:lu-x .3s ease both}}
.curve .mo{{position:absolute;bottom:-46px;font:600 26px 'JB';color:var(--grey) !important;transform:translateX(-50%)}}
.curve .hot{{position:absolute;font:900 74px var(--ui);color:{RED} !important;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.4) both}}
.chipp{{position:absolute;padding:12px 24px;border-radius:999px;background:#fff;border:3px solid {INK};font:800 32px var(--ui);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}}
/* the sleeping bill and the 3,7 % mouth */
.bill{{position:absolute;left:330px;top:420px;width:480px;height:240px;border-radius:24px;background:#9fd8b0;border:6px solid {INK};
  display:flex;align-items:center;justify-content:center;font:900 130px var(--ui);color:{INK};animation:lu-x .4s ease both;overflow:visible}}
.bill .z{{position:absolute;right:-40px;top:-90px;font:900 60px var(--ui);animation:zz 1.4s ease-in-out infinite alternate}}
@keyframes zz{{from{{transform:translateY(0);opacity:.4}}to{{transform:translateY(-20px);opacity:1}}}}
.bite{{position:absolute;width:140px;height:140px;border-radius:50%;background:{PAPER};animation:bite .16s ease-out both}}
@keyframes bite{{from{{transform:scale(0)}}}}
.mouth{{position:absolute;left:80px;top:390px;width:300px;height:300px;animation:mouth-in .5s ease both}}
@keyframes mouth-in{{from{{transform:translateX(-200px);opacity:0}}}}
.mouth svg{{width:100%;height:100%}} .mouth .jaw{{transform-origin:150px 150px;animation:chomp .25s ease-in-out infinite alternate}}
@keyframes chomp{{from{{transform:rotate(0)}}to{{transform:rotate(-22deg)}}}}
.mouth b{{position:absolute;left:0;right:40px;top:110px;text-align:center;font:900 60px var(--ui);color:#fff !important}}
/* staircase */
.stairs{{position:absolute;left:120px;width:840px;height:460px;border-bottom:4px solid {INK}}}
.stairs i{{position:absolute;bottom:0;width:190px;background:#fff;border:4px solid {INK};border-bottom:none;border-radius:10px 10px 0 0;transform-origin:bottom;animation:st-up .5s ease both}}
@keyframes st-up{{from{{transform:scaleY(0)}}}}
.stairs i.hot{{background:#ffd23a}}
.stairs em{{position:absolute;bottom:-50px;width:190px;text-align:center;font:600 26px 'JB';font-style:normal;color:var(--grey) !important}}
.stairs b{{position:absolute;font:900 50px var(--ui);animation:lu-x .35s ease both}}
/* card / app meters */
.cardp{{position:absolute;width:420px;height:264px;border-radius:26px;background:{INK};border:4px solid {INK};animation:lu-x .4s ease both}}
.cardp .ch{{position:absolute;left:34px;top:96px;width:64px;height:48px;border-radius:10px;background:#d9c58b}}
.cardp .nb{{position:absolute;left:34px;bottom:30px;font:500 26px 'JB';color:#cfcabe !important;letter-spacing:.12em}}
.meterp{{position:absolute;width:420px;padding:26px 30px;border-radius:24px;background:#fff;border:4px solid {INK};animation:lu-x .4s ease both}}
.meterp .lb{{font:700 30px 'JB';letter-spacing:.12em;color:var(--grey) !important}}
.meterp .tk{{position:relative;height:30px;border-radius:15px;background:#e6e0d2;margin-top:18px;overflow:hidden}}
.meterp .tk i{{position:absolute;left:0;top:0;bottom:0;width:var(--w0);border-radius:15px;animation:mt-up .8s cubic-bezier(.2,.8,.2,1) both}}
@keyframes mt-up{{to{{width:var(--w1)}}}}
.bigar{{position:absolute;display:flex;align-items:center;gap:18px;font:900 64px var(--ui);animation:lu-x .4s cubic-bezier(.2,.9,.3,1.35) both}}
.bigar svg{{width:110px;height:110px}}
/* the 10 000 $ chart */
.chart{{position:absolute;left:110px;width:860px;height:600px;border-bottom:4px solid {INK}}}
.chart .line{{position:absolute;left:0;right:0;border-top:5px dashed {INK};animation:ch-draw .7s ease both}}
@keyframes ch-draw{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.chart .ll{{position:absolute;left:330px;font:900 40px var(--ui);animation:lu-fd .3s ease both}}
.chart .bar{{position:absolute;bottom:0;width:260px;border:4px solid {INK};border-bottom:none;border-radius:16px 16px 0 0;transform-origin:bottom;animation:st-up .9s cubic-bezier(.2,.8,.2,1) both}}
.chart .bar.gr{{background:#b9b3a6}} .chart .bar.gn{{background:#7ed39a}}
.chart .bv{{position:absolute;width:260px;text-align:center;font:900 48px var(--ui);animation:lu-fd .3s ease both}}
.chart .bl{{position:absolute;top:calc(100% + 12px);line-height:1.25;width:260px;text-align:center;font:700 26px 'JB'}}
.chart .gap{{position:absolute;width:16px;border-radius:8px;background:{RED};transform-origin:bottom;animation:st-up .4s ease both}}
.chart .gl{{position:absolute;font:900 56px var(--ui);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.4) both}}
.chart .tv{{position:absolute;right:0;bottom:-120px;font:600 24px 'JB';color:var(--grey) !important}}
.tagd{{position:absolute;left:200px;top:330px;width:680px;padding-left:60px;box-sizing:border-box;height:240px;border-radius:28px;background:#fff;border:6px solid {INK};
  display:flex;align-items:center;justify-content:center;font:900 116px var(--ui);letter-spacing:-.03em;animation:lu-x .4s ease both}}
.tagd::before{{content:'';position:absolute;left:30px;top:90px;width:44px;height:44px;border-radius:50%;border:6px solid {INK}}}
.rk{{position:absolute;font:900 170px/1 var(--ui);letter-spacing:-.04em;animation:lu-x .4s ease both}}
.rk .sk{{position:absolute;display:block;left:-20px;right:-20px;top:50%;height:22px;margin-top:-11px;background:{RED};border-radius:11px;transform-origin:left;
  animation:lu-stk .35s ease both}}
.phonep{{position:absolute;left:250px;width:580px;height:760px;border-radius:70px;background:#fff;border:8px solid {INK};animation:lu-x .4s ease both}}
.phonep .row{{position:absolute;left:50px;right:50px;display:flex;justify-content:space-between;align-items:baseline}}
.phonep .row b{{font:900 110px/1 var(--ui);letter-spacing:-.03em}} .phonep .row span{{font:700 30px 'JB';color:var(--grey) !important}}
.formp{{position:absolute;left:540px;top:330px;width:340px;padding:26px;border-radius:16px;background:#fff;border:5px solid {INK};transform:rotate(5deg);animation:lu-x .45s ease both}}
.formp b{{display:block;font:900 42px var(--ui)}} .formp span{{display:block;font:700 22px var(--ui);color:var(--grey) !important;margin-top:6px}}
.formp i{{display:block;height:12px;border-radius:6px;background:#e2dccd;margin-top:14px}}
.coinst{{position:absolute;left:190px;top:470px;display:flex;align-items:flex-end;gap:14px}}
.coinst i{{width:96px;border-radius:12px;background:#ffd23a;border:4px solid {INK};transform-origin:bottom;animation:st-up .5s ease both}}
.coinst b{{position:absolute;left:0;right:0;top:-80px;text-align:center;font:900 64px var(--ui)}}
"""
overlays_off = True

ARU = ("<svg viewBox='0 0 100 140'><path d='M50 6 92 60H66v74H34V60H8z' fill='#fff' stroke='" + INK + "' stroke-width='5' stroke-linejoin='round'/>"
       "<path class='fill' data-at='{t}' d='M50 6 92 60H66v74H34V60H8z' fill='{c}' stroke='" + INK + "' stroke-width='5' stroke-linejoin='round'/></svg>")
ARD = ARU.replace("M50 6 92 60H66v74H34V60H8z", "M50 134 92 80H66V6H34v74H8z")
UPS = f"<svg viewBox='0 0 24 24' fill='none' stroke='{{c}}' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 20V5M5 12l7-7 7 7'/></svg>"
MOUTH = (f"<svg viewBox='0 0 300 300'><path d='M150 150 L290 90 A145 145 0 1 0 290 210 Z' fill='{RED}' stroke='{INK}' stroke-width='8' stroke-linejoin='round'/>"
         f"<g class='jaw'><path d='M150 150 L290 210 A145 145 0 0 1 220 280 Z' fill='{RED}' stroke='{INK}' stroke-width='8' stroke-linejoin='round'/></g></svg>")
SHIELDP = (f"<svg viewBox='0 0 24 24' width='220' height='220' fill='#7ed39a' stroke='{INK}' stroke-width='1.3' stroke-linejoin='round'>"
           "<path d='M12 2.5 4 5.5v6c0 5 3.4 8.6 8 10 4.6-1.4 8-5 8-10v-6z'/><path d='M8.5 12.2l2.4 2.4 4.6-4.8' fill='none' stroke-linecap='round'/></svg>")


def curve(top):
    vals = [("mars", 3.3), ("avr.", 3.8), ("mai", 4.2), ("juin", 3.5), ("juil.", 3.4), ("août", 3.4), ("sept.", 3.7)]
    W, H, lo, hi = 880, 520, 2.5, 4.5
    xs = [40 + k * (W - 80) / 6 for k in range(7)]
    ys = [H - (v - lo) / (hi - lo) * H for _, v in vals]
    y3 = H - (3 - lo) / (hi - lo) * H
    pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in zip(xs, ys))
    svg = (f"<svg viewBox='0 0 {W} {H}' width='{W}' height='{H}'><line x1='0' x2='{W}' y1='{y3:.0f}' y2='{y3:.0f}' stroke='{INK}' stroke-width='3' stroke-dasharray='12 10' opacity='.5'/>"
           f"<polyline class='ln' data-at='28.18' points='{pts}' fill='none' stroke='{INK}' stroke-width='8' stroke-linejoin='round' stroke-linecap='round'/>"
           + "".join(f"<circle class='pt' data-at='{28.30 + k * 0.12:.2f}' cx='{x:.0f}' cy='{y:.0f}' r='{16 if k == 6 else 11}' fill='{RED if k == 6 else '#fff'}' stroke='{INK}' stroke-width='5'/>"
                     for k, (x, y) in enumerate(zip(xs, ys))) + "</svg>")
    mos = "".join(f"<span class='mo' style='left:{x:.0f}px'>{m}</span>" for (m, _), x in zip(vals, xs))
    return (f"<div class='curve' style='top:{top}px'>{svg}{mos}<span class='mo' style='left:{W - 30}px;bottom:{H - y3 + 6:.0f}px;font-size:24px'>3 %</span>"
            f"<div class='hot' data-at='31.04' style='left:{xs[6] - 120:.0f}px;top:{ys[6] - 110:.0f}px'>3,7 %</div></div>")


def chart(top, grey_t=None, gap_t=None, green_t=None, plus_t=None, line_t=None, grey_static=False):
    y = lambda v: (v - 9900) / 550 * 520
    g, n, l = y(10038), y(10400), y(10370)
    gs = "animation:none;" if grey_static else ""
    h = (f"<div class='chart' style='top:{top}px'><div class='line'{at(line_t)} style='bottom:{l:.0f}px'></div>"
         f"<div class='ll'{at(line_t)} style='bottom:{l + 14:.0f}px'>10 370 $</div>")
    if grey_t or grey_static:
        h += (f"<div class='bar gr'{'' if grey_static else at(grey_t)}{''} style='{gs}left:50px;height:{g:.0f}px'></div>"
              f"<div class='bv'{'' if grey_static else at(gap_t)}{''} style='{gs}left:50px;bottom:{g + 14:.0f}px'>10 038 $</div>"
              f"<div class='bl' style='left:50px'>épargne moyenne 0,38 %</div>")
        if gap_t:
            h += (f"<div class='gap'{'' if grey_static else at(gap_t)}{''} style='{gs}left:330px;bottom:{g:.0f}px;height:{l - g:.0f}px'></div>"
                  f"<div class='gl'{'' if grey_static else at(gap_t)}{''} style='{gs}left:362px;bottom:{(g + l) / 2 - 30:.0f}px;color:{RED} !important'>-332 $</div>")
    if green_t:
        h += (f"<div class='bar gn'{at(green_t)} style='left:550px;height:{n:.0f}px'></div>"
              f"<div class='bv'{at(plus_t)} style='left:550px;bottom:{n + 14:.0f}px;color:{GRN} !important'>10 400 $</div>"
              f"<div class='bl' style='left:550px'>high-yield ~4 %</div>"
              f"<div class='gl'{at(plus_t)} style='left:470px;bottom:{n + 80:.0f}px;color:{GRN} !important;font-size:44px'>+30 $</div>"
              f"<div class='tv'>taux variables</div>")
    return h + "</div>"


beat("hook: the Fed decision that touches your money", 0.98, 8.22, "A", hook("LA DÉCISION DE LA FED QUI TOUCHE TON ARGENT", "et comment ça t'affecte"))
beat("LA FED, 3,75 % à 4 %, stamp OCTOBRE : INCHANGÉ", 8.22, 16.05, "B",
     "<div class='ink pin' data-at='10.25' style='left:110px;top:270px'>LA FED</div>"
     "<div class='ink pin' data-at='10.89' style='left:110px;top:420px;font-size:150px'>3,75 % à 4 %</div>"
     "<div class='stamp' data-at='11.10' style='left:330px;top:640px'>OCTOBRE : INCHANGÉ</div>")
beat("two empty arrows: one against you, one for you", 16.05, 27.54, "B",
     "<div class='two' style='top:300px'>"
     f"<div class='ar dn' data-at='18.90'>{ARD.format(c=RED, t=20.34)}</div>"
     f"<div class='ar' data-at='18.90'>{ARU.format(c=GRN, t=22.84)}</div></div>")
beat("the inflation curve March-September above 3 %, 3,7 % lights; gas +34 % chip", 27.54, 41.16, "B",
     curve(300) + "<div class='chipp' data-at='29.78' style='left:140px;top:250px'>essence +34 % en un an</div>")
beat("a sleeping bill, the 3,7 % mouth bites it", 41.16, 45.39, "B",
     "<div class='bill' data-at='41.66'>$<span class='z'>z z</span>"
     "<i class='bite' data-at='43.36' style='left:-60px;top:-30px'></i><i class='bite' data-at='43.62' style='left:-70px;top:120px'></i>"
     "<i class='bite' data-at='43.92' style='left:40px;top:-80px'></i></div>"
     f"<div class='mouth' data-at='42.59'>{MOUTH}<b>3,7 %</b></div>")
beat("the Fed's staircase: a step in September, flat in October", 45.39, 62.78, "B",
     "<div class='stairs' style='top:300px'>"
     "<i data-at='45.60' style='left:0;height:200px'></i><em style='left:0'>juil.</em>"
     "<i data-at='45.75' style='left:210px;height:200px'></i><em style='left:210px'>août</em>"
     "<i class='hot' data-at='51.41' style='left:420px;height:300px'></i><em style='left:420px'>sept.</em>"
     "<i class='hot' data-at='52.10' style='left:630px;height:300px'></i><em style='left:630px'>oct.</em>"
     "<b data-at='51.41' style='left:440px;top:80px'>+0,25</b></div>")
beat("credit card: APR up, CONTRE TOI", 62.78, 87.01, "B",
     "<div class='cardp' data-at='63.20' style='left:110px;top:300px'><div class='ch'></div><div class='nb'>•••• ••••</div></div>"
     "<div class='meterp' data-at='68.18' style='left:560px;top:300px'><div class='lb'>APR</div><div class='tk'><i data-at='68.98' style='--w0:55%;--w1:78%;background:" + RED + "'></i></div></div>"
     f"<div class='bigar' data-at='68.98' style='left:560px;top:500px;color:{RED} !important'>{UPS.format(c=RED)}CONTRE TOI</div>")
beat("high-yield: APY up, POUR TOI", 87.01, 117.94, "B",
     "<div class='meterp' data-at='87.66' style='left:110px;top:300px;width:860px'><div class='lb'>HIGH-YIELD · APY</div>"
     "<div class='tk'><i data-at='93.28' style='--w0:45%;--w1:72%;background:" + GRN + "'></i></div></div>"
     f"<div class='bigar' data-at='93.28' style='left:300px;top:520px;color:{GRN} !important'>{UPS.format(c=GRN)}POUR TOI</div>")
beat("the 10 000 $ tag, the dotted line at 10 370 $", 117.94, 125.19, "B",
     "<div class='tagd'><span data-count='10000:10370' data-dur='1.2' data-delay='3.4' data-loc='fr-FR' data-suf=' $'>10 000 $</span></div>"
     f"<div style='position:absolute;left:110px;right:110px;top:660px;border-top:6px dashed {INK}' class='pin' data-at='122.69'></div>")
beat("grey bar 0,38 % stalls at 10 038 $ under the line, -332 $", 125.19, 157.57, "B", chart(330, grey_t=125.94, gap_t=143.34, line_t=125.40))
beat("you can't buy what you could a year ago", 157.57, 162.10, "C")
beat("green bar ~4 % clears the line: 10 400 $, +30 $ (taux variables)", 162.10, 186.16, "B",
     chart(330, gap_t=1, green_t=165.16, plus_t=176.51, grey_static=True))
beat("RICHE crossed out; a shield", 186.16, 197.66, "B",
     "<div class='rk' data-at='188.92' style='left:200px;top:320px'>RICHE<span class='sk' data-at='189.40'></span></div>"
     f"<div class='pin' data-at='190.35' style='position:absolute;left:430px;top:600px'>{SHIELDP}</div>")
beat("3,7 % vs ? % on a bank app", 197.66, 203.40, "B",
     "<div class='phonep' data-at='197.72' style='top:260px'>"
     f"<div class='row' style='top:200px'><span>inflation</span><b class='pin' data-at='197.92' style='color:{RED} !important'>3,7 %</b></div>"
     f"<div class='row' style='top:420px'><span>APY</span><b class='pin' data-at='199.24' style='color:{GRN} !important'>? %</b></div></div>")
beat("next: what the IRS takes on the 400 $ (Form 1099-INT)", 203.40, 211.36, "B",
     "<div class='coinst'><b data-at='206.77' class='pin'>400 $</b><i data-at='206.77' style='height:140px'></i><i data-at='206.87' style='height:190px'></i>"
     "<i data-at='206.97' style='height:240px'></i></div>"
     "<div class='formp' data-at='205.14'><b>1099-INT</b><span>Interest Income · IRS</span><i></i><i style='width:70%'></i><i style='width:85%'></i></div>")
beat("hope that helps", 211.36, 212.4, "C")

CAPS = {"20.34": "r", "22.84": "g", "31.04": "r", "43.36": "r", "79.63": "r", "93.28": "g", "123.04": "r", "143.34": "r",
        "158.34": "r", "166.54": "g", "176.51": "g", "191.96": "r"}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + _json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.504' data-y='0.554'></i>")

edl = base_edl("v21_20261105_cue_reel.mp4", 0.98, 212.4)
edl.update({
    "keep": CUT["keep"], "fix": CUT["fix"],
    "sfx": [
        {"at": 0.98, "file": "typing", "gain_db": -17}, {"at": 2.0, "file": RING, "gain_db": -26},
        {"at": 10.25, "file": "pop", "gain_db": -21}, {"at": 10.89, "file": "pop", "gain_db": -21}, {"at": 11.10, "file": "impact", "gain_db": -20},
        {"at": 18.90, "file": "pop", "gain_db": -22}, {"at": 20.34, "file": FILL, "gain_db": -23}, {"at": 22.84, "file": FILL, "gain_db": -23},
        {"at": 28.18, "file": "whoosh2", "gain_db": -23}, {"at": 29.78, "file": "tap", "gain_db": -21}, {"at": 31.04, "file": PING, "gain_db": -24},
        {"at": 41.66, "file": "pop", "gain_db": -21}, {"at": 43.36, "file": "stop", "gain_db": -21}, {"at": 43.62, "file": "stop", "gain_db": -23}, {"at": 43.92, "file": "stop", "gain_db": -23},
        {"at": 45.60, "file": "tap", "gain_db": -22}, {"at": 51.41, "file": "tap2", "gain_db": -20},
        {"at": 63.20, "file": "pop", "gain_db": -21}, {"at": 68.98, "file": FILL, "gain_db": -22},
        {"at": 87.66, "file": "pop", "gain_db": -21}, {"at": 93.28, "file": FILL, "gain_db": -22}, {"at": 93.28 - 0.3, "file": REGISTER, "gain_db": -24},
        {"at": 118.20, "file": "pop", "gain_db": -21}, {"at": 122.69, "file": "whoosh2", "gain_db": -23},
        {"at": 125.94, "file": FILL_LONG, "gain_db": -22}, {"at": 143.34, "file": "stop", "gain_db": -21},
        {"at": 165.16, "file": FILL_LONG, "gain_db": -22}, {"at": 176.51 - 0.3, "file": REGISTER, "gain_db": -24},
        {"at": 188.92, "file": "pop", "gain_db": -22}, {"at": 189.40, "file": "stop", "gain_db": -21}, {"at": 190.35, "file": PING, "gain_db": -24},
        {"at": 197.72, "file": "pop", "gain_db": -22}, {"at": 199.24, "file": "tap2", "gain_db": -21},
        {"at": 205.14, "file": "whoosh2", "gain_db": -22}, {"at": 206.77, "file": BUBBLE, "gain_db": -27},
    ],
    "css": CSS, "beats": beats,
})
edl["overlays"] = []   # paper: no film grain
finish(edl, tail=0.35)
