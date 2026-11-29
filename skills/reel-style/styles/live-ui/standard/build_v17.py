"""v17: "ta facture d'électricité est trop chère ? chaque État a son site officiel" in live-ui (Nov 4 2026 recording).
Real lines read Nov 4 2026: energycentral.com (SECC survey: 51% saw their electricity bills rise over the past year, 31% struggled
to pay at least once), finance.yahoo.com (GOBankingRates / American Home Shield: 54% don't think their electricity bills are reasonable),
the state sites (powertochoose.org = Public Utility Commission of Texas, papowerswitch.com = Pennsylvania PUC, mdelectricchoice.com =
Maryland PSC). Cut for accuracy: "Pour Ohio, c'est energychoiceohio.com" (that address redirects to igs.com, a private supplier; Ohio's
official site is energychoice.ohio.gov) and "Tu parles sur ce site" (unclear word). His screen recording (powertochoose.org) with his
zip code blurred everywhere (screen/blur.py). No music (his call Oct 31)."""
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v17_20261104_live_reel"
A = (WD / "assets").as_uri()
exec(open(Path(__file__).with_name("lu_helpers.py")).read())

CSS += """
/* a real page in a light window, scrolling, lines highlighted on his words */
.pg{position:relative;overflow:hidden;background:#fff}
.pg .sc{position:absolute;left:0;top:0;width:100%;animation:pg-sc .9s cubic-bezier(.5,0,.2,1) both}
@keyframes pg-sc{from{transform:translateY(var(--y0,0px))}to{transform:translateY(var(--y1))}}
.pg img{display:block;width:100%}
.pg .hl{position:absolute;background:rgba(255,227,26,.62);mix-blend-mode:multiply;border-radius:4px;transform-origin:left;animation:pg-hl .45s ease both}
@keyframes pg-hl{from{transform:scaleX(0)}}
.win.light .body.pgb{padding:0}
/* his screen recording, framed */
.scrn{position:absolute;border-radius:58px;overflow:hidden;border:9px solid #2c2c2c;box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 0 1px rgba(255,255,255,.08)}
.scrn img,.scrn video{display:block;width:100%}
.slab{position:absolute;left:0;right:0;text-align:center;font:600 30px 'JB';color:var(--grey);letter-spacing:.06em}
/* a crowd with some turning red */
.crowd.rd i b{color:var(--red);filter:drop-shadow(0 0 14px rgba(255,90,78,.9))}
.big{position:absolute;left:0;right:0;text-align:center;font:900 150px var(--ui);letter-spacing:-.04em;line-height:1}
.big.r{color:var(--red);text-shadow:0 0 40px rgba(255,90,78,.45)}
.big small{display:block;font:500 30px 'JB';letter-spacing:.04em;color:var(--grey);margin-top:14px}
/* agency rows */
.ag{position:absolute;left:110px;right:110px;display:flex;flex-direction:column;gap:18px}
.ag .r{display:flex;align-items:center;gap:24px;padding:22px 26px;border-radius:22px;background:#1e1e1e;border:1px solid var(--line);
  animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.ag .r .ic{width:84px;height:84px;border-radius:20px;background:rgba(255,255,255,.07);display:flex;align-items:center;justify-content:center;flex:none;font-size:48px;line-height:0}
.ag .r b{display:block;font:700 34px var(--ui)}.ag .r em{display:block;font:500 25px 'JB';font-style:normal;color:var(--grey);margin-top:6px}
.ag .r .bolt{margin-left:auto;width:64px;height:64px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  background:rgba(255,227,26,.14);box-shadow:0 0 0 1px rgba(255,227,26,.5),0 0 26px rgba(255,227,26,.35);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.4) both}
/* rate tags sorting, the cheapest lights up */
.rates{position:absolute;left:150px;right:150px;display:flex;flex-direction:column;gap:20px}
.rates .t{display:flex;align-items:center;justify-content:space-between;padding:22px 34px;border-radius:22px;background:#1e1e1e;border:1px solid var(--line);
  font:800 64px var(--ui);letter-spacing:-.02em;animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.rates .t span{font:500 26px 'JB';color:var(--grey)}
.rates .ok{background:#12291c;border-color:rgba(59,224,138,.6);color:var(--acc);box-shadow:0 0 40px rgba(59,224,138,.25);animation:lu-x .35s ease both}
/* official site rows */
.off{position:absolute;left:110px;right:110px;display:flex;flex-direction:column;gap:16px}
.off .r{display:flex;align-items:center;gap:22px;padding:20px 26px;border-radius:20px;background:#1e1e1e;border:1px solid var(--line);
  animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.off .r b{font:700 32px var(--ui);width:250px}.off .r span{font:500 28px 'JB';color:#fff}
.off .r i.k{margin-left:auto;width:50px;height:50px;border-radius:50%;background:var(--acc);color:#062b16;display:flex;align-items:center;justify-content:center;
  font-size:30px;line-height:0;box-shadow:0 0 20px rgba(59,224,138,.6);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.4) both}
"""

CSS += """
.rates .okc{width:54px;height:54px;border-radius:50%;background:var(--acc);color:#062b16;display:flex;align-items:center;justify-content:center;
  font-size:32px;line-height:0;box-shadow:0 0 22px rgba(59,224,138,.6)}
/* this reel only (his note Nov 4): he sits low in this recording, so show more of him. Format A moves his footage down 120 px
   instead of 370 (chest and hands show), the panel fades out higher, and the him-only shots stay unzoomed. */
body:has(.beat[style*="display: block"] .fmtA) #bg{transform:translateY(120px) !important}
body:has(.beat[style*="display: block"] .fmtC) #bg{transform:none !important}
#lu-panel{background:linear-gradient(180deg,var(--bgk) 0,var(--bgk) 860px,rgba(20,20,20,0) 1060px) !important}
"""
EC, YH, PA, MD = f"{A}/ec_page.png", f"{A}/yh_page.png", f"{A}/pa.png", f"{A}/md.png"
S_TX, S_ZIP = WD / "screen/clip_tx.mp4", WD / "screen/clip_zip.mp4"


def page(x, y, w, h, url, img, scrolls=(), marks=(), cls="in light"):
    """a real page (captured at 760 css px wide) in a light window; scrolls = [(t, y_css)], marks = [(t, [(l, t, w, h) css])]"""
    k = w / 760
    body = f"<img src='{img}'>" + "".join(
        f"<i class='hl' data-at='{t}' style='left:{l * k - 3:.0f}px;top:{tp * k - 2:.0f}px;width:{ww * k + 6:.0f}px;height:{hh * k + 4:.0f}px'></i>"
        for t, rects in marks for l, tp, ww, hh in rects)
    for n, (t, ycss) in enumerate(scrolls):   # nested wrappers, one scroll each
        y0 = -scrolls[n - 1][1] * k if n else 0
        body = f"<div class='sc' data-at='{t}' style='--y0:0px;--y1:{-(ycss * k) - y0:.0f}px'>{body}</div>"
    body = f"<div class='pg' style='height:{h}px'>{body}</div>"
    return win(x, y, w, url, body, cls).replace("<div class='body'>", "<div class='body pgb'>")


def screen(src, x, y, w):
    return f"<div class='scrn in' style='left:{x}px;top:{y}px;width:{w}px'><video class='shot' src='{src.as_uri()}' data-from='0'></video></div>"


def agencies(top, rows):
    return (f"<div class='ag' style='top:{top}px'>" + "".join(
        f"<div class='r' data-at='{t}'><div class='ic'><i data-icon='bank'></i></div><div><b>{st}</b><em>{name}</em></div>"
        f"<div class='bolt' data-at='{tb}'>{BOLT}</div></div>" for st, name, t, tb in rows) + "</div>")


BOLT = ("<svg viewBox='0 0 24 24' width='36' height='36' fill='#ffe31a' style='filter:drop-shadow(0 0 8px rgba(255,227,26,.8))'>"
        "<path d='M13.5 2 4 14h6.5L9.5 22 20 9.5h-6.6z'/></svg>")

# ---- hook: the bill went up ----
HOOK = "TA FACTURE D'ÉLECTRICITÉ EST TROP CHÈRE ?"
beat("hook: your electricity bill is too high?", 0.54, 3.80, "A",
     hook(HOOK, "ce que la plupart ne savent pas"))
# ---- the study: 51% saw their bill rise (energycentral.com, the headline then the line) ----
EC_R = {"51": [[547.8, 631, 146.3, 23], [25, 655, 429.4, 23]], "31": [[498, 655, 175.7, 23], [25, 679, 369.1, 23]]}
beat("51% saw their electricity bill rise (energycentral.com)", 3.80, 9.11, "B",
     page(90, 340, 900, 782, "energycentral.com/customer-engagement-experience/post/new-survey-finds-half", EC,
          scrolls=[(4.88, 300)], marks=[(6.22, EC_R["51"])]))
# ---- 31% struggled to pay: a crowd, a third goes red ----
beat("31% struggled to pay at least once: a third of the crowd goes red", 9.11, 13.70, "A",
     "<div class='big r in' style='top:250px'><span data-count='0:31' data-dur='.8' data-suf=' %' data-delay='0'>31 %</span>"
     "</div>"
     + crowd(205, 470, 9.20, 11.08, n=12, green=(1, 6, 10, 3)).replace("class='crowd'", "class='crowd rd'"))
beat("and that's not all", 14.00, 15.30, "C")
# ---- 54% think their bill isn't reasonable (finance.yahoo.com) ----
YH_R = [[[676.1, 1191.5 + 89, 55.1, 23], [16, 1219.5 + 89, 602.5, 23]]]
beat("54% don't think their electricity bill is reasonable (finance.yahoo.com)", 15.30, 21.80, "B",
     page(90, 340, 900, 782, "finance.yahoo.com/news/most-americans-overwhelmed-utility-bills", YH,
          scrolls=[(16.50, 960)], marks=[(19.60, YH_R[0])]))
beat("but here's what's interesting: what they don't know", 21.80, 25.14, "C")
# ---- every state has an agency that regulates electricity (real names) ----
beat("every state has a government agency regulating electric utilities", 25.14, 37.00, "A",
     agencies(260, [("Texas", "Public Utility Commission", 25.92, 35.06), ("Pennsylvanie", "Public Utility Commission", 26.36, 35.30),
                    ("Maryland", "Public Service Commission", 27.42, 35.54)]))
# ---- Texas: powertochoose.org, his screen recording (typing the address) ----
beat("Texas: powertochoose.org (his screen recording, typing the address)", 37.00, 41.18, "G",
     screen(S_TX, 290, 240, 500))
# ---- Pennsylvania, Maryland: the real sites ----
beat("Pennsylvania: papowerswitch.com", 41.18, 52.38, "A",
     page(90, 250, 900, 560, "papowerswitch.com", PA))
beat("Maryland: mdelectricchoice.com", 52.38, 63.00, "B",
     page(90, 340, 900, 782, "mdelectricchoice.com", MD))
# ---- put your zip code in, it shows every supplier and every price (his recording, zip blurred) ----
beat("zip code in, every supplier and price in your area (his recording, zip blurred)", 63.00, 72.90, "G",
     screen(S_ZIP, 290, 240, 500))
# ---- most people find a better rate ----
beat("most people find a better rate (rates from his recording)", 72.90, 76.40, "A",
     "<div class='rates' style='top:260px'>"
     "<div class='t' data-at='73.19'>12,4 ¢<span>/ kWh</span></div>"
     "<div class='t' data-at='73.54'>11,2 ¢<span>/ kWh</span></div>"
     "<div class='t' data-at='73.68' style='position:relative'>10,1 ¢<span>/ kWh</span>"
     "<div class='t ok' data-at='75.44' style='position:absolute;inset:-1px'>10,1 ¢<i class='okc'><i data-icon='check' data-stroke='3'></i></i></div></div></div>"
     "<div class='slab' style='top:690px'>powertochoose.org · à 1 000 kWh</div>")
beat("when they search on that site", 76.40, 79.92, "C")
# ---- every state's official site, made by the government ----
beat("an official site, made by the government", 79.92, 84.93, "A",
     "<div class='off' style='top:270px'>"
     "<div class='r' data-at='80.32'><b>Texas</b><span>powertochoose.org</span><i class='k' data-at='81.02'><i data-icon='check' data-stroke='3'></i></i></div>"
     "<div class='r' data-at='80.50'><b>Pennsylvanie</b><span>papowerswitch.com</span><i class='k' data-at='81.20'><i data-icon='check' data-stroke='3'></i></i></div>"
     "<div class='r' data-at='80.70'><b>Maryland</b><span>mdelectricchoice.com</span><i class='k' data-at='81.38'><i data-icon='check' data-stroke='3'></i></i></div></div>")
beat("hope that helps", 84.93, 85.9, "C")

CAPS = {"1.56": "y", "6.22": "r", "9.32": "y", "11.08": "r", "16.50": "y", "21.12": "r", "22.52": "y", "26.36": "y",
        "39.18": "y", "42.93": "y", "53.97": "y", "64.02": "y", "71.92": "y", "75.44": "g", "81.02": "g", "82.64": "y"}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i><i id='lu-face' data-x='0.483' data-y='0.646'></i>")

edl = base_edl("v17_20261104_live_reel.mp4", 0.54, 85.9)
edl.update({
    # the box (big windows): bigger, more of him, his cap over the window's bottom edge, the caption above the window
    "pop": {"scale": 0.83, "box_top": 1281, "cut_y": 1150, "bottom": 0, "radius": 40, "eye_drop": 90, "cap_y": 280},
    "keep": [[0.54, 13.75], [14.00, 14.90], [15.27, 29.98], [34.28, 36.70], [37.00, 40.96], [41.18, 44.78], [52.38, 56.10],
             [63.00, 72.90], [72.90, 79.95], [79.92, 84.64], [84.93, 85.6]],
    "fix": [{"at": 37.26, "w": "le"}, {"at": 39.18, "w": "powertochoose.org."}],
    "sfx": [
        {"at": 0.54, "file": "typing", "gain_db": -17}, {"at": 1.56, "file": RING, "gain_db": -26},
        {"at": 3.80, "file": "pop", "gain_db": -21}, {"at": 4.88, "file": "whoosh2", "gain_db": -23}, {"at": 6.22, "file": "tap", "gain_db": -21},
        {"at": 9.20, "file": BUBBLE, "gain_db": -27}, {"at": 11.08, "file": "stop", "gain_db": -21},
        {"at": 15.30, "file": "pop", "gain_db": -21}, {"at": 16.50, "file": "whoosh2", "gain_db": -23}, {"at": 19.60, "file": "tap", "gain_db": -21},
        {"at": 25.92, "file": "tap", "gain_db": -21}, {"at": 26.36, "file": "tap", "gain_db": -21}, {"at": 27.42, "file": "tap2", "gain_db": -21},
        {"at": 35.06, "file": PING, "gain_db": -24},
        {"at": 37.20, "file": "typing", "gain_db": -19},
        {"at": 41.18, "file": "pop", "gain_db": -21}, {"at": 52.38, "file": "pop", "gain_db": -21},
        {"at": 63.30, "file": "typing", "gain_db": -20},
        {"at": 73.19, "file": "tap", "gain_db": -21}, {"at": 73.54, "file": "tap", "gain_db": -21}, {"at": 73.68, "file": "tap2", "gain_db": -21},
        {"at": 75.44, "file": "tone", "gain_db": -22},
        {"at": 80.32, "file": "tap", "gain_db": -21}, {"at": 80.50, "file": "tap", "gain_db": -21}, {"at": 80.70, "file": "tap2", "gain_db": -21},
        {"at": 81.02, "file": "tone", "gain_db": -23},
    ],
    "css": CSS, "beats": beats,
})
finish(edl, tail=0.35)
