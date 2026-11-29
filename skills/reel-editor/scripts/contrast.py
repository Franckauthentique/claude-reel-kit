"""Text contrast audit, measured on the rendered frame (glass mode).

the creator's text has no outline or shadow, so legibility has to come from what is behind it. At sample
frames, every visible text element's color is compared with the actual pixels in a thin ring just
outside its box (the median, so a few stray pixels do not decide it), or, when the text sits directly on its
own surface (a pill, a glass card), inside that surface's padding. WCAG ratio:
4.5:1 for normal text, 3:1 for large text (24px+, or 19px+ bold).
"""
import io

from PIL import Image

PROBE = r"""() => {
  const out = [];
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(',').map(s => parseFloat(s)); return [p[0], p[1], p[2], p[3] ?? 1]; };
  const chainOpacity = el => { let o = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity || 1); return o; };
  for (const el of document.querySelectorAll('#stage *, #cap .w, #badge .pill')) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1)) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') continue;
    const op = chainOpacity(el);
    if (op < 0.6) continue;                       // mid-entrance or fading: not a reading moment
    const r = el.getBoundingClientRect();
    if (r.width < 12 || r.height < 12 || r.right < 0 || r.bottom < 0 || r.left > 1080 || r.top > 1920) continue;
    const gradient = (cs.webkitTextFillColor || '').includes('0, 0, 0, 0') || cs.color.endsWith(', 0)');
    // text sitting directly on its own surface (a pill, a glass card): measure inside that surface
    const surface = el.classList.contains('glass') || cs.backgroundImage !== 'none' || (parse(cs.backgroundColor) || [0, 0, 0, 0])[3] > 0.3;
    const pad = [parseFloat(cs.paddingLeft) || 0, parseFloat(cs.paddingTop) || 0];
    out.push({ text: el.textContent.trim().slice(0, 40), color: parse(cs.color), gradient,
               size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight) || 400,
               box: [r.left, r.top, r.width, r.height], surface, pad });
  }
  return out;
}"""


def _lum(rgb):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def ring_median(img, box, pad=5):
    x, y, w, h = box
    W, H = img.size
    x0, y0 = max(0, int(x) - pad), max(0, int(y) - pad)
    x1, y1 = min(W - 1, int(x + w) + pad), min(H - 1, int(y + h) + pad)
    px = img.load()
    pts = [px[i, y0] for i in range(x0, x1, 2)] + [px[i, y1] for i in range(x0, x1, 2)] + \
          [px[x0, j] for j in range(y0, y1, 2)] + [px[x1, j] for j in range(y0, y1, 2)]
    if not pts:
        return None
    return tuple(sorted(p[c] for p in pts)[len(pts) // 2] for c in range(3))


def audit(page, jpeg_bytes, t):
    """Measure every text element on this frame. Returns a list of findings."""
    img = Image.open(io.BytesIO(jpeg_bytes)).convert("RGB")
    rows = []
    for el in page.evaluate(PROBE):
        if not el["color"]:
            continue
        large = el["size"] >= 24 or (el["size"] >= 19 and el["weight"] >= 700)
        need = 3.0 if large else 4.5
        box = el["box"]
        if el.get("surface") and min(el["pad"]) >= 8:  # the ring sits in the padding, between text and edge
            ix, iy = el["pad"][0] / 2, el["pad"][1] / 2
            box = [box[0] + ix, box[1] + iy, box[2] - 2 * ix, box[3] - 2 * iy]
            bg = ring_median(img, box, pad=0)
        else:
            bg = ring_median(img, box)
        if bg is None:
            continue
        r = ratio(el["color"], bg)
        rows.append({"t": round(t, 2), "text": el["text"], "ratio": round(r, 2), "need": need,
                     "ok": r >= need, "gradient": el["gradient"],
                     "box": [round(v) for v in el["box"]], "bg": list(bg)})
    return rows
