"""reel vocab [--out file.html] [--no-open]

Builds the cheat sheet: every layout, animation, glass piece, icon and style pack, live and looping,
each labelled with the exact word to use in feedback ("make the pills blob in", "use a split here").
Written to ~/Documents/Claude Records/reel-cheatsheet.html and opened.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

from common import SKILL_DIR, TEMPLATES

STYLES = Path.home() / ".claude" / "skills" / "reel-style" / "styles"

MOTIONS = [
    ("a-pop", "pop", "scales up from small with a snap"), ("a-up", "rise up", "slides up into place"),
    ("a-down", "drop down", "slides down into place"), ("a-left", "slide from right", "comes in from the right"),
    ("a-right", "slide from left", "comes in from the left"), ("a-fade", "fade", "simple fade in"),
    ("a-melt", "melt in", "blur to sharp while rising (titles)"), ("a-blob", "blob in", "liquid squash and settle (glass)"),
    ("a-wipe", "wipe", "reveals left to right (bars, lines)"), ("a-shake", "shake", "nervous shake (warnings)"),
    ("a-zoom", "slow zoom", "Ken Burns push on images"), ("a-scope", "scope in", "zooms down from huge (hooks)"),
    ("a-sheen", "sheen", "a light sweep across glass"),
    ("k-rise", "kinetic rise", "word rises in on the beat it is said"), ("k-punch", "kinetic punch", "word slams in big (the key word)"),
    ("k-slide", "kinetic slide", "word slides in from the left"),
    ("k-cycle", "font cycle", "word swaps fonts fast, then settles (clicks)"), ("k-flash", "text flash", "word shows dim, then flashes bright (camera shutter)"),
    ("k-blur", "blur slide", "word whips in from the left with a motion blur (whoosh)"),
]
LAYOUTS = [
    ("full", "Full", "You full screen; graphics float on top."),
    ("card", "Card", "Blurred you behind a phone-shaped card holding the visual."),
    ("split", "Split", "Visual on top, you in a rounded box underneath."),
    ("broll", "B-roll", "Visual fills the screen; your voice keeps going."),
    ("popout", "Popout", "Camera pushes in on you, a glass panel owns the top."),
]
TRANSITIONS = [("push-up", "next point"), ("push-left", "next item"), ("blur", "this continues, drift"),
    ("zoom", "punch into it"), ("wipe", "reveal or compare"), ("iris", "focus on one thing"),
    ("flash", "act break (rare)"), ("blocks", "new section")]
MARKS = [("mk-circle", "circle that"), ("mk-under", "underline that"), ("mk-highlight", "highlight that"),
    ("mk-burst", "make it burst"), ("mk-strike", "cross that out")]
PHRASES = [
    ("hold longer on X", "keep a beat on screen longer"), ("faster hook", "shorten or tighten the first seconds"),
    ("punch in here", "zoom the framing on a jump cut"), ("B&W moment", "black and white for one beat (bg_filter)"),
    ("circle that", "red pencil circle around a word or number"), ("highlight that", "marker sweep under a phrase"),
    ("kinetic text", "bare words over me, landing as I say them"), ("count it up", "number counts up from 0"),
    ("push in / popout", "camera moves in on me, panel on top"), ("bring in with X", "a transition by name (see below)"),
    ("add a sound / no sound here", "a cue on a visible action, or keep it quiet"), ("music under it", "a bed ~11 dB under my voice"),
    ("three openings", "compare first-3-second options before choosing"), ("make it glass", "liquid glass panel behind it"),
    ("gold word", "one emphasis word in gold italic"), ("cut that", "remove a phrase or take"),
    ("keep that pause", "allow a longer pause than the tight default"), ("wrong word", "caption fix; tell me the right word"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path.home() / "Documents" / "Claude Records" / "reel-cheatsheet.html"))
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    stage = (TEMPLATES / "stage.html").read_text()
    stage_css = re.search(r"<style>(.*?)</style>", stage, re.S).group(1).replace("__FONTS__", (SKILL_DIR / "fonts").as_uri())
    stage_css = stage_css.replace("html, body { width: 1080px; height: 1920px; background: transparent; overflow: hidden;", "html, body {")
    svg_defs = re.search(r'(<svg width="0" height="0".*?</svg>)', stage, re.S).group(1)
    icons_js = (TEMPLATES / "icons.js").read_text()
    names = re.findall(r"^\s+'?([\w-]+)'?: '", icons_js, re.M)

    styles = []
    for d in sorted(p for p in STYLES.iterdir() if (p / "style.css").exists()) if STYLES.exists() else []:
        md = (d / "style.md").read_text() if (d / "style.md").exists() else ""
        desc = next((l.split(":", 1)[1].strip() for l in md.splitlines() if l.startswith("description:")), "")
        notes = [s.get("note", "") for s in json.loads((d / "samples.json").read_text())] if (d / "samples.json").exists() else []
        styles.append((d.name, desc, (d / "preview.jpg").as_uri() if (d / "preview.jpg").exists() else "", notes))

    motion_html = "".join(f'<div class="tile"><div class="demo{" dark" if c == "a-sheen" else ""}"><div class="chip {c}{" glass" if c == "a-sheen" else ""}">Aa</div></div>'
                          f'<b>{w}</b><code>{c}</code><span>{d}</span></div>' for c, w, d in MOTIONS)
    layout_html = "".join(f'<div class="tile"><div class="lay {k}"><i class="vis"></i><i class="you"></i></div><b>{n}</b><code>layout: {k}</code><span>{d}</span></div>'
                          for k, n, d in LAYOUTS)
    glass_html = """
      <div class="tile"><div class="demo dark"><div class="glass glass-pill a-blob" style="font-size:20px">Clear glass</div></div><b>clear glass</b><code>.glass</code><span>over darker footage</span></div>
      <div class="tile"><div class="demo dark"><div class="glass dark glass-pill a-blob" style="font-size:20px">Dark glass</div></div><b>dark glass</b><code>.glass.dark</code><span>over bright spots (lamps, windows)</span></div>
      <div class="tile"><div class="demo dark"><div class="glass tint-forest glass-pill a-blob" style="font-size:20px">Forest glass</div></div><b>forest glass</b><code>.tint-forest</code><span>house style tint</span></div>
      <div class="tile"><div class="demo dark"><div class="glass tint-ivory glass-pill a-blob" style="font-size:20px">Ivory glass</div></div><b>ivory glass</b><code>.tint-ivory</code><span>paper feel over footage</span></div>"""
    icon_html = "".join(f'<div class="ico"><i data-icon="{n}"></i><code>{n}</code></div>' for n in names)
    style_html = "".join(f'<div class="style"><img src="{p}" alt="{n} preview"><div><h3>{n}</h3><p>{d}</p><p class="muted">Beats: {", ".join(x)}</p><code>"style": "{n}"</code></div></div>'
                         for n, d, p, x in styles)
    phrase_html = "".join(f"<tr><td><b>{p}</b></td><td>{d}</td></tr>" for p, d in PHRASES)
    trans_html = "".join(f'<div class="tile"><div class="demo"><div class="chip tdemo" data-t="{k}">Aa</div></div><b>{k}</b><code>"in": "{k}"</code><span>{d}</span></div>' for k, d in TRANSITIONS)
    marks_html = "".join(f'<div class="tile"><div class="demo" style="background:#f3eee2;color:#1b1a17;font-weight:800;font-size:28px"><span class="{c}" style="--mk:#e5432f">3,7 %</span></div><b>{w}</b><code>.{c}</code></div>' for c, w in MARKS)
    sfx_dir = Path.home() / ".claude" / "skills" / "reel-sound" / "sfx"
    sfx_html = "".join(f'<div class="tile"><b>{f.stem}</b><audio controls preload="none" src="{f.as_uri()}" style="width:100%"></audio></div>' for f in sorted(sfx_dir.glob("*.wav"))) if sfx_dir.exists() else ""

    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reel Cheat Sheet</title><style>{stage_css}
:root {{ --bgp: #0f1012; --panelp: #17191c; --linep: #2a2d32; }}
body {{ background: var(--bgp); color: #ecebe6; font-family: var(--sans); margin: 0; padding: 32px 28px 60px; }}
h1 {{ font-size: 30px; margin: 0 0 6px; }} h2 {{ font-size: 20px; margin: 40px 0 14px; color: #d4b26a; }}
h3 {{ margin: 0 0 6px; font-size: 18px; }} p {{ margin: 0 0 8px; }} .muted {{ color: #9a9ea6; font-size: 14px; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 14px; }}
.tile {{ background: var(--panelp); border: 1px solid var(--linep); border-radius: 14px; padding: 12px; display: flex; flex-direction: column; gap: 4px; }}
.tile b {{ font-size: 16px; }} .tile span {{ color: #9a9ea6; font-size: 13px; }}
code {{ font-family: ui-monospace, Menlo, monospace; font-size: 12px; color: #c9b8ff; }}
.demo {{ height: 120px; display: grid; place-items: center; border-radius: 10px; background: #22252a; overflow: hidden; }}
.demo.dark {{ background: radial-gradient(circle at 30% 30%, #f2d9a0, #5b6e58 45%, #1c2420); }}
.chip {{ width: 74px; height: 74px; border-radius: 18px; background: #d4b26a; color: #17140c; display: grid; place-items: center; font-weight: 800; font-size: 26px; }}
.lay {{ height: 160px; aspect-ratio: 9/16; margin: 0 auto 6px; border-radius: 10px; background: #5b6e58; position: relative; overflow: hidden; }}
.lay i {{ position: absolute; border-radius: 6px; }}
.lay.full .you {{ inset: 0; background: #7d8f78; }} .lay.full .vis {{ left: 20%; right: 20%; top: 10%; height: 14%; background: rgba(255,255,255,.75); z-index: 2; }}
.lay.card {{ background: #3e4a3c; }} .lay.card .vis {{ left: 20%; right: 20%; top: 16%; bottom: 25%; background: #1d3a2a; border: 2px solid #2c2c2e; }}
.lay.split .vis {{ left: 4%; right: 4%; top: 6%; height: 44%; background: #1d3a2a; }} .lay.split .you {{ left: 4%; right: 4%; bottom: 6%; height: 40%; background: #7d8f78; }}
.lay.broll .vis {{ inset: 0; background: #1d3a2a; }}
.lay.popout .you {{ inset: 0; background: #8a9b85; }} .lay.popout .vis {{ left: 6%; right: 6%; top: 8%; height: 36%; background: rgba(255,255,255,.35); border-radius: 8px; z-index: 2; }}
.ico {{ background: var(--panelp); border: 1px solid var(--linep); border-radius: 10px; padding: 10px; text-align: center; font-size: 34px; color: #d4b26a; display: flex; flex-direction: column; align-items: center; gap: 6px; }}
.icons {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(96px, 1fr)); gap: 10px; }}
.style {{ display: grid; grid-template-columns: minmax(0, 520px) 1fr; gap: 18px; background: var(--panelp); border: 1px solid var(--linep); border-radius: 14px; padding: 14px; margin-bottom: 14px; }}
.style img {{ width: 100%; border-radius: 8px; display: block; }}
table {{ border-collapse: collapse; width: 100%; max-width: 820px; }} td {{ border-bottom: 1px solid var(--linep); padding: 10px 8px; vertical-align: top; }}
@media (max-width: 720px) {{ .style {{ grid-template-columns: 1fr; }} body {{ padding: 20px 16px; }} }}
</style></head><body>{svg_defs}
<h1>Reel cheat sheet</h1>
<p class="muted">The words to use when you give me feedback. Animations replay every few seconds.</p>
<h2>Layouts</h2><div class="grid">{layout_html}</div>
<h2>How things come in</h2><div class="grid">{motion_html}</div>
<h2>Liquid glass</h2><div class="grid">{glass_html}</div>
<h2>Transitions (per scene: "in" / "out")</h2><div class="grid">{trans_html}</div>
<h2>Marks on words</h2><div class="grid">{marks_html}</div>
<h2>Sounds (the kit)</h2><p class="muted">Ask for one by name on a moment: "tap when the number lands".</p><div class="grid">{sfx_html or '<p class="muted">Run sound kit to make them.</p>'}</div>
<h2>Phrases that work</h2><table>{phrase_html}</table>
<h2>Styles</h2>{style_html or '<p class="muted">No style packs yet.</p>'}
<h2>Icons</h2><p class="muted">Ask for any of these by name. They take any colour and can draw themselves in.</p><div class="icons">{icon_html}</div>
<script>{icons_js}
document.querySelectorAll('.tdemo').forEach(el => {{ el.style.animation = 't-in-' + el.dataset.t + ' .5s cubic-bezier(.2,.9,.3,1) both'; }});
const MK = {{ 'mk-circle': ['0 0 200 100', 'M14 54 C 8 20, 74 6, 132 9 C 190 13, 206 42, 192 64 C 176 90, 78 96, 32 82 C 10 74, 8 48, 34 28'],
  'mk-under': ['0 0 200 20', 'M4 13 C 58 5, 124 16, 196 7'], 'mk-strike': ['0 0 200 100', 'M6 70 L 194 32'],
  'mk-burst': ['0 0 200 200', 'M100 30 L100 6 M150 50 L168 32 M170 100 L194 100 M150 150 L168 168 M100 170 L100 194 M50 150 L32 168 M30 100 L6 100 M50 50 L32 32'] }};
for (const [c, [vb, d]] of Object.entries(MK)) document.querySelectorAll('.' + c).forEach(el => el.insertAdjacentHTML('beforeend', `<svg class="mk-svg" viewBox="${{vb}}" preserveAspectRatio="none"><path pathLength="1" d="${{d}}"/></svg>`));
function replay() {{ document.getAnimations().forEach(a => {{ a.cancel(); a.play(); }}); }}
setInterval(replay, 2800);
</script></body></html>"""
    out = Path(a.out)
    out.write_text(page)
    print(f"cheat sheet: {out}")
    if not a.no_open:
        subprocess.run(["open", str(out)])


if __name__ == "__main__":
    main()
