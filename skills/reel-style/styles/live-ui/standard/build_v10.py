"""v10: "Les 3 meilleures cartes de crédit si tu es étudiant" (v4's recording). Built on v9's helpers. Was v9: "Comment bien utiliser ta carte de crédit en 5 étapes" (v5's recording) in live-ui, from the v8 standard.
Real lines: Experian (30%), myFICO (payment history 35%), CFPB (pay in full, no interest), apple.com (iPhone 18 Pro),
Discover it vs Amex Blue Cash Everyday (read Oct 30 2026)."""
import json
import sys
from pathlib import Path

WD = Path.home() / "Documents/Claude Records/v10_20261030_live_reel"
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



Z = " class='z'"
# ---------------- v10: the 3 best student credit cards (v4's recording) ----------------
QS, SV, DS = f"{A}/capital-one-quicksilver.png", f"{A}/capital-one-savor.png", f"{A}/discover-it-student.png"
C1 = f"{A}/capital-one-logo-white.svg"
DLOGO = f"{A}/discover-logo-white.png"
COS = "capitalone.com/credit-cards/students"
DSC = "discover.com/credit-cards/student-credit-card/it-card"

CSS += """
.neq{position:absolute;left:0;right:0;display:flex;justify-content:center;align-items:flex-start;gap:40px}
.neq .side{width:400px;text-align:center}
.neq .side img{width:400px;border-radius:22px;display:block;box-shadow:0 24px 60px rgba(0,0,0,.55)}
.neq .side b{display:block;margin-top:18px;font:700 28px var(--ui)}
.neq .side.ok img{box-shadow:0 24px 60px rgba(0,0,0,.55),0 0 50px rgba(59,224,138,.35)}
.neq .side.ok b{color:var(--acc)}
.neq .side.no{filter:grayscale(.4) brightness(.6)}
.neq .sym{font:900 110px var(--sans);color:var(--red);text-shadow:0 0 30px rgba(255,90,78,.5);margin-top:70px;animation:lu-x .35s cubic-bezier(.2,.9,.3,1.3) both}
.big0{font:900 200px var(--ui);letter-spacing:-.05em;color:var(--acc);text-shadow:0 0 40px rgba(59,224,138,.45);line-height:1}
.cmp{position:absolute;left:150px;right:150px;display:flex;align-items:flex-end;justify-content:center;gap:120px;height:420px}
.cmp .col{width:220px;display:flex;flex-direction:column;align-items:center;gap:16px}
.cmp .bar{width:200px;border-radius:20px 20px 6px 6px;transform-origin:bottom;animation:lu-up .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes lu-up{from{transform:scaleY(0)}}
.cmp .v{font:800 64px var(--ui)}.cmp .l{font:600 26px var(--ui);color:var(--grey);text-align:center}
.prog{position:absolute;left:110px;width:860px}
.prog .trk{height:44px;border-radius:12px;background:rgba(255,255,255,.08);overflow:hidden;position:relative}
.prog .f{position:absolute;left:0;top:0;bottom:0;width:0;background:var(--acc);box-shadow:0 0 22px rgba(59,224,138,.55);animation:lu-pw 1s cubic-bezier(.2,.8,.2,1) both}
@keyframes lu-pw{to{width:100%}}
.prog .lab{display:flex;justify-content:space-between;margin-top:12px;font:600 26px 'JB';color:var(--grey)}
.bonus{display:inline-flex;align-items:center;gap:16px;padding:20px 30px;border-radius:24px;background:rgba(59,224,138,.14);border:1px solid rgba(59,224,138,.55);
  font:800 64px var(--ui);color:var(--acc);text-shadow:0 0 24px rgba(59,224,138,.5);animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.bonus .tot{display:inline-block;color:#fff;text-shadow:0 0 26px rgba(59,224,138,.75);animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.cbox{position:absolute;left:110px;right:110px;border-radius:26px;background:#1e1e1e;border:1px solid var(--line);padding:26px 30px;box-shadow:0 24px 60px rgba(0,0,0,.5)}
.cbox .who{display:flex;align-items:center;gap:16px;font:700 28px var(--ui)}
.cbox .who i{width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,#3BE08A,#00441B);display:block}
.cbox .q{margin-top:18px;font:600 34px var(--ui);line-height:1.3}
.cbox .q i{font-style:normal;opacity:0;animation:lu-tyin .01s linear var(--d) forwards}
.stack{position:absolute;display:flex;flex-direction:column;align-items:center;gap:10px}
.stack .c{width:220px;height:46px;border-radius:10px;background:linear-gradient(180deg,#3BE08A,#1f9e5c);box-shadow:0 0 18px rgba(59,224,138,.45);animation:lu-chip .35s cubic-bezier(.2,.9,.3,1.25) both}
.stack .c.m{background:linear-gradient(180deg,#ffd23f,#d6a400);box-shadow:0 0 18px rgba(255,210,63,.45)}
.stack b{font:800 48px var(--ui)}
"""


def neq(top, l_img, l_txt, r_img, r_txt, t_sym, t_r=None):
    return (f"<div class='neq' style='top:{top}px'>"
            f"<div class='side ok in'><img src='{l_img}'><b>{l_txt}</b></div>"
            f"<div class='sym' data-at='{t_sym}'>≠</div>"
            f"<div class='side no fade'{at(t_r or t_sym)}><img src='{r_img}'><b>{r_txt}</b></div></div>")


def rank_head(n, logo, name, top=250, logo_w=230):
    return (f"<div class='ab in' style='left:110px;top:{top}px;display:flex;align-items:center;gap:26px'>"
            f"<div class='rkb' style='position:relative'>#{n}</div><div><img src='{logo}' style='width:{logo_w}px;display:block'>"
            f"<div class='sub' style='margin-top:8px;font-size:26px'>{name}</div></div></div>")


def bonus_scene(t50, t100, t3m, src_line, url, top=300):
    return (win(90, top, 900, url,
                f"<div class='sub' style='font-size:26px;color:#fff;line-height:1.35'>“{src_line}”</div>")
            + f"<div class='ab' style='left:110px;top:{top + 300}px'><div class='bonus' data-at='{t50}'>+$50</div></div>"
            + f"<div class='prog in' style='top:{top + 460}px'><div class='trk'><div class='f' data-at='{t100}'></div></div>"
            f"<div class='lab'><span>$0</span><span class='fade' data-at='{t3m}'>3 premiers mois</span><span>$100 dépensés</span></div></div>")


CARD_TRAY = [QS, SV, DS]
REV = [32.71, 89.12, 169.28]
HOOK = "3 meilleures cartes de crédit"
letters = "".join(f"<i{Z if k == len(HOOK) - 1 else ''} style='--d:{k * 1.1 / len(HOOK):.3f}s'>{c}</i>" for k, c in enumerate(HOOK))
HW = 240
HFROM = [(540 - 1.5 * HW - 30 + k * (HW + 30), 700, HW, (-6, 0, 6)[k]) for k in range(3)]

# ---- the hook: three "?" cards land on "trois meilleures cartes" ----
beat("hook: 3 best credit cards if you're a student", 19.48, 30.51, "A",
     f"<div class='lu-hook'><div class='t'>{letters}</div><div class='sub y'>[ si tu es étudiant ]</div></div>"
     + "".join(card(CARD_TRAY[k], x, y, w, r, 20.82, "", "?", "q", mystery=True) for k, (x, y, w, r) in enumerate(HFROM)))
# ---- #3 Quicksilver Rewards for Students ----
beat("#3 Quicksilver Student", 30.51, 35.76, "A",
     rank_head(3, C1, "Quicksilver Rewards for Students", 260)
     + card(QS, 290, 470, 500, -3, 32.71, "", None))
beat("not the regular Quicksilver", 35.76, 48.73, "G",
     neq(470, QS, "Quicksilver Rewards for Students", QS, "Quicksilver Rewards", 36.16, 37.84))
beat("$0 annual fee (capitalone.com)", 48.73, 56.96, "B",
     win(90, 270, 900, COS, f"<div class='row' style='justify-content:space-between'><img class='logo' src='{C1}' style='height:44px'>"
         f"<img src='{QS}' style='width:150px;border-radius:9px'></div><div class='h2' style='margin-top:12px;font-size:30px'>Quicksilver Rewards for Students</div>")
     + "<div class='ab' style='left:0;right:0;top:640px;text-align:center'><div class='big0 fade' data-at='49.32'>$0</div>"
       "<div class='sub fade' data-at='51.92' style='font-size:34px;margin-top:10px'>annual fee</div></div>")
beat("1.5% cash back on every purchase", 56.96, 63.74, "A",
     card(QS, 290, 270, 500, -3, None, "", None)
     + chips(620, [("1.5%", "Cash back on every purchase", "Quicksilver Rewards for Students", 57.86)])
     + "<div class='ab fade' data-at='63.24' style='left:700px;top:290px'><div class='fee0'><i data-icon='check' data-stroke='3'></i>très bien</div></div>")
beat("most cards 1%, they give 1.5%", 63.74, 71.68, "G",
     "<div class='cmp' style='top:480px'>"
     "<div class='col'><div class='v' style='color:rgba(255,255,255,.6)'>1%</div><div class='bar' data-at='65.04' style='height:200px;background:rgba(255,255,255,.18)'></div><div class='l'>la plupart des cartes</div></div>"
     "<div class='col'><div class='v' style='color:var(--acc)'>1.5%</div><div class='bar' data-at='66.98' style='height:300px;background:var(--acc);box-shadow:0 0 30px rgba(59,224,138,.5)'></div><div class='l'>Quicksilver Student</div></div></div>")
beat("$50 if you spend $100 in 3 months", 71.68, 83.96, "B",
     bonus_scene(73.76, 75.52, 76.52, "Earn a $50 cash bonus after spending $100 on purchases within the first 3 months from account opening.", COS, 270))
# ---- #2 Savor Rewards for Students ----
beat("nothing compared to the second card", 83.96, 87.0, "C")
beat("#2 Savor Student", 87.0, 91.28, "A",
     rank_head(2, C1, "Savor Rewards for Students", 260) + card(SV, 290, 470, 500, -3, 89.12, "", None))
beat("not the regular Savor", 91.28, 101.86, "G",
     neq(470, SV, "Savor Rewards for Students", SV, "Savor Rewards", 91.76, 92.96))
beat("$0 annual fee, 1% (capitalone.com)", 101.86, 112.57, "B",
     win(90, 270, 900, COS, f"<div class='row' style='justify-content:space-between'><img class='logo' src='{C1}' style='height:44px'>"
         f"<img src='{SV}' style='width:150px;border-radius:9px'></div><div class='h2' style='margin-top:12px;font-size:30px'>Savor Rewards for Students</div>"
         "<div class='earn' data-at='102.76' style='animation:lu-glow .4s ease both'><div class='x5'>$0</div><div><b>Annual fee</b><span>tu as la carte gratuitement</span></div></div>"
         "<div class='earn' data-at='106.68' style='animation:lu-glow .4s ease both'><div class='x5'>1%</div><div><b>On other purchases</b><span>tous les achats</span></div></div>"))
beat("and 5% on one category (his words)", 112.57, 127.5, "A",
     "<div class='ab' style='left:0;right:0;top:330px;text-align:center'><div class='big0 fade' data-at='112.86'>5%</div>"
     "<div class='sub fade' data-at='114.74' style='font-size:34px;margin-top:10px'>sur une catégorie</div></div>")
beat("3% dining, groceries (not Walmart), streaming (capitalone.com)", 127.5, 151.65, "B",
     win(90, 270, 900, COS, f"<div class='row'><img class='logo' src='{C1}' style='height:44px'></div>"
         "<div class='sub' style='margin-top:16px;font-size:26px;color:#fff;line-height:1.35'>“3% cash back at grocery stores, on dining &amp; entertainment and 1% on other purchases”</div>"
         "<div class='sub fade' data-at='134.04' style='margin-top:12px;font-size:22px;line-height:1.35'>The 3% grocery earn is limited to purchases made at grocery stores, <b style='color:var(--red)'>excluding superstores like Walmart® and Target®</b></div>")
     + "<div class='ab' style='left:110px;right:110px;top:720px;display:flex;flex-direction:column;gap:14px'>"
     + "".join(f"<div class='buy' data-at='{t}'><div class='ic'>{ICO[i]}</div><b>{l}</b><span style='color:var(--acc);font-size:30px;font-weight:800'>3%</span></div>"
               for t, i, l in ((130.54, "fork", "Restos"), (132.86, "cart", "Courses"), (138.3, "burger", "Streaming")))
     + "</div>")
beat("$50 for students too", 151.65, 163.58, "G",
     bonus_scene(154.02, 155.94, 157.0, "Earn a $50 cash bonus after spending $100 on purchases within the first 3 months from account opening.", COS, 330))
# ---- #1 Discover it Student Cash Back ----
beat("and #1, my best card for beginners", 163.58, 168.42, "C")
beat("#1 Discover it Student: the reveal", 168.42, 172.51, "G",
     "<div class='rkb in' style='left:110px;top:300px'>#1<small>DISCOVER</small></div>"
     + f"<img class='ab fade' data-at='169.28' src='{DLOGO}' style='left:560px;top:320px;width:400px'>"
     + "<div class='flip' style='left:270px;top:480px;width:540px;height:339px'><div class='inner' data-at='169.28'>"
     f"<div class='face'><img src='{DS}' style='filter:brightness(0)'><div class='myst'>?</div></div>"
     f"<div class='face back glowc'><img src='{DS}'></div></div></div>"
     + "<div class='ab fade' data-at='170.64' style='left:0;right:0;top:860px;text-align:center;font:700 34px var(--ui)'>Discover it® Student Cash Back</div>")
beat("I don't have it, don't do like me", 172.51, 178.16, "A",
     card(DS, 290, 300, 500, -3, None, "glowc", None)
     + "<div class='ab' style='left:600px;top:290px'><div class='fee0' data-at='173.5' style='background:rgba(255,90,78,.16);border-color:rgba(255,90,78,.6);color:#fff'>pas la mienne</div></div>"
     + "<div class='ab' style='left:110px;top:680px'><div class='fee0' data-at='177.0'><i data-icon='check' data-stroke='3'></i>commence avec celle-ci</div></div>")
beat("the best for beginners and students", 178.16, 185.83, "B",
     card(DS, 270, 300, 540, 0, None, "glowc", None)
     + "<div class='ab' style='left:110px;top:720px;display:flex;gap:18px'><div class='fee0' data-at='179.42'><i data-icon='check' data-stroke='3'></i>débutants</div>"
       "<div class='fee0' data-at='180.58'><i data-icon='check' data-stroke='3'></i>étudiants</div></div>")
beat("not the regular Discover it", 185.83, 197.11, "G",
     neq(470, DS, "Discover it® Student Cash Back", DS, "Discover it® Cash Back", 186.28, 188.24))
beat("$0 fee, 1%, 5% each quarter (discover.com)", 197.11, 241.6, "B",
     win(90, 260, 900, DSC, f"<div class='row' style='justify-content:space-between'><img src='{DLOGO}' style='height:34px'><img src='{DS}' style='width:150px;border-radius:9px'></div>"
         "<div class='earn' data-at='197.46' style='animation:lu-glow .4s ease both'><div class='x5'>$0</div><div><b>No annual fee</b><span>Discover it® Student Cash Back</span></div></div>"
         "<div class='earn' data-at='200.52' style='animation:lu-glow .4s ease both'><div class='x5'>1%</div><div><b>All other purchases</b><span>Plus, earn 1% cash back on all other purchases.</span></div></div>"
         "<div class='earn' data-at='206.54' style='animation:lu-glow .4s ease both'><div class='x5'>5%</div><div><b>Everyday purchases, each quarter</b><span>at different places you shop each quarter, up to the quarterly maximum when you activate</span></div>"
         "<div class='btn' id='act' style='margin-left:auto;height:60px;min-width:180px;padding:0 20px;font-size:24px;flex:none'>Activate"
         "<div class='ok' data-at='216.9'><i data-icon='check' data-stroke='3'></i>Activé</div></div></div>")
     + cursor(216.0, 900, 1150, "#act", click=216.82))
beat("Cashback Match: doubled the first year (discover.com)", 241.6, 264.55, "G",
     win(90, 300, 900, DSC, f"<div class='row'><img src='{DLOGO}' style='height:34px'></div>"
         "<div class='h2' style='margin-top:14px;font-size:34px;color:var(--acc)'>Unlimited Cashback Match</div>"
         "<div class='sub' style='margin-top:8px;font-size:24px'>all the cash back you earn in your first year, matched</div>")
     + "<div class='stack' style='left:200px;top:640px'>" + "".join(f"<div class='c' data-at='{247.24 + k * 0.12:.2f}'></div>" for k in range(4)) + "<b style='color:var(--acc)'>500$</b></div>"
     + "<div class='ab fade' data-at='249.7' style='left:500px;top:700px;font:900 90px var(--sans);color:#fff'>+</div>"
     + "<div class='stack' style='left:640px;top:640px'>" + "".join(f"<div class='c m' data-at='{250.02 + k * 0.12:.2f}'></div>" for k in range(4)) + "<b style='color:#ffd23f'>500$</b></div>"
     + "<div class='ab' style='left:0;right:0;top:1000px;text-align:center'><div class='bonus' data-at='254.6'>×2<span class='tot' data-at='263.84'>= 1000$</span></div></div>")
beat("0% intro APR for 6 months (discover.com)", 264.55, 281.89, "B",
     win(90, 280, 900, DSC, f"<div class='row'><img src='{DLOGO}' style='height:34px'></div>"
         "<div class='h2' style='margin-top:14px;font-size:30px'>Intro APR Offer</div>"
         "<div class='earn' data-at='269.80' style='animation:lu-glow .4s ease both'><div class='x5'>0%</div><div><b>intro APR for 6 months on purchases</b><span>Discover it® Student Cash Back</span></div></div>")
     + "<div class='prog in' style='top:780px'><div class='trk'><div class='f' data-at='272.49' style='animation-duration:1.4s'></div></div>"
       "<div class='lab'><span>mois 1</span><span>6 premiers mois</span><span>mois 6</span></div></div>")
Q = "Quelle sera ta première carte d'étudiant ?"
qletters = "".join(f"<i style='--d:{k * 1.2 / len(Q):.3f}s'>{c}</i>" for k, c in enumerate(Q))
beat("tell me: your first student card? (comment)", 281.89, 285.7, "A",
     f"<div class='cbox in' style='top:420px'><div class='who'><i></i>the creator</div><div class='q'>{qletters}</div></div>")
beat("hope that helps: him, centred", 285.7, 287.0, "C")

FACES = {"nothing compared to the second card": (0.592, 0.524), "and #1, my best card for beginners": (0.559, 0.530),
         "hope that helps: him, centred": (0.584, 0.538)}
for b in beats:
    if b["note"] in FACES:
        fx, fy = FACES[b["note"]]
        b["html"] = b["html"].replace("<i class='fmtC'></i>", f"<i class='fmtC' data-x='{fx}' data-y='{fy}'></i>")
CAPS = {"19.90": "y", "21.10": "y", "32.71": "y", "36.16": "r", "49.32": "g", "55.28": "g", "57.86": "g", "65.04": "r",
        "66.98": "g", "73.76": "g", "89.12": "y", "91.76": "r", "102.76": "g", "105.44": "g", "112.86": "g", "128.10": "g",
        "134.58": "r", "154.02": "g", "158.28": "g", "166.38": "y", "169.28": "y", "172.51": "r", "177.12": "r",
        "186.00": "r", "197.46": "g", "206.54": "g", "242.60": "g", "254.60": "g", "269.76": "g"}
TRAY = {"w": 130, "gap": 28,
        "cards": [{"img": CARD_TRAY[k], "at": REV[k], "tag": n, "from": HFROM[k]} for k, n in enumerate(("Quicksilver", "Savor", "Discover it"))]}
beats[0]["html"] += ("<i id='lu-caps' data-map='" + json.dumps(CAPS) + "'></i>"
                     "<i id='lu-face' data-x='0.512' data-y='0.546'></i>"
                     "<i id='lu-tray' data-cfg='" + json.dumps(TRAY).replace("'", "&#39;") + "'></i>")

edl = {
    "keep": [[19.48, 23.12], [30.51, 40.07], [48.73, 67.7], [70.97, 80.3], [83.96, 94.44], [101.86, 115.65], [127.5, 140.37],
             [151.65, 180.98], [185.83, 191.07], [197.11, 209.24], [215.99, 218.18], [241.6, 245.68], [247.24, 254.79],
             [263.80, 267.05], [269.70, 274.13], [281.89, 286.36]],
    "output": str(WD / "v10_20261030_live_reel.mp4"),
    "style": "live-ui", "glass": True, "max_pause": 0.15,
    "caption_style": "mono", "caption_anim": "none", "caption_y": 960, "auto_punch": False,
    "pop": {"scale": 0.86, "box_top": 1360, "bottom": 0, "radius": 40, "eye_drop": 90, "cap_y": 1212},
    "fix": [{"at": 21.1, "w": "meilleures"}, {"at": 89.12, "w": "Savor"}, {"at": 93.66, "w": "Savor"}, {"at": 162.36, "w": "la"},
            {"at": 169.82, "w": "it"}, {"at": 188.88, "w": "it"}, {"at": 189.99, "w": "Cash Back"}, {"at": 216.86, "w": "trimestriellement."},
            {"at": 217.92, "w": ""}],
    "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": 19.48, "end": 287.0, "amount": 15}],
    "sfx": [
        {"at": 19.48, "file": "typing", "gain_db": -17}, {"at": 20.82, "file": RING, "gain_db": -26},
        {"at": 32.71, "file": "pop", "gain_db": -19}, {"at": 36.16, "file": "stop", "gain_db": -21},
        {"at": 49.32, "file": "tap", "gain_db": -20}, {"at": 57.86, "file": "tap", "gain_db": -20},
        {"at": 65.04, "file": "tap", "gain_db": -21}, {"at": 66.98, "file": "tap2", "gain_db": -20},
        {"at": 73.76, "file": "tone", "gain_db": -21}, {"at": 75.52, "file": "tap", "gain_db": -21},
        {"at": 89.12, "file": "pop", "gain_db": -19}, {"at": 91.76, "file": "stop", "gain_db": -21},
        {"at": 102.76, "file": "tap", "gain_db": -21}, {"at": 106.68, "file": "tap2", "gain_db": -21}, {"at": 112.86, "file": "tap", "gain_db": -20},
        {"at": 130.54, "file": "tap", "gain_db": -21}, {"at": 132.86, "file": "tap2", "gain_db": -21}, {"at": 134.58, "file": "stop", "gain_db": -21},
        {"at": 138.3, "file": "tap", "gain_db": -21}, {"at": 154.02, "file": "tone", "gain_db": -21},
        {"at": 169.28, "file": "whoosh2", "gain_db": -20}, {"at": 173.5, "file": "stop", "gain_db": -21},
        {"at": 186.28, "file": "stop", "gain_db": -21}, {"at": 197.46, "file": "tap", "gain_db": -21}, {"at": 200.52, "file": "tap2", "gain_db": -21},
        {"at": 206.54, "file": "tap", "gain_db": -21}, {"at": 216.82, "file": "click", "gain_db": -18},
        {"at": 247.24, "file": "tap", "gain_db": -21}, {"at": 250.02, "file": "tap2", "gain_db": -21}, {"at": 254.6, "file": "tone", "gain_db": -21},
        {"at": 269.8, "file": "tap", "gain_db": -21}, {"at": 281.9, "file": "typing", "gain_db": -12},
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
