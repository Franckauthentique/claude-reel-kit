# live-ui helpers (from build_v10.py). The reel builder sets WD and A, then exec()s this file.
import json, sys
from pathlib import Path
from urllib.parse import quote
RING = str(Path.home() / ".claude/skills/reel-style/styles/live-ui-v2/assets/ring-short.wav")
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


def finish(edl, extra_print=True, tail=0):
    """tight locked cuts from his words, snapped scene edges (the v8 standard), writes edl.json"""
    info = json.loads((WD / "words.json").read_text())
    WORDS = [w for w in info["words"] if w["w"].strip()]
    SIL = info["silences"]
    GAP = 0.15

    def tight(keep):
        out = []
        for s0, e0 in keep:
            ws = [w for w in WORDS if s0 - 0.02 <= w["s"] < e0 - 0.05]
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
            if tail:   # slow, drawn-out speech: run each edge to the real silence (up to `tail` s past the word)
                st = max(min(a - 0.06, sil_end - 0.04 if sil_end >= a - tail else a - 0.06), prev_e)
                en = min(max(b + 0.08, sil_start + 0.03 if sil_start <= b + tail else b + 0.08), next_s)
            else:
                st = max(a - 0.06, sil_end - 0.04, prev_e)
                en = min(b + 0.08, sil_start + 0.03, next_s)
            rng.append([round(st, 3), round(max(en, b + 0.02), 3)])
        return rng

    edl["keep"] = tight(edl["keep"])
    edl["keep"][-1][1] = round(edl["keep"][-1][1] + 0.3, 3)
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
    hj = WD / "head.json"   # his head top over time (head_track.py): the captions sit just above it (his call Nov 6 2026)
    if hj.exists():
        H = json.loads(hj.read_text())
        if H.get("keep") == edl["keep"]:
            B[0]["html"] += f"<i id='lu-head' data-fps='{H['fps']}' data-top='{json.dumps(H['top'])}'></i>"
        else:
            print("head.json is from another cut: render once (a --draft is enough), run head_track.py, build again")
    else:
        print("no head.json: captions use the fixed heights; render once, run head_track.py, build again")
    (WD / "edl.json").write_text(json.dumps(edl, ensure_ascii=False, indent=1))
    print("beats", len(B), "edges", [round(b["start"], 2) for b in B])
    print("keep", len(K), "ranges", round(sum(b - a for a, b in K), 2), "s")
    return K


def base_edl(out, first, last):
    return {"output": str(WD / out), "style": "live-ui-v2", "glass": True, "max_pause": 0.15,
            "caption_style": "mono", "caption_anim": "none", "caption_y": 952, "auto_punch": False,
            "pop": {"scale": 1.0, "box_top": 1398, "side": 72, "bottom": 0, "radius": 30, "eye_drop": 98, "cap_y": 1250},   # Liam Johnston's box: 936 wide, top 1398, him full size, his head ~100 px above it
            "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": first, "end": last, "amount": 15}]}


def hook_letters(text, dur=1.1):
    return "".join(f"<i{Z if k == len(text) - 1 else ''} style='--d:{k * dur / len(text):.3f}s'>{c}</i>" for k, c in enumerate(text))


# ---------------- motion pieces added Nov 1 2026 (his v14 / v15 notes) ----------------
FILL = str(Path.home() / ".claude/skills/reel-style/styles/live-ui-v2/assets/fill-pour.wav")        # a bar filling (bottle filling up)
FILL_LONG = str(Path.home() / ".claude/skills/reel-style/styles/live-ui-v2/assets/fill-pour-long.wav")
REGISTER = str(Path.home() / ".claude/skills/reel-sound/sfx/custom/cash-register-short.wav")   # a real cash register (Freesound 209578, CC0); bell peaks 0.41 s in: cue it ~0.3 s early
SHINE = str(Path.home() / ".claude/skills/reel-sound/sfx/custom/shine.wav")

CSS += """
/* chart floor: a dark metal base each bar grows from, on a faint grid (no empty screen before the bars rise) */
.cgrid{position:absolute;border-radius:18px;
  background-image:repeating-linear-gradient(to top,rgba(255,255,255,.11) 0 1px,transparent 1px 64px),
                   repeating-linear-gradient(to right,rgba(255,255,255,.06) 0 1px,transparent 1px 96px);
  -webkit-mask-image:linear-gradient(to top,#000 55%,transparent);mask-image:linear-gradient(to top,#000 55%,transparent)}
.cmp .base{width:236px;height:14px;border-radius:7px;flex:none;margin-top:-16px;
  background:linear-gradient(180deg,#5a5a5a 0%,#2b2b2b 45%,#161616 100%);box-shadow:0 1px 0 rgba(255,255,255,.18) inset,0 8px 18px rgba(0,0,0,.6)}
/* an icon that draws itself in, then sits still */
@keyframes lu-icon{0%{clip-path:inset(0 100% 0 0);transform:scale(.55) rotate(-14deg)}60%{clip-path:inset(0 0 0 0);transform:scale(1.15) rotate(4deg)}100%{clip-path:inset(0 0 0 0);transform:none}}
.ipop{animation:lu-icon .6s cubic-bezier(.2,.9,.3,1.2) both}
/* his emphasis, quoted and typed big (not a button) */
.quote{position:absolute;left:0;right:0;text-align:center;font:900 112px var(--sans);letter-spacing:-.02em;color:#fff;
  text-shadow:0 0 30px rgba(255,255,255,.35)}
.quote i{font-style:normal;opacity:0;animation:lu-tyin .01s linear forwards}
.quote .qz{animation:lu-qz 1.6s ease both}
@keyframes lu-qz{0%{transform:scale(.9)}35%{transform:scale(1.12)}100%{transform:scale(1.04)}}
/* social-media like: a heart pops, then rests */
.heart{position:absolute;animation:lu-heart 1.1s cubic-bezier(.2,.9,.3,1.3) both}
.heart svg{display:block;filter:drop-shadow(0 0 24px rgba(255,59,92,.7))}
@keyframes lu-heart{0%{transform:scale(0);opacity:0}25%{transform:scale(1.25);opacity:1}45%{transform:scale(.92)}60%{transform:scale(1.05)}100%{transform:scale(1);opacity:1}}
/* a light sweep across a card */
.shw{position:relative;overflow:hidden;border-radius:16px}
.shw .sh{position:absolute;top:-20%;bottom:-20%;width:38%;left:-60%;transform:skewX(-20deg);
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.95),transparent);mix-blend-mode:screen;animation:lu-sweep .9s ease-in-out both}
@keyframes lu-sweep{to{left:130%}}
/* infinity + AURA */
.aura{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}
.aura svg{overflow:visible}
.aura .inf{fill:none;stroke:#ffd23f;stroke-width:10;stroke-linecap:round;filter:drop-shadow(0 0 14px rgba(255,210,63,.85))}
.aura .run{fill:none;stroke:#fff;stroke-width:12;stroke-linecap:round;stroke-dasharray:.12 .88;filter:drop-shadow(0 0 16px #fff);animation:lu-run 1.6s linear infinite}
@keyframes lu-run{to{stroke-dashoffset:-1}}
.aura .draw{stroke-dasharray:1;stroke-dashoffset:1;animation:lu-drawp 1s ease forwards}
@keyframes lu-drawp{to{stroke-dashoffset:0}}
.aura b{margin-top:6px;font:900 116px var(--sans);letter-spacing:.08em;color:#ffe9a8;
  text-shadow:0 0 18px rgba(255,200,40,.9),0 0 46px rgba(255,170,0,.6);animation:lu-x .45s cubic-bezier(.2,.9,.3,1.3) both}
/* iPhone-style calendar app tile: the month flips */
.cal{position:absolute;width:190px;height:190px;border-radius:44px;background:#fff;box-shadow:0 20px 50px rgba(0,0,0,.55);overflow:hidden;
  display:flex;flex-direction:column;align-items:center;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.cal .mo{margin-top:20px;height:34px;overflow:hidden;font:700 28px var(--ui);color:#ff3b30;letter-spacing:.04em}
.cal .mo span{display:block;height:34px;line-height:34px;text-align:center;animation:lu-months 3s steps(11) both}
@keyframes lu-months{from{transform:translateY(0)}to{transform:translateY(-374px)}}
.cal .dy{font:300 92px var(--ui);color:#111;line-height:1;margin-top:4px}
/* coins stacking up */
.coins{position:absolute;display:flex;gap:26px;align-items:flex-end}
.coins .st{display:flex;flex-direction:column-reverse;align-items:center}
.coins .cn{width:96px;height:26px;margin-top:-12px;border-radius:50%;background:radial-gradient(ellipse at 50% 35%,#fff3b0,#f5c518 45%,#b98a00);
  box-shadow:0 3px 0 #8a6500,0 0 14px rgba(255,200,40,.45);animation:lu-coinin .35s cubic-bezier(.2,.9,.3,1.4) both}
@keyframes lu-coinin{from{transform:translateY(-140px);opacity:0}to{transform:none;opacity:1}}
/* a plane flies off */
.fly{animation:lu-fly 1.4s cubic-bezier(.5,0,.8,.4) both}
@keyframes lu-fly{0%{transform:translate(0,0) rotate(-20deg) scale(.8);opacity:0}15%{opacity:1;transform:translate(0,0) rotate(-20deg) scale(1)}
  100%{transform:translate(520px,-300px) rotate(-28deg) scale(.5);opacity:0}}
"""

SUITCASE = ("<svg viewBox='0 0 24 24' width='120' height='120' fill='none' stroke='#fff' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'>"
            "<rect x='4' y='7' width='16' height='13' rx='2.2'/><path d='M9 7V4.8A1.3 1.3 0 0 1 10.3 3.5h3.4A1.3 1.3 0 0 1 15 4.8V7M9 11v6M15 11v6'/>"
            "<circle cx='7.5' cy='21.2' r='.9'/><circle cx='16.5' cy='21.2' r='.9'/></svg>")
CART_FULL = ("<svg viewBox='0 0 24 24' width='170' height='170' fill='none' stroke='#fff' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
             "<path d='M2.5 4h2.3l2.4 11h10.9l2.1-8H6.1'/><circle cx='9.5' cy='19.5' r='1.4'/><circle cx='16.8' cy='19.5' r='1.4'/></svg>")
PUMP = ("<svg viewBox='0 0 24 24' width='170' height='170' fill='none' stroke='#fff' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
        "<path d='M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h12M6.5 9h5'/></svg>")


def chart_floor(left, right, top, height):
    """the faint grid behind a bar chart; pair with <div class='base'></div> right after each .bar"""
    return f"<div class='cgrid' style='left:{left}px;right:{right}px;top:{top}px;height:{height}px'></div>"


def ipop_svg(svg, t):
    """an inline icon that draws itself in on t"""
    return svg.replace("<svg ", f"<svg class='ipop' data-at='{t}' ", 1)


def quote(text, t, top, dur=0.6, size=112):
    n = len(text)
    text = f"« {text} »"
    n = len(text)
    letters = "".join(f"<i data-at='{t + k * dur / n:.3f}'>{'&nbsp;' if c == ' ' else c}</i>" for k, c in enumerate(text))
    return f"<div class='quote' style='top:{top}px;font-size:{size}px'><span class='qz' data-at='{t}' style='display:inline-block'>{letters}</span></div>"


def heart(x, y, t, s=220):
    return (f"<div class='heart' data-at='{t}' style='left:{x}px;top:{y}px'><svg width='{s}' height='{s}' viewBox='0 0 24 24'>"
            "<path d='M12 21s-7.5-4.6-9.6-9.2C.9 8.4 2.9 4.5 6.6 4.5c2.2 0 3.6 1.2 5.4 3.2 1.8-2 3.2-3.2 5.4-3.2 3.7 0 5.7 3.9 4.2 7.3C19.5 16.4 12 21 12 21z' "
            "fill='#ff3b5c'/></svg></div>")


def aura(top, t_inf, t_word, w=420):
    import math
    pts = []
    for k in range(121):   # lemniscate of Bernoulli: a true infinity sign
        th = 2 * math.pi * k / 120
        d = 1 + math.sin(th) ** 2
        pts.append((130 + 72 * math.cos(th) / d, 50 + 72 * math.sin(th) * math.cos(th) / d))
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    return (f"<div class='aura' style='top:{top}px'><div class='fade' data-at='{t_inf}'><svg width='{w}' height='{w * 0.42:.0f}' viewBox='50 10 160 80'>"
            f"<path class='inf draw' pathLength='1' data-at='{t_inf}' d='{path}'/>"
            f"<path class='run' pathLength='1' d='{path}'/></svg></div><b data-at='{t_word}'>AURA</b></div>")


MONTHS = ["JANV.", "FÉVR.", "MARS", "AVR.", "MAI", "JUIN", "JUIL.", "AOÛT", "SEPT.", "OCT.", "NOV.", "DÉC."]


def calendar(x, y, t, body="+$7"):
    ms = "".join(f"<span data-at='{t}'>{m}</span>" for m in MONTHS)
    return (f"<div class='cal' data-at='{t}' style='left:{x}px;top:{y}px'><div class='mo'>{ms}</div>"
            f"<div class='dy' style='color:#16a34a;font-weight:500;font-size:74px;margin-top:14px'>{body}</div></div>")


def coins(x, y, t, stacks=(5, 7, 9), step=0.07):
    out, k = "", 0
    for n in stacks:
        out += "<div class='st'>" + "".join(f"<i class='cn' data-at='{t + (k + j) * step:.2f}'></i>" for j in range(n)) + "</div>"
        k += n
    return f"<div class='coins' style='left:{x}px;top:{y}px'>{out}</div>"


# ---------------- Nov 1 2026, round 2 (his v14 / v15 notes) ----------------
COINS = str(Path.home() / ".claude/skills/reel-sound/sfx/custom/cash-register-short.wav")   # money up: the cash register (his call Nov 1, round 3)
PING = str(Path.home() / ".claude/skills/reel-style/styles/live-ui-v2/assets/ping.wav")
BUBBLE = str(Path.home() / ".claude/skills/reel-style/styles/live-ui-v2/assets/bubble-tap.wav")
_LU = Path.home() / ".claude/skills/reel-style/styles/live-ui-v2/assets"
LUGGAGE_IMG, PLANE_IMG = (_LU / "luggage-white.png").as_uri(), (_LU / "plane-white.png").as_uri()   # his picks (Pinterest), white

CSS += """
/* the typed hook, his rule Nov 1: a little higher, title sized by its length, second line in IvyPresto Display Light Italic
   (falls back to Cormorant Garamond Light Italic until IvyPresto is installed), no square brackets */
@font-face{font-family:'LuSerif';font-style:italic;font-weight:300;
  src:local('IvyPresto Display Light Italic'),local('IvyPrestoDisplay-LightItalic'),url('""" + (_LU / "CormorantGaramond-LightItalic.woff2").as_uri() + """') format('woff2')}
.lu-hook{top:250px}
.lu-hook .sub.y{margin-top:10px;line-height:1.2;margin-left:-6px}   /* the mono '[' sits flush with the title's left edge */
.cmp .base{display:none}
.cgrid{border-bottom:2px solid rgba(255,255,255,.28)}
/* big white thumbs up, glowing */
.thumb{position:absolute;animation:lu-thumb .6s cubic-bezier(.2,.9,.3,1.35) both}
.thumb svg{display:block;filter:drop-shadow(0 0 22px rgba(255,255,255,.8)) drop-shadow(0 0 50px rgba(255,255,255,.35))}
@keyframes lu-thumb{0%{transform:scale(0) rotate(-25deg);opacity:0}60%{transform:scale(1.15) rotate(6deg);opacity:1}100%{transform:none;opacity:1}}
/* a bag of coins, coins popping out */
.bag{position:absolute;animation:lu-x .45s cubic-bezier(.2,.9,.3,1.35) both}
.bag .pct{position:absolute;left:0;right:0;text-align:center;font:900 54px var(--ui);color:#062b16}
.bag .cj{position:absolute;width:34px;height:34px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fff3b0,#f5c518 50%,#b98a00);
  box-shadow:0 0 12px rgba(255,200,40,.6);animation:lu-cj .9s cubic-bezier(.2,.7,.4,1) both}
@keyframes lu-cj{0%{transform:translate(0,0) scale(.4);opacity:0}20%{opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1);opacity:0}}
/* cash leaving a wallet into a card terminal */
.spendfx{position:absolute;width:860px;height:220px}
.spendfx .bill{position:absolute;left:150px;top:80px;width:96px;height:52px;border-radius:8px;background:linear-gradient(135deg,#3BE08A,#1f9e5c);
  box-shadow:0 0 16px rgba(59,224,138,.5);animation:lu-bill 1s cubic-bezier(.4,0,.3,1) both}
.spendfx .bill::after{content:'$';position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:900 30px var(--ui);color:#063}
@keyframes lu-bill{0%{transform:translate(0,0) rotate(0);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translate(520px,-10px) rotate(14deg) scale(.7);opacity:0}}
/* a crowd of people; most light up green */
.crowd{position:absolute;display:grid;grid-template-columns:repeat(6,1fr);gap:22px 30px}
.crowd i{display:block;width:84px;height:84px;color:#fff;filter:drop-shadow(0 0 10px rgba(255,255,255,.55));animation:lu-x .3s cubic-bezier(.2,.9,.3,1.3) both}
.crowd i svg{width:100%;height:100%}
.crowd i b{position:absolute;inset:0;opacity:0;color:var(--acc);filter:drop-shadow(0 0 14px rgba(59,224,138,.9));animation:lu-noin2 .3s ease both}
.crowd i{position:relative}
@keyframes lu-noin2{to{opacity:1}}
/* love rising from him to the card (white hearts, fading as they reach it) */
.rise{position:absolute;animation:lu-rise 2.2s cubic-bezier(.3,.1,.5,1) both}
@keyframes lu-rise{0%{transform:translate(0,0) scale(.6);opacity:0}15%{opacity:.95}70%{opacity:.85}100%{transform:translate(var(--sx),var(--h)) scale(1.05);opacity:0}}
.rise svg{display:block;filter:drop-shadow(0 0 12px rgba(255,255,255,.75))}
/* a bank statement, rows dropping in */
.stmt{position:absolute;border-radius:22px;background:#1b1b1b;border:1px solid var(--line);padding:20px 24px;box-shadow:0 20px 50px rgba(0,0,0,.5)}
.stmt h5{font:700 24px var(--ui);color:var(--grey);margin-bottom:10px}
.stmt .tx{display:flex;align-items:center;gap:14px;padding:10px 0;border-top:1px solid rgba(255,255,255,.07);font:600 24px var(--ui);
  animation:lu-chip .35s cubic-bezier(.2,.9,.3,1.25) both}
.stmt .tx em{margin-left:auto;font-style:normal;color:#fff}.stmt .tx b{color:var(--acc);width:80px;text-align:right}
/* his plane: bobbing, with air lines behind */
.planefx{position:absolute;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.3) both}
.planefx .bob{animation:lu-bob 1.6s ease-in-out infinite alternate}
@keyframes lu-bob{from{transform:translateY(-12px) rotate(-2deg)}to{transform:translateY(12px) rotate(2deg)}}
.planefx .ln{position:absolute;height:5px;border-radius:3px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.85));animation:lu-ln .7s linear infinite}
@keyframes lu-ln{0%{transform:translateX(40px) scaleX(.4);opacity:0}30%{opacity:1}100%{transform:translateX(-120px) scaleX(1);opacity:0}}
.swapout{animation:lu-qout .3s ease both}
@keyframes lu-qout{to{opacity:0}}
"""


def hook_size(text):
    """his rule Nov 1: the hook title's size follows its length, so long titles don't look heavy"""
    n = len(text)
    return 86 if n <= 20 else 78 if n <= 28 else 70 if n <= 38 else 62 if n <= 52 else 56


def hook(title, sub, dur=None):
    dur = dur or min(1.8, 0.6 + len(title) * 0.022)
    return (f"<div class='lu-hook'><div class='t' style='font-size:{hook_size(title)}px'>{hook_letters(title, dur)}</div>"
            f"<div class='sub y' style='font-size:{52 if len(sub) <= 30 else 46 if len(sub) <= 44 else 42}px'>{sub}</div></div>")


THUMB = ("<svg viewBox='0 0 24 24' width='{s}' height='{s}' fill='#fff'><path d='M2 10.5h3.6V21H2zM7.2 21V10.4l4.6-7.2c.3-.5.9-.7 1.5-.5 1 .4 1.4 1.5 1.1 2.5L13.4 9h5.4"
         "c1.4 0 2.4 1.3 2.1 2.6l-1.6 7.3c-.2 1.2-1.3 2.1-2.5 2.1z'/></svg>")


def thumbs_up(x, y, t, s=230):
    return f"<div class='thumb' data-at='{t}' style='left:{x}px;top:{y}px'>{THUMB.format(s=s)}</div>"


CSS += """
.mbag{position:absolute;animation:lu-x .4s cubic-bezier(.2,.9,.3,1.35) both}
.mbag svg{display:block;overflow:visible;filter:drop-shadow(0 0 16px rgba(255,196,64,.45))}
.mbag .bagg{transform-origin:60px 112px;animation:lu-squash .35s ease-out both}
@keyframes lu-squash{0%{transform:none}40%{transform:scale(1.08,.9)}75%{transform:scale(.97,1.04)}100%{transform:none}}
.mbag .coin{transform-box:fill-box;transform-origin:center;animation:lu-coindrop .55s cubic-bezier(.5,0,.8,.6) both}
@keyframes lu-coindrop{0%{transform:translateY(-120px) scaleX(1);opacity:0}15%{opacity:1}30%{transform:translateY(-84px) scaleX(.15)}
  50%{transform:translateY(-52px) scaleX(1)}70%{transform:translateY(-24px) scaleX(.15)}92%{transform:translateY(0) scaleX(.9);opacity:1}100%{transform:translateY(6px) scaleX(.6);opacity:0}}
.mbag .lab{position:absolute;left:0;right:0;text-align:center;font:800 40px var(--ui);color:var(--acc);text-shadow:0 0 18px rgba(59,224,138,.5)}
"""
MBAG = ("<svg viewBox='0 0 140 150' width='{w}' height='{h}' fill='none' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'>"
        "<defs><linearGradient id='mbgold' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffe48a'/><stop offset='.55' stop-color='#f2b632'/>"
        "<stop offset='1' stop-color='#b97a12'/></linearGradient>"
        "<filter id='mbglow' x='-60%' y='-60%' width='220%' height='220%'><feGaussianBlur in='SourceGraphic' stdDeviation='5' result='b'/>"
        "<feMerge><feMergeNode in='b'/><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter></defs>"
        "<g filter='url(#mbglow)'>"
        "<g class='bagg' data-at='{t1}' stroke='#ffe9a8'><path d='M50 20h22l-6 12H56z' fill='url(#mbgold)'/>"
        "<path d='M54 32h14c20 8 33 30 33 48 0 18-14 26-40 26S21 98 21 80c0-18 13-40 33-48z' fill='url(#mbgold)'/>"
        "<path d='M69 58c-3-4-14-4-14 3 0 8 15 4 15 12 0 7-12 7-15 2M62 52v4M62 79v4' stroke='#6b4708' stroke-width='5'/></g>"
        "<path class='hand' stroke='#fff' d='M8 104v40M8 112h18c8 0 14 4 20 9h22c5 0 6 7 0 7H52M26 140h46l40-22c6-4 2-12-5-9l-30 13'/>"
        "<g class='coin' data-at='{t0}' stroke='#ffe9a8'><circle cx='62' cy='2' r='11' fill='url(#mbgold)'/><path d='M62 -3v10' stroke='#6b4708' stroke-width='4'/></g>"
        "<g class='coin' data-at='{t2}' stroke='#ffe9a8'><circle cx='62' cy='2' r='11' fill='url(#mbgold)'/><path d='M62 -3v10' stroke='#6b4708' stroke-width='4'/></g>"
        "</g></svg>")


def coin_bag(x, y, t, label="", w=170):
    """his money bag (Nov 1; gold bag and coins, white hand, glowing, Nov 3): two coins flipping into it; for cash back and any money he's up.
    Place it in empty space: never over or touching another graphic (his rule, Nov 3)."""
    h = int(w * 150 / 140)
    lab = f"<div class='lab fade' data-at='{t + 0.6:.2f}' style='top:{h + 4}px'>{label}</div>" if label else ""
    return (f"<div class='mbag' data-at='{t}' style='left:{x}px;top:{y}px;width:{w}px'>"
            + MBAG.format(w=w, h=h, t0=f"{t + 0.12:.2f}", t1=f"{t + 0.62:.2f}", t2=f"{t + 0.75:.2f}") + lab + "</div>")


WALLET = ("<svg viewBox='0 0 24 24' width='150' height='150' fill='none' stroke='#fff' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
          "<path d='M4 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a1 1 0 0 1-1-1V7zM4 7l11-3v3M16 13.5h2'/></svg>")
TERMINAL = ("<svg viewBox='0 0 24 24' width='150' height='150' fill='none' stroke='#fff' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
            "<rect x='6' y='2.5' width='12' height='19' rx='2.5'/><rect x='8.5' y='5' width='7' height='4.5' rx='1'/>"
            "<path d='M9 13h.01M12 13h.01M15 13h.01M9 16h.01M12 16h.01M15 16h.01'/></svg>")


def spend_fx(x, y, t_in, bills):
    """cash leaves a wallet into a card terminal; bills = times a bill flies"""
    return (f"<div class='spendfx' style='left:{x}px;top:{y}px'><div class='ab' style='left:30px;top:30px'>{ipop_svg(WALLET, t_in)}</div>"
            f"<div class='ab' style='left:640px;top:30px'>{ipop_svg(TERMINAL, t_in + 0.15)}</div>"
            + "".join(f"<i class='bill' data-at='{b:.2f}'></i>" for b in bills) + "</div>")


PERSON = "<svg viewBox='0 0 24 24' fill='currentColor'><circle cx='12' cy='7.5' r='4.2'/><path d='M3.5 21.5c0-4.9 3.8-8 8.5-8s8.5 3.1 8.5 8z'/></svg>"


def crowd(x, y, t_in, t_green, n=18, green=(0, 1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 13, 15, 16, 17), step=0.035):
    cells = ""
    for k in range(n):
        g = f"<b data-at='{t_green + k * 0.03:.2f}'>{PERSON}</b>" if k in green else ""
        cells += f"<i data-at='{t_in + k * step:.2f}'>{PERSON}{g}</i>"
    return f"<div class='crowd' style='left:{x}px;top:{y}px'>{cells}</div>"


def rising_hearts(t, y0=1010, h=-420, xs=(150, 880, 220, 810, 290, 740), step=0.28, s=70):
    """white hearts rising from the blur line at the sides (clear of the caption), drifting in toward the card, fading on it"""
    heart_svg = (f"<svg width='{s}' height='{s}' viewBox='0 0 24 24'><path d='M12 21s-7.5-4.6-9.6-9.2C.9 8.4 2.9 4.5 6.6 4.5c2.2 0 3.6 1.2 5.4 3.2 "
                 "1.8-2 3.2-3.2 5.4-3.2 3.7 0 5.7 3.9 4.2 7.3C19.5 16.4 12 21 12 21z' fill='#fff'/></svg>")
    return "".join(f"<div class='rise' data-at='{t + k * step:.2f}' style='left:{x}px;top:{y0}px;--h:{h}px;--sx:{(140 if x < 540 else -140)}px'>{heart_svg}</div>"
                   for k, x in enumerate(xs))


def statement(x, y, w, rows, title="Relevé"):
    """rows = [(icon key, merchant, amount, cashback, t)]"""
    body = "".join(f"<div class='tx' data-at='{t}'><span style='width:40px;height:40px;display:inline-flex'>{ICO[i].replace('<svg ', '<svg width=36 height=36 ', 1)}</span>"
                   f"{m}<em>{a}</em><b>{c}</b></div>" for i, m, a, c, t in rows)
    return f"<div class='stmt in' style='left:{x}px;top:{y}px;width:{w}px'><h5>{title}</h5>{body}</div>"


def plane_fx(x, y, t, w=360):
    lines = "".join(f"<i class='ln' style='left:{-30 - k * 25}px;top:{60 + k * 34}px;width:{120 - k * 20}px;animation-delay:{k * 0.18:.2f}s'></i>" for k in range(3))
    return (f"<div class='planefx' data-at='{t}' style='left:{x}px;top:{y}px;width:{w}px'><div class='bob'>{lines}"
            f"<img src='{PLANE_IMG}' style='width:{w}px;display:block'></div></div>")
