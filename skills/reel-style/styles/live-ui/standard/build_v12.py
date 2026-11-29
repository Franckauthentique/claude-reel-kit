"""v12: "Balance transfer ou loan pour payer ta carte de crédit ?" (v2's recording) in live-ui.
Real lines (read Oct 31 2026): Chase Freedom Unlimited (creditcards.chase.com: "0% intro APR for 15 months from account opening on
purchases and balance transfers"; its pricing & terms: "Intro fee of either $5 or 3% of the amount of each transfer, whichever is
greater, on transfers made within 60 days of account opening"); Google's real autocomplete for "balance transfer or personal loan".
Loan rate on screen: the Fed's G.19 (Oct 7 2026 release), personal loans 24-month at commercial banks, 11.90% in Aug 2026 (his call: show the real average, not his 5 to 8 %). No music: his voice and effects only (his call Oct 31)."""
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v12_20261031_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())

CH_LOGO, FU, GLOGO = f"{A}/chase-logo-white.svg", f"{A}/freedom-unlimited.png", f"{A}/google-logo-color.png"
CHURL = "creditcards.chase.com/cash-back-credit-cards/freedom/unlimited"
TERMSURL = "sites.chase.com/services/creatives/pricingandterms.html"

CSS += """
.opt2{position:absolute;width:400px;height:230px;border-radius:26px;background:#1e1e1e;border:1px solid var(--line);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;box-shadow:0 24px 60px rgba(0,0,0,.5)}
.opt2 i[data-icon]{display:block;font-size:80px;line-height:0;color:#fff}
.opt2 i[data-icon] svg{width:100%;height:100%}
.opt2.go i[data-icon]{color:var(--acc)}
.opt2 b{font:800 40px var(--ui)}
.opt2.go{border-color:rgba(59,224,138,.7);box-shadow:0 24px 60px rgba(0,0,0,.5),0 0 60px rgba(59,224,138,.3)}
.opt2.go b{color:var(--acc)}
.pill{display:inline-flex;align-items:center;gap:14px;padding:18px 30px;border-radius:999px;font:700 44px var(--ui);
  background:#1e1e1e;border:1px solid var(--line);color:#fff;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.pill.g{background:rgba(59,224,138,.14);border-color:rgba(59,224,138,.55);color:var(--acc)}
.pill.r{background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff}
.pill.y{background:rgba(255,227,26,.12);border-color:rgba(255,227,26,.55);color:#ffe31a}
.app{position:absolute;left:110px;right:110px;border-radius:26px;background:#1e1e1e;border:1px solid var(--line);padding:30px 34px;box-shadow:0 24px 60px rgba(0,0,0,.5)}
.app h4{font:800 38px var(--ui)}
.app .fl{margin-top:22px;font:600 26px var(--ui);color:var(--grey)}
.app .trk{margin-top:10px;height:34px;border-radius:10px;background:rgba(255,255,255,.08);overflow:hidden;position:relative}
.app .trk i{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:10px;background:var(--red);box-shadow:0 0 20px rgba(255,90,78,.5);animation:lu-dw .9s cubic-bezier(.2,.8,.2,1) both}
@keyframes lu-dw{to{width:var(--w)}}
.stamp{position:absolute;padding:10px 30px;border:5px solid var(--red);border-radius:14px;font:900 64px var(--sans);color:var(--red);
  transform:rotate(-8deg);text-shadow:0 0 24px rgba(255,90,78,.5);animation:lu-stamp .35s cubic-bezier(.2,.9,.3,1.3) both}
@keyframes lu-stamp{from{opacity:0;transform:rotate(-8deg) scale(1.6)}}
.bk{position:absolute;width:330px;height:208px;border-radius:22px;background:linear-gradient(135deg,#3b3b3b,#1d1d1d 55%,#2c2c2c);
  border:1px solid rgba(255,255,255,.2);box-shadow:0 24px 60px rgba(0,0,0,.6)}
.bk .nm{position:absolute;left:24px;top:20px;font:700 24px var(--ui);color:rgba(255,255,255,.85)}
.bk .rt{position:absolute;right:24px;bottom:18px;font:900 64px var(--ui);letter-spacing:-.03em}
.bk.bad .rt{color:var(--red);text-shadow:0 0 24px rgba(255,90,78,.45)}
.bk.good{background:linear-gradient(135deg,#0b5a2a,#00441B 50%,#03301a);border-color:rgba(59,224,138,.6);box-shadow:0 24px 60px rgba(0,0,0,.6),0 0 50px rgba(59,224,138,.3)}
.bk.good .rt{color:#fff;text-shadow:0 0 24px rgba(59,224,138,.6)}
.debt{position:absolute;padding:14px 24px;border-radius:16px;background:#ffe31a;color:#111;font:800 30px var(--ui);box-shadow:0 0 30px rgba(255,227,26,.4)}
.debt.mv{animation:lu-mv 1.1s cubic-bezier(.5,0,.2,1) both}
@keyframes lu-mv{from{transform:translateX(0)}to{transform:translateX(var(--dx))}}
.arrow{position:absolute;font:900 90px var(--sans);color:var(--acc);text-shadow:0 0 24px rgba(59,224,138,.5);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.big{font:900 150px var(--ui);letter-spacing:-.05em;line-height:1}
.fx{position:absolute;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:26px;font:800 64px var(--ui)}
.fx span{animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
@keyframes lu-noin{to{opacity:1}}
.mo{position:absolute;top:-56px;transform:translateX(-50%);font:700 28px 'JB';color:#fff}
"""


def pill(text, kind, t, icon=None):
    ic = f"<i data-icon='{icon}'></i>" if icon else ""
    return f"<div class='pill {kind}' data-at='{t}'>{ic}{text}</div>"


def opt(x, y, icon, label, t=None, go=False):
    return (f"<div class='ab in' style='left:0;top:0'{at(t)}><div class='opt2{' go' if go else ''}' style='left:{x}px;top:{y}px'>"
            f"<i data-icon='{icon}'></i><b>{label}</b></div></div>")


def bk(x, y, name, rate, kind, t=None):
    return (f"<div class='ab in' style='left:0;top:0'{at(t)}><div class='bk {kind}' style='left:{x}px;top:{y}px'>"
            f"<div class='nm'>{name}</div><div class='rt'>{rate}</div></div></div>")


def search(top, t0, t1, q, sugs, t_sug):
    n = len(q)
    letters = "".join(f"<i data-at='{t0 + (t1 - t0) * k / n:.3f}' style='--cd:{(t1 - t0) / n if k < n - 1 else 99:.3f}s'>{c if c != ' ' else '&nbsp;'}</i>"
                      for k, c in enumerate(q))
    mag = ("<svg class='mag' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.4' stroke-linecap='round'>"
           "<circle cx='10.5' cy='10.5' r='6.5'/><path d='M15.5 15.5 21 21'/></svg>")
    sg = "".join(f"<div>{q}<b>{s[len(q):]}</b></div>" for s in sugs)
    return (f"<div class='gs light' style='left:110px;width:860px;top:{top}px'><img class='glogo' src='{GLOGO}' style='height:74px'>"
            f"<div class='box' style='font-size:30px'>{mag}<div class='q'>{letters}</div></div>"
            f"<div class='sug fade' data-at='{t_sug}'>{sg}</div></div>")


HOOK = "BALANCE TRANSFER OU LOAN ?"
beat("hook: balance transfer or loan?", 15.22, 21.74, "A",
     f"<div class='lu-hook'><div class='t'>{hook_letters(HOOK)}</div><div class='sub y'>[ pour payer ta carte de crédit ]</div></div>"
     + opt(110, 620, "card", "Balance transfer", 18.24) + opt(570, 620, "bank", "Loan", 21.10))
beat("the question people ask him (Google)", 21.74, 35.53, "G",
     search(420, 21.95, 24.4, "balance transfer or personal loan",
            ["balance transfer or personal loan to pay off credit card debt", "balance transfer or personal loan for debt consolidation",
             "balance transfer or personal loan better"], 24.6))
beat("a loan comes with interest", 35.53, 39.22, "A",
     opt(340, 280, "bank", "Loan", None) + "<div class='ab' style='left:0;right:0;top:620px;text-align:center'>" + pill("+ taux d'intérêt", "r", 38.06) + "</div>")
beat("high card debt: no loan for you", 39.22, 56.22, "B",
     "<div class='app in' style='top:270px'><h4>Demande de prêt</h4>"
     "<div class='fl'>Dette sur ta carte de crédit</div><div class='trk'><i data-at='40.84' style='--w:88%'></i></div>"
     "<div class='fl' data-at='43.24' style='animation:lu-noin .3s ease both;opacity:0'>Éligible ?</div></div>"
     "<div class='stamp' data-at='46.50' style='left:560px;top:600px'>REFUSÉ</div>")
beat("banks want you as a new client", 56.22, 62.32, "C")
beat("their marketing: balance transfers (chase.com)", 62.32, 68.79, "B",
     win(90, 270, 900, CHURL,
         f"<div class='row' style='justify-content:space-between'><img src='{CH_LOGO}' style='height:34px'><img src='{FU}' style='width:150px;border-radius:9px'></div>"
         "<div class='h2' style='margin-top:12px;font-size:28px'>Chase Freedom Unlimited®</div>"
         "<div class='sub' style='margin-top:14px;font-size:27px;color:#fff;line-height:1.38'>“0% intro APR for 15 months from account opening on purchases and "
         "<b class='fade' data-at='66.70' style='color:var(--acc)'>balance transfers</b>.”</div>")
     + "<div class='ab' style='left:110px;top:780px'>" + pill("leur marketing", "y", 63.63) + "</div>")
beat("loan: maybe not eligible, higher rate than a balance transfer", 68.79, 77.30, "A",
     "<div class='cmp' style='top:300px;height:560px'>"
     "<div class='col'><div class='v' style='color:var(--red)'>%</div><div class='bar' data-at='73.66' style='height:260px;background:rgba(255,90,78,.55);box-shadow:0 0 30px rgba(255,90,78,.35)'></div><div class='l'>Loan</div></div>"
     "<div class='col'><div class='v' style='color:var(--acc)'>0%</div><div class='bar' data-at='76.42' style='height:14px;background:var(--acc);box-shadow:0 0 30px rgba(59,224,138,.5)'></div><div class='l'>Balance transfer</div></div></div>")
beat("balance transfer: no interest on the moved balance", 77.30, 86.22, "G",
     bk(110, 450, "Banque actuelle", "24%", "bad") + bk(640, 450, "Nouvelle banque", "0%", "good", 79.88)
     + "<div class='debt mv' data-at='83.58' style='left:150px;top:690px;--dx:530px'>ta balance</div>"
     + "<div class='ab' style='left:0;right:0;top:820px;text-align:center'>" + pill("aucun intérêt", "g", 79.27) + "</div>")
beat("you just pay a 3% transfer fee (chase.com terms)", 86.22, 100.58, "B",
     win(90, 270, 900, TERMSURL,
         f"<div class='row'><img src='{CH_LOGO}' style='height:34px'></div><div class='sub' style='margin-top:10px;font-size:24px'>Balance Transfers</div>"
         "<div class='sub' style='margin-top:12px;font-size:27px;color:#fff;line-height:1.38'>“Intro fee of either $5 or "
         "<b class='fade' data-at='90.63' style='color:#ffe31a'>3% of the amount of each transfer</b>, whichever is greater, on transfers made within 60 days of account opening.”</div>")
     + "<div class='ab' style='left:110px;top:800px;display:flex;gap:18px'>" + pill("3 % de frais", "y", 90.63) + pill("0 % d'intérêt", "g", 97.38) + "</div>")
beat("I know it's a lot of words, follow me", 100.58, 104.71, "C")
beat("example: your first card at 24%", 104.71, 111.90, "A",
     bk(375, 300, "Ta première carte", "24%", "bad", 107.52)
     + "<div class='debt' data-at='108.54' style='left:420px;top:560px;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both'>dette</div>"
     + "<div class='ab' style='left:0;right:0;top:680px;text-align:center'>" + pill("par exemple", "", 110.83) + "</div>")
beat("transfer to 0% for 12 or 15 months", 111.90, 123.44, "G",
     bk(90, 360, "Ta première carte", "24%", "bad") + bk(660, 360, "Nouvelle banque", "0%", "good", 113.84)
     + "<div class='arrow' data-at='112.68' style='left:470px;top:400px'>→</div>"
     + "<div class='prog in' style='top:760px'><div class='trk'><div class='f' data-at='118.07' style='animation-duration:2.2s'></div></div>"
       "<div class='lab'><span>mois 1</span><span>0 % d'intérêt</span><span>mois 15</span></div>"
       "<div class='mo fade' data-at='119.06' style='left:80%'>12</div><div class='mo fade' data-at='120.10' style='left:100%'>15</div></div>")
beat("to transfer, you pay 3% of your debt", 123.44, 137.41, "B",
     bk(110, 270, "Ta carte", "24%", "bad") + bk(640, 270, "Nouvelle carte", "0%", "good")
     + "<div class='arrow' data-at='127.40' style='left:470px;top:310px'>→</div>"
     + "<div class='fx' style='top:640px'><span data-at='133.65' style='color:#ffe31a'>3 %</span><span data-at='133.94'>×</span>"
       "<span data-at='135.80'>ta dette</span></div>"
     + "<div class='ab' style='left:0;right:0;top:780px;text-align:center'>" + pill("frais de transfert", "y", 134.90) + "</div>")
beat("still a great deal against 24%", 137.41, 146.73, "A",
     "<div class='cmp' style='top:300px;height:560px'>"
     "<div class='col'><div class='v' style='color:#ffe31a'>3%</div><div class='bar' data-at='137.68' style='height:60px;background:#ffe31a;box-shadow:0 0 30px rgba(255,227,26,.4)'></div><div class='l'>une seule fois</div></div>"
     "<div class='col'><div class='v' style='color:var(--red)'>24%</div><div class='bar' data-at='141.40' style='height:420px;background:rgba(255,90,78,.55);box-shadow:0 0 30px rgba(255,90,78,.35)'></div><div class='l'>par an</div></div></div>"
     + "<div class='ab' style='left:110px;top:250px'>" + pill("très bon deal", "g", 138.50) + "</div>")
beat("a loan: the real average rate, 11.90% (federalreserve.gov G.19)", 146.73, 154.91, "G",
     opt(340, 250, "bank", "Loan", 148.48)
     + win(90, 560, 900, "federalreserve.gov/releases/g19/current",
           "<div class='h2' style='font-size:28px'>Consumer Credit - G.19</div>"
           "<div class='sub' style='margin-top:8px;font-size:23px'>Commercial bank interest rates · Personal loans, 24-month</div>"
           "<div class='earn' data-at='151.76' style='animation:lu-glow .4s ease both'><div class='x5' style='color:#ffe31a;width:230px'>11.90%</div>"
           "<div><b>Aug 2026</b><span>taux moyen d'un prêt personnel</span></div></div>", extra="data-at='149.95'"))
beat("big card debt: your score won't get you the loan", 154.91, 164.25, "B",
     "<div class='app in' style='top:270px'><h4>Demande de prêt</h4>"
     "<div class='fl'>Dette sur ta carte de crédit</div><div class='trk'><i data-at='158.28' style='--w:92%'></i></div>"
     "<div class='fl'>Ton crédit score</div><div class='trk'><i data-at='160.30' style='--w:28%'></i></div></div>"
     "<div class='stamp' data-at='161.58' style='left:420px;top:640px'>PAS ÉLIGIBLE</div>")
beat("so don't think about it for now", 164.25, 168.22, "C")
beat("start with a balance transfer, then grow", 168.22, 173.0, "A",
     opt(340, 300, "card", "Balance transfer", 169.24, go=True)
     + "<div class='ab' style='left:0;right:0;top:620px;text-align:center'>" + pill("commence ici", "g", 169.68, "check") + "</div>")
beat("hope that helps", 173.0, 173.7, "C")

FACES = {}   # measured below, per C shot
CAPS = {"18.24": "y", "21.10": "y", "38.06": "r", "40.84": "r", "46.62": "r", "56.92": "y", "63.63": "y", "66.70": "g",
        "73.66": "r", "79.27": "g", "79.88": "g", "90.63": "y", "97.74": "g", "109.62": "r", "115.16": "g", "120.10": "g",
        "125.90": "r", "128.52": "g", "133.65": "y", "138.50": "g", "141.40": "r", "158.28": "r",
        "161.58": "r", "165.18": "r", "169.24": "g"}

edl = base_edl("v12_20261031_live_reel.mp4", 15.22, 174.0)
edl.update({
    "keep": [[15.22, 26.9], [28.19, 29.2], [35.53, 48.9], [56.22, 60.6], [62.32, 67.8], [68.79, 86.9], [90.63, 99.9],
             [100.58, 103.9], [104.71, 121.4], [123.44, 136.7], [137.41, 142.34], [146.73, 154.6], [154.91, 167.2],
             [168.22, 172.0], [173.0, 173.6]],
    "fix": [{"at": 16.2, "w": "the creator,"}, {"at": 40.84, "w": "dette"}, {"at": 41.18, "w": "élevée"},
            {"at": 106.92, "w": "sur"}, {"at": 107.14, "w": "ta"}, {"at": 107.28, "w": "première"}, {"at": 107.52, "w": "carte"},
            {"at": 66.70, "w": "balance"}, {"at": 168.22, "w": "commencez"}, {"at": 170.99, "w": "évoluez"}],
    "sfx": [
        {"at": 15.22, "file": "typing", "gain_db": -17}, {"at": 18.24, "file": "pop", "gain_db": -21}, {"at": 21.10, "file": RING, "gain_db": -26},
        {"at": 21.95, "file": "typing", "gain_db": -20},
        {"at": 38.06, "file": "tap", "gain_db": -21}, {"at": 40.84, "file": "tap2", "gain_db": -21}, {"at": 46.50, "file": "stop", "gain_db": -19},
        {"at": 63.63, "file": "tap", "gain_db": -21}, {"at": 66.70, "file": "tone", "gain_db": -22},
        {"at": 73.66, "file": "tap", "gain_db": -21}, {"at": 76.42, "file": "tap2", "gain_db": -21},
        {"at": 79.27, "file": "tone", "gain_db": -22}, {"at": 83.58, "file": "whoosh2", "gain_db": -21},
        {"at": 90.63, "file": "tap", "gain_db": -21}, {"at": 97.38, "file": "tap2", "gain_db": -21},
        {"at": 107.52, "file": "pop", "gain_db": -21}, {"at": 109.62, "file": "stop", "gain_db": -21},
        {"at": 112.68, "file": "whoosh2", "gain_db": -21}, {"at": 113.84, "file": "pop", "gain_db": -21}, {"at": 119.06, "file": "tap", "gain_db": -21},
        {"at": 120.10, "file": "tap2", "gain_db": -21},
        {"at": 127.40, "file": "whoosh2", "gain_db": -22}, {"at": 133.65, "file": "tap", "gain_db": -21},
        {"at": 137.68, "file": "tap", "gain_db": -21}, {"at": 138.50, "file": "tone", "gain_db": -22}, {"at": 141.40, "file": "tap2", "gain_db": -21},
        {"at": 148.48, "file": "pop", "gain_db": -21}, {"at": 151.76, "file": "tap", "gain_db": -21},
        {"at": 158.28, "file": "tap", "gain_db": -21}, {"at": 161.58, "file": "impact", "gain_db": -19},
        {"at": 169.24, "file": "tone", "gain_db": -21},
    ],
    "css": CSS, "beats": beats,
})
import json as _j
_f = WD / "faces.json"
if _f.exists():
    for b in beats:
        fx, fy = _j.loads(_f.read_text()).get(b["note"], (None, None))
        if fx:
            b["html"] = b["html"].replace("<i class='fmtC'></i>", f"<i class='fmtC' data-x='{fx}' data-y='{fy}'></i>")
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.495' data-y='0.588'></i>")
finish(edl)
