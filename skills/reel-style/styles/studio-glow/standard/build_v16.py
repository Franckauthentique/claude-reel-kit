"""v16: the first reel in studio-glow (Nov 3 2026), on his "carte de crédit ou carte de débit" recording (v3 / v13).
Him full frame with his own footage colour, khaki glass cards above his head, tiny white captions on his chest,
keyword moments, one black-and-white turn. Real line: experian.com (debit cards don't build credit, read Oct 31 2026).
No music (his rule). Built on live-ui's cut helpers (lu_helpers.finish)."""
import json
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v16_20261103_glow_reel"
A = (WD / "assets").as_uri()
exec(open(Path.home() / ".claude/skills/reel-style/styles/live-ui/standard/lu_helpers.py").read())   # finish(), sounds
CSS = ""            # studio-glow's own CSS comes from the pack; nothing from live-ui
beats = []


def beat(note, s, e, html="", bg_filter=None, front=False):
    b = {"note": note, "start": s, "end": e, "layout": "full", "html": html}
    if front:
        b["front"] = True   # him in front of this beat's window (his cutout over it)
    if bg_filter:
        b["bg_filter"] = bg_filter
    beats.append(b)


EXP = f"{A}/experian-logo-white.svg"
CARD = lambda kind, x, y, t, rot=0, sc=1: (   # a generic card (no brand is named in this video)
    f"<div class='sg-pop' data-at='{t}' style='position:absolute;left:{x}px;top:{y}px;width:330px;height:208px;border-radius:22px;"
    f"transform:rotate({rot}deg) scale({sc});background:linear-gradient(135deg,#2c2c2a,#161614);border:1.5px solid "
    f"{'var(--sg-acc)' if kind == 'CRÉDIT' else 'rgba(255,255,255,.3)'};box-shadow:0 20px 50px rgba(0,0,0,.55)"
    f"{',0 0 34px var(--sg-glow)' if kind == 'CRÉDIT' else ''}'>"
    f"<div style='position:absolute;left:24px;top:20px;font:800 24px var(--sg-sans);letter-spacing:.18em;color:#fff'>{kind}</div>"
    f"<div style='position:absolute;left:24px;top:84px;width:50px;height:38px;border-radius:8px;background:linear-gradient(135deg,#dcc78d,#9a8350)'></div>"
    f"<div style='position:absolute;left:24px;bottom:20px;font:500 20px var(--sg-sans);letter-spacing:.12em;color:rgba(255,255,255,.6)'>•••• ••••</div></div>")

# ---- hook: the question, both cards land on their names ----
beat("hook: credit or debit? both cards land on their names", 23.20, 26.42,
     "<div class='sg-kin' style='top:250px'><small>C'est quoi la différence ?</small></div>"
     + CARD("CRÉDIT", 150, 640, 24.00, -6, 1.25) + CARD("DÉBIT", 600, 640, 25.62, 6, 1.25), front=True)
# ---- credit = the bank's money ----
beat("credit: the bank's money, not yours", 26.42, 30.66,
     "<div class='sg-card' style='top:250px'><div class='sg-t'>Carte de crédit : <b>l'argent de la banque</b></div>"
     "<div class='sg-row' style='margin-top:26px;gap:30px'>"
     "<div class='sg-stat sg-pop' data-at='28.00'><i data-icon='bank'></i><div><b>La banque</b><small>te prête</small></div></div>"
     "<span class='sg-pill red' data-at='29.42' style='margin-left:auto'>pas ton argent</span></div></div>")
# ---- debit = your money ----
beat("debit: your money, your income", 30.66, 34.86,
     "<div class='sg-card plain' style='top:250px'><div class='sg-t'>Carte de débit : <b>ton argent</b></div>"
     "<div class='sg-row' style='margin-top:26px;gap:30px'>"
     "<div class='sg-stat sg-pop' data-at='32.20'><i data-icon='user'></i><div><b>Toi</b><small>ton revenu</small></div></div>"
     "<div class='sg-stat sg-pop' data-at='33.26' style='margin-left:auto'><i data-icon='wallet'></i><div><b>Ton salaire</b><small>sur ton compte</small></div></div></div></div>")
# ---- credit pays you: cash back or points ----
beat("credit pays you: cash back or points", 34.86, 41.11,
     "<div class='sg-reels' style='top:240px'>"
     "<div class='sg-reel' data-at='36.94'><b>Cash back</b><div class='fr'><div style='display:flex;align-items:center;justify-content:center;font-size:110px;line-height:0;color:#fff'><i data-icon='coin'></i></div></div><small>sur tes achats</small></div>"
     "<div class='sg-reel' data-at='38.84'><b>Points</b><div class='fr'><div style='display:flex;align-items:center;justify-content:center;font-size:110px;line-height:0;color:#fff'><i data-icon='sparkle'></i></div></div><small>quand tu utilises la carte</small></div></div>")
# ---- debit: nothing ----
beat("debit: no points, no advantage", 41.11, 44.59,
     "<div class='sg-card plain' style='top:250px'><div class='sg-h'>Carte de <b>débit</b></div>"
     "<div class='sg-list'><div data-at='42.62' style='background:#2a2a28;color:#fff'><em>01</em>Points <span class='sg-pill red' style='float:right;padding:2px 16px;font-size:30px'>0</span></div>"
     "<div data-at='43.52' style='background:#2a2a28;color:#fff'><em>02</em>Avantages <span class='sg-pill red' style='float:right;padding:2px 16px;font-size:30px'>0</span></div></div></div>")
# ---- so: the bank pays you (money up) ----
beat("so: with credit, the bank pays you", 44.59, 56.28,
     "<div class='sg-card' style='top:250px'><div class='sg-row' style='justify-content:space-between'><div class='sg-t'>Crédit : <b>la banque te paie</b></div></div>"
     "<div class='sg-graph' data-pts='0,90 30,78 60,45 100,8' data-w='780' data-h='520' data-x='achat||achat' data-at='54.42' style='margin-top:16px'></div></div>"
     + coin_bag(110, 1040, 54.92, "", 130), front=True)
# ---- but debit: you pay the bank (the turn, black and white) ----
beat("but debit: you pay the bank (B&W turn)", 56.28, 66.78,
     "<div class='sg-serif' style='top:300px'><small>Mais au débit,</small>tu paies la banque</div>"
     "<div style='position:absolute;left:0;right:0;top:640px;text-align:center'><span class='sg-pill red' data-at='60.68'>frais</span></div>",
     bg_filter="grayscale(1) contrast(1.12) brightness(.82)")
# ---- credit builds your credit score ----
beat("credit builds your score", 66.78, 69.72,
     "<div class='sg-card' style='top:250px'><div class='sg-row' style='justify-content:space-between'><div class='sg-t'>Ton <b>crédit score</b></div>"
     "<span class='sg-pill' data-at='68.80'>se construit</span></div>"
     "<div class='sg-graph' data-pts='0,92 25,84 50,62 75,32 100,8' data-w='780' data-h='260' data-x='Mois 1|Mois 6|Mois 12' data-at='68.80' style='margin-top:16px'></div></div>")
# ---- debit doesn't (the real line) ----
beat("debit doesn't build it (experian.com)", 69.72, 73.48,
     "<div class='sg-doc' style='top:250px'><div class='sg-row' style='justify-content:space-between'><h4>Can You Build Credit With a Debit Card?</h4></div>"
     f"<img src='{EXP}' style='height:46px;margin-bottom:16px'><br>"
     "“Unlike credit cards, most debit cards <mark data-at='71.18'>do not help you build credit</mark> because your account activity isn't reported to the major credit bureaus.”</div>")
beat("hope that helps", 73.48, 74.4)

edl = base_edl("v16_20261103_glow_reel.mp4", 23.2, 74.5)
edl.update({
    "style": "studio-glow", "caption_style": "plain", "caption_y": 1300,
    "emph_at": [25.62, 54.92],
    "keep": [[23.20, 44.92], [53.02, 61.05], [66.78, 74.05]],
    "fix": [{"at": 25.62, "w": "débit ?"}, {"at": 25.9, "w": ""}],
    "sfx": [
        {"at": 24.00, "file": "pop", "gain_db": -21}, {"at": 25.62, "file": PING, "gain_db": -24},
        {"at": 28.00, "file": "tap", "gain_db": -21}, {"at": 29.42, "file": "stop", "gain_db": -21},
        {"at": 32.20, "file": "tap", "gain_db": -21}, {"at": 33.26, "file": "tap2", "gain_db": -21},
        {"at": 36.94, "file": BUBBLE, "gain_db": -24}, {"at": 38.84, "file": BUBBLE, "gain_db": -24},
        {"at": 42.62, "file": "stop", "gain_db": -22}, {"at": 43.52, "file": "stop", "gain_db": -22},
        {"at": 54.42, "file": FILL, "gain_db": -23}, {"at": 54.62, "file": REGISTER, "gain_db": -24},
        {"at": 56.28 - 0.52, "file": str(Path.home() / ".claude/skills/reel-sound/sfx/custom/wasted-sting.wav"), "gain_db": -17}, {"at": 60.68, "file": "stop", "gain_db": -21},
        {"at": 68.80, "file": FILL, "gain_db": -23}, {"at": 71.18, "file": "tap", "gain_db": -21},
    ],
    "css": CSS, "beats": beats,
})
for k in ("pop",):
    edl.pop(k, None)
edl["overlays"] = []   # no film grain in this look
finish(edl, tail=0.35)
