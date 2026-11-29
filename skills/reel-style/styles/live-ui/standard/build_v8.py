"""v8: "4 meilleures cartes de crédit pour te faire payer par la banque" in live-ui, from the v7 standard.
Capital One Savor Rewards, Apple Card (Goldman Sachs Bank USA), Amex Blue Cash Everyday, Discover it Cash Back
(real card art, logos and page lines read Oct 30 2026)."""
import json
import sys
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v8_20261030_live_reel"
A = (WD / "assets").as_uri()
SAVOR, APPLE, BCE, DISC = f"{A}/capital-one-savor.png", f"{A}/apple-card-wallet.png", f"{A}/amex-blue-cash-everyday.png", f"{A}/discover-it.png"
C1_LOGO, AMEX_LOGO, DISC_LOGO = f"{A}/capital-one-logo-white.svg", f"{A}/amex-logo-white.svg", f"{A}/discover-logo-white.png"
RING = str(Path.home() / ".claude/skills/reel-style/styles/live-ui/assets/ring-short.wav")

CSS = """
.tag.c1{background:#cc2427;color:#fff}.tag.ap{background:#f2f2f7;color:#111}.tag.bce{background:#2f7bd8;color:#fff}
.tag.dc{background:#ff6000;color:#fff}.tag.q{background:#2a2a2a;color:rgba(255,255,255,.8);box-shadow:0 0 0 1px rgba(255,255,255,.3)}
.myst{position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 2px rgba(255,255,255,.38);display:flex;align-items:center;
  justify-content:center;font:900 64px var(--sans);color:rgba(255,255,255,.55)}
/* rank badge */
.rkb{position:absolute;font:900 120px var(--sans);letter-spacing:-.04em;color:#fff;line-height:1}
.rkb small{display:block;font:500 26px 'JB';letter-spacing:.14em;color:var(--grey);margin-top:6px}
/* reward chips that pop in on his words */
.chips{position:absolute;left:110px;right:110px;display:flex;flex-direction:column;gap:16px}
.chip{display:flex;align-items:center;gap:22px;padding:18px 24px;border-radius:20px;background:#1e1e1e;border:1px solid var(--line);
  animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
@keyframes lu-chip{from{opacity:0;transform:translateX(-40px) scale(.96)}}
.chip b{font:800 50px var(--ui);letter-spacing:-.03em;color:var(--acc);width:120px;text-shadow:0 0 18px rgba(59,224,138,.45)}
.chip span{font:600 29px var(--ui)}.chip span em{display:block;font-style:normal;font-weight:500;font-size:22px;color:var(--grey);margin-top:3px}
.fee0{display:inline-flex;align-items:center;gap:12px;padding:12px 22px;border-radius:999px;background:rgba(59,224,138,.14);
  border:1px solid rgba(59,224,138,.5);color:var(--acc);font:700 28px var(--ui);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
/* money flow: coins travelling along a line between the bank and him */
.flow{position:absolute;left:110px;width:860px;height:170px;border-radius:24px;background:#1e1e1e;border:1px solid var(--line);
  display:flex;align-items:center;padding:0 34px;gap:22px}
.flow .end{width:92px;height:92px;border-radius:24px;display:flex;align-items:center;justify-content:center;font-size:50px;flex:none;
  background:rgba(255,255,255,.07);box-shadow:0 0 0 1px var(--line)}
.flow .lane{position:relative;flex:1;height:8px;border-radius:4px;background:rgba(255,255,255,.08)}
.flow .lane i{position:absolute;top:-11px;width:30px;height:30px;border-radius:50%;animation:lu-coin 1.2s linear infinite}
@keyframes lu-coin{from{left:0;opacity:0}12%{opacity:1}88%{opacity:1}to{left:calc(100% - 30px);opacity:0}}
.flow.g .lane i{background:var(--acc);box-shadow:0 0 16px rgba(59,224,138,.8)}
.flow.r .lane i{background:var(--red);box-shadow:0 0 16px rgba(255,90,78,.8);animation-direction:reverse}
.flow.r .cut{transform-origin:right}
.flow .lbl{position:absolute;left:0;right:0;top:-48px;text-align:center;font:700 28px var(--ui)}
.flow.g .lbl{color:var(--acc)}.flow.r .lbl{color:var(--red)}
.flow .amt{font:800 44px var(--ui);width:110px;text-align:right}
.flow.g .amt{color:var(--acc)}.flow.r .amt{color:var(--red)}
.cut{position:absolute;left:0;right:0;top:50%;height:6px;margin-top:-3px;background:var(--red);border-radius:3px;transform-origin:left;
  box-shadow:0 0 14px rgba(255,90,78,.7);animation:lu-stk .35s ease both}
.flow.dead{animation:lu-dim .5s ease both}
/* the "?" card flips over into the real one */
.flip{position:absolute;perspective:1600px}
.flip .face{position:absolute;inset:0;backface-visibility:hidden;border-radius:26px;overflow:hidden}
.flip .inner{position:absolute;inset:0;transform-style:preserve-3d;animation:lu-flip .7s cubic-bezier(.3,.7,.2,1) both}
@keyframes lu-flip{from{transform:rotateY(0)}to{transform:rotateY(180deg)}}
.flip .back{transform:rotateY(180deg)}
.flip img{width:100%;height:100%;display:block}
.glowc{box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 70px rgba(255,96,0,.35)}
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


def win(x, y, w, url, inner, cls="in", extra=""):
    return (f"<div class='ab {cls} win' style='left:{x}px;top:{y}px;width:{w}px' {extra}><div class='bar'><i class='d'></i><i class='d'></i><i class='d'></i>"
            f"<div class='url'>{LOCK}{url}</div></div><div class='body'>{inner}</div></div>")


def card(src, x, y, w, rot=0, t=None, glow="", tag=None, tagcls="", mystery=False, cls="in"):
    tg = f"<div class='tag {tagcls}' style='left:16px;top:-24px'>{tag}</div>" if tag else ""
    r = f"{w * .055:.0f}px"
    return (f"<div class='ab {cls}' style='left:0;top:0'{at(t)}><div class='ab' style='left:{x:.0f}px;top:{y:.0f}px;transform:rotate({rot}deg)'>"
            f"<div style='position:relative;border-radius:{r}'><img class='amx {glow}' src='{src}' style='position:relative;width:{w}px;border-radius:{r}"
            + (";filter:brightness(0);box-shadow:none" if mystery else "") + "'>"
            + ("<div class='myst'>?</div>" if mystery else "") + f"</div>{tg}</div></div>")


def four(cx, cy, t=None, w=200, mystery=True):
    """the four cards fanned: Savor, Apple Card, Blue Cash Everyday, Discover (a '?' until its reveal)"""
    k = w / 200
    xs = [(-430, 20, -10), (-205, -25, -4), (20, -25, 4), (245, 20, 10)]
    if mystery == "all":   # the hook (his idea, Oct 30): four "?" silhouettes, revealed one by one in the tray
        imgs = [SAVOR, f"{A}/apple-card.png", BCE, DISC]
        return "".join(card(im, cx + a * k, cy + b * k, w, r, t, "", "?", "q", mystery=True) for im, (a, b, r) in zip(imgs, xs))
    out = card(SAVOR, cx + xs[0][0] * k, cy + xs[0][1] * k, w, xs[0][2], t, "", "Savor", "c1")
    out += card(f"{A}/apple-card.png", cx + xs[1][0] * k, cy + xs[1][1] * k, w, xs[1][2], t, "", "Apple Card", "ap")
    out += card(BCE, cx + xs[2][0] * k, cy + xs[2][1] * k, w, xs[2][2], t, "", "Blue Cash", "bce")
    out += (card(DISC, cx + xs[3][0] * k, cy + xs[3][1] * k, w, xs[3][2], t, "", "?", "q", mystery=True) if mystery
            else card(DISC, cx + xs[3][0] * k, cy + xs[3][1] * k, w, xs[3][2], t, "glowc", "Discover it", "dc"))
    return out


def chips(top, rows):
    """reward lines from the issuer's page: rows = [(rate, line, sub, t)]"""
    return (f"<div class='chips' style='top:{top}px'>" + "".join(
        f"<div class='chip'{at(t)}><b>{r}</b><span>{l}<em>{s}</em></span></div>" for r, l, s, t in rows) + "</div>")


def x_mark(t, x, y, s=120):
    return f"<div class='x' data-at='{t}' style='left:{x}px;top:{y}px;width:{s}px;height:{s}px;font-size:{s * .55:.0f}px'><i data-icon='cross' data-stroke='3'></i></div>"


beats = []


def beat(note_, s, e, fmt, html=""):
    layout = {"A": "full", "B": "pop", "C": "full", "G": "broll"}[fmt]
    pre = "<div class='fmtA'></div>" if fmt == "A" else ("<i class='fmtC'></i>" if fmt == "C" else "")
    beats.append({"note": note_, "start": s, "end": e, "layout": layout, "html": pre + "<div class='ui'>" + html + "</div>"})


HOOK = "4 meilleures cartes de crédit"
Z = " class='z'"
letters = "".join(f"<i{Z if k == len(HOOK) - 1 else ''} style='--d:{k * 1.1 / len(HOOK):.3f}s'>{c}</i>" for k, c in enumerate(HOOK))

# ---------- the hook: typed title, the four real cards land on "4 meilleures cartes" (ring); Discover kept as a "?" ----------
beat("hook: typed title, 4 cards land (Discover = ?)", 20.1, 22.92, "A",
     f"<div class='lu-hook'><div class='t'>{letters}</div><div class='sub y'>[ pour te faire payer par la banque ]</div></div>"
     + four(560, 700, t=20.4, w=190, mystery="all"))
# ---------- the promise: the bank pays you (green flow) instead of you paying it interest (red flow, cut) ----------
beat("bank pays you instead of interest, let's go", 22.92, 29.1, "G",
     "<div class='flow g in' style='top:520px'><div class='lbl'>Cashback</div><div class='end'><i data-icon='bank'></i></div>"
     "<div class='lane'><i style='animation-delay:0s'></i><i style='animation-delay:.4s'></i><i style='animation-delay:.8s'></i></div>"
     "<div class='end' style='color:var(--acc)'><i data-icon='user'></i></div><div class='amt'>+$</div></div>"
     "<div class='ab fade' data-at='23.64' style='left:0;top:0'><div class='flow r' style='top:800px'><div class='lbl'>Intérêts</div>"
     "<div class='end'><i data-icon='bank'></i></div><div class='lane'><i style='animation-delay:0s'></i><i style='animation-delay:.4s'></i>"
     "<i style='animation-delay:.8s'></i><div class='cut' data-at='24.14'></div></div><div class='end'><i data-icon='user'></i></div>"
     "<div class='amt'>−$</div></div></div>"
     + x_mark(24.3, 480, 825, 110))
# ---------- #1 Capital One Savor ----------
beat("#1 Capital One Savor (capitalone.com)", 29.1, 32.9, "B",
     "<div class='rkb in' style='left:110px;top:250px'>#1<small>CAPITAL ONE</small></div>"
     + f"<img class='ab in' src='{C1_LOGO}' style='left:720px;top:262px;width:250px'>"
     + card(SAVOR, 300, 440, 480, -3, 29.15, "", None)
     + chips(780, [("3%", "Grocery stores & dining", "unlimited", 29.6), ("3%", "Entertainment & streaming", "unlimited", 29.92),
                   ("1%", "All other purchases", "+ $0 annual fee", 30.2)]))
# ---------- #2 Apple Card ----------
beat("#2 Apple Card (apple.com)", 32.9, 39.65, "A",
     "<div class='rkb in' style='left:110px;top:250px'>#2<small>APPLE CARD</small></div>"
     + f"<img class='ab in' src='{APPLE}' style='left:540px;top:250px;width:430px;border-radius:30px;box-shadow:0 30px 80px rgba(0,0,0,.6)'>"
     + chips(640, [("3%", "Daily Cash at Apple", "and select merchants with Apple Pay", 33.28),
                   ("2%", "Daily Cash with Apple Pay", "apple.com/apple-card", 34.9)])
     + "<div class='ab fade' data-at='35.8' style='left:110px;top:520px'><div class='fee0' style='background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.3);color:#fff'>Goldman Sachs Bank USA</div></div>"
     + "<div class='ab fade' data-at='34.0' style='left:110px;top:430px'><div class='fee0'><i data-icon='check' data-stroke='3'></i>No fees</div></div>")
# ---------- #3 Amex Blue Cash Everyday ----------
beat("#3 Amex Blue Cash Everyday (americanexpress.com)", 39.65, 45.15, "B",
     win(90, 250, 900, "americanexpress.com/us/credit-cards/card/blue-cash-everyday",
         f"<div class='row' style='justify-content:space-between'><div class='row' style='gap:18px'><div class='rkb' style='position:relative;font-size:64px'>#3</div>"
         f"<img class='logo' src='{AMEX_LOGO}'></div><img src='{BCE}' style='width:170px;border-radius:10px'></div>"
         "<div class='h2' style='margin-top:12px;font-size:32px'>Blue Cash Everyday® Card</div>"
         + chips(0, [("3%", "U.S. supermarkets", "up to $6,000 a year, then 1%", 40.26), ("3%", "U.S. online retail", "up to $6,000 a year, then 1%", 40.64),
                     ("3%", "U.S. gas stations", "up to $6,000 a year, then 1%", 41.22)]).replace("class='chips' style='top:0px'", "class='chips' style='position:relative;left:0;right:0;margin-top:22px'")
         + "<div class='fade' data-at='41.68' style='margin-top:20px'><div class='fee0'><i data-icon='check' data-stroke='3'></i>No Annual Fee</div></div>"))
# ---------- #4 Discover it Cash Back: the "?" flips into the real card ----------
beat("#4 Discover it Cash Back: the reveal (discover.com)", 45.15, 49.45, "G",
     "<div class='rkb in' style='left:110px;top:300px'>#4<small>DISCOVER</small></div>"
     + f"<img class='ab fade' data-at='45.64' src='{DISC_LOGO}' style='left:560px;top:320px;width:400px'>"
     + "<div class='flip' style='left:270px;top:480px;width:540px;height:341px'><div class='inner' data-at='45.64'>"
     f"<div class='face'><img src='{DISC}' style='filter:brightness(0)'><div class='myst'>?</div></div>"
     f"<div class='face back glowc'><img src='{DISC}'></div></div></div>"
     + "<div class='chips' style='top:860px'>"
       "<div class='chip' data-at='46.5'><b>5%</b><span>Everyday purchases, each quarter<em>up to the quarterly maximum when you activate</em></span>"
       "<div class='btn' id='act' style='margin-left:auto;height:64px;min-width:200px;padding:0 22px;font-size:26px;flex:none'>Activate"
       "<div class='ok' data-at='47.0'><i data-icon='check' data-stroke='3'></i>Activé</div></div></div>"
       "<div class='chip' data-at='47.58'><b>1%</b><span>All other purchases<em>+ Cashback Match, no annual fee</em></span></div></div>"
     + cursor(46.15, 900, 1250, '#act', click=46.95))
# ---------- the end: all four, revealed (loops to the opening) ----------
beat("hope that helps: him only, centred", 49.45, 50.55, "C")

CAPS = {"21.74": "g", "24.14": "r", "29.92": "y", "31.07": "y", "32.95": "y", "40.64": "y", "45.64": "y", "25.28": "g"}
k4 = 190 / 200
FROM = [(560 + a * k4, 700 + b * k4, 190, r) for a, b, r in [(-430, 20, -10), (-205, -25, -4), (20, -25, 4), (245, 20, 10)]]
TRAY = {"w": 120, "gap": 26, "cards": [
    {"img": SAVOR, "at": 29.92, "tag": "Savor", "from": FROM[0]},
    {"img": f"{A}/apple-card.png", "at": 32.95, "tag": "Apple Card", "from": FROM[1]},
    {"img": BCE, "at": 40.64, "tag": "Blue Cash Everyday", "from": FROM[2]},
    {"img": DISC, "at": 45.64, "tag": "Discover it", "from": FROM[3]}]}
beats[0]["html"] += "<i id='lu-tray' data-cfg='" + json.dumps(TRAY) + "'></i>"
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i>"
                     "<i id='lu-face' data-x='0.535' data-y='0.531'></i>")

edl = {
    "keep": [[20.1, 25.86], [29.11, 30.46], [32.91, 33.78], [34.61, 36.86], [39.68, 42.32], [45.18, 49.0], [49.44, 50.23]],
    "output": str(WD / "v8_20261030_live_reel.mp4"),
    "style": "live-ui",
    "glass": True,
    "max_pause": 0.15,
    "caption_style": "mono",
    "caption_anim": "none",
    "caption_y": 960,
    "auto_punch": False,
    "pop": {"scale": 0.86, "box_top": 1360, "bottom": 0, "radius": 40, "eye_drop": 90, "cap_y": 1212},
    "fix": [{"at": 20.4, "w": "meilleures"}, {"at": 36.26, "w": ""}, {"at": 36.54, "w": "Sachs."},
            {"at": 45.22, "w": "Et"}, {"at": 45.64, "w": "Discover"}],
    "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": 20.1, "end": 50.25, "amount": 15}],
    "sfx": [
        {"at": 20.14, "file": "typing", "gain_db": -5},
        {"at": 20.4, "file": RING, "gain_db": -26},
        {"at": 22.95, "file": "whoosh2", "gain_db": -22}, {"at": 23.64, "file": "tap", "gain_db": -21},
        {"at": 24.14, "file": "stop", "gain_db": -20},
        {"at": 29.15, "file": "pop", "gain_db": -19}, {"at": 29.6, "file": "tap", "gain_db": -21}, {"at": 29.92, "file": "tap2", "gain_db": -21},
        {"at": 30.2, "file": "tap", "gain_db": -21},
        {"at": 32.95, "file": "pop", "gain_db": -20}, {"at": 33.28, "file": "tap", "gain_db": -21}, {"at": 34.0, "file": "tone", "gain_db": -22},
        {"at": 34.9, "file": "tap2", "gain_db": -21}, {"at": 35.8, "file": "tap", "gain_db": -21},
        {"at": 39.72, "file": "pop", "gain_db": -20}, {"at": 40.26, "file": "tap", "gain_db": -21}, {"at": 40.64, "file": "tap2", "gain_db": -21},
        {"at": 41.22, "file": "tap", "gain_db": -21}, {"at": 41.68, "file": "tone", "gain_db": -22},
        {"at": 45.64, "file": "whoosh2", "gain_db": -20}, {"at": 46.95, "file": "click", "gain_db": -18}, {"at": 46.5, "file": "tap", "gain_db": -21},
        {"at": 47.58, "file": "tap2", "gain_db": -21},
    ],
    "css": CSS,
    "beats": beats,
}
music = sorted((WD / "music").rglob("*.wav"))
if music:
    edl["music"] = {"file": str(music[0]), "level": -16, "duck": True}
# tight cuts (his call Oct 30: "make the cuts tighter"): edges from his words, not from the silence map. Each group of
# words with no gap over GAP starts 0.06 s before its first word and ends just after its last (never past the silence
# start + 0.03), and every edge is locked so the renderer's snap (which adds ~0.2 s of air) leaves it alone.
info = json.loads((WD / "words.json").read_text())
WORDS = [w for w in info["words"] if w["w"].strip()]
SIL = info["silences"]
GAP = 0.15


def tight(keep):
    out = []
    for s0, e0 in keep:
        ws = [w for w in WORDS if s0 - 0.02 <= w["s"] and w["e"] <= e0 + 0.06]
        grp = []
        for w in ws:
            if grp and w["s"] - grp[-1]["e"] > GAP:
                out.append(grp); grp = []
            grp.append(w)
        if grp:
            out.append(grp)
    rng = []
    for g in out:
        a, b = g[0]["s"], g[-1]["e"]
        sil_end = max([y for x, y in SIL if y <= a + 0.02] or [a - 1])
        sil_start = min([x for x, y in SIL if x >= b - 0.02] or [b + 1])
        st = max(a - 0.06, sil_end - 0.04)
        en = min(b + 0.08, sil_start + 0.03)
        rng.append([round(st, 3), round(max(en, b + 0.02), 3)])
    return rng


edl["keep"] = tight(edl["keep"])
edl["keep"][-1][1] = 50.55   # hold him a beat after "Hope that helps." (the end shot)
edl["locks"] = sorted({x for r in edl["keep"] for x in r})
(WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))

# snap every scene edge onto its footage cut (the v7 standard)
sys.path.insert(0, str(Path.home() / ".claude/skills/reel-editor/scripts"))
import render
K = render.plan(WD / "edl.json", log=lambda *a: None).keep


def snap(t):
    for k, (a, b) in enumerate(K):
        if t < a:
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
    x["end"] = y["start"] = snap(y["start"])
B[-1]["end"] = K[-1][1]
(WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
print("beats", len(B), "edges", [round(b["start"], 2) for b in B], "keep", [[round(a, 2), round(b, 2)] for a, b in K])
