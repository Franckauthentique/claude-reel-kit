// live-ui: aim every cursor at its target, so the click lands on the object.
// <div class="cur" data-aim=".btn" data-aim-x=".5" data-aim-y=".5" style="--x0:..;--y0:.."> : the arrow tip ends on that
// point of the first element matching data-aim inside the same beat. Positions come from the layout (offsetLeft/Top up to
// the beat's frame), so entrance animations (scale, blur) don't skew them. The tip sits 2 px inside the svg box.
(function () {
  const TIP = 2;
  const pos = (el, stop) => {   // layout position of el inside stop, ignoring transforms
    let x = 0, y = 0;
    for (let n = el; n && n !== stop; n = n.offsetParent) {
      x += n.offsetLeft; y += n.offsetTop;
      const p = n.offsetParent;
      if (p && p !== stop) { x += p.clientLeft; y += p.clientTop; }   // offsets start inside the parent's border
    }
    return [x, y];
  };
  const aim = () => document.querySelectorAll('.cur[data-aim]').forEach(cur => {
    const beat = cur.closest('.beat'), frame = beat && beat.querySelector('.frame');
    if (!frame) return;
    const prev = beat.style.display;
    beat.style.display = 'block';   // measure with the beat laid out
    const t = frame.querySelector(cur.dataset.aim);
    if (t) {
      const [x, y] = pos(t, frame);
      const fx = Number(cur.dataset.aimX ?? .5), fy = Number(cur.dataset.aimY ?? .5);
      cur.style.setProperty('--x1', (x + t.offsetWidth * fx - TIP).toFixed(1) + 'px');
      cur.style.setProperty('--y1', (y + t.offsetHeight * fy - TIP).toFixed(1) + 'px');
    }
    beat.style.display = prev;
  });
  // aim once the layout is final: images (card art, logos) and fonts change heights; the render waits on STYLE_READY
  const imgs = () => Promise.all([...document.images].map(i => (i.complete ? null : new Promise(r => { i.onload = i.onerror = r; }))));
  window.STYLE_READY = Promise.all([document.fonts.ready, imgs()]).then(aim);
})();

// ---------- formats, caption height and the moves between them (his notes Oct 29: "captions move too much",
// "make the transitions even more smooth") ----------
// Each format has one caption height; when the format changes, the caption glides there (0.35 s) instead of jumping.
// Format A: his footage sits 320 px lower under a charcoal panel. Every format change TRANSFORMS (Motion design rules,
// Nov 22 2026; replaces the crossfade and the zoom-blur): the outgoing shot's key object (B: the box; A / graphic only: its
// biggest window, card or panel; C: a circle on his face) squashes ~8 %, then grows to fill the frame while the obsidian
// floods it from its centre; at the cut the next shot eases in from 93 % to 100 % over that same obsidian. No dissolve, no
// blur, no slide. Driven by the stage's own clock (seek), so the render and the Studio's live view move the same way.
(function () {
  if (typeof window.seek !== 'function' || typeof beats === 'undefined') return;
  const bgEl = document.getElementById('bg'), capEl = document.getElementById('cap');
  const panel = document.createElement('div'); panel.id = 'lu-panel';
  bgEl.after(panel);
  // the obsidian under everything: under the footage in A, and around an incoming shot while it is still at 93 %
  const under = document.createElement('div'); under.id = 'lu-under';
  bgEl.before(under);
  // one wrapper for every layer of a shot (footage, panel, scene, box, his cutout), so the next shot scales in as one piece;
  // the captions, the tray and the overlays stay outside it
  const shot = document.createElement('div'); shot.id = 'lu-shot';
  under.after(shot);
  for (const id of ['bg', 'lu-panel', 'vig', 'stage', 'popbox', 'popwrap']) { const el = document.getElementById(id); if (el) shot.appendChild(el); }
  // the morph shape: a box that starts on the outgoing key object and grows to the frame; .fl is the flood (the obsidian,
  // frame-anchored so it matches #lu-under exactly once it covers the frame), .rim its faint edge
  const morph = document.createElement('div'); morph.id = 'lu-morph';
  morph.innerHTML = '<div class="fl"></div><div class="rim"></div>';
  shot.after(morph);
  const mFl = morph.firstChild, mRim = morph.lastChild;
  const popY = () => ((typeof DATA !== 'undefined' && DATA.pop && DATA.pop.cap_y) || (typeof CAP_Y !== 'undefined' ? CAP_Y.pop : 1212));
  const kind = b => !b ? 'C' : b.el.querySelector('.fmtA') ? 'A' : b.layout === 'pop' ? 'B' : b.layout === 'broll' ? 'G'
                   : b.layout === 'full' ? 'C' : 'X';
  // what each format wants: caption centre, footage shift, panel opacity (B and G cover the footage, so they keep A's values)
  const want = (b, t) => { const w = want0(b); if (w && t != null) w.y = capAbove(kind(b), b, t, w.y); return w; };
  const want0 = b => { const k = kind(b);
    // proportions from Liam Johnston's Higgsfield reel (his call Nov 6 2026, refs/liamjohnston-higgsfield): footage at full size,
    // 320 px down in the split, caption 952 / 1250 (box) / 1478 (him only, graphic only)
    if (k === 'A') return { y: 952, shift: 320, panel: 1 };
    if (k === 'B') return { y: popY(), shift: 320, panel: 1 };
    if (k === 'G') return { y: 1478, shift: 320, panel: 1 };
    if (k === 'C') return { y: 1478, shift: 0, panel: 0, cz: CZ };
    return null; };
  // him-only shots (C), his call Oct 30: centred on his face. The zoom is done here (the renderer's punch-in crops from the
  // top-left corner and pushed him right and down). The reel gives his face position: <i id="lu-face" data-x=".535" data-y=".531">
  // (Apple Vision, gaze/face); the face lands at x 540 and y FACE_Y, with the frame always covered.
  const faceEl = document.getElementById('lu-face');
  const FX = faceEl ? Number(faceEl.dataset.x) : 0.5, FY = faceEl ? Number(faceEl.dataset.y) : 0.53, CZ = faceEl && faceEl.dataset.cz ? Number(faceEl.dataset.cz) : 1.0, FACE_Y = faceEl && faceEl.dataset.fy ? Number(faceEl.dataset.fy) : 1210;   // him only: no punch-in, like the reference; a reel filmed from far back sets data-cz on #lu-face
  const cxf = (z, b) => {   // translate + origin that put his face at (540, FACE_Y) at zoom z, clamped so no edge shows
    const m = b && b.el.querySelector('.fmtC'), fx = m && m.dataset.x ? Number(m.dataset.x) : FX, fy = m && m.dataset.y ? Number(m.dataset.y) : FY;
    const ox = fx * 1080, oy = fy * 1920;   // this shot's own face position when the reel measured it, else the average
    let tx = 540 - ox, ty = FACE_Y - oy;
    tx = Math.min(tx, z * ox - ox, 0 + (z * ox - ox)); tx = Math.max(tx, 1080 - ox - z * (1080 - ox));
    ty = Math.min(ty, z * oy - oy); ty = Math.max(ty, 1920 - oy - z * (1920 - oy));
    return { origin: `${ox.toFixed(1)}px ${oy.toFixed(1)}px`, t: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${z.toFixed(4)})`, z, oy, ty };
  };
  // the caption always sits just above his head (his call Nov 6 2026), under the graphics: <i id="lu-head" data-fps data-top>
  // holds his head top over time in his own frame; each shot takes its highest point, so the caption holds still (standard/head_track.py, from the cutout); per format it is mapped to the
  // screen and the caption's line (41 px) ends 30 px above it. A floors at 930 and B at 1190 so it never rides up into the
  // graphics; C (him only) only keeps clear of the top safe zone; graphic-only shots keep their place.
  const headEl = document.getElementById('lu-head');
  let HEAD = null; try { HEAD = headEl ? { fps: Number(headEl.dataset.fps), top: JSON.parse(headEl.dataset.top) } : null; } catch (e) {}
  const headAt = t => { if (!HEAD || !HEAD.top.length) return null; const n = HEAD.top.length, x = Math.max(0, t * HEAD.fps), i = Math.min(n - 1, Math.floor(x));
    const a = HEAD.top[i], b = HEAD.top[Math.min(n - 1, i + 1)]; return a + (b - a) * (x - i); };
  // one height per shot (his call Nov 7: the caption never rides along with his head): the highest his head gets in it
  const headOf = b => { if (!HEAD || !HEAD.top.length || !b) return null;
    if (b._head == null) { let m = Infinity; for (let t = b.s; t <= b.e; t += 1 / HEAD.fps) m = Math.min(m, headAt(t)); b._head = m; }
    return b._head; };
  const capAbove = (k, b, t, y) => { const h = headOf(b); if (h == null) return y; const up = 41 + 30;
    if (k === 'A') return Math.min(1150, Math.max(930, h + 320 - up));
    if (k === 'B' && typeof popGeo === 'function' && typeof DATA !== 'undefined' && DATA.pop) { const g = popGeo(b); return Math.max(1190, g.y + h * g.s - up); }
    if (k === 'C') { const w = want0(b), c = cxf(w.cz || 1, b); return Math.max(250, c.oy + (h - c.oy) * c.z + c.ty - up); }
    return y; };
  const DUR = 0.35,   // the caption's glide to its new height
        smooth = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); },
        cl = x => Math.min(1, Math.max(0, x)), outCubic = x => 1 - Math.pow(1 - cl(x), 3);
  // ---- the morph (timings in s): squash, then grow into the cut; the next shot then settles (fast, then slow for longer)
  const M_OUT = 0.36, M_SQ = 0.12 / 0.36, M_IN = 0.55, SQUASH = 0.08, IN_FROM = 0.93, IN_R = 44;
  const lpos = (el, stop) => { let x = 0, y = 0;   // layout position inside stop, ignoring transforms (entrance animations)
    for (let n = el; n && n !== stop; n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; const p = n.offsetParent; if (p && p !== stop) { x += p.clientLeft; y += p.clientTop; } }
    return [x, y]; };
  // the outgoing shot's key object, in frame px: {x, y, w, h, r: [tl, tr, br, bl], el: [real elements that squash with it], o: their origin}
  const keyOf = b => {
    if (b._key) return b._key;
    const k = kind(b);
    let key = null;
    if (k === 'B' && typeof DATA !== 'undefined' && DATA.pop) {   // the box: 72 px side margins, top at box_top, flat bottom
      const P = { ...DATA.pop, ...(b.pop || {}) }, side = P.side || 0, r = P.radius || 30, y0 = P.box_top, y1 = 1920 - (P.bottom || 0);
      key = { x: side, y: y0, w: 1080 - 2 * side, h: y1 - y0, r: [r, r, 0, 0], el: ['popbox', 'popwrap'].map(id => document.getElementById(id)).filter(Boolean), o: 'zero' };
    } else if (k === 'C') {   // him only: a circle on his face
      const c = cxf(want0(b).cz || 1, b), m = c.t.match(/translate\(([-\d.]+)px, ([-\d.]+)px\)/), [ox, oy] = c.origin.split(' ').map(parseFloat);
      const fx = ox + Number(m[1]), fy = oy + Number(m[2]), R = 250;
      key = { x: fx - R, y: Math.min(1920 - 2 * R, Math.max(0, fy - R)), w: 2 * R, h: 2 * R, r: [R, R, R, R], el: [] };
    } else {   // A / graphic only: the biggest window, card or panel of the scene
      const ui = b.el.querySelector('.frame > .ui:not(.lu-dotlight)'), glow = ui && ui.previousElementSibling;
      let best = null, area = 150 * 150;
      if (ui) [...ui.children].forEach((n, i) => {
        if (n.classList.contains('cur') || n.tagName === 'I' || !n.offsetWidth) return;
        const a = n.offsetWidth * n.offsetHeight; if (a <= area) return;
        const [x, y] = lpos(n, shot); area = a;
        const rr = parseFloat(getComputedStyle(n).borderTopLeftRadius) || 28;
        best = { x, y, w: n.offsetWidth, h: n.offsetHeight, r: [rr, rr, rr, rr], el: [n], o: 'self' };
        const twin = glow && glow.classList.contains('lu-dotlight') ? glow.children[i] : null; if (twin) best.el.push(twin);
      });
      key = best || (k === 'A' ? { x: 90, y: 250, w: 900, h: 640, r: [36, 36, 36, 36], el: [] } : { x: 90, y: 420, w: 900, h: 900, r: [36, 36, 36, 36], el: [] });
      key.x = Math.max(0, key.x); key.y = Math.max(0, key.y); key.w = Math.min(1080 - key.x, key.w); key.h = Math.min(1920 - key.y, key.h);
    }
    return (b._key = key);
  };
  let squashed = [];
  const unsquash = () => { for (const el of squashed) { el.style.scale = ''; el.style.translate = ''; } squashed = []; };
  // u: 0 -> 1 over the outgoing morph (ends exactly on the cut)
  const morphOut = (b, u) => {
    const key = keyOf(b), sq = u < M_SQ ? smooth(u / M_SQ) : 1, g = u < M_SQ ? 0 : Math.pow((u - M_SQ) / (1 - M_SQ), 2);
    const s = 1 - SQUASH * sq, cx = key.x + key.w / 2, cy = key.y + key.h / 2;
    // the real object squashes with the shape (and stays squashed while the flood covers it)
    for (const el of key.el) {
      if (key.o === 'zero') { el.style.translate = `${(cx * (1 - s)).toFixed(2)}px ${(cy * (1 - s)).toFixed(2)}px`; }
      el.style.scale = s.toFixed(4); squashed.push(el);
    }
    const x0 = cx - key.w * s / 2, y0 = cy - key.h * s / 2, w0 = key.w * s, h0 = key.h * s;
    const x = x0 * (1 - g), y = y0 * (1 - g), w = w0 + (1080 - w0) * g, h = h0 + (1920 - h0) * g;
    const r = key.r.map(v => Math.min(v * s * (1 - g), w / 2, h / 2));
    morph.style.display = 'block';
    morph.style.left = x.toFixed(2) + 'px'; morph.style.top = y.toFixed(2) + 'px';
    morph.style.width = w.toFixed(2) + 'px'; morph.style.height = h.toFixed(2) + 'px';
    morph.style.borderRadius = r.map(v => v.toFixed(2) + 'px').join(' ');
    mFl.style.left = (-x).toFixed(2) + 'px'; mFl.style.top = (-y).toFixed(2) + 'px';
    // the flood spreads from the object's centre: a soft-edged disc, never an opacity dissolve
    // its radius follows the shape's own size, so the object is seen filling while it grows (full before the cut)
    const R = (Math.hypot(Math.max(Math.abs(x - cx), Math.abs(x + w - cx)), Math.max(Math.abs(y - cy), Math.abs(y + h - cy))) + 70) * smooth((u - M_SQ * 0.5) / (0.9 - M_SQ * 0.5)), m = `radial-gradient(circle at ${cx.toFixed(1)}px ${cy.toFixed(1)}px, #000 ${Math.max(0, R - 70).toFixed(1)}px, rgba(0,0,0,0) ${R.toFixed(1)}px)`;
    mFl.style.webkitMaskImage = mFl.style.maskImage = m;
    mRim.style.opacity = (Math.min(1, u / M_SQ) * (1 - g)).toFixed(3);
  };
  const morphOff = () => { morph.style.display = 'none'; };
  const shotIn = v => {   // the next shot eases in, 93 % -> 100 %, its corners squaring off
    if (v >= 1) { shot.style.transform = ''; shot.style.clipPath = ''; return false; }
    const e = outCubic(v), s = IN_FROM + (1 - IN_FROM) * e, r = IN_R * (1 - e);
    shot.style.transform = `scale(${s.toFixed(5)})`;
    shot.style.clipPath = `inset(0px round ${r.toFixed(2)}px)`;
    return true;
  };
  // caption colours (his call Oct 29): words he leans on glow green (good, yes, a gain), red (bad, no, a cost) or Moody
  // yellow (plain emphasis). The reel lists them by source time in a hidden <i id="lu-caps" data-map='{"70.88":"r"}'>.
  const capMap = (() => { const el = document.getElementById('lu-caps'); try { return el ? JSON.parse(el.dataset.map) : {}; } catch (e) { return {}; } })();
  const COL = { g: 'lu-g', r: 'lu-r', y: 'lu-y' };
  const orig = window.seek;
  window.seek = function (t) {
    let sig = orig(t);
    const i = beats.findIndex(b => t >= b.s && t < b.e);
    const cur = i >= 0 ? beats[i] : null, prev = i > 0 && Math.abs(beats[i - 1].e - cur.s) < 0.06 ? beats[i - 1] : null;
    const next = cur && i + 1 < beats.length && Math.abs(beats[i + 1].s - cur.e) < 0.06 ? beats[i + 1] : null;
    unsquash(); morphOff();
    const w1 = want(cur, t);
    if (!w1) { panel.style.opacity = 0; bgEl.style.transform = ''; shotIn(1); return sig; }
    let v = { ...w1 }, moving = false;
    const w0 = prev && want(prev, t), w2 = next && want(next, t);
    // the shot's own state is never blended with the one before (no dissolve): footage, panel and box are the new shot's
    // from its first frame, and the morph hides the change (outgoing: shape grows over the cut; incoming: 93 % -> 100 %)
    const kc = kind(cur), outD = next && w2 && kind(next) !== kc ? Math.min(M_OUT, 0.4 * (cur.e - cur.s)) : 0;
    if (outD > 0 && cur.e - t < outD) { morphOut(cur, 1 - (cur.e - t) / outD); moving = true; }
    const inD = prev && w0 && kind(prev) !== kc ? Math.min(M_IN, 0.6 * (cur.e - cur.s)) : 0;
    if (shotIn(inD > 0 ? (t - cur.s) / inD : 1)) moving = true;
    if (w0) {   // captions glide between format heights
      const k = smooth((t - cur.s) / DUR);
      if (k < 1) { moving = true; v.y = w0.y + (w1.y - w0.y) * k; }
    }
    if (w1.cz) { const c = cxf(w1.cz, cur); bgEl.style.transformOrigin = c.origin; bgEl.style.transform = c.t; }
    else {
      bgEl.style.transformOrigin = '540px 1000px';   // his face, in the footage's own frame
      bgEl.style.transform = v.shift ? `translateY(${v.shift}px)` : '';
    }
    // in format A the footage's top edge sits under the panel: feathered, so it never shows a hard line
    const m = v.shift > 0.5 ? 'linear-gradient(rgba(0,0,0,0) 0px, #000 230px)' : '';
    bgEl.style.webkitMaskImage = bgEl.style.maskImage = m;
    panel.style.opacity = v.panel.toFixed(3);
    if (capEl.innerHTML && window.CAP_DRAG_Y == null) capEl.style.top = v.y.toFixed(1) + 'px';
    // caption colours
    const chunk = typeof DATA !== 'undefined' && DATA.captions ? DATA.captions.find(c => t >= c.s && t < c.e) : null;
    if (chunk) {
      const spans = capEl.querySelectorAll('.w');
      chunk.words.forEach((w, k) => { const c = capMap[(w.src ?? -1).toFixed(2)]; if (c && spans[k]) spans[k].classList.add(COL[c] || 'lu-y'); });
    }
    // the pop box: rounded top corners, a flat bottom closed on the base of the screen (his call Oct 30)
    if (cur && cur.layout === 'pop') {
      const pb = document.getElementById('popbox');
      if (pb && pb.style.clipPath) pb.style.clipPath = pb.style.clipPath.replace(/inset\(([^)]*?) round ([\d.]+)px\)/, (m, a, r) => {
        // the box is narrower than his footage (pop.side px margins on the frame, 72 in the reference): crop its sides
        const P = { ...(typeof DATA !== 'undefined' && DATA.pop || {}), ...(cur.pop || {}) }, s = P.scale || 1;
        const side = P.side != null ? Math.max(0, (P.side - (1080 - 1080 * s) / 2) / s) : null;
        const v4 = a.trim().split(/\s+/); while (v4.length < 4) v4.push(v4[v4.length > 1 ? v4.length - 2 : 0]);
        if (side != null) { v4[1] = side.toFixed(1) + 'px'; v4[3] = side.toFixed(1) + 'px'; }
        v4[2] = '0px';
        return `inset(${v4.join(' ')} round ${r}px ${r}px 0px 0px)`; });
    }
    // the box arrives with its shot (the 93 % -> 100 % ease-in), never fading in on its own
    for (const id of ['popbox', 'popwrap']) { const el = document.getElementById(id); if (el) el.style.opacity = ''; }
    return moving && typeof sig === 'string' && sig[0] === 'S' ? 'M' + sig.slice(1) : sig;
  };
})();

// ---------- the card tray (his idea, Oct 30): a list reel's items as "?" silhouettes that reveal one by one ----------
// The reel puts <i id="lu-tray" data-cfg='{"cards":[{"img":"..","at":29.92,"tag":"Savor","from":[x,y,w,rot]},...]}'>
// in its first beat. During that beat (the hook) the tray is hidden (the hook draws its own big "?" cards at the "from"
// spots). When the hook ends the four cards glide down and shrink into a small row (y 1392; 1220 in graphic-only scenes,
// gliding between the two), above the pop box and under the captions. Each card flips from "?" to its real face on the
// word whose source time is "at" (looked up in the captions), with a short green glow; at the end every card is shown.
(function () {
  if (typeof window.seek !== 'function' || typeof beats === 'undefined') return;
  const cfgEl = document.getElementById('lu-tray');
  if (!cfgEl) return;
  let cfg; try { cfg = JSON.parse(cfgEl.dataset.cfg); } catch (e) { return; }
  const cards = cfg.cards || [];
  const W = cfg.w || 120, GAP = cfg.gap || 26, H = W * 0.63;
  const x0 = (1080 - (cards.length * W + (cards.length - 1) * GAP)) / 2;
  const tray = document.createElement('div'); tray.id = 'lu-tray-layer';
  tray.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;display:none';
  (document.getElementById('lu-morph') || document.getElementById('popwrap') || document.getElementById('stage')).after(tray);   // above the morph shape: the row stays on screen through a format change
  const out = src => {   // a source time -> output time, through the caption word said at that moment
    if (typeof DATA === 'undefined' || !DATA.captions) return Infinity;
    for (const c of DATA.captions) for (const w of c.words) if (Math.abs((w.src ?? -9) - src) < 0.035) return w.s;
    return Infinity; };
  const els = cards.map(c => {
    const el = document.createElement('div');
    el.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;border-radius:${W * 0.06}px;overflow:hidden;transform-origin:50% 50%;`
      + 'box-shadow:0 14px 30px rgba(0,0,0,.55)';
    el.innerHTML = `<img src="${c.img}" style="width:100%;height:100%;object-fit:cover;display:block">`
      + `<div class="q" style="position:absolute;inset:0;background:#050505;box-shadow:inset 0 0 0 2px rgba(255,255,255,.38);border-radius:inherit;`
      + `display:flex;align-items:center;justify-content:center;font:900 ${W * 0.32}px Montserrat,sans-serif;color:rgba(255,255,255,.55)">?</div>`;
    tray.appendChild(el);
    return { ...c, el, q: el.querySelector('.q'), t: out(c.at) }; });
  const smooth = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
  // a steps reel can start the row later than the hook: cfg.start = the source time of the word where it takes over
  // (the scene before it draws the big tiles at their "from" spots and ends there)
  const startOut = cfg.start != null ? out(cfg.start) : beats[0].e;
  // where the row sits in each format (clear of his face, the graphics and the caption) and how wide each card is
  const spot = b => !b ? { y: 1045, w: W }
    : b.el.querySelector('.fmtA') ? { y: 1045, w: W }          // A: above his cap, under the caption
    : b.layout === 'pop' ? { y: 1126, w: Math.round(W * 0.77) } // B: between the graphic and the caption, a bit smaller
    : b.layout === 'broll' ? { y: 1220, w: W }                  // graphic only: between the graphic and the caption
    : { y: 826, w: W };                                          // C (him only): above the caption, on the wall
  const kindY = b => spot(b).y;
  const orig = window.seek;
  window.seek = function (t) {
    let sig = orig(t), moving = false;
    const hookEnd = startOut;   // when the row takes over (the hook's end, or cfg.start: the source time of a word)
    if (t < hookEnd) { tray.style.display = 'none'; return sig; }
    tray.style.display = 'block';
    const i = beats.findIndex(b => t >= b.s && t < b.e);
    const cur = i >= 0 ? beats[i] : beats[beats.length - 1], prev = i > 0 ? beats[i - 1] : null;
    let y = spot(cur).y, tw = spot(cur).w;
    if (prev && Math.abs(prev.e - cur.s) < 0.06 && (spot(prev).y !== y || spot(prev).w !== tw) && t - cur.s < 0.35) {
      const k = smooth((t - cur.s) / 0.35); y = spot(prev).y + (y - spot(prev).y) * k; tw = spot(prev).w + (tw - spot(prev).w) * k; moving = true; }
    const tg = tw * GAP / W, tx0 = (1080 - (els.length * tw + (els.length - 1) * tg)) / 2;
    const m = smooth((t - hookEnd) / 0.6); if (m < 1) moving = true;
    els.forEach((c, n) => {
      const [fx, fy, fw, fr] = c.from || [tx0 + n * (tw + tg), y, tw, 0];
      const sx = tx0 + n * (tw + tg);
      const w = fw + (tw - fw) * m, s = w / W;
      const left = fx + (sx - fx) * m, top = fy + (y - fy) * m, r = (fr || 0) * (1 - m);
      const x = left - (W - w) / 2, yy = top - (H - w * 0.63) / 2;   // scale works around the centre: keep the top-left on target
      const k = (t - c.t) / 0.45;
      let flip = 1, real = k >= 0.5;
      if (k >= 0 && k < 1) { flip = Math.abs(Math.cos(Math.PI * k)); moving = true; }
      c.q.style.display = real ? 'none' : 'flex';
      const glow = k >= 0.5 && k < 2.2 ? (1 - (k - 0.5) / 1.7) : 0; if (glow > 0) moving = true;
      c.el.style.boxShadow = `0 14px 30px rgba(0,0,0,.55)${glow > 0 ? `, 0 0 ${(26 * glow).toFixed(0)}px rgba(59,224,138,${(0.85 * glow).toFixed(2)})` : ''}`;
      c.el.style.transform = `translate(${x.toFixed(1)}px, ${yy.toFixed(1)}px) rotate(${r.toFixed(2)}deg) scale(${(s * flip).toFixed(4)}, ${s.toFixed(4)})`;
    });
    return moving && typeof sig === 'string' && sig[0] === 'S' ? 'M' + sig.slice(1) : sig;
  };
})();

// ---------- the dots catch the light (his call Nov 6 2026, from Kallaway's "content formats" reel) ----------
// The background dots are barely there on plain black. Behind each scene's graphics sits a blurred copy of them, seen
// only through the dot grid (.lu-dotlight in style.css): the dots near a glow, a window or a title light up in its
// colour, and follow it as it moves (the copy keeps the same animations, the stage clock drives both).
(function () {
  if (typeof beats === 'undefined') return;
  for (const b of beats) {
    const ui = b.el.querySelector('.frame > .ui'); if (!ui) continue;
    const c = ui.cloneNode(true);
    c.classList.add('lu-dotlight'); c.setAttribute('aria-hidden', 'true');
    c.querySelectorAll('[id]').forEach(n => n.removeAttribute('id'));
    ui.before(c);
  }
})();
