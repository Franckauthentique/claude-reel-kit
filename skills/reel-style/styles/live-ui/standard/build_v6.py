"""v6 round 2: the reference's two formats (A: graphic over full-width footage that fades in at its top edge;
B: big rounded box with his head breaking out above it), real Amex Gold / Platinum card art and their
americanexpress.com earning lines (read Oct 28 2026)."""
import json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v6_20261028_oobit_reel"
A = (WD / "assets").as_uri()
FONT = (Path.home() / ".claude/skills/vision-editor-v2/assets/template/assets/fonts/JetBrainsMono-500-normal.woff2").as_uri()
ON = 'body:has(.beat[style*="display: block"] .fmtA)'

CSS = ""

ARROW = ("<svg width='40' height='58' viewBox='0 0 17 25'><path d='M1 1 V20.5 L5.6 16.2 L8.7 23.4 L11.6 22.2 L8.6 15.1 L14.7 15.1 Z' "
         "fill='#fff' stroke='#000' stroke-width='1.2' stroke-linejoin='round'/></svg>")
LOCK = "<svg width='16' height='18' viewBox='0 0 16 18'><rect x='2' y='8' width='12' height='9' rx='2' fill='rgba(255,255,255,.55)'/><path d='M5 8V5.5a3 3 0 0 1 6 0V8' fill='none' stroke='rgba(255,255,255,.55)' stroke-width='2'/></svg>"
GOLD, PLAT = f"{A}/amex-gold.png", f"{A}/amex-platinum.png"
LOGO = f"<img class='logo' src='{A}/amex-logo-white.svg'>"


def cursor(at, x0, y0, aim, click=None, ax=.5, ay=.5):
    svg = ARROW if click is None else ARROW.replace("<svg ", f"<svg class='press' data-at='{click}' ", 1)
    rip = f"<i class='rip' data-at='{click}'></i>" if click else ""
    return (f"<div class='cur' data-at='{at}' data-aim='{aim}' data-aim-x='{ax}' data-aim-y='{ay}' "
            f"style='--x0:{x0}px;--y0:{y0}px'>{svg}{rip}</div>")


def toggle(at):
    return f"<div class='tg' style='margin-left:auto'><i data-at='{at}'></i><b data-at='{at}'></b></div>"


def win(x, y, w, url, inner, cls="in", extra=""):
    return (f"<div class='ab {cls} win' style='left:{x}px;top:{y}px;width:{w}px' {extra}><div class='bar'><i class='d'></i><i class='d'></i><i class='d'></i>"
            f"<div class='url'>{LOCK}{url}</div></div><div class='body'>{inner}</div></div>")


def cards(cx, cy, at2=None, tags=True, at1=None, w=440):
    """the real Amex Gold and Platinum card art, fanned around (cx, cy), with name tags"""
    a2 = f" data-at='{at2}'" if at2 else ""
    a1 = f" data-at='{at1}'" if at1 else ""
    k = w / 440   # offsets scale with the card size
    g = (f"<div class='ab in' style='left:0;top:0'{a1}><div class='ab' style='left:{cx - 400 * k:.0f}px;top:{cy - 200 * k:.0f}px;transform:rotate(-7deg)'>"
         f"<img class='amx g' src='{GOLD}' style='position:relative;width:{w}px'>"
         + (f"<div class='tag g' style='left:20px;top:-26px'>Amex Gold</div>" if tags else "") + "</div></div>")
    p = (f"<div class='ab in' style='left:0;top:0'{a2}><div class='ab' style='left:{cx - 60 * k:.0f}px;top:{cy - 70 * k:.0f}px;transform:rotate(6deg)'>"
         f"<img class='amx p' src='{PLAT}' style='position:relative;width:{w}px'>"
         + (f"<div class='tag p' style='right:20px;bottom:-24px'>Amex Platinum</div>" if tags else "") + "</div></div>")
    return g + p


GLOGO = (Path.home() / ".claude/skills/reel-style/styles/live-ui/assets/google-logo-color.png").as_uri()
MAG = "<svg class='mag' viewBox='0 0 24 24'><circle cx='10.5' cy='10.5' r='6.5' fill='none' stroke='currentColor' stroke-width='2.2'/><path d='M15.5 15.5 L21 21' stroke='currentColor' stroke-width='2.2' stroke-linecap='round'/></svg>"


def typed(t0, t1, end_extra=""):
    """his question, each letter on the word he's saying (words.json source times), a caret after the newest letter"""
    W = json.loads((WD / "words.json").read_text())["words"]
    ws = [w for w in W if t0 - .01 <= w["s"] < t1]
    marks = []
    for k, w in enumerate(ws):
        txt = w["w"].strip().strip(".,").lower() if k == 0 else w["w"].strip().strip(".,")
        txt = txt[:1].upper() + txt[1:] if k == 0 else txt
        d = (w["e"] - w["s"]) / max(1, len(txt))
        marks += [(c, w["s"] + i * d) for i, c in enumerate(txt)]
        marks.append((" ", w["e"]))
    marks = marks[:-1] + [(c, ws[-1]["e"] + .04 * (i + 1)) for i, c in enumerate(end_extra.replace(' ', '\u00a0'))]
    out = ""
    for i, (c, t) in enumerate(marks):
        cd = (marks[i + 1][1] - t) if i + 1 < len(marks) else 99
        out += f"<i data-at='{t:.3f}' style='--cd:{cd:.3f}s'>{c}</i>"
    return out


def search(top, t0, t1, light=True, end_extra=" ?"):
    return (f"<div class='gs{' light' if light else ''}' style='left:110px;width:860px;top:{top}px'>"
            f"<img class='glogo' src='{GLOGO}' style='height:74px'>"
            f"<div class='box' style='font-size:30px'>{MAG}<div class='q'>{typed(t0, t1, end_extra)}</div></div></div>")


beats = []


def beat(note, s, e, layout, html, fmt_a=False, **kw):
    beats.append({"note": note, "start": s, "end": e, "layout": "full" if fmt_a else layout,
                  "html": ("<div class='fmtA'></div>" if fmt_a else "") + "<div class='ui'>" + html + "</div>", **kw})


PHONE_TRIPS = ("<div class='ph in' style='left:{x}px;top:250px;width:{w}px;height:{h}px'><div class='sb'>9:41</div><div class='scr'>"
               "<div class='h1' style='font-size:52px'>Voyages</div>"
               "<div class='row' style='margin-top:22px;gap:14px'><div class='field' style='padding:10px 22px;color:#fff;border-color:rgba(255,255,255,.35)'>À venir</div>"
               "<div class='field' style='padding:10px 22px'>Passés</div></div>"
               "<div class='fade' data-at='{a}' style='margin-top:{m}px;display:flex;flex-direction:column;align-items:center;gap:26px'>"
               "<div class='ico gr' style='width:120px;height:120px;border-radius:60px;font-size:60px'><i data-icon='plane'></i></div>"
               "<div class='h2' style='color:rgba(255,255,255,.75)'>Aucun voyage prévu</div>"
               "<div class='sub' style='font-size:26px'>Réserve ton prochain vol</div></div></div></div>")


def checkout(y, x, w, icon, title, sub, pay_img, pay_name, num, b0, ok, b1, url, glow_at=None, dim_at=None, fields=False):
    g = f"data-at='{glow_at}' style='margin:26px 0;animation:glow .4s ease both'" if glow_at else "style='margin:26px 0'"
    pay = f"<div class='mini' {g}><img src='{pay_img}'>{pay_name}<span class='r'>•••• {num}</span></div>" if pay_img else ""
    flds = ("<div class='row' style='margin:26px 0;gap:18px'><div class='field' style='flex:1'>Départ<b>Choisir</b></div>"
            "<div class='field' style='flex:1'>Retour<b>Choisir</b></div></div>") if fields else ""
    okd = f"<div class='ok' data-at='{ok}'><i data-icon='check' data-stroke='3'></i>{b1}</div>" if ok else ""
    inner = (f"<div class='row'><div class='ico'><i data-icon='{icon}'></i></div><div><div class='h1'>{title}</div>"
             f"<div class='sub'>{sub}</div></div></div>{flds}{pay}<div class='btn'>{b0}{okd}</div>")
    w_html = win(x, y, w, url, inner)
    return f"<div class='dim' data-at='{dim_at}' style='position:absolute;inset:0'>{w_html}</div>" if dim_at else w_html


def note(at, y, img, title, why):
    return f"<div class='nt' data-at='{at}' style='top:{y}px'><img src='{img}'><div><b>{title}</b><span>{why}</span></div></div>"


# 1. A: context, the two real cards drop in with their names
import os
VARIANT = os.environ.get("V6_VARIANT", "cards")
if VARIANT == "hook":   # our typed hook intro, keyboard sound while it types
    HOOK = "Tu n'as pas besoin de ces deux cartes"
    letters = "".join(f"<i{' class=\'z\'' if k == len(HOOK) - 1 else ''} style='--d:{k * 1.1 / len(HOOK):.3f}s'>{c}</i>" for k, c in enumerate(HOOK))
    beat("hook 1/3 context: typed hook", 31.2, 33.88, None,
         f"<div class='lu-hook'><div class='t'>{letters}</div><div class='sub y'>[ Amex Gold et Platinum ]</div></div>"
         + cards(550, 752, at1=33.24, at2=33.24, w=290), fmt_a=True)   # the visual hook: the real cards under the title
else:   # the cards intro as approved in round 2
    beat("hook 1/3 context: Amex Gold + Platinum", 31.2, 33.88, None,
         cards(540, 560, at2=33.06) + cursor(32.1, 900, 900, '.amx.p', ax=.55, ay=.6), fmt_a=True)
# 2. B: you don't travel much (phone needs room)
beat("hook 2/3 lean: you don't travel much", 33.88, 36.85, "pop", PHONE_TRIPS.format(x=230, w=620, h=980, a=35.22, m=110))
# 3. A: a flight checkout he never clicks, greys out
beat("hook 2/3 lean: no plane tickets", 36.85, 44.95, None,
     checkout(260, 140, 800, "plane", "Billet d'avion", "Aller-retour · 1 adulte", None, "", "", "Réserver", None, "", "Réservation de vol",
              dim_at=41.62, fields=True) + cursor(40.5, 900, 980, '.btn', ay=.55), fmt_a=True)
# 4. B: a hotel room he doesn't book, greys out
beat("hook 2/3 lean: no hotel rooms", 44.95, 47.25, "pop",
     checkout(420, 140, 800, "house", "Chambre d'hôtel", "2 nuits · 1 chambre", None, "", "", "Réserver", None, "", "Réservation d'hôtel",
              dim_at=46.2, fields=True) + cursor(45.3, 900, 1180, '.btn', ay=.55))
# 5. graphic only (the biggest change): their page, no cash back, Membership Rewards points
beat("hook 3/3 snapback: not cash back, points", 47.25, 50.75, "broll",
     win(100, 400, 880, "americanexpress.com/us/credit-cards/card/platinum",
         f"<div class='row'>{LOGO}</div>"
         f"<div class='row' style='margin-top:26px;gap:28px'><img src='{PLAT}' style='width:250px;border-radius:13px'>"
         "<div><div class='h1' style='font-size:40px'>The Platinum Card®</div><div class='sub'>American Express</div></div></div>"
         "<div class='earn' style='margin-top:30px'><div class='ico gr'><i data-icon='percent'></i></div>"
         "<div style='position:relative'><b>Cashback</b><div class='strike' data-at='49.08'></div></div>"
         "<div class='x' data-at='49.2' style='position:relative;margin-left:auto;width:70px;height:70px;font-size:38px'><i data-icon='cross' data-stroke='3'></i></div></div>"
         "<div class='earn fade' data-at='49.7' style='position:relative'><div class='ico'><i data-icon='sparkle'></i></div>"
         "<div><b>Membership Rewards® points</b><span>points, pas de cashback</span></div>"
         ""+toggle(50.36)+"</div>")
     + cursor(49.45, 900, 1180, '.tg', click=50.24, ax=.3))
# 6. A: the real earning lines, lit on "uniquement"
beat("points: flights and hotels (americanexpress.com)", 50.75, 53.45, None,
     win(110, 250, 860, "americanexpress.com/us/credit-cards/card/platinum",
         f"<div class='row' style='justify-content:space-between'>{LOGO}<div class='sub' style='font-size:22px'>Earn And Redeem Points</div></div>"
         "<div class='earn' data-at='51.74' style='animation:glow .4s ease both'><div class='x5'>5X</div><div><b>Points on Flights</b>"
         "<span>Booked directly with airlines or through American Express Travel®</span></div></div>"
         "<div class='earn' data-at='51.95' style='animation:glow .4s ease both'><div class='x5'>5X</div><div><b>Points on Prepaid Hotels</b>"
         "<span>Booked on American Express Travel®</span></div></div>"), fmt_a=True)
# 7. B: paying a flight with the Platinum: click, paid, +5X points
beat("paying a flight earns points", 53.45, 55.5, "pop",
     checkout(420, 140, 800, "plane", "Billet d'avion", "Aller-retour · 1 adulte", PLAT, "Amex Platinum", "7997", "Payer", 54.82, "Payé",
              "Réservation de vol")
     + note(55.06, 250, PLAT, "+5X points", "Vol payé avec ta Platinum")
     + cursor(53.7, 900, 1180, '.btn', click=54.7, ay=.55))
# 8. A: renting a hotel room with the Gold: booked, +5X points (prepaid via Amex Travel)
beat("renting a hotel room earns points", 55.5, 68.35, None,
     checkout(380, 140, 800, "house", "Chambre d'hôtel", "Prépayée · Amex Travel", GOLD, "Amex Gold", "7997", "Réserver", 56.42, "Réservé",
              "amextravel.com", glow_at=57.3)
     + note(56.62, 240, GOLD, "+5X points", "Hôtel prépayé avec ta Gold")
     + cursor(55.55, 900, 980, '.btn', click=56.3, ay=.55), fmt_a=True)
# 9. C: speaker only, tighter framing, caption on the chest, no shade
beat("breather: best way to use points", 68.35, 71.5, "full", "")
# 10. B: use the points on flights and hotels (Amex Travel, pay with points)
beat("use points: flights and hotels", 71.5, 74.0, "pop",
     "<div class='ph in' style='left:230px;top:250px;width:620px;height:980px'><div class='sb'>9:41</div><div class='scr'>"
     f"<div class='row' style='justify-content:space-between'><div class='h1' style='font-size:48px'>Amex Travel</div><img src='{PLAT}' style='width:96px;border-radius:7px'></div>"
     "<div class='sub' style='margin-top:6px'>Membership Rewards®</div>"
     "<div class='lr' style='margin-top:36px'>Payer avec tes points"+toggle(71.9)+"</div>"
     "<div class='lr fade' data-at='72.6'><div class='ico' style='width:64px;height:64px;font-size:34px'><i data-icon='plane'></i></div>Billet d'avion"
     "<div class='ck'><i data-icon='check' data-stroke='3'></i></div></div>"
     "<div class='lr fade' data-at='73.3'><div class='ico' style='width:64px;height:64px;font-size:34px'><i data-icon='house'></i></div>Chambre d'hôtel"
     "<div class='ck'><i data-icon='check' data-stroke='3'></i></div></div></div></div>")
# 11. A: callback, the trips app is still empty
beat("so if you don't travel much", 74.0, 77.6, None, PHONE_TRIPS.format(x=280, w=520, h=640, a=75.4, m=60), fmt_a=True)
# 12. graphic only: the opening cards return, greyed and crossed out (loops to the opening)
beat("stay away from these cards (loops to the opening)", 77.6, 79.8, "broll",
     "<div class='dim' data-at='78.18' style='position:absolute;inset:0'>" + cards(540, 760) + "</div>"
     "<div class='x' data-at='78.3' style='left:480px;top:660px'><i data-icon='cross' data-stroke='3'></i></div>")

edl = {
    "keep": [[31.2, 34.2], [34.88, 36.35], [36.85, 37.4], [40.25, 42.5], [44.95, 46.95], [47.25, 52.3], [52.5, 53.1],
             [53.45, 57.70], [68.35, 73.98], [74.1, 77.35], [77.8, 78.85], [79.2, 79.75]],
    "output": str(WD / f"v6_20261028_oobit_reel_{VARIANT}.mp4"),
    "glass": True,
    "caption_style": "mono",
    "caption_anim": "none",
    "caption_y": 1400,
    "auto_punch": False,
    "punch": [{"start": 68.35, "end": 70.44, "scale": 1.22}, {"start": 70.44, "end": 71.5, "scale": 1.08}],
    "pop": {"scale": 0.86, "box_top": 1360, "bottom": 0, "radius": 40, "eye_drop": 90, "cut_y": 940, "cap_y": 1190},
    "fix": [{"at": 68.41, "w": "Et le"}, {"at": 77.84, "w": "Reste"}, {"at": 78.4, "w": "ces"}, {"at": 79.26, "w": "Hope that"}, {"at": 79.42, "w": "helps."}],
    "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": 31.2, "end": 79.8, "amount": 15}],
    "sfx": [
        *([{"at": 31.28, "file": "typing", "gain_db": -5}] if VARIANT == "hook" else [{"at": 31.3, "file": "whoosh", "gain_db": -20}]), *([{"at": 33.24, "file": str(WD / "assets/ring-short.wav"), "gain_db": -26}] if VARIANT == "hook" else [{"at": 33.06, "file": "tap", "gain_db": -19}]),
        {"at": 33.9, "file": "click2", "gain_db": -21}, {"at": 36.9, "file": "whoosh", "gain_db": -22},
        {"at": 41.62, "file": "tap2", "gain_db": -21}, {"at": 45.0, "file": "click2", "gain_db": -21},
        {"at": 47.3, "file": "whoosh", "gain_db": -18}, {"at": 49.08, "file": "stop", "gain_db": -20},
        {"at": 50.24, "file": "click", "gain_db": -18}, {"at": 51.74, "file": "tap", "gain_db": -20},
        {"at": 54.7, "file": "click", "gain_db": -18}, {"at": 55.06, "file": "tone", "gain_db": -22},
        {"at": 55.95, "file": "click", "gain_db": -18}, {"at": 56.4, "file": "tone", "gain_db": -22},
        {"at": 71.9, "file": "click", "gain_db": -19}, {"at": 72.6, "file": "tap", "gain_db": -20},
        {"at": 73.3, "file": "tap2", "gain_db": -20}, {"at": 78.3, "file": "stop", "gain_db": -19},
    ],
    "style": "live-ui",
    "beats": beats,
}
music = sorted((WD / "music").rglob("*.wav"))
if music:
    edl["music"] = {"file": str(music[0]), "level": -16, "duck": True}
(WD / ("edl.json" if VARIANT == "cards" else "edl.hook.json")).write_text(json.dumps(edl, ensure_ascii=False, indent=1))
print("beats", len(beats))
