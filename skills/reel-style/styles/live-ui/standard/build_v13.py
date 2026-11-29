"""v13: "C'est quoi une carte de crédit et c'est quoi une carte de débit ?" (v3's recording) in live-ui.
Real line: experian.com "Can You Build Credit With a Debit Card?" (read Oct 31 2026). Generic cards (no brand is named).
No music: his voice and effects only (his call Oct 31)."""
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v13_20261031_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())

EXP = f"{A}/experian-logo-white.svg"
EXPURL = "experian.com/blogs/ask-experian/can-you-build-credit-debit-card"

CSS += """
.pill{display:inline-flex;align-items:center;gap:14px;padding:18px 30px;border-radius:999px;font:700 44px var(--ui);
  background:#1e1e1e;border:1px solid var(--line);color:#fff;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.pill.g{background:rgba(59,224,138,.14);border-color:rgba(59,224,138,.55);color:var(--acc)}
.pill.r{background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff}
.pill i[data-icon]{width:42px;height:42px}
.nope{position:relative;display:flex;align-items:center;gap:24px;padding:24px 28px;border-radius:22px;background:#1e1e1e;border:1px solid var(--line);
  animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.nope b{font:700 40px var(--ui)}
.nope .cut{left:20px;right:20px}
.score{position:absolute;left:110px;width:860px}
.score .lab{display:flex;justify-content:space-between;margin-bottom:14px;font:700 30px var(--ui)}
.score .trk{height:54px;border-radius:14px;background:rgba(255,255,255,.08);overflow:hidden;position:relative}
.score .f{position:absolute;left:0;top:0;bottom:0;width:18%;border-radius:14px;background:var(--acc);box-shadow:0 0 24px rgba(59,224,138,.5)}
.score .f.up{animation:lu-sup 1.6s cubic-bezier(.2,.8,.2,1) both}
@keyframes lu-sup{from{width:18%}to{width:82%}}
.score.flat .f{background:rgba(255,255,255,.3);box-shadow:none}
"""


def pill(text, kind, t, icon=None):
    ic = f"<i data-icon='{icon}'></i>" if icon else ""
    return f"<div class='pill {kind}' data-at='{t}'>{ic}{text}</div>"


def nope(label, t_in, t_no):
    return f"<div class='nope' data-at='{t_in}'><b>{label}</b><i class='cut' data-at='{t_no}'></i></div>"


def flow(kind, label, amt, t=None):
    """bank on the left, him on the right; green coins run to him, red ones (reversed) to the bank"""
    return ((f"<div class='ab fade' data-at='{t}' style='left:0;top:0'>" if t else "<div class='ab' style='left:0;top:0'>")
            + f"<div class='flow {kind}' style='top:620px'><div class='lbl'>{label}</div><div class='end'><i data-icon='bank'></i></div>"
            "<div class='lane'><i style='animation-delay:0s'></i><i style='animation-delay:.4s'></i><i style='animation-delay:.8s'></i></div>"
            f"<div class='end'><i data-icon='user'></i></div><div class='amt'>{amt}</div></div></div>")


HOOK = "CARTE DE CRÉDIT OU DE DÉBIT ?"
beat("hook: credit card or debit card?", 23.20, 26.42, "A",
     f"<div class='lu-hook'><div class='t'>{hook_letters(HOOK)}</div><div class='sub y'>[ la vraie différence ]</div></div>"
     + gcard(110, 610, "credit", 24.00, -5) + gcard(570, 610, "debit", 25.62, 5))
beat("credit card: the bank's money, not yours", 26.42, 30.66, "G",
     gcard(340, 380, "credit", None, -3)
     + "<div class='ab' style='left:0;right:0;top:740px;display:flex;flex-direction:column;align-items:center;gap:20px'>"
     + pill("l'argent de la banque", "", 28.00, "bank") + pill("pas ton argent", "r", 29.42) + "</div>")
beat("debit card: your money, your income", 30.66, 34.86, "A",
     gcard(340, 280, "debit", 31.18, 3)
     + "<div class='ab' style='left:0;right:0;top:640px;display:flex;justify-content:center;gap:20px'>"
     + pill("ton argent", "g", 32.20, "user") + pill("ton revenu", "g", 33.26) + "</div>")
beat("credit card pays you cash back or points", 34.86, 41.11, "B",
     gcard(340, 260, "credit", None, -3)
     + chips(640, [("+$", "Cashback", "à chaque achat", 36.94), ("+pts", "Points", "quand tu utilises la carte", 38.84)]))
beat("debit card: no points, no advantage", 41.11, 44.59, "G",
     f"<div class='dim' data-at='42.62' style='position:absolute;inset:0'>{gcard(340, 300, 'debit', None, 3)}</div>"
     + "<div class='ab' style='left:110px;right:110px;top:690px;display:flex;flex-direction:column;gap:22px'>"
     + nope("Aucun point", 42.26, 43.06) + nope("Aucun avantage", 43.51, 44.24) + "</div>")
beat("so, for the credit card", 44.59, 54.24, "C")
beat("the bank pays you to use it", 54.24, 56.28, "G",
     gcard(340, 300, "credit", None, -3) + flow("g", "la banque te paie", "+$", 54.92))
beat("debit: you pay the bank, fees", 56.28, 66.78, "B",
     gcard(340, 260, "debit", None, 3) + flow("r", "tu paies la banque", "−$", 57.88)
     + "<div class='ab' style='left:0;right:0;top:880px;text-align:center'>" + pill("frais", "r", 60.68) + "</div>")
beat("credit card builds your credit score", 66.78, 69.72, "A",
     gcard(110, 270, "credit", None, -3)
     + "<div class='ab' style='left:560px;top:330px'>" + pill("construit", "g", 68.80) + "</div>"
     + "<div class='score' style='top:660px'><div class='lab'><span>ton crédit score</span><span style='color:var(--acc)'>↑</span></div>"
       "<div class='trk'><div class='f up' data-at='68.80'></div></div></div>")
beat("debit card doesn't (experian.com)", 69.72, 73.48, "G",
     win(90, 300, 900, EXPURL, f"<div class='row'><img class='logo' src='{EXP}' style='height:40px'></div>"
         "<div class='sub' style='margin-top:16px;font-size:27px;color:#fff;line-height:1.38'>“Unlike credit cards, most debit cards "
         "<b style='color:var(--red)'>do not help you build credit</b> because your account activity isn't reported to the major credit bureaus.”</div>")
     + "<div class='score flat' style='top:830px'><div class='lab'><span>carte de débit</span><span style='color:var(--red)'>aucun impact</span></div>"
       "<div class='trk'><div class='f'></div></div></div>"
     + x_mark(71.18, 900, 880, 90))
beat("hope that helps", 73.48, 74.4, "C")

FACES = {"so, for the credit card": (0.544, 0.522), "hope that helps": (0.555, 0.528)}
for b in beats:
    if b["note"] in FACES:
        fx, fy = FACES[b["note"]]
        b["html"] = b["html"].replace("<i class='fmtC'></i>", f"<i class='fmtC' data-x='{fx}' data-y='{fy}'></i>")
CAPS = {"24.00": "y", "25.62": "y", "29.42": "r", "32.36": "g", "33.26": "g", "36.94": "g", "38.84": "g",
        "42.62": "r", "43.51": "r", "54.92": "g", "57.88": "r", "60.80": "r", "68.80": "g", "71.18": "r"}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.535' data-y='0.521'></i>")

edl = base_edl("v13_20261031_live_reel.mp4", 23.2, 74.5)
edl.update({
    "keep": [[23.20, 44.92], [53.02, 61.05], [66.78, 74.05]],
    "fix": [{"at": 25.62, "w": "débit ?"}, {"at": 25.9, "w": ""}],
    "sfx": [
        {"at": 23.20, "file": "typing", "gain_db": -17}, {"at": 24.00, "file": "pop", "gain_db": -21},
        {"at": 25.62, "file": RING, "gain_db": -26},
        {"at": 28.00, "file": "tap", "gain_db": -21}, {"at": 29.42, "file": "stop", "gain_db": -21},
        {"at": 31.18, "file": "pop", "gain_db": -21}, {"at": 32.20, "file": "tap", "gain_db": -21}, {"at": 33.26, "file": "tap2", "gain_db": -21},
        {"at": 36.94, "file": "tap", "gain_db": -20}, {"at": 38.84, "file": "tap2", "gain_db": -20},
        {"at": 43.06, "file": "stop", "gain_db": -21}, {"at": 44.24, "file": "stop", "gain_db": -21},
        {"at": 54.92, "file": "tone", "gain_db": -21}, {"at": 57.88, "file": "tap", "gain_db": -21}, {"at": 60.68, "file": "stop", "gain_db": -21},
        {"at": 68.80, "file": "tone", "gain_db": -21}, {"at": 71.18, "file": "impact", "gain_db": -19},
    ],
    "css": CSS, "beats": beats,
})
finish(edl)
