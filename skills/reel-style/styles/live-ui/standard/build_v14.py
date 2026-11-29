"""v14: "3 cartes de crédit pour lesquelles appliquer si tu n'as jamais eu de carte de crédit" in live-ui (Nov 1 2026 recording).
Real lines read Nov 1 2026: chase.com Freedom Rise ($0 annual fee, 1.5% on all purchases, no intro APR: so his "0% de frais
annuels" take is used, not the "0% de taux d'intérêt" one); capitalone.com Savor ($0 fee, 0% intro APR 12 months, 3% grocery /
dining / entertainment / streaming, $200 after $500 in 3 months: his "Non, ça n'a pas 0%" correction is wrong, so it's cut, and
the "3 premiers mois" bonus take is used); discover.com it Cash Back (no annual fee, 5% each quarter when you activate, 1%,
Cashback Match, 0% intro APR 15 months, pre-approval doesn't impact your score). No music (his call Oct 31)."""
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v14_20261101_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())

FR, SV, DS = f"{A}/freedom-rise.png", f"{A}/savor.png", f"{A}/discover-it.png"
CH, C1, DL = f"{A}/chase-logo-white.svg", f"{A}/capital-one-logo-white.svg", f"{A}/discover-logo-white.png"
RISE = "creditcards.chase.com/cash-back-credit-cards/freedom/rise"
SAV = "capitalone.com/credit-cards/savor"
DSC = "discover.com/credit-cards/cash-back/it-card"

CSS += """
.pill{display:inline-flex;align-items:center;gap:14px;padding:18px 30px;border-radius:999px;font:700 44px var(--ui);
  background:#1e1e1e;border:1px solid var(--line);color:#fff;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.pill.g{background:rgba(59,224,138,.14);border-color:rgba(59,224,138,.55);color:var(--acc)}
.pill.r{background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff}
.pill.y{background:rgba(255,227,26,.12);border-color:rgba(255,227,26,.55);color:#ffe31a}
.qbar{background:repeating-linear-gradient(135deg,rgba(255,255,255,.08) 0 12px,rgba(255,255,255,.03) 12px 24px)!important;box-shadow:inset 0 0 0 2px rgba(255,255,255,.25)!important}
.spend{position:absolute;left:110px;width:860px}
.spend .top{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:14px}
.spend .top b{font:800 72px var(--ui);color:#fff}.spend .top span{font:600 28px 'JB';color:var(--grey)}
.spend .trk{height:48px;border-radius:14px;background:rgba(255,255,255,.08);overflow:hidden;position:relative}
.spend .f{position:absolute;left:0;top:0;bottom:0;border-radius:14px;background:var(--acc);box-shadow:0 0 22px rgba(59,224,138,.5);width:0}
.spend .f.a{animation:lu-s1 .5s cubic-bezier(.2,.8,.2,1) both}.spend .f.b{animation:lu-s2 .8s cubic-bezier(.2,.8,.2,1) both}
@keyframes lu-s1{to{width:20%}}@keyframes lu-s2{from{width:20%}to{width:100%}}
.swap{position:absolute;left:0;right:0;display:flex;justify-content:center;gap:50px}
.swap .s{width:380px;text-align:center}.swap .s img{width:380px;border-radius:20px;display:block;box-shadow:0 24px 60px rgba(0,0,0,.55)}
.swap .s .rk{font:900 90px var(--sans);margin-bottom:14px}
.swap .s.no{filter:grayscale(.5) brightness(.55)}
.cmp .l{height:40px}
"""


def pill(text, kind, t, icon=None):
    ic = f"<i data-icon='{icon}' style='font-size:44px;line-height:0'></i>" if icon else ""
    return f"<div class='pill {kind}' data-at='{t}'>{ic}{text}</div>"


def bonus200(t200, t500, t3m, line, url, top=270):
    return (win(90, top, 900, url, f"<div class='sub' style='font-size:26px;color:#fff;line-height:1.38'>“{line}”</div>")
            + f"<div class='ab' style='left:110px;top:{top + 300}px'><div class='bonus' data-at='{t200}'>+$200</div></div>"
            + f"<div class='prog in' style='top:{top + 460}px'><div class='trk'><div class='f' data-at='{t500}'></div></div>"
            f"<div class='lab'><span>$0</span><span class='fade' data-at='{t3m}'>3 premiers mois</span><span>$500 dépensés</span></div></div>")


CARD_TRAY = [FR, SV, DS]
REV = [21.10, 115.63, 246.58]
HOOK = "PREMIÈRE CARTE DE CRÉDIT ?"
HW = 240
HFROM = [(540 - 1.5 * HW - 30 + k * (HW + 30), 630, HW, (-6, 0, 6)[k]) for k in range(3)]
NFX, DPL = f"{A}/netflix.svg", f"{A}/disneyplus.svg"
CSS += """
.months{position:absolute;left:110px;right:110px;display:flex;gap:10px}
.months i{flex:1;height:64px;border-radius:12px;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12);position:relative;overflow:hidden}
.months i b{position:absolute;inset:0;background:var(--acc);box-shadow:0 0 16px rgba(59,224,138,.6);transform-origin:bottom;animation:lu-up .35s cubic-bezier(.2,.8,.2,1) both}
.months i span{position:absolute;left:0;right:0;bottom:-34px;text-align:center;font:600 18px 'JB';color:var(--grey)}
.mlab{position:absolute;left:0;right:0;text-align:center;font:800 40px var(--ui);color:var(--acc)}
.xfer{position:absolute;left:110px;right:110px;height:200px}
.xfer .gc{transform:scale(.6);transform-origin:left top}
.xfer .debt{position:absolute;left:40px;top:150px;padding:12px 22px;border-radius:14px;background:#ffe31a;color:#111;font:800 28px var(--ui);
  box-shadow:0 0 26px rgba(255,227,26,.4);animation:lu-mvx 1.1s cubic-bezier(.5,0,.2,1) both}
@keyframes lu-mvx{from{transform:translateX(0)}to{transform:translateX(560px)}}
"""

beat("hook: 3 best cards to start your credit history like a pro", 0.14, 19.46, "A",
     hook(HOOK, "[VOICI MON TOP 3 !]")
     + "".join(card(CARD_TRAY[k], x, y, w, r, 0.46, "", "?", "q", mystery=True) for k, (x, y, w, r) in enumerate(HFROM)))
# ---- #3 Chase Freedom Rise ----
beat("#3 Chase Freedom Rise", 19.46, 22.65, "A",
     rank_head(3, CH, "Freedom Rise®", 260, 220) + card(FR, 290, 470, 500, -3, 21.10, "", None))
beat("$0 annual fee (chase.com)", 22.65, 76.77, "B",
     win(90, 270, 900, RISE, f"<div class='row' style='justify-content:space-between'><img src='{CH}' style='height:34px'>"
         f"<img src='{FR}' style='width:150px;border-radius:9px'></div><div class='h2' style='margin-top:12px;font-size:30px'>Chase Freedom Rise®</div>"
         "<div class='sub' style='margin-top:6px;font-size:24px'>Best for: New to Credit and Students</div>")
     + "<div class='ab' style='left:0;right:0;top:640px;text-align:center'><div class='big0 fade' data-at='22.98'>$0</div>"
       "<div class='sub fade' data-at='24.48' style='font-size:34px;margin-top:10px'>Annual Fee</div></div>")
beat("1.5% cash back on all purchases (chase.com) + a statement", 76.77, 83.58, "A",
     card(FR, 110, 270, 300, -3, None, "", None)
     + statement(450, 255, 520, [("cart", "Courses", "", "+1.5%", 81.15), ("fuel", "Essence", "", "+1.5%", 81.40), ("fork", "Resto", "", "+1.5%", 81.56)])
     + chips(560, [("1.5%", "cash back on all purchases", "Chase Freedom Rise®", 77.62)])
     + coin_bag(470, 700, 79.86, "", 120))
beat("not bad, but the cash back isn't that great: third", 83.58, 95.39, "G",
     chart_floor(130, 130, 380, 484)
     + "<div class='cmp' style='top:360px;height:560px'>"
     "<div class='col'><div class='v' style='color:#fff'>1.5%</div><div class='bar' data-at='84.62' style='height:150px;background:rgba(255,255,255,.35)'></div><div class='l'>Freedom Rise</div></div>"
     "<div class='col'><div class='v' style='color:rgba(255,255,255,.5)'>?</div><div class='bar qbar' data-at='88.48' style='height:300px'></div><div class='l'>#2</div></div>"
     "<div class='col'><div class='v' style='color:rgba(255,255,255,.5)'>?</div><div class='bar qbar' data-at='88.70' style='height:400px'></div><div class='l'>#1</div></div></div>")
beat("still a great first card", 95.39, 113.15, "C")
# ---- #2 Capital One Savor ----
beat("#2 Capital One Savor", 113.15, 117.35, "A",
     rank_head(2, C1, "Savor", 260) + card(SV, 290, 470, 500, -3, 115.63, "", None))
beat("this one (he shows it); could have been first", 117.35, 124.45, "C")
beat("$0 fee, 0% intro APR 12 months (capitalone.com) + 12 months lighting up", 124.45, 152.32, "B",
     win(90, 260, 900, SAV, f"<div class='row' style='justify-content:space-between'><img class='logo' src='{C1}' style='height:44px'>"
         f"<img src='{SV}' style='width:150px;border-radius:9px'></div><div class='h2' style='margin-top:12px;font-size:30px'>Savor</div>"
         "<div class='earn' data-at='126.24' style='animation:lu-glow .4s ease both'><div class='x5'>$0</div><div><b>annual fee</b><span>Capital One Savor</span></div></div>"
         "<div class='earn' data-at='127.86' style='animation:lu-glow .4s ease both'><div class='x5'>0%</div><div><b>intro APR for 12 months</b>"
         "<span>on purchases and balance transfers; 18.74% - 28.74% variable APR after that</span></div></div>")
     + "<div class='mlab fade' data-at='131.23' style='top:905px;font-size:30px'>0 % d'intérêt, 12 mois</div><div class='months in' data-at='131.23' style='top:955px'>"
     + "".join(f"<i><b data-at='{131.5 + k * 0.17:.2f}'></b><span>{m[:3]}</span></i>" for k, m in enumerate(MONTHS))
     + "</div>")
beat("3% dining, groceries, streaming (capitalone.com)", 152.32, 164.91, "G",
     win(90, 270, 900, SAV, f"<div class='row'><img class='logo' src='{C1}' style='height:44px'></div>"
         "<div class='sub' style='margin-top:14px;font-size:26px;color:#fff;line-height:1.38'>“Earn unlimited 3% cash back at grocery stores, on dining, entertainment and popular streaming services, plus 1% cash back on all other purchases.”</div>")
     + f"<div class='swapout' data-at='156.05'>{coin_bag(460, 640, 152.88, '3%', 160)}</div>"
     + "<div class='ab' style='left:110px;right:110px;top:640px;display:flex;flex-direction:column;gap:14px'>"
     + "".join(f"<div class='buy' data-at='{t}'><div class='ic'>{ipop_svg(ICO[i], t)}</div><b>{l}</b>{x}<span style='color:var(--acc);font-size:30px;font-weight:800'>3%</span></div>"
               for t, i, l, x in ((156.30, "fork", "Restos", ""), (158.38, "cart", "Courses", ""),
                                  (161.82, "burger", "Streaming",
                                   f"<img class='fade' data-at='162.46' src='{NFX}' style='height:34px;margin-left:22px'>"
                                   f"<img class='fade' data-at='163.41' src='{DPL}' style='height:44px;margin-left:18px;filter:brightness(0) invert(1)'>")))
     + "</div>")
beat("3% where we spend the most (coins), a big thumbs up, every time you eat out", 164.91, 188.47, "A",
     card(SV, 110, 260, 320, -3, None, "", None)
     + f"<div class='swapout' data-at='171.05'>{coin_bag(640, 255, 165.18, '3%', 190)}</div>"
     + thumbs_up(660, 250, 171.26, 220)
     + "<div class='ab' style='left:110px;right:110px;top:560px'><div class='buy' data-at='174.72'><div class='ic'>" + ipop_svg(ICO["fork"], 174.72) + "</div><b>Resto</b>"
       "<span class='fade' data-at='177.82' style='color:var(--acc);font-size:34px;font-weight:800'>+3%</span></div></div>"
     + coin_bag(470, 690, 177.82, "", 120))
beat("$200 after $500 in 3 months (capitalone.com) + coins", 188.47, 217.91, "B",
     bonus200(192.10, 195.46, 198.93, "Earn a one-time $200 cash bonus once you spend $500 on purchases within the first 3 months from account opening.", SAV)
     + coins(390, 860, 192.2, (4, 6, 8), 0.06))
beat("$500: you go out, you breathe, $100 gone (wallet to terminal)", 217.91, 242.37, "A",
     "<div class='spend' style='top:300px'><div class='top'><b class='fade' data-at='217.91'>$500</b><span>à dépenser</span></div>"
     "<div class='trk'><div class='f a' data-at='220.28'></div><div class='f b' data-at='223.28'></div></div>"
     "<div class='lab' style='display:flex;justify-content:space-between;margin-top:12px;font:600 26px JB;color:var(--grey)'>"
     "<span class='fade' data-at='220.28' style='color:var(--acc)'>$100 en une sortie</span><span>$500</span></div></div>"
     + spend_fx(110, 560, 219.12, (219.30, 219.75, 220.28, 223.28, 223.6, 223.9)))
# ---- #1 Discover it Cash Back ----
beat("#1 Discover it Cash Back: the reveal", 242.37, 253.67, "G",
     "<div class='rkb in' style='left:110px;top:300px'>#1<small>DISCOVER</small></div>"
     + f"<img class='ab fade' data-at='246.58' src='{DL}' style='left:560px;top:320px;width:400px'>"
     + "<div class='flip' style='left:270px;top:480px;width:540px;height:339px'><div class='inner' data-at='246.58'>"
     f"<div class='face'><img src='{DS}' style='filter:brightness(0)'><div class='myst'>?</div></div>"
     f"<div class='face back glowc'><img src='{DS}'></div></div></div>"
     + "<div class='ab fade' data-at='247.59' style='left:0;right:0;top:860px;text-align:center;font:700 34px var(--ui)'>Discover it® Cash Back</div>")
beat("first instead of the Savor", 253.67, 259.72, "A",
     "<div class='swap' style='top:290px'>"
     f"<div class='s in'><div class='rk' style='color:var(--acc)'>#1</div><img class='glowc' src='{DS}'></div>"
     f"<div class='s no fade' data-at='255.62'><div class='rk' style='color:#fff'>#2</div><img src='{SV}'></div></div>")
_late = (3, 9, 14)
_cells = "".join(f"<i data-at='{260.68 + k * 0.035:.2f}'>{PERSON}<b data-at='{(268.70 if k in _late else 261.68) + k * 0.03:.2f}'>{PERSON}</b></i>" for k in range(18))
beat("high approval: most people light up green, even weak credit (discover.com)", 259.72, 273.10, "B",
     win(90, 270, 900, DSC, f"<div class='row'><img src='{DL}' style='height:30px'></div>"
         "<div class='h2' style='margin-top:14px;font-size:32px'>See if You’re Pre-Approved</div>"
         "<div class='sub' style='margin-top:10px;font-size:26px;color:#fff;line-height:1.38'>“Find out which credit cards you may qualify for with our online credit card pre-approval tool - "
         "<b style='color:var(--acc)'>checking doesn’t impact your credit score.</b>”</div>")
     + f"<div class='crowd' style='left:150px;top:660px'>{_cells}</div>")
beat("chances at every credit level: my best card for beginners", 273.10, 283.01, "C")
beat("$0 fee, 1%, 5% each quarter (discover.com) + coins", 283.01, 302.95, "B",
     win(90, 260, 900, DSC, f"<div class='row' style='justify-content:space-between'><img src='{DL}' style='height:30px'><img src='{DS}' style='width:150px;border-radius:9px'></div>"
         "<div class='earn' data-at='283.72' style='animation:lu-glow .4s ease both'><div class='x5'>$0</div><div><b>No annual fee</b><span>Discover it® Cash Back</span></div></div>"
         "<div class='earn' data-at='289.78' style='animation:lu-glow .4s ease both'><div class='x5'>1%</div><div><b>All other purchases</b><span>Plus, earn 1% cash back on all other purchases.</span></div></div>"
         "<div class='earn' data-at='293.34' style='animation:lu-glow .4s ease both'><div class='x5'>5%</div><div><b>Everyday purchases, each quarter</b><span>at different places you shop each quarter, up to the quarterly maximum when you activate</span></div>"
         "<div class='btn' id='act' style='margin-left:auto;height:60px;min-width:180px;padding:0 20px;font-size:24px;flex:none'>Activate"
         "<div class='ok' data-at='296.5'><i data-icon='check' data-stroke='3'></i>Activé</div></div></div>")
     + cursor(295.6, 900, 1150, "#act", click=296.4))
beat("Cashback Match: $100 becomes $200 (discover.com)", 302.95, 318.52, "G",
     win(90, 300, 900, DSC, f"<div class='row'><img src='{DL}' style='height:30px'></div>"
         "<div class='h2' style='margin-top:14px;font-size:34px;color:var(--acc)'>Unlimited Cashback Match</div>"
         "<div class='sub' style='margin-top:8px;font-size:24px'>an unlimited dollar-for-dollar match of all the cash back you earn at the end of your first year</div>")
     + "<div class='stack' style='left:200px;top:640px'>" + "".join(f"<div class='c' data-at='{309.36 + k * 0.12:.2f}'></div>" for k in range(4)) + "<b style='color:var(--acc)'>100$</b></div>"
     + "<div class='ab fade' data-at='311.70' style='left:500px;top:700px;font:900 90px var(--sans);color:#fff'>+</div>"
     + "<div class='stack' style='left:640px;top:640px'>" + "".join(f"<div class='c m' data-at='{312.06 + k * 0.12:.2f}'></div>" for k in range(4)) + "<b style='color:#ffd23f'>100$</b></div>"
     + "<div class='ab' style='left:0;right:0;top:1000px;text-align:center'><div class='bonus' data-at='303.82'>×2<span class='tot' data-at='313.54'>= 200$</span></div></div>")
beat("0% intro APR 15 months, great for a balance transfer (debt moving over)", 318.52, 333.47, "A",
     win(90, 250, 900, DSC, f"<div class='row'><img src='{DL}' style='height:30px'></div>"
         "<div class='earn' data-at='319.64' style='animation:lu-glow .4s ease both'><div class='x5'>0%</div><div><b>intro APR for 15 months</b>"
         "<span>on purchases and balance transfers; 18.74% to 28.74% variable APR after that</span></div></div>")
     + "<div class='xfer fade' data-at='325.64' style='top:665px'>"
       "<div class='gc cr' style='left:0;top:0;position:absolute'><div class='nm'>CRÉDIT</div><div class='chip'></div><div class='num'>•••• ••••</div></div>"
       f"<div class='ab' style='left:350px;top:30px;font:900 70px var(--sans);color:var(--acc)'>→</div>"
       f"<img src='{DS}' style='position:absolute;left:520px;top:0;width:240px;border-radius:14px'>"
       "<div class='debt' data-at='327.00'>ta dette</div></div>")
beat("hope that helps", 333.47, 334.4, "C")

FACES = {"still a great first card": (0.564, 0.535), "this one (he shows it); could have been first": (0.557, 0.532),
         "chances at every credit level: my best card for beginners": (0.566, 0.507), "hope that helps": (0.533, 0.505)}
for b in beats:
    if b["note"] in FACES:
        fx, fy = FACES[b["note"]]
        b["html"] = b["html"].replace("<i class='fmtC'></i>", f"<i class='fmtC' data-x='{fx}' data-y='{fy}'></i>")
CAPS = {"0.14": "y", "2.46": "r", "21.10": "y", "22.98": "g", "77.62": "g", "89.61": "r", "96.28": "g", "115.63": "y",
        "119.38": "y", "126.24": "g", "127.86": "g", "152.88": "g", "171.50": "g", "177.82": "g", "192.10": "g",
        "221.80": "g", "244.80": "y", "246.58": "y", "260.86": "g", "279.30": "g", "283.72": "g", "293.34": "g",
        "303.82": "g", "313.54": "g", "319.64": "g", "329.78": "g"}
TRAY = {"w": 130, "gap": 28, "cards": [{"img": CARD_TRAY[k], "at": REV[k], "tag": n, "from": HFROM[k]}
                                       for k, n in enumerate(("Freedom Rise", "Savor", "Discover it"))]}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.562' data-y='0.528'></i>"
                     "<i id='lu-tray' data-cfg='" + json.dumps(TRAY).replace("'", "&#39;") + "'></i>")

edl = base_edl("v14_20261101_live_reel.mp4", 0.14, 334.5)
edl.update({
    "keep": [[0.14, 4.72], [10.56, 11.1], [19.46, 25.0], [76.77, 91.44], [95.39, 99.52], [113.15, 117.9], [118.70, 123.9],
             [124.45, 134.04], [152.32, 180.45], [188.47, 199.86], [217.91, 224.6], [240.77, 243.54], [246.58, 247.9],
             [253.67, 263.56], [264.18, 270.89], [273.10, 280.44], [283.01, 286.08], [289.78, 297.48], [302.95, 316.12],
             [318.52, 330.77], [333.47, 334.1]],
    "fix": [{"at": 116.54, "w": "Savor."}, {"at": 125.62, "w": "Savor"}, {"at": 177.32, "w": "Savor,"}, {"at": 256.74, "w": "Savor"},
            {"at": 247.22, "w": "it"}, {"at": 247.59, "w": "Cash Back."}, {"at": 82.40, "w": "la"}],
    "sfx": [
        {"at": 0.14, "file": "typing", "gain_db": -17}, {"at": 0.46, "file": RING, "gain_db": -26},
        {"at": 21.10, "file": "pop", "gain_db": -19}, {"at": 22.98, "file": "tap", "gain_db": -20},
        {"at": 77.62, "file": "tap", "gain_db": -20}, {"at": 79.56, "file": COINS, "gain_db": -23},
        {"at": 81.15, "file": "tap", "gain_db": -22}, {"at": 81.40, "file": "tap2", "gain_db": -22}, {"at": 81.56, "file": "tap", "gain_db": -22},
        {"at": 84.62, "file": FILL, "gain_db": -22}, {"at": 88.48, "file": FILL, "gain_db": -23},
        {"at": 115.63, "file": "pop", "gain_db": -19}, {"at": 126.24, "file": "tap", "gain_db": -21}, {"at": 127.86, "file": "tap2", "gain_db": -21},
        {"at": 131.5, "file": FILL_LONG, "gain_db": -23},
        {"at": 152.58, "file": COINS, "gain_db": -23},
        {"at": 156.30, "file": "tap", "gain_db": -21}, {"at": 158.38, "file": "tap2", "gain_db": -21}, {"at": 161.82, "file": "tap", "gain_db": -21},
        {"at": 162.46, "file": "pop", "gain_db": -23}, {"at": 163.41, "file": "pop", "gain_db": -23},
        {"at": 164.88, "file": COINS, "gain_db": -23}, {"at": 171.26, "file": "tone", "gain_db": -22},
        {"at": 174.72, "file": "tap", "gain_db": -22}, {"at": 177.52, "file": COINS, "gain_db": -23},
        {"at": 191.80, "file": REGISTER, "gain_db": -24}, {"at": 195.46, "file": FILL, "gain_db": -22},
        {"at": 219.30, "file": "whoosh2", "gain_db": -23}, {"at": 220.28, "file": FILL, "gain_db": -22}, {"at": 223.28, "file": FILL, "gain_db": -22},
        {"at": 246.58, "file": "whoosh2", "gain_db": -20}, {"at": 255.62, "file": "tap", "gain_db": -21},
        {"at": 260.68, "file": "tap", "gain_db": -22}, {"at": 261.68, "file": "tone", "gain_db": -21}, {"at": 268.70, "file": "tap2", "gain_db": -22},
        {"at": 283.72, "file": "tap", "gain_db": -21}, {"at": 290.10, "file": COINS, "gain_db": -23},
        {"at": 293.84, "file": COINS, "gain_db": -23}, {"at": 296.4, "file": "click", "gain_db": -18},
        {"at": 304.30, "file": "tap", "gain_db": -22}, {"at": 309.46, "file": COINS, "gain_db": -23}, {"at": 312.06, "file": "tap2", "gain_db": -21},
        {"at": 313.24, "file": REGISTER, "gain_db": -24},
        {"at": 319.64, "file": "tap", "gain_db": -21}, {"at": 327.00, "file": "whoosh2", "gain_db": -22},
    ],
    "css": CSS, "beats": beats,
})
finish(edl)
