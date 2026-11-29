"""v11: "La pire carte de crédit aux USA" (v1's recording, take 2) in live-ui. His pick (Oct 31): the card on screen is the
Credit One Platinum Visa for Rebuilding Credit ($75 first year then $99, 1%, 29.99% APR), read on creditonebank.com Oct 31 2026;
the market line is Capital One Quicksilver (1.5% on every purchase, $0 annual fee), capitalone.com the same day.
No music: his voice and effects only (his call Oct 31)."""
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v11_20261031_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())

CO, CO_LOGO, QSV = f"{A}/credit-one-platinum.png", f"{A}/credit-one-logo-white.svg", f"{A}/quicksilver.png"
COURL = "creditonebank.com/credit-cards/platinum-visa-for-rebuilding-credit"

CSS += """
.red0{font:900 170px var(--ui);letter-spacing:-.05em;color:var(--red);text-shadow:0 0 40px rgba(255,90,78,.45);line-height:1}
.nope{position:relative;display:flex;align-items:center;gap:24px;padding:24px 28px;border-radius:22px;background:#1e1e1e;border:1px solid var(--line);
  animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.nope .ic{width:84px;height:84px;border-radius:20px;background:rgba(255,255,255,.07);display:flex;align-items:center;justify-content:center;flex:none}
.nope .ic svg{width:48px;height:48px}
.nope b{position:relative;font:700 44px var(--ui)}
.nope .no{margin-left:auto;font:700 28px var(--ui);color:var(--red);text-align:right;width:190px;line-height:1.15;opacity:0;animation:lu-noin .3s ease both}
@keyframes lu-noin{to{opacity:1}}
.nope b .cut{left:-6px;right:-6px}
.cmp .col{width:280px}
.cmp .bar{width:220px}
"""
ICO2 = {
    "headset": "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='M4 14v-2a8 8 0 0 1 16 0v2'/><rect x='3' y='14' width='4' height='6' rx='1.5'/><rect x='17' y='14' width='4' height='6' rx='1.5'/><path d='M19 20c0 1.5-2 2-5 2'/></svg>",
    "user": "<svg viewBox='0 0 24 24' width='50' height='50' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='8' r='4'/><path d='M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7'/></svg>",
    "bank": "<svg viewBox='0 0 24 24' width='50' height='50' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='M3 9.5 12 4l9 5.5M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20.5h18'/></svg>",
    "phone": "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><rect x='6' y='2.5' width='12' height='19' rx='3'/><path d='M10.5 18.5h3'/></svg>",
}


def nope(icon, label, t_in, t_no):
    return (f"<div class='nope' data-at='{t_in}'><div class='ic'>{ICO2[icon]}</div><b>{label}<i class='cut' data-at='{t_no}'></i></b>"
            f"<span class='no' data-at='{t_no}'>ne vaut pas la peine</span></div>")


HOOK = "LA PIRE CARTE DE CRÉDIT"
# ---- hook: typed title, the real card lands on "Platinum" ----
beat("hook: the worst credit card in the US (Credit One Platinum)", 75.99, 83.25, "A",
     f"<div class='lu-hook'><div class='t'>{hook_letters(HOOK)}</div><div class='sub y'>[ Credit One Platinum ]</div></div>"
     + card(CO, 330, 660, 420, -4, 76.66, "", "Credit One", "q"))
# ---- $99 a year ----
beat("$75 first year, then $99 (creditonebank.com)", 83.25, 89.57, "B",
     win(90, 270, 900, COURL,
         f"<div class='row' style='justify-content:space-between'><img class='logo' src='{CO_LOGO}' style='height:40px'><img src='{CO}' style='width:150px;border-radius:9px'></div>"
         "<div class='h2' style='margin-top:12px;font-size:28px'>Platinum Visa® for Rebuilding Credit</div>"
         "<div class='sub' style='margin-top:14px;font-size:24px'>Annual Fee†</div>"
         "<div class='earn' data-at='83.30' style='animation:lu-glow .4s ease both'><div class='x5' style='color:var(--red)'>$99</div>"
         "<div><b>$75 first year, then $99 annually</b><span>(billed at $8.25 per month)</span></div></div>")
     + "<div class='ab fade' data-at='85.60' style='left:0;top:0'><div class='flow r' style='top:800px'><div class='lbl'>tu paies juste pour l'avoir</div>"
       "<div class='end'><i data-icon='bank'></i></div><div class='lane'><i style='animation-delay:0s'></i><i style='animation-delay:.4s'></i>"
       "<i style='animation-delay:.8s'></i></div><div class='end'><i data-icon='user'></i></div><div class='amt'>−$99</div></div></div>")
# ---- only 1% ----
beat("only 1% cash back (creditonebank.com)", 89.57, 96.02, "A",
     card(CO, 110, 270, 380, -3, None, "", None)
     + "<div class='ab fade' data-at='90.12' style='left:560px;top:330px'><div class='fee0' style='background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff'>cashback pas intéressant</div></div>"
     + chips(600, [("1%", "Cash Back Rewards on Eligible Purchases†", "gas, groceries, phone, internet, cable", 92.44)]).replace("<b>1%</b>", "<b style='color:var(--red);text-shadow:0 0 18px rgba(255,90,78,.45)'>1%</b>"))
# ---- what the market offers ----
beat("vs the market: Quicksilver 1.5%, $0 fee (capitalone.com)", 96.02, 99.67, "G",
     "<div class='cmp' style='top:330px;height:560px;gap:90px'>"
     f"<div class='col'><img src='{CO}' style='width:260px;border-radius:14px'><div class='v' style='color:var(--red)'>1%</div>"
     "<div class='bar' data-at='96.40' style='height:190px;background:rgba(255,90,78,.55);box-shadow:0 0 30px rgba(255,90,78,.35)'></div><div class='l'>Credit One<br>$99 / an</div></div>"
     f"<div class='col'><img src='{QSV}' style='width:260px;border-radius:14px'><div class='v' style='color:var(--acc)'>1.5%</div>"
     "<div class='bar' data-at='98.41' style='height:300px;background:var(--acc);box-shadow:0 0 30px rgba(59,224,138,.5)'></div><div class='l'>Quicksilver<br>$0 / an</div></div></div>")
# ---- astronomical APR ----
beat("29.99% APR (creditonebank.com)", 99.67, 104.16, "B",
     win(90, 270, 900, COURL,
         f"<div class='row'><img class='logo' src='{CO_LOGO}' style='height:40px'></div>"
         "<div class='sub' style='margin-top:14px;font-size:24px'>APR†</div>"
         "<div class='h2' style='margin-top:6px;font-size:34px'>29.99% (variable rate)</div>")
     + "<div class='ab' style='left:0;right:0;top:640px;text-align:center'><div class='red0 fade' data-at='101.59'>29.99%</div>"
       "<div class='sub fade' data-at='102.89' style='font-size:34px;margin-top:12px;color:#fff'>d'intérêt par an</div></div>")
# ---- service and app ----
beat("customer service and app: not worth it", 104.16, 110.16, "G",
     "<div class='ab' style='left:110px;right:110px;top:460px;display:flex;flex-direction:column;gap:26px'>"
     + nope("headset", "Service client", 104.62, 107.34) + nope("phone", "Application", 107.50, 109.22) + "</div>")
# ---- him ----
beat("is there anything worth it there?", 110.16, 115.55, "C")
# ---- avoid it ----
beat("avoid this card", 115.55, 118.41, "A",
     f"<div class='dim' data-at='116.57' style='position:absolute;inset:0'>{card(CO, 240, 330, 600, 0, None, '')}</div>"
     + x_mark(116.57, 480, 470)
     + "<div class='ab' style='left:0;right:0;top:780px;text-align:center'><div class='fee0' data-at='116.98' style='background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff'>à éviter</div></div>")
beat("hope that helps", 118.41, 119.2, "C")

FACES = {"is there anything worth it there?": (0.540, 0.527), "hope that helps": (0.545, 0.523)}
for b in beats:
    if b["note"] in FACES:
        fx, fy = FACES[b["note"]]
        b["html"] = b["html"].replace("<i class='fmtC'></i>", f"<i class='fmtC' data-x='{fx}' data-y='{fy}'></i>")
CAPS = {"75.99": "y", "76.66": "y", "78.24": "r", "83.25": "r", "85.60": "r", "90.12": "r", "92.44": "r",
        "97.08": "r", "98.98": "g", "101.59": "r", "103.26": "r", "107.08": "r", "108.90": "r", "116.57": "r"}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.540' data-y='0.527'></i>")

edl = base_edl("v11_20261031_live_reel.mp4", 75.99, 119.5)
edl.update({
    "keep": [[75.99, 104.62], [106.36, 112.44], [113.08, 114.32], [115.55, 118.86]],
    "fix": [{"at": 75.99, "w": "Credit"}, {"at": 76.66, "w": "Platinum,"}, {"at": 77.2, "w": ""},
            {"at": 81.6, "w": "aux"}, {"at": 81.84, "w": "States."}],
    "sfx": [
        {"at": 75.99, "file": "typing", "gain_db": -17}, {"at": 76.66, "file": RING, "gain_db": -26},
        {"at": 83.30, "file": "tap", "gain_db": -21}, {"at": 85.60, "file": "tone", "gain_db": -22},
        {"at": 90.12, "file": "tap2", "gain_db": -21}, {"at": 92.44, "file": "tap", "gain_db": -21},
        {"at": 96.40, "file": "tap", "gain_db": -21}, {"at": 98.41, "file": "tap2", "gain_db": -20},
        {"at": 101.59, "file": "stop", "gain_db": -20},
        {"at": 104.62, "file": "tap", "gain_db": -21}, {"at": 107.34, "file": "stop", "gain_db": -21},
        {"at": 107.50, "file": "tap2", "gain_db": -21}, {"at": 109.22, "file": "stop", "gain_db": -21},
        {"at": 116.57, "file": "impact", "gain_db": -18},
    ],
    "css": CSS, "beats": beats,
})
finish(edl)
