"""v23 (Nov 6 2026): the same Nov 1 recording as v15, re-edited in today's live-ui (Liam layouts, reflective dots). Assets fetched again Nov 6 from americanexpress.com (card art) and Wikimedia (Disney+, Hulu, ESPN); offer lines re-checked Nov 6.
v15: "American Express Blue Cash Everyday: la carte la plus sous-cotée" in live-ui (Nov 1 2026 recording).
Real lines read Nov 1 2026 on americanexpress.com: Blue Cash Everyday (no annual fee; 3% at U.S. supermarkets / U.S. gas stations
on up to $6,000 a year each, then 1%; $84 Disney Streaming Credit, up to $7 a month at DisneyPlus.com, Hulu.com, Stream.ESPN.com;
as high as $200 back after $2,000 in the first 6 months); Gold $325 and Platinum $895 annual fees.
Cuts for accuracy: "Netflix" (not covered by the credit), the "premier mois" / "trois premiers mois" bonus takes (his "2000 dollars"
is joined to his own "pendant les six premiers mois"), the "n'offrent pas les points" slip. No music (his call Oct 31)."""
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v23_20261106_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())

BCE, GOLD, PLAT, GREEN = f"{A}/blue-cash-everyday.png", f"{A}/gold-card.png", f"{A}/platinum-card.png", f"{A}/green-card.png"
AX = f"{A}/amex-logo-white.svg"
BURL = "americanexpress.com/us/credit-cards/card/blue-cash-everyday"

CSS += """
.pill{display:inline-flex;align-items:center;gap:14px;padding:18px 30px;border-radius:999px;font:700 44px var(--ui);
  background:#1e1e1e;border:1px solid var(--line);color:#fff;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.pill.g{background:rgba(59,224,138,.14);border-color:rgba(59,224,138,.55);color:var(--acc)}
.pill.r{background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff}
.pill.y{background:rgba(255,227,26,.12);border-color:rgba(255,227,26,.55);color:#ffe31a}
.glowb{box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 70px rgba(0,111,207,.45)}
.fam{position:absolute;left:0;right:0;display:flex;justify-content:center;gap:26px}
.fam .c{width:300px;text-align:center}.fam .c img{width:300px;border-radius:16px;display:block;box-shadow:0 20px 50px rgba(0,0,0,.55)}
.fam .c b{display:block;margin-top:14px;font:700 28px var(--ui)}
.cmp .col img{width:200px;border-radius:12px}
.cmp .col{width:240px}
/* "presque 900 $": a red outline wraps the Platinum column */
.ring{position:absolute;left:-16px;right:-16px;top:-16px;bottom:-16px;border-radius:22px;border:4px solid var(--red);box-shadow:0 0 40px rgba(255,90,78,.55);animation:v23-ring .4s cubic-bezier(.2,.9,.3,1.3) both}
@keyframes v23-ring{from{opacity:0;transform:scale(.92)}}
"""


def pill(text, kind, t, icon=None):
    ic = f"<i data-icon='{icon}' style='font-size:44px;line-height:0'></i>" if icon else ""
    return f"<div class='pill {kind}' data-at='{t}'>{ic}{text}</div>"


DPLUS, HULU, ESPN = f"{A}/disneyplus.svg", f"{A}/hulu.svg", f"{A}/espn.svg"
CSS += """
.qwrap{animation:lu-qout .4s ease both}@keyframes lu-qout{to{opacity:0}}
.logos{position:absolute;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:56px}
.logos img{animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.logos img.w{filter:brightness(0) invert(1)}
.drop{position:absolute;width:34px;height:34px;border-radius:9px;animation:lu-drop .5s cubic-bezier(.5,0,.6,1.3) both}
@keyframes lu-drop{from{transform:translateY(-170px) rotate(-30deg);opacity:0}to{transform:none;opacity:1}}
.nozzle{transform-origin:20px 10px;animation:lu-noz 1.1s ease-in-out infinite alternate}
@keyframes lu-noz{from{transform:rotate(-14deg)}to{transform:rotate(16deg)}}
.chk{position:absolute;width:120px;height:120px;border-radius:50%;background:var(--acc);display:flex;align-items:center;justify-content:center;
  box-shadow:0 0 40px rgba(59,224,138,.7);animation:lu-x .4s cubic-bezier(.2,.9,.3,1.4) both;color:#062b16;font-size:70px;line-height:0}
.bigic{position:absolute;display:flex;flex-direction:column;align-items:center;gap:10px;font:700 26px var(--ui);color:var(--grey)}
.bigic i[data-icon]{font-size:120px;line-height:0;color:#fff}
.bigic .cut{left:-10px;right:-10px;top:60px}
"""
BED = ("<svg viewBox='0 0 24 24' width='120' height='120' fill='none' stroke='#fff' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'>"
       "<path d='M3 18V6M3 14h18v4M21 14v-2a3 3 0 0 0-3-3h-8v5M6.5 11.5a1.5 1.5 0 1 0 0-.01'/></svg>")
STAR = ("<svg viewBox='0 0 24 24' width='120' height='120' fill='#ffd23f' style='filter:drop-shadow(0 0 16px rgba(255,210,63,.7))'>"
        "<path d='M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z'/></svg>")


def logos(top, t, h=64, step=0.18):
    items = [(DPLUS, "w", 1.0), (HULU, "", 0.8), (ESPN, "w", 0.6)]
    return (f"<div class='logos' style='top:{top}px'>" + "".join(
        f"<img class='{c}' data-at='{t + k * step:.2f}' src='{src}' style='height:{h * s:.0f}px'>" for k, (src, c, s) in enumerate(items)) + "</div>")


HOOK = "VOICI LA CARTE LA PLUS SOUS‑COTÉE AMERICAN EXPRESS"
_g0 = _g1 = 0
hook_html = "".join(f"<i class='{'gl ' if _g0 <= k < _g1 else ''}{'z' if k == len(HOOK) - 1 else ''}' style='--d:{k * 1.6 / len(HOOK):.3f}s'>{c}</i>"
                    for k, c in enumerate(HOOK))
beat("hook: the most underrated card at American Express (Blue Cash Everyday)", 0.84, 14.40, "A",
     hook(HOOK, "[peu de gens la connaissent]")
     + card(BCE, 345, 610, 380, -4, 1.74, "glowb", "Blue Cash Everyday", "q"))
beat("first, its look: the least flow in the family", 14.40, 21.81, "C")
beat("look at Gold, Platinum, even Green: lots of flow -> shine + AURA", 21.81, 41.30, "G",
     "<div class='fam' style='top:420px'>"
     + "".join(f"<div class='c' data-at='{ta}' style='animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both'><div class='shw'><img src='{im}'>"
               f"<i class='sh' data-at='{29.55 + k * 0.14:.2f}'></i></div><b>{nm}</b></div>"
               for k, (ta, im, nm) in enumerate(((23.98, GOLD, "Gold"), (26.23, PLAT, "Platinum"), (28.26, GREEN, "Green"))))
     + "</div>" + aura(690, 29.75, 30.01))
beat("but honestly I like the Blue -> a like heart", 41.30, 54.13, "A",
     card(BCE, 270, 270, 540, -3, None, "glowb", None)
     + rising_hearts(41.50, y0=900) + rising_hearts(48.64, y0=900, xs=(170, 880, 230, 820), step=0.3, s=60))
beat("3% on everyday spending: groceries, gas (americanexpress.com)", 54.13, 85.56, "B",
     win(90, 250, 900, BURL,
         f"<div class='row' style='justify-content:space-between'><img src='{AX}' style='height:40px'><img src='{BCE}' style='width:150px;border-radius:9px'></div>"
         "<div class='earn' data-at='59.24' style='animation:lu-glow .4s ease both'><div class='x5'>3%</div><div><b>At U.S. supermarkets</b><span>on up to $6,000 per year in purchases (then 1%)</span></div></div>"
         "<div class='earn' data-at='68.26' style='animation:lu-glow .4s ease both'><div class='x5'>3%</div><div><b>On Gas</b><span>At U.S. gas stations, on up to $6,000 per year in purchases (then 1%)</span></div></div>")
     + f"<div class='qwrap' data-at='59.10'>{quote('sous-cotée', 56.24, 870, 0.55, 118)}</div>"
     + f"<div class='swapout' data-at='66.90'>{coin_bag(455, 870, 59.92, '3%', 160)}</div>"
     # groceries going into the cart, the pump's nozzle moving: under the window, above the caption
     + f"<div class='ab' style='left:250px;top:880px'>{ipop_svg(CART_FULL, 67.10)}"
       + "".join(f"<i class='drop' data-at='{67.25 + k * 0.16:.2f}' style='left:{58 + k * 30}px;top:{48 - k % 2 * 10}px;background:{c}'></i>"
                 for k, c in enumerate(("#3BE08A", "#ffd23f", "#ff7a59")))
       + "</div>"
     + f"<div class='ab' style='left:640px;top:880px'>{ipop_svg(PUMP, 68.26)}"
       "<svg class='fade' data-at='68.40' style='position:absolute;left:112px;top:30px' width='70' height='120' viewBox='0 0 70 120' fill='none' stroke='#fff' stroke-width='5' stroke-linecap='round'>"
       "<g class='nozzle'><path d='M20 10 C50 10 52 40 52 70 L52 96'/><path d='M44 96h18l-4 14h-10z' fill='#3BE08A' stroke='#3BE08A'/></g></svg></div>")
beat("every time you pay gas or groceries: 3%", 85.56, 96.36, "A",
     card(BCE, 110, 260, 380, -3, None, "glowb", None)
     + "<div class='ab' style='left:110px;right:110px;top:560px;display:flex;flex-direction:column;gap:14px'>"
     + "".join(f"<div class='buy' data-at='{t}'><div class='ic'>{ipop_svg(ICO[i], t)}</div><b>{l}</b><span class='fade' data-at='92.92' style='color:var(--acc);font-size:34px;font-weight:800'>+3%</span></div>"
               for t, i, l in ((89.14, "fuel", "Carburant"), (90.44, "cart", "Courses")))
     + "</div>")
beat("and no annual fee (americanexpress.com)", 96.36, 115.46, "G",
     card(BCE, 340, 380, 400, -3, None, "glowb", None)
     + "<div class='ab' style='left:0;right:0;top:700px;text-align:center'><div class='big0 fade' data-at='97.92'>$0</div>"
       "<div class='sub fade' data-at='99.28' style='font-size:34px;margin-top:10px'>No Annual Fee</div></div>")
beat("compared with Gold ($325) and Platinum ($895)", 115.46, 143.58, "B",
     chart_floor(120, 120, 330, 371)
     + "<div class='cmp' style='top:260px;height:640px;gap:50px'>"
     f"<div class='col'><div class='v' style='color:var(--acc)'>$0</div><div class='bar' style='height:8px;background:var(--acc)'></div><div class='base'></div><img src='{BCE}'><div class='l'>Blue Cash</div></div>"
     f"<div class='col' data-at='118.92' style='animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both'><div class='v fade' data-at='128.94' style='color:#ffd23f'>$325</div><div class='bar' data-at='128.94' style='height:130px;background:rgba(255,210,63,.6)'></div><div class='base'></div><img src='{GOLD}'><div class='l'>Gold</div></div>"
     f"<div class='col' data-at='121.96' style='position:relative;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both'><div class='v fade' data-at='136.27' style='color:var(--red)'>$895</div><div class='bar' data-at='136.27' style='height:360px;background:rgba(255,90,78,.6);box-shadow:0 0 30px rgba(255,90,78,.35)'></div><div class='base'></div><img src='{PLAT}'><div class='l'>Platinum</div><i class='ring' data-at='140.70'></i></div></div>")
beat("let's be serious: if you don't travel much", 143.58, 150.48, "C")
BED_BIG = BED.replace("width='120' height='120'", "width='210' height='210'")
beat("Gold and Platinum: points only, useful for travel", 150.48, 163.41, "G",
     "<div class='fam' style='top:300px'>"
     f"<div class='c'><img src='{GOLD}'><b>Gold</b></div><div class='c'><img src='{PLAT}'><b>Platinum</b></div></div>"
     + "<div class='bigic' data-at='154.30' style='left:230px;top:600px;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both'><i data-icon='coin'></i>cashback"
       "<i class='cut' data-at='154.56'></i></div>"
     + f"<div class='bigic' style='left:660px;top:600px'>{ipop_svg(STAR, 155.78)}points</div>"
     + f"<div class='swapout' data-at='161.95'>{plane_fx(330, 800, 160.96, 420)}</div>"
     + f"<div class='ab' style='left:440px;top:770px'>{ipop_svg(BED_BIG, 162.02)}</div>")
beat("don't travel (luggage, the plane flies off)? stay away, take the Blue", 163.41, 179.36, "A",
     "<div class='dim' data-at='167.63' style='position:absolute;inset:0'><div class='fam' style='top:260px;gap:20px'>"
     f"<div class='c' style='width:250px'><img src='{GOLD}' style='width:250px'></div><div class='c' style='width:250px'><img src='{PLAT}' style='width:250px'></div></div>"
     "</div>"
     + f"<div class='swapout' data-at='165.15'><img class='ab' data-at='164.50' src='{LUGGAGE_IMG}' style='left:475px;top:440px;height:230px;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both'></div>"
     + f"<div class='swapout' data-at='167.55'>{plane_fx(330, 470, 165.24, 420)}</div>"
     + x_mark(167.96, 480, 300, 110)
     + card(BCE, 360, 640, 360, -3, 169.75, "glowb", None)
     + "<div class='chk' data-at='170.20' style='left:660px;top:610px'><i data-icon='check' data-stroke='3'></i></div>")
beat("streaming credit: $84 Disney Streaming Credit (americanexpress.com)", 179.36, 196.69, "B",
     win(90, 260, 900, BURL,
         f"<div class='row'><img src='{AX}' style='height:40px'></div>"
         "<div class='h2' style='margin-top:12px;font-size:32px;color:var(--acc)'>$84 Disney Streaming Credit</div>"
         "<div class='sub fade' data-at='185.04' style='margin-top:10px;font-size:25px;color:#fff;line-height:1.38'>“get up to a $7 monthly statement credit after using your enrolled Blue Cash Everyday® Card for a subscription purchase, "
         "including a bundle subscription purchase, at DisneyPlus.com, Hulu.com, or Stream.ESPN.com U.S. websites.”</div>")
     + logos(800, 188.07, 76))
beat("they pay that service for you, every year (calendar)", 196.69, 214.75, "A",
     "<div class='flow g in' style='top:300px'><div class='lbl'>ton abonnement streaming</div><div class='end'><i data-icon='bank'></i></div>"
     "<div class='lane'><i style='animation-delay:0s'></i><i style='animation-delay:.4s'></i><i style='animation-delay:.8s'></i></div>"
     "<div class='end' style='color:var(--acc)'><i data-icon='user'></i></div><div class='amt'>+$7</div></div>"
     + logos(520, 196.90, 52, 0.12)
     + calendar(150, 640, 197.82)
     + "<div class='ab' style='left:400px;top:700px'>" + pill("jusqu'à $84 / an", "g", 209.20) + "</div>")
beat("best part: $200 after $2,000 in 6 months (americanexpress.com) + coins", 214.75, 265.34, "B",
     win(90, 260, 900, BURL,
         f"<div class='row'><img src='{AX}' style='height:40px'></div>"
         "<div class='sub' style='margin-top:12px;font-size:26px;color:#fff;line-height:1.38'>“As High As $200 Cash Back after you spend $2,000 in purchases on your new Card within the first 6 months of Card Membership.”</div>")
     + "<div class='ab' style='left:110px;top:540px'><div class='bonus' data-at='219.89'>+$200</div></div>"
     + "<div class='prog in' style='top:700px'><div class='trk'><div class='f' data-at='226.03' style='animation-duration:1.6s'></div></div>"
       "<div class='lab'><span>$0</span><span class='fade' data-at='253.48'>6 premiers mois</span><span>$2,000 dépensés</span></div></div>"
     + coins(390, 850, 219.95, (4, 6, 8), 0.06))
beat("if you can get it, take it", 265.34, 272.06, "A",
     card(BCE, 270, 270, 540, -3, None, "glowb", None)
     + "<div class='chk' data-at='270.36' style='left:800px;top:200px'><i data-icon='check' data-stroke='3'></i></div>")
beat("hope that helps", 272.06, 272.9, "C")

FACES = {"first, its look: the least flow in the family": (0.502, 0.528), "let's be serious: if you don't travel much": (0.486, 0.528),
         "hope that helps": (0.513, 0.528)}
for b in beats:
    if b["note"] in FACES:
        fx, fy = FACES[b["note"]]
        b["html"] = b["html"].replace("<i class='fmtC'></i>", f"<i class='fmtC' data-x='{fx}' data-y='{fy}'></i>")
CAPS = {"0.84": "y", "1.74": "y", "5.28": "y", "23.98": "y", "26.23": "y", "59.24": "g", "67.10": "g", "68.26": "g",
        "92.92": "g", "97.92": "g", "128.94": "r", "136.27": "r", "141.16": "r", "154.38": "r", "155.56": "y", "166.76": "r",
        "167.63": "r", "171.06": "g", "202.72": "g", "219.89": "g", "226.03": "y", "253.48": "y", "270.72": "g"}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.495' data-y='0.527' data-cz='1.5' data-fy='860'></i>")

edl = base_edl("v23_20261106_live_reel.mp4", 0.84, 273.0)
edl.update({
    "keep": [[0.84, 10.61], [11.20, 11.6], [14.40, 19.88], [21.81, 30.19], [40.28, 48.98], [54.13, 60.70], [61.84, 67.48],
             [68.10, 68.94], [85.56, 94.11], [96.36, 100.5], [115.46, 122.52], [124.53, 126.82], [127.17, 131.22],
             [133.26, 143.17], [143.58, 148.97], [150.48, 151.9], [153.75, 166.2], [167.5, 171.4], [179.36, 186.9], [188.07, 189.4],
             [191.15, 192.54], [196.69, 198.44], [199.81, 202.72], [205.97, 210.33], [214.75, 226.86], [251.88, 252.36], [253.15, 254.85],
             [265.34, 271.53], [272.06, 272.6]],
    "sfx": [
        {"at": 0.84, "file": "typing", "gain_db": -17}, {"at": 1.74, "file": RING, "gain_db": -26},
        {"at": 23.98, "file": "pop", "gain_db": -21}, {"at": 26.23, "file": "pop", "gain_db": -21}, {"at": 28.26, "file": "pop", "gain_db": -21},
        {"at": 29.55, "file": SHINE, "gain_db": -20}, {"at": 30.01, "file": PING, "gain_db": -23},
        {"at": 41.50, "file": BUBBLE, "gain_db": -27}, {"at": 41.78, "file": BUBBLE, "gain_db": -27}, {"at": 42.06, "file": BUBBLE, "gain_db": -27}, {"at": 42.34, "file": BUBBLE, "gain_db": -27}, {"at": 42.62, "file": BUBBLE, "gain_db": -27}, {"at": 42.90, "file": BUBBLE, "gain_db": -27}, {"at": 48.64, "file": BUBBLE, "gain_db": -28}, {"at": 48.94, "file": BUBBLE, "gain_db": -28}, {"at": 49.24, "file": BUBBLE, "gain_db": -28}, {"at": 49.54, "file": BUBBLE, "gain_db": -28}, 
        {"at": 56.24, "file": str(Path.home() / ".claude/skills/reel-sound/sfx/custom/text-click-2.wav"), "gain_db": -21},
        {"at": 59.24, "file": "tap", "gain_db": -21}, {"at": 59.62, "file": COINS, "gain_db": -23}, {"at": 67.10, "file": "pop", "gain_db": -21}, {"at": 68.26, "file": "tap2", "gain_db": -21},
        {"at": 89.14, "file": "tap", "gain_db": -21}, {"at": 90.44, "file": "tap2", "gain_db": -21}, {"at": 92.62, "file": COINS, "gain_db": -23},
        {"at": 97.92, "file": "tap", "gain_db": -20}, {"at": 128.94, "file": FILL, "gain_db": -22}, {"at": 136.27, "file": FILL, "gain_db": -21},
        {"at": 154.30, "file": "stop", "gain_db": -21}, {"at": 155.78, "file": "tap", "gain_db": -21}, {"at": 160.96, "file": "tap2", "gain_db": -21},
        {"at": 162.02, "file": "tap", "gain_db": -21}, {"at": 164.50, "file": "pop", "gain_db": -22}, {"at": 165.24, "file": "whoosh2", "gain_db": -21},
        {"at": 167.96, "file": "impact", "gain_db": -19}, {"at": 169.75, "file": "tone", "gain_db": -22},
        {"at": 185.04, "file": "tap", "gain_db": -21}, {"at": 188.07, "file": "pop", "gain_db": -22},
        {"at": 197.82, "file": "tap2", "gain_db": -21}, {"at": 202.42, "file": REGISTER, "gain_db": -24}, {"at": 209.20, "file": "tap", "gain_db": -21},
        {"at": 219.59, "file": REGISTER, "gain_db": -24}, {"at": 226.03, "file": FILL_LONG, "gain_db": -22}, {"at": 253.48, "file": "tap2", "gain_db": -21},
        {"at": 270.36, "file": "tone", "gain_db": -22},
    ],
    "css": CSS, "beats": beats,
})
# caption fixes (Nov 6): whisper's mishearings, checked against a second whisper pass on the rendered reel
FIX = [(2.96, "everyday"), (3.36, ""), (4.68, "la"), (5.28, "sous-cotée"), (5.34, ""), (56.238, "sous-cotée"), (56.39, ""),
       (18.424, "flow"), (30.013, "flow"), (43.883, "flow"), (45.78, "je sais"), (42.3, "carte"), (57.56, "déjà"),
       (116.149, ""), (116.3, ""), (118.34, "american"), (170.46, "american"), (119.644, ""), (119.86, ""),
       (121.96, "platinum"), (122.3, ""), (133.82, "platinum"), (134.32, ""), (151.28, "platinum"), (151.68, ""),
       (128.722, "a"), (135.691, "a"), (139.74, "donc"), (153.803, "n'offrent"), (161.64, "loues"), (169.1, "cartes"),
       (169.751, "prends-toi"), (169.94, ""), (218.5, "card")]
edl["fix"] = [{"at": a, "w": w} for a, w in FIX]
finish(edl, tail=0.35)
