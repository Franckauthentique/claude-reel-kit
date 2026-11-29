"""reel overlap check: no two things on screen that aren't meant to touch may overlap (his rule, Nov 19 2026).

usage: overlapcheck.py <reel folder> [--step 0.2]
Run it after a render, draft or final (`--until` renders only write the scenes up to that time: not enough) (it opens the reel's own stage.html, the page the render drew, and seeks it every `step`
seconds). At each time it measures every visible text (its ink, not its block) and every box (cards, images, svg,
pills, bars) of the scene and the captions, and reports:
  - text on text      two words or labels overlapping (e.g. "30 %" on "UTILISATION")
  - text on a box     a label running into a graphic that isn't its own background (e.g. "TA LIMITE" on the dial)
  - box on a box      two separate graphics of the scene overlapping (inside one card, fills on their track are fine)
Designed overlaps are left alone: anything inside its own parent (text on its pill, a fill on its bar), page highlights
and rings, cursors, check / cross badges and coins. Mark any other deliberate one with data-ok on the element.
Writes <reel>/check/overlaps.json and prints one line per overlap with its output times (fix every one, re-render).
"""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PROBE = r"""() => {
  const OK = ['hlr','ringc','hlm','rgm','strk','cur','rip','x','okc','chk','coin','coinf','dipd','drop','drop2','lu-dotlight','sh','gl','press','cut','ln2','x2','spin','pv','cn','cgrid','thumb','ipop'];
  const skipIds = new Set(['bg','popbox','popwrap','popfg','safe-guide','lu-under']);
  const okEl = el => { for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      if (n.hasAttribute && n.hasAttribute('data-ok')) return true;
      if (n.classList && OK.some(c => n.classList.contains(c))) return true; } return false; };
  const visible = el => { for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return false;
      if (skipIds.has(n.id)) return false; } return true; };
  const opacity = el => { let o = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity || 1); return o; };
  const hasText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
  const ink = el => { let l = 1e9, t = 1e9, r = -1e9, b = -1e9;
      for (const n of el.childNodes) { if (n.nodeType !== 3 || !n.textContent.trim()) continue;
        const rg = document.createRange(); rg.selectNodeContents(n);
        for (const q of rg.getClientRects()) { if (q.width < 1) continue;
          l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom); } }
      return r > l ? [l, t, r, b] : null; };
  const isBox = el => { const cs = getComputedStyle(el), tag = el.tagName;
      if (['IMG','VIDEO','CANVAS','svg'].includes(tag)) return true;
      const bg = cs.backgroundColor.match(/rgba?\(([^)]+)\)/), a = bg ? (bg[1].split(',')[3] ?? 1) : 0;
      return parseFloat(a) > 0.15 || cs.backgroundImage !== 'none' || parseFloat(cs.borderTopWidth) > 0 || cs.backdropFilter !== 'none'; };
  const W = 1080, H = 1920;
  const frameOf = el => el.closest('.frame') || el.closest('#cap, #capbox');
  // the scene-level group an element belongs to: its first ancestor below the scene that draws something
  const groupOf = el => { const f = frameOf(el); if (!f) return el; const path = [];
      for (let n = el; n && n !== f; n = n.parentElement) path.unshift(n);
      for (const n of path) { if (n.classList && (n.classList.contains('ui') || n.classList.contains('fmtA'))) continue;
        if (hasText(n) || isBox(n)) return n; } return el; };
  const items = [];
  for (const el of document.querySelectorAll('#stage *, #cap *')) {
    if (el.closest('svg') && el.tagName !== 'svg') continue;
    const text = hasText(el), box = isBox(el);
    if (!text && !box) continue;
    if (!visible(el) || opacity(el) < 0.6 || okEl(el)) continue;
    const q = el.getBoundingClientRect();
    let r = [q.left, q.top, q.right, q.bottom];
    if (r[2] - r[0] > 0.85 * W && r[3] - r[1] > 0.6 * H) continue;          // full-frame layers
    if (!text && r[2] - r[0] > 0.95 * W) continue;                         // full-width bands
    if (r[2] <= 0 || r[3] <= 0 || r[0] >= W || r[1] >= H) continue;
    if (text && !box) { const k = ink(el); if (!k) continue; const d = 0.14 * (k[3] - k[1]); r = [k[0], k[1] + d, k[2], k[3] - d]; }   // the font box has padding above and below the letters
    if (r[2] - r[0] < 6 || r[3] - r[1] < 6) continue;
    items.push({el, text, box, r, g: groupOf(el), cap: !!el.closest('#cap, #capbox')});
  }
  const label = it => it.text ? it.el.textContent.trim().replace(/\s+/g, ' ').slice(0, 30)
      : (it.el.tagName.toLowerCase() + (it.el.classList.length ? '.' + [...it.el.classList].slice(0, 2).join('.') : ''));
  const out = [];
  for (let i = 0; i < items.length; i++) for (let k = i + 1; k < items.length; k++) {
    const a = items[i], b = items[k];
    if (a.el.contains(b.el) || b.el.contains(a.el)) continue;              // nested: designed (text on its pill, fill on its bar)
    const w = Math.min(a.r[2], b.r[2]) - Math.max(a.r[0], b.r[0]), h = Math.min(a.r[3], b.r[3]) - Math.max(a.r[1], b.r[1]);
    if (w < 3 || h < 3) continue;
    let kind = null;
    if (a.text && b.text && !a.box && !b.box) kind = 'text on text';
    else if ((a.text && !a.box) || (b.text && !b.box)) {
      const t = a.text && !a.box ? a : b, o = t === a ? b : a;
      if (o.el.contains(t.el)) continue;
      kind = 'text on a box';
    } else {
      if (a.g === b.g || a.g.contains(b.g) || b.g.contains(a.g)) continue;   // inside one component: track + fill, card + chip
      if (w < 10 || h < 10) continue;
      kind = 'box on a box';
    }
    out.push({kind, a: label(a), b: label(b), cap: a.cap || b.cap, box: [Math.round(Math.max(a.r[0], b.r[0])), Math.round(Math.max(a.r[1], b.r[1])), Math.round(w), Math.round(h)]});
  }
  return out;
}"""


def main():
    wd = Path(sys.argv[1]).expanduser().resolve()
    step = float(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else 0.2
    stage = wd / "stage.html"
    if not stage.exists():
        sys.exit("no stage.html: render the reel first")
    dur = json.loads((wd / "render.json").read_text()).get("duration") if (wd / "render.json").exists() else None
    hits = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(stage.as_uri())
        pg.evaluate("window.ready")
        dur = pg.evaluate("Math.max(0, ...DATA.layouts.map(l => l.e || 0), ...(DATA.beats || []).map(b => b.e || 0))") or dur or 60
        t = 0.0
        while t < dur:
            pg.evaluate("t => window.seek(t)", t)
            for o in pg.evaluate(PROBE):
                key = (o["kind"], o["a"], o["b"])
                h = hits.setdefault(key, {**o, "from": t, "to": t})
                h["to"] = t
            t = round(t + step, 3)
        b.close()
    rows = sorted(hits.values(), key=lambda h: h["from"])
    (wd / "check").mkdir(exist_ok=True)
    (wd / "check" / "overlaps.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    if not rows:
        print("overlaps: clean, nothing overlaps")
        return
    print(f"overlaps: {len(rows)} found (fix each one, then render and run this again)")
    for h in rows:
        print(f"  {h['from']:6.2f}-{h['to']:6.2f}s  {h['kind']:13s} '{h['a']}'  x  '{h['b']}'  at {h['box']}")


if __name__ == "__main__":
    main()
