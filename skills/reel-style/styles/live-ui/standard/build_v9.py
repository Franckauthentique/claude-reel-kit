"""v9: "Comment bien utiliser ta carte de crédit en 5 étapes" (v5's recording) in live-ui, from the v8 standard.
Real lines: Experian (30%), myFICO (payment history 35%), CFPB (pay in full, no interest), apple.com (iPhone 18 Pro),
Discover it vs Amex Blue Cash Everyday (read Oct 30 2026)."""
import json
import sys
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v9_20261030_live_reel"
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



# ---------------- v9 ----------------
from urllib.parse import quote
FICO, EXP, CFPB = f"{A}/myfico-logo-white.svg", f"{A}/experian-logo-white.svg", f"{A}/cfpb-logo-white.png"
IPHONE = f"{A}/iphone-18-pro.jpg"

CSS += """
/* generic cards (debit / credit), not a brand: plain charcoal metal */
.gc{position:absolute;width:400px;height:252px;border-radius:24px;background:linear-gradient(135deg,#3b3b3b,#1d1d1d 55%,#2c2c2c);
  border:1px solid rgba(255,255,255,.2);box-shadow:0 30px 70px rgba(0,0,0,.6);color:#fff}
.gc.cr{background:linear-gradient(135deg,#0b5a2a,#00441B 50%,#03301a);border-color:rgba(59,224,138,.6);box-shadow:0 30px 70px rgba(0,0,0,.6),0 0 50px rgba(59,224,138,.3)}
.gc .nm{position:absolute;left:30px;top:26px;font:800 26px var(--ui);letter-spacing:.2em;color:rgba(255,255,255,.9)}
.gc .chip{position:absolute;left:30px;top:96px;width:56px;height:42px;border-radius:8px;background:linear-gradient(135deg,#dcc78d,#9a8350)}
.gc .num{position:absolute;left:30px;bottom:26px;font-family:'JB';font-size:22px;letter-spacing:.12em;color:rgba(255,255,255,.65)}
/* the step title of each step */
.stt{position:absolute;left:110px;right:110px;display:flex;align-items:center;gap:30px}
.stt .rkb{position:relative}
.stt h3{font:800 50px var(--ui);letter-spacing:-.02em;color:#fff;line-height:1.08}
.stt .rkb{flex:none}
.stt h3 em{display:block;font:500 28px 'JB';font-style:normal;color:var(--grey);letter-spacing:.04em;margin-top:8px}
/* purchase rows with a card tap */
.buy{display:flex;align-items:center;gap:22px;padding:20px 26px;border-radius:20px;background:#1e1e1e;border:1px solid var(--line);
  animation:lu-chip .4s cubic-bezier(.2,.9,.3,1.25) both}
.buy .ic{width:70px;height:70px;border-radius:18px;background:rgba(255,255,255,.07);display:flex;align-items:center;justify-content:center;flex:none}
.buy .ic svg{width:40px;height:40px}
.buy b{font:700 32px var(--ui)}.buy span{margin-left:auto;display:flex;align-items:center;gap:12px;font:600 24px var(--ui);color:var(--acc)}
.buy span i{width:46px;height:30px;border-radius:6px;background:linear-gradient(135deg,#0b5a2a,#00441B);border:1px solid rgba(59,224,138,.6);display:block}
/* utilisation gauge */
.gauge{position:absolute;left:110px;width:860px}
.gauge .trk{position:relative;height:64px;border-radius:16px;background:rgba(255,255,255,.08);overflow:hidden}
.gauge .f{position:absolute;left:0;top:0;bottom:0;border-radius:16px;width:var(--w0);background:var(--acc);box-shadow:0 0 24px rgba(59,224,138,.5)}
.gauge .mark{position:absolute;left:30%;top:-14px;bottom:-14px;width:4px;background:#fff;border-radius:2px}
.gauge .ml{position:absolute;left:30%;top:-58px;transform:translateX(-50%);font:700 28px 'JB';color:#fff}
.gauge .lab{display:flex;justify-content:space-between;margin-top:14px;font:500 24px 'JB';color:var(--grey)}
.gauge .pct{position:absolute;right:0;top:-62px;font:800 48px var(--ui)}
@keyframes lu-gw{to{width:var(--w1)}}
@keyframes lu-gred{to{background:var(--red);box-shadow:0 0 24px rgba(255,90,78,.6)}}
@keyframes lu-ggreen{to{background:var(--acc);box-shadow:0 0 24px rgba(59,224,138,.5)}}
/* FICO bars */
.bars{display:flex;flex-direction:column;gap:14px;margin-top:22px}
.bars .br{display:flex;align-items:center;gap:18px;font:600 26px var(--ui)}
.bars .br .lbl{width:300px;color:rgba(255,255,255,.75)}
.bars .br .t{flex:1;height:30px;border-radius:9px;background:rgba(255,255,255,.07);position:relative;overflow:hidden}
.bars .br .t i{position:absolute;left:0;top:0;bottom:0;border-radius:9px;background:rgba(255,255,255,.35);width:0;animation:lu-bw .7s cubic-bezier(.2,.8,.2,1) both}
.bars .br .p{width:80px;text-align:right;font-weight:800}
.bars .br.hot .t i{background:var(--acc);box-shadow:0 0 18px rgba(59,224,138,.6)}
.bars .br.hot .lbl,.bars .br.hot .p{color:var(--acc)}
@keyframes lu-bw{to{width:var(--w)}}
/* radio options (statement payment) */
.opt{display:flex;align-items:center;gap:20px;padding:22px 26px;border-radius:20px;border:1px solid var(--line);background:#1e1e1e;margin-top:14px;font:600 30px var(--ui)}
.opt .rd{width:34px;height:34px;border-radius:50%;border:3px solid rgba(255,255,255,.4);position:relative;flex:none}
.opt .rd i{position:absolute;inset:5px;border-radius:50%;background:var(--acc);transform:scale(0);animation:lu-rd .25s cubic-bezier(.2,.9,.3,1.4) both}
@keyframes lu-rd{to{transform:scale(1)}}
.opt.sel{animation:lu-glow .4s ease both}
.opt em{margin-left:auto;font:500 22px 'JB';font-style:normal;color:var(--grey)}
/* the five "?" step tiles (big, before the row takes over) */
.tile{position:absolute;border-radius:20px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.6),inset 0 0 0 2px rgba(255,255,255,.38);
  background:#050505;display:flex;align-items:center;justify-content:center;font:900 64px var(--sans);color:rgba(255,255,255,.55);
  animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
/* tiers: better card, better perks */
.tier{position:absolute;width:300px;height:189px;border-radius:20px;border:1px solid rgba(255,255,255,.2);box-shadow:0 24px 60px rgba(0,0,0,.6)}
.pp{animation:lu-pp .45s ease both}
@keyframes lu-pp{0%{color:rgba(255,255,255,.35)}60%{color:#fff;filter:drop-shadow(0 0 18px rgba(255,255,255,.9));transform:scale(1.12)}100%{color:#fff;filter:drop-shadow(0 0 10px rgba(255,255,255,.55))}}
.vs{position:absolute;left:0;right:0;text-align:center;font:900 90px var(--sans);color:var(--red);text-shadow:0 0 30px rgba(255,90,78,.5);animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
"""

# small inline icons for purchases (white line icons)
ICO = {
    "cart": "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='M3 4h2l2.4 11h11l2-8H6.2'/><circle cx='10' cy='19.5' r='1.4'/><circle cx='17' cy='19.5' r='1.4'/></svg>",
    "fuel": "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M4 21h12M7 9h6M15 8l3 3v7a1.5 1.5 0 0 0 3 0V9l-3-3'/></svg>",
    "fork": "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='M7 3v8a2 2 0 0 0 2 2v8M5 3v5M9 3v5M17 3c-2 2-2.5 5-2.5 8h2.5v10'/></svg>",
    "burger": "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='M4 11a8 6 0 0 1 16 0zM3.5 14.5h17M5 18h14a1.5 1.5 0 0 1-1.5 2h-11A1.5 1.5 0 0 1 5 18z'/></svg>",
}


def gcard(x, y, kind, t=None, rot=0, cls="in"):
    nm, c = ("DÉBIT", "") if kind == "debit" else ("CRÉDIT", " cr")
    return (f"<div class='ab {cls}' style='left:0;top:0'{at(t)}><div class='gc{c}' style='left:{x}px;top:{y}px;transform:rotate({rot}deg)'>"
            f"<div class='nm'>{nm}</div><div class='chip'></div><div class='num'>•••• ••••</div></div></div>")


def tile_svg(n, label, icon_path):
    """a step tile for the row: dark card, big green number, the step's word"""
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='360' height='227' viewBox='0 0 360 227'>"
           f"<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#2c2c2c'/><stop offset='1' stop-color='#171717'/></linearGradient></defs>"
           f"<rect width='360' height='227' rx='22' fill='url(#g)'/><rect x='1.5' y='1.5' width='357' height='224' rx='21' fill='none' stroke='#3BE08A' stroke-opacity='.75' stroke-width='3'/>"
           f"<text x='30' y='120' font-family='Helvetica Neue,Arial' font-weight='800' font-size='96' fill='#3BE08A'>{n}</text>"
           f"<g transform='translate(270 34) scale(2.6)' fill='none' stroke='#fff' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'><path d='{icon_path}'/></g>"
           f"<text x='30' y='190' font-family='Helvetica Neue,Arial' font-weight='700' font-size='38' fill='#fff'>{label}</text></svg>")
    return "data:image/svg+xml;utf8," + quote(svg)


STEPS = [("1", "Au quotidien", "M3 4h2l2.4 11h11l2-8H6.2"),
         ("2", "Sous 30 %", "M4 20L20 4M7 7h.01M17 17h.01"),
         ("3", "À temps", "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 2"),
         ("4", "Payer 100 %", "M4 12.5 9.5 18 20 6"),
         ("5", "Cashback", "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM14.5 9.2c-.6-.8-1.5-1.2-2.5-1.2-1.4 0-2.5.8-2.5 2s1.1 1.7 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2c-1 0-1.9-.4-2.5-1.2")]
TILES = [tile_svg(*s) for s in STEPS]
REVEAL = [46.77, 89.59, 113.14, 136.84, 171.42]   # the word that opens each step
TW = 170   # the big tiles' width in the "5 étapes" scene
TX0 = (1080 - (5 * TW + 4 * 22)) / 2
TFROM = [(TX0 + k * (TW + 22), 640, TW, 0) for k in range(5)]


def step_title(n, title, sub, top=250, t=None):
    return (f"<div class='stt in' style='top:{top}px'{at(t)}><div class='rkb'>#{n}</div>"
            f"<h3>{title}<em>{sub}</em></h3></div>")


def gauge(top, w0, w1=None, t1=None, red_at=None, green_at=None, label=""):
    anim = []
    if w1 is not None:
        anim.append(f"lu-gw .6s cubic-bezier(.2,.8,.2,1) both")
    f_style = f"--w0:{w0}%;--w1:{w1 if w1 is not None else w0}%"
    f = f"<div class='f' style='{f_style}{';animation:' + anim[0] if anim else ''}' {('data-at=' + repr(str(t1))) if t1 else ''}></div>"
    extra = ""
    if red_at:
        extra += f"<div class='f' style='--w0:{w1}%;--w1:{w1}%;width:{w1}%;animation:lu-gred .3s ease both' data-at='{red_at}'></div>"
    return (f"<div class='gauge in' style='top:{top}px'><div class='ml'>30 %</div><div class='trk'>{f}{extra}<div class='mark'></div></div>"
            f"<div class='lab'><span>0 %</span><span>{label}</span><span>100 %</span></div></div>")


# ---------------- the scenes ----------------
HOOK = "Jette ta carte de débit"
Z = " class='z'"
letters = "".join(f"<i{Z if k == len(HOOK) - 1 else ''} style='--d:{k * 1.1 / len(HOOK):.3f}s'>{c}</i>" for k, c in enumerate(HOOK))

beat("hook: jette ta carte de débit, utilise ta carte de crédit", 8.5, 12.3, "A",
     f"<div class='lu-hook'><div class='t'>{letters}</div><div class='sub y'>[ utilise ta carte de crédit ]</div></div>"
     + gcard(150, 600, "debit", 9.28, -6) + x_mark(9.78, 300, 660, 110)
     + gcard(560, 610, "credit", 11.04, 5))
beat("everyone says credit, not debit, to build your score", 12.3, 17.78, "G",
     "<div class='ppl in' style='position:absolute;left:150px;width:780px;top:420px;display:flex;flex-wrap:wrap;gap:22px;justify-content:center'>"
     + "".join(f"<i data-icon='user' class='pp' data-at='{12.31 + k * 0.06:.2f}' style='font-size:84px;color:rgba(255,255,255,.35)'></i>" for k in range(8)) + "</div>"
     + gcard(130, 660, "credit", 14.24, -4) + "<div class='ab' style='left:180px;top:940px'><div class='fee0' data-at='14.24'><i data-icon='check' data-stroke='3'></i>Crédit</div></div>"
     + gcard(550, 660, "debit", 15.42, 4) + x_mark(15.56, 690, 720, 100)
     + "<div class='ab fade' data-at='17.1' style='left:0;right:0;top:1000px;text-align:center;font:700 34px var(--ui);color:var(--acc)'>→ ton crédit score</div>")
beat("but how exactly? 5 steps (the five tiles)", 17.78, 46.72, "B",
     "<div class='ab in' style='left:0;right:0;top:300px;text-align:center;font:800 76px var(--ui);letter-spacing:-.02em'>Comment<br>exactement ?</div>"
     + "".join(f"<div class='tile' data-at='{21.98 + k * 0.07:.2f}' style='left:{x:.0f}px;top:{y}px;width:{w}px;height:{w * .63:.0f}px'>?</div>"
               for k, (x, y, w, r) in enumerate(TFROM)))
# ---- step 1: everyday purchases, not what you can't afford ----
beat("step 1 title", 46.72, 49.19, "A", step_title(1, "Utiliser ta carte de crédit pour les transactions quotidiennes", "courses, essence, resto", 280))
beat("step 1: groceries, gas, restaurant, fast food", 49.19, 56.3, "B",
     "<div class='ab' style='left:110px;right:110px;top:270px;display:flex;flex-direction:column;gap:16px'>"
     + "".join(f"<div class='buy' data-at='{t}'><div class='ic'>{ICO[i]}</div><b>{l}</b><span><i></i>Crédit ✓</span></div>"
               for t, i, l in ((50.14, "cart", "Courses"), (50.98, "fuel", "Carburant"), (54.24, "fork", "Restaurant"), (54.84, "burger", "Fast food")))
     + "</div>")
beat("step 1: switch the default card from debit to credit", 56.3, 64.1, "A",
     win(110, 260, 860, "Wallet · Carte par défaut",
         "<div class='h2' style='font-size:32px'>Carte par défaut</div>"
         "<div class='opt'><div class='rd'></div>Carte de débit<em>avant</em></div>"
         "<div class='opt sel' data-at='62.22' style='animation:lu-glow .4s ease both'><div class='rd'><i data-at='62.22'></i></div>Carte de crédit<em>maintenant</em></div>")
     + cursor(61.4, 900, 900, ".opt.sel .rd", click=62.1))
beat("not what you can't afford", 64.1, 66.06, "C")
beat("not the latest iPhone you can't afford (apple.com)", 66.06, 89.55, "B",
     f"<img class='ab in' src='{IPHONE}' style='left:40px;top:250px;width:1000px;border-radius:24px'>"
     + win(140, 760, 800, "apple.com/iphone",
           "<div class='row' style='justify-content:space-between'><div><div class='h1' style='font-size:40px'>iPhone 18 Pro</div>"
           "<div class='sub'>The ultimate performance and camera of any iPhone</div></div>"
           "<div style='font:800 44px var(--ui)'>From $1199</div></div>"
           "<div class='btn' id='buyip' style='margin-top:20px;height:76px'>Payer avec la carte de crédit</div>")
     + cursor(69.6, 900, 1200, "#buyip", click=70.38)
     + x_mark(71.3, 480, 905, 110))
# ---- step 2: utilisation under 30% ----
beat("step 2 title", 89.55, 96.16, "A", step_title(2, "Garder ton utilisation de crédit sous 30 %", "de ta limite de crédit", 280))
beat("step 2: the 30% line (experian.com)", 96.16, 104.58, "G",
     win(90, 330, 900, "experian.com/blogs/ask-experian/credit-utilization-rate",
         f"<div class='row'><img class='logo' src='{EXP}' style='height:46px'></div>"
         "<div class='sub' style='margin-top:18px;font-size:27px;color:#fff;line-height:1.35'>“30% is the point at which it starts to have a more pronounced negative effect on your credit score.”</div>")
     + gauge(860, 0, 22, 98.74, red_at=None, label="ton utilisation")
     + "<div class='ab fade' data-at='103.62' style='left:0;top:0'><div class='gauge' style='top:860px'><div class='trk' style='background:none'>"
       "<div class='f' data-at='103.62' style='--w0:22%;--w1:46%;width:22%;animation:lu-gw .6s cubic-bezier(.2,.8,.2,1) both,lu-gred .3s ease both'></div></div></div></div>")
beat("step 2: pay it back down to 30%", 104.58, 113.1, "B",
     "<div class='ab in' style='left:110px;right:110px;top:300px;font:700 40px var(--ui)'>Ton utilisation</div>"
     + "<div class='gauge in' style='top:470px'><div class='ml'>30 %</div><div class='trk'>"
       "<div class='f' style='--w0:46%;--w1:28%;width:46%;background:var(--red);animation:lu-gw .7s cubic-bezier(.2,.8,.2,1) both,lu-ggreen .4s ease both' data-at='105.5'></div>"
       "<div class='mark'></div></div><div class='lab'><span>0 %</span><span></span><span>100 %</span></div></div>"
     + "<div class='ab' style='left:110px;top:640px'><div class='btn' id='pay2' style='width:420px;height:84px'>Payer maintenant"
       "<div class='ok' data-at='105.45'><i data-icon='check' data-stroke='3'></i>Payé</div></div></div>"
     + cursor(104.6, 900, 1150, "#pay2", click=105.38))
# ---- step 3: always pay on time ----
beat("step 3 title", 113.1, 117.2, "A", step_title(3, "Toujours payer ta dette de crédit à temps", "le facteur n°1 de ton score", 280))
beat("step 3: paid on time", 117.2, 121.06, "B",
     win(140, 300, 800, "Relevé · Carte de crédit",
         "<div class='row' style='justify-content:space-between'><div><div class='sub'>Date d'échéance</div><div class='h1' style='font-size:40px'>Paiement du mois</div></div>"
         "<div class='ico'><i data-icon='calendar'></i></div></div>"
         "<div class='btn' style='margin-top:26px'>Payer<div class='ok' data-at='119.8'><i data-icon='check' data-stroke='3'></i>Payé à temps</div></div>"))
beat("step 3: payment history 35% (myfico.com)", 121.06, 123.94, "G",
     win(90, 330, 900, "myfico.com/credit-education/whats-in-your-credit-score",
         f"<div class='row'><img class='logo' src='{FICO}' style='height:52px'></div>"
         "<div class='bars'>"
         + "".join(f"<div class='br{' hot' if k == 0 else ''}'><div class='lbl'>{l}</div><div class='t'><i style='--w:{p * 2.6}%;animation-delay:{k * .08}s'></i></div><div class='p'>{p}%</div></div>"
                   for k, (l, p) in enumerate((("Payment history", 35), ("Amounts owed", 30), ("Length of history", 15), ("New credit", 10), ("Credit mix", 10))))
         + "</div><div class='sub fade' data-at='122.1' style='margin-top:22px;font-size:24px;color:#fff;line-height:1.35'>“Payment history is the most influential factor in FICO® Scores, accounting for 35% of the calculation.”</div>"))
beat("so always pay on time", 123.94, 136.8, "C")
# ---- step 4: pay it in full ----
beat("step 4: pay the full balance", 136.8, 146.21, "A",
     step_title(4, "Payer ta carte à 100 %", "à la fin du mois, pas le minimum", 250)
     + "<div class='ab in' style='left:110px;right:110px;top:470px'>"
       "<div class='opt'><div class='rd'></div>Paiement minimum<em>intérêts</em></div>"
       "<div class='opt sel' data-at='140.32' style='animation:lu-glow .4s ease both'><div class='rd'><i data-at='140.32'></i></div>Solde total<em>0 intérêt</em></div></div>"
     + cursor(139.5, 900, 900, ".opt.sel .rd", click=140.25))
beat("step 4: no interest (consumerfinance.gov)", 146.21, 171.22, "G",
     win(90, 330, 900, "consumerfinance.gov/ask-cfpb/grace-period",
         f"<div class='row'><img class='logo' src='{CFPB}' style='height:52px'></div>"
         "<div class='sub' style='margin-top:18px;font-size:27px;color:#fff;line-height:1.35'>“you can avoid paying interest on new purchases if you pay your balance in full by the due date.”</div>")
     + "<div class='flow r in' style='top:860px'><div class='lbl'>Intérêts</div><div class='end'><i data-icon='bank'></i></div>"
       "<div class='lane'><i style='animation-delay:0s'></i><i style='animation-delay:.4s'></i><i style='animation-delay:.8s'></i><div class='cut' data-at='148.92'></div></div>"
       "<div class='end'><i data-icon='user'></i></div><div class='amt'>−$</div></div>"
     + x_mark(149.0, 480, 885, 110))
# ---- step 5: maximise your cash back ----
beat("step 5 title", 171.22, 178.78, "A", step_title(5, "Maximiser tes cashbacks", "avec la bonne carte", 280))
beat("step 5: a better card, better perks", 178.78, 183.92, "B",
     "".join(f"<div class='ab in' style='left:0;top:0' data-at='{t}'><div class='tier' style='left:{x}px;top:{y}px;background:{bg}'></div></div>"
             for t, x, y, bg in ((179.2, 120, 620, "linear-gradient(135deg,#3a3a3a,#1d1d1d)"), (179.56, 390, 500, "linear-gradient(135deg,#9aa0a8,#5b6068)"),
                                 (179.84, 660, 380, "linear-gradient(135deg,#0b5a2a,#00441B)")))
     + "<div class='ab fade' data-at='181.22' style='left:660px;top:300px'><div class='fee0'><i data-icon='sparkle'></i>+ avantages</div></div>")
beat("step 5: Discover vs American Express", 183.92, 193.2, "G",
     f"<div class='ab in' style='left:80px;top:300px;width:430px' data-at='184.82'><img src='{DISC_LOGO}' style='width:300px;display:block'>"
     f"<img src='{DISC}' style='width:430px;border-radius:22px;margin-top:20px;box-shadow:0 0 50px rgba(255,96,0,.3)'>"
     "<div class='chip' style='margin-top:20px'><b style='font-size:40px;width:80px'>5%</b><span style='font-size:24px'>Each quarter<em>when you activate</em></span></div></div>"
     + "<div class='vs' data-at='188.74' style='top:520px'>≠</div>"
     + f"<div class='ab fade' data-at='191.87' style='left:570px;top:300px;width:430px'><img src='{AMEX_LOGO}' style='height:44px;display:block;margin-top:8px'>"
     f"<img src='{BCE}' style='width:430px;border-radius:22px;margin-top:28px;box-shadow:0 0 50px rgba(47,123,216,.35)'>"
     "<div class='chip' style='margin-top:20px'><b style='font-size:40px;width:80px'>3%</b><span style='font-size:24px'>U.S. supermarkets<em>Blue Cash Everyday</em></span></div></div>")
beat("hope that helps (all five steps shown)", 193.2, 194.2, "C")

CAPS = {"9.46": "r", "11.44": "g", "14.24": "g", "15.56": "r", "21.98": "y", "50.14": "y", "66.50": "y", "67.88": "r",
        "98.74": "g", "103.08": "r", "105.38": "g", "116.66": "y", "119.80": "g", "122.10": "y", "148.92": "r",
        "173.08": "g", "174.06": "g", "179.56": "y", "187.41": "y", "191.87": "y"}
TRAY = {"w": 112, "gap": 20, "start": REVEAL[0],
        "cards": [{"img": TILES[k], "at": REVEAL[k], "tag": STEPS[k][1], "from": TFROM[k]} for k in range(5)]}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i>"
                     "<i id='lu-face' data-x='0.466' data-y='0.553'></i>"
                     "<i id='lu-tray' data-cfg='" + json.dumps(TRAY).replace("'", "&#39;") + "'></i>")

edl = {
    "keep": [[8.5, 16.2], [16.94, 22.62], [46.72, 55.55], [56.33, 58.27], [59.22, 63.95], [64.1, 72.15], [89.55, 90.2],
             [94.5, 110.6], [113.1, 126.62], [136.8, 141.74], [146.21, 149.86], [171.22, 174.6], [178.78, 193.9]],
    "output": str(WD / "v9_20261030_live_reel.mp4"),
    "style": "live-ui", "glass": True, "max_pause": 0.15,
    "caption_style": "mono", "caption_anim": "none", "caption_y": 960, "auto_punch": False,
    "pop": {"scale": 0.86, "box_top": 1360, "bottom": 0, "radius": 40, "eye_drop": 90, "cap_y": 1212},
    "fix": [{"at": 8.55, "w": "Jette"}, {"at": 50.98, "w": "carburer,"}, {"at": 66.5, "w": "iPhone"}, {"at": 118.32, "w": "payer"},
            {"at": 119.8, "w": "à temps."}, {"at": 123.94, "w": "Donc,"}, {"at": 126.22, "w": "à temps."}, {"at": 140.32, "w": "payer"},
            {"at": 171.96, "w": "cinq."}, {"at": 173.08, "w": "Maximise"}, {"at": 173.92, "w": "tes"}, {"at": 187.41, "w": "Discover,"}],
    "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": 8.5, "end": 194.2, "amount": 15}],
    "sfx": [
        {"at": 8.55, "file": "typing", "gain_db": -5}, {"at": 9.78, "file": "stop", "gain_db": -20}, {"at": 11.04, "file": RING, "gain_db": -26},
        {"at": 14.24, "file": "tap", "gain_db": -21}, {"at": 15.56, "file": "stop", "gain_db": -20},
        {"at": 21.98, "file": "pop", "gain_db": -20},
        {"at": 46.77, "file": "whoosh2", "gain_db": -21}, {"at": 50.14, "file": "tap", "gain_db": -21}, {"at": 50.98, "file": "tap2", "gain_db": -21},
        {"at": 54.24, "file": "tap", "gain_db": -21}, {"at": 54.84, "file": "tap2", "gain_db": -21}, {"at": 62.1, "file": "click", "gain_db": -18},
        {"at": 70.38, "file": "click", "gain_db": -18}, {"at": 71.3, "file": "stop", "gain_db": -19},
        {"at": 89.59, "file": "whoosh2", "gain_db": -21}, {"at": 98.74, "file": "tap", "gain_db": -21}, {"at": 103.62, "file": "stop", "gain_db": -20},
        {"at": 105.38, "file": "click", "gain_db": -18},
        {"at": 113.14, "file": "whoosh2", "gain_db": -21}, {"at": 119.8, "file": "tone", "gain_db": -21}, {"at": 122.1, "file": "tap", "gain_db": -21},
        {"at": 136.84, "file": "whoosh2", "gain_db": -21}, {"at": 140.25, "file": "click", "gain_db": -18}, {"at": 148.92, "file": "stop", "gain_db": -20},
        {"at": 171.42, "file": "whoosh2", "gain_db": -21}, {"at": 179.84, "file": "pop", "gain_db": -20}, {"at": 184.82, "file": "tap", "gain_db": -21},
        {"at": 188.74, "file": "stop", "gain_db": -21}, {"at": 191.87, "file": "tap2", "gain_db": -21},
    ],
    "css": CSS,
    "beats": beats,
}
music = sorted((WD / "music").rglob("*.wav"))
if music:
    edl["music"] = {"file": str(music[0]), "level": -16, "duck": True}

# tight cuts from his words, locked (the v8 standard)
info = json.loads((WD / "words.json").read_text())
WORDS = [w for w in info["words"] if w["w"].strip()]
SIL = info["silences"]
GAP = 0.15


def tight(keep):
    out = []
    for s0, e0 in keep:
        ws = [w for w in WORDS if s0 - 0.02 <= w["s"] < e0 - 0.05]   # a word that starts inside the range is kept whole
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
        prev_e = max([w["e"] for w in WORDS if w["e"] <= a + 0.01 and w is not g[0]] or [a - 1])
        next_s = min([w["s"] for w in WORDS if w["s"] >= b - 0.01 and w is not g[-1]] or [b + 1])
        st = max(a - 0.06, sil_end - 0.04, prev_e)      # never start inside the word before
        en = min(b + 0.08, sil_start + 0.03, next_s)    # never end inside the word after
        rng.append([round(st, 3), round(max(en, b + 0.02), 3)])
    return rng


edl["keep"] = tight(edl["keep"])
edl["keep"][-1][1] = round(edl["keep"][-1][1] + 0.3, 3)   # hold the end shot a beat
edl["locks"] = sorted({x for r in edl["keep"] for x in r})
(WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))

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
print("beats", len(B), "edges", [round(b["start"], 2) for b in B])
print("keep", len(K), "ranges")
