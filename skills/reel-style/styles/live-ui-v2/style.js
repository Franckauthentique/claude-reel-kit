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
// Format A: his footage sits 370 px lower under a charcoal panel; going to or from a him-only shot (C) is a zoom-blur:
// the old shot zooms in and blurs, the new one settles sharp, the panel blurs in or out. A pop box (format B) rises in. Driven by the stage's own clock (seek), so
// the render and the Studio's live view move the same way.
(function () {
  if (typeof window.seek !== 'function' || typeof beats === 'undefined') return;
  const bgEl = document.getElementById('bg'), capEl = document.getElementById('cap');
  const panel = document.createElement('div'); panel.id = 'lu-panel';
  bgEl.after(panel);
  // charcoal under the footage: while it slides between formats A and C, the strip it uncovers is charcoal, not white
  const under = document.createElement('div'); under.id = 'lu-under';
  bgEl.before(under);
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
  const DUR = 0.25, OUT = 0, ZOOM = 0, BLUR = 0,   // format changes are a soft crossfade (the reference), no zoom, no blur
        smooth = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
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
    const w1 = want(cur, t);
    if (!w1) { panel.style.opacity = 0; bgEl.style.transform = ''; return sig; }
    let v = { ...w1 }, moving = false, zoom = 1, blur = 0, pblur = 0;
    const w0 = prev && want(prev, t), w2 = next && want(next, t);
    // A <-> C (his notes Oct 29): no slide. The outgoing shot zooms in and blurs over its last 0.18 s; the new one starts
    // zoomed and blurred and settles sharp over 0.35 s, while the charcoal graphics area blurs in or out.
    if (w2 && w2.shift !== w1.shift && cur.e - t < OUT) {
      const k = smooth(1 - (cur.e - t) / OUT); moving = true;
      zoom = 1 + ZOOM * k; blur = BLUR * k;
      if (w1.panel > w2.panel) { v.panel = w1.panel * (1 - 0.5 * k); pblur = 24 * k; }
    }
    if (w0) {
      const k = smooth((t - cur.s) / DUR);
      if (k < 1) {
        moving = true;
        v.y = w0.y + (w1.y - w0.y) * k;
        if (w0.shift !== w1.shift) {
          v.panel = w0.panel + (w1.panel - w0.panel) * k;   // the graphics area dissolves in or out over his footage
        } else v.panel = w0.panel + (w1.panel - w0.panel) * k;
      }
    }
    if (w1.cz) { const c = cxf(w1.cz * zoom, cur); bgEl.style.transformOrigin = c.origin; bgEl.style.transform = c.t; }
    else {
      bgEl.style.transformOrigin = '540px 1000px';   // his face, in the footage's own frame
      bgEl.style.transform = (v.shift ? `translateY(${v.shift}px) ` : '') + (zoom > 1.0005 ? `scale(${zoom.toFixed(4)})` : '');
    }
    bgEl.style.filter = blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : (bgEl.style.filter === 'none' ? 'none' : bgEl.style.filter.replace(/blur\([^)]*\)/, '').trim() || 'none');
    // in format A the footage's top edge sits under the panel: feathered, so a fading panel never shows a hard line
    const m = v.shift > 0.5 ? 'linear-gradient(rgba(0,0,0,0) 0px, #000 230px)' : '';
    bgEl.style.webkitMaskImage = bgEl.style.maskImage = m;
    panel.style.opacity = v.panel.toFixed(3);
    panel.style.filter = pblur > 0.05 ? `blur(${pblur.toFixed(1)}px)` : '';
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
    // a pop box rises in (fade + 60 px) over its first 0.3 s
    if (cur && cur.layout === 'pop') {
      const k = smooth((t - cur.s) / 0.3);
      for (const id of ['popbox', 'popwrap']) {
        const el = document.getElementById(id); if (!el) continue;
        el.style.opacity = k.toFixed(3);   // the box fades in (no slide), like the reference
        if (k < 1) moving = true;
      }
    }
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
  (document.getElementById('popwrap') || document.getElementById('stage')).after(tray);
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
