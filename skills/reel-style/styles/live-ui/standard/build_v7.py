"""v7: "les 3 cartes de crédit à éviter" in live-ui (his default). Amex Gold, Amex Platinum, Credit One Platinum
(Visa for Rebuilding Credit). Real card art, logos and their pages (read Oct 28-29 2026)."""
import json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v7_20261029_live_reel"
A = (WD / "assets").as_uri()
GOLD, PLAT, CO = f"{A}/amex-gold.png", f"{A}/amex-platinum.png", f"{A}/credit-one-platinum.png"
AMEX_LOGO, CO_LOGO = f"{A}/amex-logo-white.svg", f"{A}/credit-one-logo-white.svg"
RING = str(Path.home() / ".claude/skills/reel-style/styles/live-ui/assets/ring-short.wav")

# page-specific bits the pack doesn't have
CSS = """
/* him only, bright background: white like the whole video, with a barely-there shadow (his call, Oct 29) */
body:has(.beat[style*="display: block"] .fmtC) #cap.mono .w{color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.38),0 0 9px rgba(0,0,0,.22)}
.rk{position:absolute;left:110px;width:860px;display:flex;align-items:center;gap:30px;padding:18px 26px;border-radius:22px;
  background:#1f1f1f;border:1px solid var(--line)}
.rk .n{font-family:var(--sans);font-weight:900;font-size:58px;width:96px;color:#fff}
.rk img{width:190px;border-radius:12px;display:block}
.rk .nm{font-weight:700;font-size:36px}.rk .nm span{display:block;font-weight:500;font-size:24px;color:var(--grey);margin-top:4px}
.rk .q{width:190px;height:120px;border-radius:12px;background:repeating-linear-gradient(135deg,#2c2c2c 0 14px,#262626 14px 28px);
  display:flex;align-items:center;justify-content:center;font:900 64px var(--sans);color:rgba(255,255,255,.45)}
.rk.hot{border-color:rgba(255,90,78,.7);box-shadow:0 0 34px rgba(255,90,78,.25)}
.mine{position:absolute;right:26px;top:-18px;background:var(--red);color:#fff;font:800 22px var(--ui);padding:6px 14px;border-radius:999px;
  animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.shine{position:absolute;inset:0;border-radius:22px;overflow:hidden;pointer-events:none}
.shine::after{content:'';position:absolute;top:-20%;bottom:-20%;width:34%;left:-40%;transform:skewX(-18deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);animation:shine 1.1s ease-in-out both;animation-delay:inherit}
@keyframes shine{to{left:120%}}
.fee{display:flex;align-items:baseline;gap:16px;margin-top:22px;padding:22px 26px;border:1px solid var(--line);border-radius:20px}
.fee b{font-weight:800;font-size:76px;letter-spacing:-.03em}.fee span{font-size:28px;color:var(--grey)}
.ppl{position:absolute;left:150px;width:780px;display:flex;flex-wrap:wrap;gap:22px;justify-content:center}
.ppl i{font-size:92px;color:rgba(255,255,255,.28)}
.ppl i.on{animation:lu-pplon .35s ease both}@keyframes lu-pplon{to{color:var(--acc);filter:drop-shadow(0 0 14px rgba(59,224,138,.5))}}
.spin{width:84px;height:84px;border-radius:50%;border:8px solid rgba(255,255,255,.12);border-top-color:#fff;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.tag.co{background:#0a5ec0;color:#fff}
.myst{position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 2px rgba(255,255,255,.38);display:flex;align-items:center;justify-content:center;font:900 64px var(--sans);color:rgba(255,255,255,.55)}
.tag.q{background:#2a2a2a;color:rgba(255,255,255,.8);box-shadow:0 0 0 1px rgba(255,255,255,.3)}
.pill2{display:inline-flex;align-items:center;gap:12px;padding:12px 22px;border-radius:999px;background:rgba(59,224,138,.14);
  border:1px solid rgba(59,224,138,.5);color:var(--acc);font:700 28px var(--ui)}
"""

ARROW = ("<svg width='40' height='58' viewBox='0 0 17 25'><path d='M1 1 V20.5 L5.6 16.2 L8.7 23.4 L11.6 22.2 L8.6 15.1 L14.7 15.1 Z' "
         "fill='#fff' stroke='#000' stroke-width='1.2' stroke-linejoin='round'/></svg>")
LOCK = "<svg width='16' height='18' viewBox='0 0 16 18'><rect x='2' y='8' width='12' height='9' rx='2' fill='rgba(255,255,255,.55)'/><path d='M5 8V5.5a3 3 0 0 1 6 0V8' fill='none' stroke='rgba(255,255,255,.55)' stroke-width='2'/></svg>"


def at(t):
    return f" data-at='{t}'" if t else ""


def cursor(t0, x0, y0, aim, click=None, ax=.5, ay=.5):
    svg = ARROW if click is None else ARROW.replace("<svg ", f"<svg class='press' data-at='{click}' ", 1)
    rip = f"<i class='rip' data-at='{click}'></i>" if click else ""
    return (f"<div class='cur' data-at='{t0}' data-aim='{aim}' data-aim-x='{ax}' data-aim-y='{ay}' "
            f"style='--x0:{x0}px;--y0:{y0}px'>{svg}{rip}</div>")


def toggle(t):
    return f"<div class='tg' style='margin-left:auto'><i data-at='{t}'></i><b data-at='{t}'></b></div>"


def win(x, y, w, url, inner, cls="in", extra=""):
    return (f"<div class='ab {cls} win' style='left:{x}px;top:{y}px;width:{w}px' {extra}><div class='bar'><i class='d'></i><i class='d'></i><i class='d'></i>"
            f"<div class='url'>{LOCK}{url}</div></div><div class='body'>{inner}</div></div>")


def card(src, x, y, w, rot=0, t=None, glow="", tag=None, tagcls="", shine=None, mystery=False):
    sh = f"<div class='shine' data-at='{shine}'></div>" if shine else ""
    tg = f"<div class='tag {tagcls}' style='left:16px;top:-24px'>{tag}</div>" if tag else ""
    return (f"<div class='ab in' style='left:0;top:0'{at(t)}><div class='ab' style='left:{x}px;top:{y}px;transform:rotate({rot}deg)'>"
            f"<div style='position:relative;border-radius:{w * .05:.0f}px'><img class='amx {glow}' src='{src}' style='position:relative;width:{w}px;border-radius:{w * .05:.0f}px"
            + (";filter:brightness(0);box-shadow:none" if mystery else "") + "'>"
            + ("<div class='myst'>?</div>" if mystery else "") + f"</div>{sh}{tg}</div></div>")


def three(cx, cy, t=None, w=250, mystery=False):
    """the three real cards fanned: Gold, Platinum, Credit One"""
    k = w / 250
    return (card(GOLD, cx - 380 * k, cy - 120 * k, w, -9, t, "g", "Amex Gold", "g")
            + (card(CO, cx - 125 * k, cy - 70 * k, w, 0, t, "", "?", "q", mystery=True) if mystery
               else card(CO, cx - 125 * k, cy - 70 * k, w, 0, t, "", "Credit One", "co"))
            + card(PLAT, cx + 130 * k, cy - 120 * k, w, 9, t, "p", "Amex Platinum", "p"))


def rank(top, rows):
    """the ranking board: rows = [(n, img or None, name, sub, extra_cls, extra_html, t)]"""
    out = ""
    for k, (n, img, name, sub, cls, extra, t) in enumerate(rows):
        pic = f"<img src='{img}'>" if img else "<div class='q'>?</div>"
        out += (f"<div class='rk in {cls}' style='top:{top + k * 190}px'{at(t)}><div class='n'>#{n}</div>{pic}"
                f"<div class='nm'>{name}<span>{sub}</span></div>{extra}</div>")
    return out


def phone(x, top, w, h, inner, cls="in"):
    return (f"<div class='ph {cls}' style='left:{x}px;top:{top}px;width:{w}px;height:{h}px'><div class='sb'>9:41</div>"
            f"<div class='scr'>{inner}</div></div>")


def note(t, y, img, title, why):
    return f"<div class='nt' data-at='{t}' style='top:{y}px'><img src='{img}'><div><b>{title}</b><span>{why}</span></div></div>"


def x_mark(t, x, y, s=120):
    return f"<div class='x' data-at='{t}' style='left:{x}px;top:{y}px;width:{s}px;height:{s}px;font-size:{s * .55:.0f}px'><i data-icon='cross' data-stroke='3'></i></div>"


beats, punches = [], []


def beat(note_, s, e, fmt, html=""):
    """fmt: 'A' (graphic over him full width), 'B' (pop box), 'C' (him only), 'G' (graphic only)"""
    layout = {"A": "full", "B": "pop", "C": "full", "G": "broll"}[fmt]
    pre = "<div class='fmtA'></div>" if fmt == "A" else ("<i class='fmtC'></i>" if fmt == "C" else "")
    beats.append({"note": note_, "start": s, "end": e, "layout": layout, "html": pre + "<div class='ui'>" + html + "</div>"})
    if fmt == "C":
        punches.append({"start": s, "end": e, "scale": 1.18})


HOOK = "3 cartes de crédit à éviter"
Z = " class='z'"
letters = "".join(f"<i{Z if k == len(HOOK) - 1 else ''} style='--d:{k * 1.1 / len(HOOK):.3f}s'>{c}</i>" for k, c in enumerate(HOOK))

# ---------- intro: typed hook + the three real cards landing on "trois cartes" (ring) ----------
beat("hook: typed title, the 3 cards land on 'trois cartes'", 45.65, 50.75, "A",
     f"<div class='lu-hook'><div class='t'>{letters}</div><div class='sub y'>[ si tu construis ton crédit score ]</div></div>"
     + three(560, 760, t=46.02, w=230, mystery=True))
# open loop: #1 is a mystery, and it's his
beat("loop: #1 is the worst, and it's mine", 54.2, 59.6, "A",
     rank(270, [(3, GOLD, "Amex Gold", "American Express", "", "", None),
                (2, PLAT, "Amex Platinum", "American Express", "", "", None),
                (1, None, "La pire", "?", "", "", 54.46)])
     + f"<div class='ab' style='left:110px;top:650px;width:860px;height:170px;border-radius:22px;border:2px solid var(--red);box-shadow:0 0 34px rgba(255,90,78,.3);animation:lu-fd .3s ease both' data-at='55.22'></div>"
     + f"<div class='mine' data-at='56.7' style='left:auto;right:136px;top:636px;position:absolute'>ma carte</div>")

# ---------- #3 Amex Gold ----------
beat("#3: Amex Gold", 61.1, 65.25, "A",
     rank(270, [(3, GOLD, "Amex Gold", "American Express", "", "", None)])
     + card(GOLD, 300, 500, 480, -4, 64.4, "g"))
beat("the card has the flow, it shines", 65.25, 69.3, "B",
     card(GOLD, 190, 380, 700, -3, None, "g", None, "", shine=68.3)
     + f"<img class='ab in' src='{AMEX_LOGO}' style='left:440px;top:270px;height:60px'>")
beat("$325 every year (americanexpress.com)", 69.3, 75.6, "A",
     win(110, 260, 860, "americanexpress.com/us/credit-cards/card/gold-card",
         f"<div class='row' style='justify-content:space-between'><img class='logo' src='{AMEX_LOGO}'><img src='{GOLD}' style='width:150px;border-radius:9px'></div>"
         "<div class='fee glow' data-at='70.88'><b>$325</b><span>Annual Fee</span></div>"
         "<div class='sub fade' data-at='72.56' style='margin-top:16px;font-size:26px'>chaque année, juste pour l'utiliser</div>"))
beat("je ne pense pas", 75.6, 76.9, "C")
beat("no cash back, points", 76.9, 81.4, "G",
     win(100, 430, 880, "americanexpress.com/us/credit-cards/card/gold-card",
         f"<div class='row'><img class='logo' src='{AMEX_LOGO}'></div>"
         f"<div class='row' style='margin-top:24px;gap:26px'><img src='{GOLD}' style='width:230px;border-radius:12px'>"
         "<div><div class='h1' style='font-size:38px'>American Express® Gold Card</div><div class='sub'>American Express</div></div></div>"
         "<div class='earn' style='margin-top:28px'><div class='ico gr'><i data-icon='percent'></i></div>"
         "<div style='position:relative'><b>Cashback</b><div class='strike' data-at='78.12'></div></div>"
         "<div class='x' data-at='78.22' style='position:relative;margin-left:auto;width:70px;height:70px;font-size:38px'><i data-icon='cross' data-stroke='3'></i></div></div>"
         "<div class='earn fade' data-at='78.7' style='position:relative'><div class='ico'><i data-icon='sparkle'></i></div>"
         "<div><b>Membership Rewards® points</b><span>des points, pas de cashback</span></div>" + toggle(79.16) + "</div>")
     + cursor(78.3, 900, 1180, '.tg', click=79.08, ax=.3))
beat("points pay for trips, hotels, vacations", 81.4, 90.95, "B",
     phone(230, 250, 620, 980,
           f"<div class='row' style='justify-content:space-between'><div class='h1' style='font-size:46px'>Amex Travel</div><img src='{GOLD}' style='width:96px;border-radius:7px'></div>"
           "<div class='sub' style='margin-top:6px'>Membership Rewards®</div>"
           "<div class='lr' style='margin-top:30px'>Payer avec tes points" + toggle(81.62) + "</div>"
           "<div class='lr fade' data-at='83.96'><div class='ico' style='width:64px;height:64px;font-size:34px'><i data-icon='plane'></i></div>Voyages<div class='ck'><i data-icon='check' data-stroke='3'></i></div></div>"
           "<div class='lr fade' data-at='84.6'><div class='ico' style='width:64px;height:64px;font-size:34px'><i data-icon='house'></i></div>Chambres d'hôtel<div class='ck'><i data-icon='check' data-stroke='3'></i></div></div>"
           "<div class='lr fade' data-at='89.83'><div class='ico' style='width:64px;height:64px;font-size:34px'><i data-icon='globe'></i></div>Tes vacances<div class='ck'><i data-icon='check' data-stroke='3'></i></div></div>"))
beat("not a traveler? stay away from the Gold", 90.95, 96.7, "A",
     f"<div class='dim' data-at='93.5' style='position:absolute;inset:0'>{card(GOLD, 280, 330, 520, -3, None, 'g', 'Amex Gold', 'g')}</div>"
     + x_mark(93.88, 480, 520))

# ---------- #2 Amex Platinum ----------
beat("#2: Amex Platinum", 96.7, 107.2, "A",
     rank(270, [(3, GOLD, "Amex Gold", "American Express", "dim", "", None),
                (2, PLAT, "Amex Platinum", "American Express", "", "", 100.57)])
     + card(PLAT, 300, 680 - 10, 360, 4, 100.57, "p"))
beat("we like it for the look", 107.2, 112.6, "B",
     card(PLAT, 190, 380, 700, 3, None, "p", None, "", shine=111.5))
beat("the name: American Express", 112.6, 117.4, "A",
     f"<img class='ab in' src='{AMEX_LOGO}' style='left:290px;top:420px;width:500px;filter:drop-shadow(0 0 30px rgba(0,111,207,.55))'>")
beat("a certain flow, an aura", 117.4, 122.8, "C")
beat("not made for everyone", 122.8, 125.38, "A",
     "<div class='ppl in' style='top:330px'>" + "".join(f"<i data-icon='user'{' class=\"on\" data-at=\"124.86\"' if k in (3, 8) else ''}></i>" for k in range(10)) + "</div>")
beat("$895 annual fee (americanexpress.com)", 125.38, 134.1, "G",
     win(100, 470, 880, "americanexpress.com/us/credit-cards/card/platinum",
         f"<div class='row' style='justify-content:space-between'><img class='logo' src='{AMEX_LOGO}'><img src='{PLAT}' style='width:150px;border-radius:9px'></div>"
         "<div class='fee glow' data-at='126.87'><b data-count='0:895' data-pre='$' data-dur='.9' data-delay='1.49'>$0</b><span>Annual Fee</span></div>"
         "<div class='sub fade' data-at='129.27' style='margin-top:16px;font-size:26px'>de frais annuels, chaque année</div>"))
beat("if you don't have that kind of money", 134.1, 140.4, "B",
     phone(230, 340, 620, 900,
           "<div class='h1' style='font-size:46px'>Mon compte</div><div class='sub' style='margin-top:6px'>Solde disponible</div>"
           "<div style='font:800 84px var(--ui);margin-top:20px;letter-spacing:-.03em'>$<span data-count='1200:305' data-dur='.8' data-delay='2.3'>1,200</span></div>")
     + note(136.3, 250, PLAT, "−$895 · Frais annuels", "American Express Platinum"))
beat("like the Gold, only points", 140.4, 148.15, "A",
     card(GOLD, 150, 330, 360, -6, None, "g", "Amex Gold", "g") + card(PLAT, 570, 330, 360, 6, None, "p", "Amex Platinum", "p")
     + "<div class='ab fade' data-at='146.58' style='left:0;right:0;top:640px;display:flex;justify-content:center'><div class='pill2'><i data-icon='sparkle'></i>Membership Rewards® points</div></div>")
beat("better for people who fly a lot (5X)", 148.15, 156.95, "B",
     win(110, 300, 860, "americanexpress.com/us/credit-cards/card/platinum",
         f"<div class='row' style='justify-content:space-between'><img class='logo' src='{AMEX_LOGO}'><div class='sub' style='font-size:22px'>Earn And Redeem Points</div></div>"
         "<div class='earn' data-at='152.22' style='animation:lu-glow .4s ease both'><div class='x5'>5X</div><div><b>Points on Flights</b>"
         "<span>Booked directly with airlines or through American Express Travel®</span></div></div>"
         "<div class='earn' data-at='152.76' style='animation:lu-glow .4s ease both'><div class='x5'>5X</div><div><b>Points on Prepaid Hotels</b>"
         "<span>Booked on American Express Travel®</span></div></div>"))

# ---------- #1 Credit One Platinum ----------
beat("#1: the worst, the one I have", 156.95, 163.05, "A",
     rank(270, [(3, GOLD, "Amex Gold", "American Express", "dim", "", None),
                (2, PLAT, "Amex Platinum", "American Express", "dim", "", None),
                (1, None, "La pire", "?", "hot", "<div class='mine' data-at='160.54'>ma carte</div>", 158.82)]))
beat("Credit One Platinum: the reveal", 163.05, 165.5, "G",
     card(CO, 240, 560, 600, 0, 163.09, "")
     + f"<img class='ab fade' data-at='164.19' src='{CO_LOGO}' style='left:390px;top:440px;height:92px'>")
beat("never take it", 165.5, 170.45, "C")
beat("$99 annual fee (creditonebank.com)", 170.45, 176.4, "A",
     win(90, 250, 900, "creditonebank.com/credit-cards/platinum-visa-for-rebuilding-credit",
         f"<div class='row' style='justify-content:space-between'><img class='logo' src='{CO_LOGO}' style='height:40px'><img src='{CO}' style='width:150px;border-radius:9px'></div>"
         "<div class='h2' style='margin-top:14px;font-size:30px'>Platinum Visa® for Rebuilding Credit</div>"
         "<div class='fee glow' data-at='171.48' style='display:block'><span style='display:block;margin-bottom:6px'>Annual Fee</span>"
         "<b style='font-size:40px'>$75 first year, then $99 annually</b><span style='display:block;margin-top:6px;font-size:22px'>(billed at $8.25 per month)</span></div>"))
beat("1% cash back, that's all", 176.4, 184.45, "B",
     win(90, 300, 900, "creditonebank.com/credit-cards/platinum-visa-for-rebuilding-credit",
         f"<div class='row'><img class='logo' src='{CO_LOGO}' style='height:40px'></div>"
         "<div class='earn glow' data-at='177.52' style='margin-top:24px'><div class='x5'>1%</div><div><b>Cash Back Rewards on Eligible Purchases</b>"
         "<span>Gas, groceries, mobile phone, internet, cable and satellite TV</span></div></div>"
         "<div class='ab fade' data-at='179.6' style='right:40px;bottom:-70px'><div class='pill2' style='color:#fff;background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6)'>c'est tout</div></div>"))
beat("not interesting vs the market", 184.45, 190.38, "C")
beat("the app", 190.38, 195.68, "B",
     phone(230, 250, 620, 980,
           f"<div class='row'><img src='{CO_LOGO}' style='height:44px'></div>"
           "<div style='display:flex;flex-direction:column;align-items:center;gap:30px;margin-top:150px'><div class='spin'></div>"
           "<div class='h2' style='color:rgba(255,255,255,.7)'>Chargement…</div></div>"))
beat("customer service", 195.68, 198.1, "A",
     phone(280, 250, 520, 640,
           "<div class='sub' style='text-align:center;margin-top:20px'>Credit One Bank</div><div class='h1' style='text-align:center;font-size:46px'>Service client</div>"
           "<div class='sub' style='text-align:center;margin-top:10px'>En attente… <span data-count='0:47' data-dur='1.6' data-delay='.2'>0</span> min</div>"))
beat("stay far away from this card", 198.1, 201.55, "G",
     f"<div class='dim' data-at='199.52' style='position:absolute;inset:0'>{card(CO, 240, 560, 600, 0, None, '')}</div>"
     + x_mark(199.88, 480, 690))
beat("if you have a Credit One card", 201.55, 210.7, "C")
beat("I pray for you (loops to the opening)", 210.7, 213.0, "A", three(560, 600, None, 230))

# caption colours (his call Oct 29): r = a cost / negative / no, g = a gain / good / yes, y = plain emphasis (Moody yellow)
CAPS = {"47.92": "r", "55.34": "r", "58.02": "r", "64.40": "y", "68.30": "y", "70.88": "r", "76.36": "r", "78.12": "r",
        "79.16": "g", "83.96": "g", "92.42": "y", "93.88": "r", "100.57": "y", "111.92": "y", "124.18": "r", "126.87": "r",
        "139.30": "r", "146.58": "y", "147.60": "g", "151.08": "g", "158.82": "r", "164.19": "y", "164.62": "y",
        "166.12": "r", "167.28": "r", "171.48": "r", "173.62": "r", "177.52": "r", "180.48": "r", "184.88": "r",
        "194.22": "r", "196.88": "r", "199.88": "r", "210.98": "y"}
beats[0]["html"] += "<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i>"

edl = {
    "keep": [[45.65, 50.75], [54.2, 59.5], [61.1, 64.98], [66.62, 75.56], [75.83, 79.45], [81.4, 86.86],
             [87.1, 90.6], [90.93, 92.92], [93.45, 96.4], [96.7, 101.38], [107.2, 107.89], [109.05, 117.2], [117.4, 120.15], [122.8, 125.32],
             [125.38, 132.0], [134.1, 139.6], [142.48, 147.92], [148.15, 148.55], [150.4, 154.8], [156.95, 162.7], [163.05, 165.25],
             [165.5, 168.8], [170.45, 184.16], [184.45, 188.22], [190.38, 194.6], [195.68, 197.36],
             [198.15, 200.64], [201.55, 204.0], [210.7, 211.68], [212.25, 212.88]],
    "output": str(WD / "v7_20261029_live_reel.mp4"),
    "style": "live-ui",
    "glass": True,
    "caption_style": "mono",
    "caption_anim": "none",
    "caption_y": 960,
    "auto_punch": False,
    "punch": punches,
    "pop": {"scale": 0.86, "box_top": 1360, "bottom": 0, "radius": 40, "eye_drop": 90, "cap_y": 1212},
    "fix": [{"at": 201.9, "w": "as"}, {"at": 201.96, "w": "une"}],
    "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": 45.65, "end": 213.0, "amount": 15}],
    "sfx": [
        {"at": 45.69, "file": "typing", "gain_db": -5},
        {"at": 46.02, "file": RING, "gain_db": -26},
        {"at": 55.22, "file": "stop", "gain_db": -21}, {"at": 56.7, "file": "pop", "gain_db": -20},
        {"at": 64.4, "file": "pop", "gain_db": -19}, {"at": 68.3, "file": "whoosh2", "gain_db": -22},
        {"at": 70.88, "file": "tap", "gain_db": -20}, {"at": 78.12, "file": "stop", "gain_db": -20},
        {"at": 79.08, "file": "click", "gain_db": -18}, {"at": 81.62, "file": "click", "gain_db": -20},
        {"at": 83.96, "file": "tap", "gain_db": -21}, {"at": 84.6, "file": "tap2", "gain_db": -21}, {"at": 89.83, "file": "tap", "gain_db": -21},
        {"at": 93.88, "file": "stop", "gain_db": -20}, {"at": 100.57, "file": "pop", "gain_db": -19},
        {"at": 111.5, "file": "whoosh2", "gain_db": -22}, {"at": 116.04, "file": "tone", "gain_db": -22},
        {"at": 124.86, "file": "tap", "gain_db": -21}, {"at": 126.87, "file": "tap2", "gain_db": -20},
        {"at": 136.3, "file": "tone", "gain_db": -21}, {"at": 146.58, "file": "pop", "gain_db": -20},
        {"at": 152.22, "file": "tap", "gain_db": -21}, {"at": 152.76, "file": "tap2", "gain_db": -21},
        {"at": 158.82, "file": "stop", "gain_db": -20}, {"at": 160.54, "file": "pop", "gain_db": -20},
        {"at": 163.09, "file": "impact", "gain_db": -18}, {"at": 171.48, "file": "tap", "gain_db": -20},
        {"at": 177.52, "file": "tap", "gain_db": -20}, {"at": 199.88, "file": "stop", "gain_db": -19},
    ],
    "css": CSS,
    "beats": beats,
}
edl["music"] = {"file": str(WD / "music/monaco/monaco-instrumental.wav"), "level": -16, "duck": True}   # his pick: MONACO (instrumental)
music = [1]
(WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
import sys
sys.path.insert(0, str(Path.home() / ".claude/skills/reel-editor/scripts"))
import render
K = render.plan(WD / "edl.json", log=lambda *a: None).keep      # the ranges as rendered (snapped, pauses trimmed)


def snap(t):
    for k, (a, b) in enumerate(K):
        if t < a:                       # in a cut: the next range's start
            return a
        if a <= t <= b:
            if t - a < 0.45:
                return a
            if b - t < 0.45 and k + 1 < len(K):
                return K[k + 1][0]
            return t
    return K[-1][1]


B = edl["beats"]
B[0]["start"] = K[0][0]
for x, y in zip(B, B[1:]):
    edge = snap(y["start"])
    x["end"] = y["start"] = edge
B[-1]["end"] = K[-1][1]
(WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
print("edges snapped:", [round(b["start"], 2) for b in B])
print("beats", len(beats), "music", bool(music))
