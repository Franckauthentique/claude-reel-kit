"""Instagram Reels safe zone, measured on the rendered page.

On a 1080x1920 reel, Instagram draws its own UI over the video: the header across the top, the username,
caption and audio row across the bottom, and the like / comment / share buttons down the right side. Anything
of ours under them is hidden or unreadable on the phone. Areas (from Marc's video-edit skill, Oct 2026):
  top      y < 220
  bottom   y > 1470
  sides    x < 35 or x > 1045
  buttons  x > 980 and y > 1155   (the right-hand button column)

At sample frames, every visible caption word, text element and card / window / image of ours is measured
(clipped by any overflow-hidden parent) and checked against those areas. Full-frame layers (backgrounds, dims,
b-roll) and the speaker footage are skipped, so are elements still fading in. `GUIDE` shades the areas red for
`reel render --draft --safe`.
"""
TOP, BOTTOM, SIDE, BTN_X, BTN_Y = 220, 1470, 35, 980, 1155
W, H = 1080, 1920
SLACK = 4   # px of tolerance: anti-aliasing and glass rims

PROBE = r"""(z) => {
  const out = [];
  const skip = new Set(['bg', 'popbox', 'popwrap', 'popfg', 'safe-guide']);
  const visible = el => { for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.display === 'none' || cs.visibility === 'hidden') return false;
      if (skip.has(n.id)) return false; } return true; };
  const opacity = el => { let o = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity || 1); return o; };
  const clipped = el => { let r = el.getBoundingClientRect(), [l, t, rt, b] = [r.left, r.top, r.right, r.bottom];
      for (let n = el.parentElement; n && n !== document.body; n = n.parentElement) {
        const cs = getComputedStyle(n);
        if (cs.overflow !== 'visible' || cs.overflowX !== 'visible' || cs.overflowY !== 'visible') {
          const p = n.getBoundingClientRect(); l = Math.max(l, p.left); t = Math.max(t, p.top);
          rt = Math.min(rt, p.right); b = Math.min(b, p.bottom); } }
      return [l, t, rt, b]; };
  const hasText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
  // a text element's real extent is its words, not its block (centred text sits in a full-width box)
  const inkRect = el => { let l = 1e9, t = 1e9, r = -1e9, b = -1e9;
      for (const n of el.childNodes) { if (n.nodeType !== 3 || !n.textContent.trim()) continue;
        const rg = document.createRange(); rg.selectNodeContents(n);
        for (const q of rg.getClientRects()) { if (q.width < 1) continue;
          l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom); } }
      return r > l ? [l, t, r, b] : null; };
  // typed or per-letter text: name the word or line it belongs to, so it is reported once
  const owner = el => { let n = el; while (n.parentElement && n.textContent.trim().length <= 2 && !['stage', 'cap'].includes(n.parentElement.id)) n = n.parentElement; return n; };
  const isBox = el => { const cs = getComputedStyle(el), tag = el.tagName;
      if (['IMG', 'VIDEO', 'CANVAS', 'svg'].includes(tag)) return true;
      const bg = cs.backgroundColor.match(/rgba?\(([^)]+)\)/), a = bg ? (bg[1].split(',')[3] ?? 1) : 0;
      return parseFloat(a) > 0.15 || cs.backgroundImage !== 'none' || parseFloat(cs.borderTopWidth) > 0
             || cs.backdropFilter !== 'none' || el.classList.contains('glass'); };
  const els = [...document.querySelectorAll('#stage *, #cap *, #capbox, #badge .pill')   /* #cap *: style packs draw their own caption blocks */];
  for (const el of els) {
    if (el.closest('svg') && el.tagName !== 'svg') continue;   // an svg counts as one box
    const text = hasText(el);
    if (!text && !isBox(el)) continue;
    if (!visible(el) || opacity(el) < 0.6) continue;
    let [l, t, r, b] = clipped(el);
    if (text && !isBox(el)) {   // words only: intersect the ink with the visible (clipped) area
      const ink = inkRect(el);
      if (ink) { l = Math.max(l, ink[0]); t = Math.max(t, ink[1]); r = Math.min(r, ink[2]); b = Math.min(b, ink[3]); }
    }
    const w = r - l, h = b - t;
    if (w < 8 || h < 8) continue;
    if (r <= 0 || b <= 0 || l >= z.W || t >= z.H) continue;               // off frame (sliding in or parked)
    if (w > 0.85 * z.W && h > 0.7 * z.H) continue;                         // full-frame layer: bg, dim, b-roll
    if (!text && w > 0.95 * z.W) continue;                                 // full-width band with no words: a shade or divider
    const zones = [];
    if (t < z.TOP - z.SLACK) zones.push('top');
    if (b > z.BOTTOM + z.SLACK) zones.push('bottom');
    if (l < z.SIDE - z.SLACK || r > z.W - z.SIDE + z.SLACK) zones.push('side');
    if (r > z.BTN_X + z.SLACK && b > z.BTN_Y + z.SLACK) zones.push('buttons');
    if (!zones.length) continue;
    const where = el.closest('#cap, #capbox') ? 'caption' : el.closest('#badge') ? 'badge' : 'graphic';
    const label = text ? owner(el).textContent.trim().replace(/\s+/g, ' ').slice(0, 40)
                       : (el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.classList.length ? '.' + [...el.classList].slice(0, 2).join('.') : ''));
    out.push({ el: text ? owner(el) : el, what: where, label, text, zones, box: [Math.round(l), Math.round(t), Math.round(r), Math.round(b)] });
  }
  // a title and the line inside it are one thing: keep the outermost element flagged for each area
  // (typed letters were already named after their word or line, so several rows can share one element)
  return out.filter((o, i) => !out.some((p, k) => p !== o && o.zones.every(z => p.zones.includes(z))
                                             && (p.el === o.el ? k < i : p.el.contains(o.el))))
            .map(({ el, ...rest }) => rest);
}"""

GUIDE = (f"""() => {{
  const g = document.createElement('div'); g.id = 'safe-guide';
  g.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:2147483647';
  const red = 'rgba(255,0,0,.28)';
  for (const [l, t, w, h] of [[0, 0, {W}, {TOP}], [0, {BOTTOM}, {W}, {H - BOTTOM}], [0, {TOP}, {SIDE}, {BOTTOM - TOP}],
                              [{W - SIDE}, {TOP}, {SIDE}, {BTN_Y - TOP}], [{BTN_X}, {BTN_Y}, {W - BTN_X}, {BOTTOM - BTN_Y}]]) {{
    const d = document.createElement('div');
    d.style.cssText = `position:absolute;left:${{l}}px;top:${{t}}px;width:${{w}}px;height:${{h}}px;background:${{red}}`;
    g.appendChild(d);
  }}
  document.body.appendChild(g);
}}""")

HINT = {"top": f"move it below y {TOP} (Instagram's header covers the top)",
        "bottom": f"move it above y {BOTTOM} (the username, caption and audio row cover the bottom)",
        "side": f"keep {SIDE} px clear on both sides",
        "buttons": f"keep it left of x {BTN_X} below y {BTN_Y} (the like / comment / share buttons)"}


def check(page, t):
    """Every element of ours under Instagram's UI on this frame."""
    z = {"W": W, "H": H, "TOP": TOP, "BOTTOM": BOTTOM, "SIDE": SIDE, "BTN_X": BTN_X, "BTN_Y": BTN_Y, "SLACK": SLACK}
    return [{**row, "t": round(t, 2)} for row in page.evaluate(PROBE, z)]
