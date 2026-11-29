// Live preview: the stage page playing in real time, for the Reel Studio.
// The renderer bakes the speaker layers with ffmpeg; here the same geometry is drawn on a canvas from the
// source footage (a light H.264 proxy), so every edit shows at once without a render:
// cuts (two players hand over at each join), speed changes and freeze frames, punch-ins, zoom/pan moves, the colour
// look, popout push, blurred backgrounds, the split box, the beats, overlays and captions (the stage's own seek),
// the music bed (gain, fades, ducking) and the cues.
// Direct manipulation (Oct 28 2026, CapCut-style): drag an overlay, a graphic or the captions to move them; the round
// handle scales and rotates; double-click a text overlay to retype it. Each change goes to the Studio as a message.
// The Studio drives it with postMessage: {cmd: 'play' | 'pause' | 'seek' | 'mix' | 'focus' | 'volume' | 'ovEdit' | 'selectOv'}.
(function () {
  const P = window.PREVIEW, W = 1080, H = 1920, K = 0.5;          // canvas at half size: plenty for a preview
  const cv = document.getElementById('bg'), g = cv.getContext('2d');
  const zc = document.createElement('canvas'); zc.width = W * K; zc.height = H * K;
  const zg = zc.getContext('2d');
  const segs = P.segs, off = P.offsets, n = segs.length;
  const send = m => parent.postMessage({ ...m, from: 'preview', id: P.id }, '*');
  const segLen = s => s.hold ? s.hold : (s.e - s.s) / s.rate;
  const srcEnd = s => s.hold ? s.s : s.e;
  // a segment that doesn't continue the footage where the one before stopped needs the waiting player
  const jump = segs.map((s, i) => i === 0 || Math.abs(s.s - srcEnd(segs[i - 1])) > 0.05);

  // ---------- footage: two players, one plays the current segment while the other waits on the next jump ----------
  const mk = () => { const v = document.createElement('video'); v.src = P.video.url; v.preload = 'auto'; v.playsInline = true;
    v.preservesPitch = true; v.style.display = 'none'; document.body.appendChild(v); return v; };
  let A = mk(), B = mk(), seg = 0, t = 0, playing = false, prevT = 0, holdWall = 0, holdT = 0;
  const segOf = x => { for (let i = n - 1; i >= 0; i--) if (x >= off[i] - 1e-6) return i; return 0; };
  const srcAt = (i, x) => segs[i].hold ? segs[i].s : segs[i].s + (x - off[i]) * segs[i].rate;
  const nextJump = i => { for (let j = i + 1; j < n; j++) if (jump[j]) return j; return -1; };
  const landed = v => new Promise(r => { if (!v.seeking && v.readyState >= 2) return r(); v.addEventListener('seeked', () => r(), { once: true }); setTimeout(r, 1500); });
  const meta = v => new Promise(r => v.readyState >= 1 ? r() : v.addEventListener('loadedmetadata', r, { once: true }));
  function prepB() { const j = nextJump(seg); if (j >= 0) { B.currentTime = segs[j].s; B.playbackRate = segs[j].hold ? 1 : segs[j].rate; } }

  // ---------- audio: voice through Web Audio (so the master gain applies), bed + cues on the same clock ----------
  const ac = new AudioContext(), master = ac.createGain();
  master.connect(ac.destination);
  const voice = ac.createGain();
  voice.connect(master);
  [A, B].forEach(v => ac.createMediaElementSource(v).connect(voice));
  let mix = { music: P.music, master_db: P.master_db, volume: 1 };
  const db = x => Math.pow(10, x / 20);
  const setMaster = () => master.gain.value = db(mix.master_db || 0) * mix.volume;
  setMaster();
  const buffers = {};
  const load = url => buffers[url] || (buffers[url] = fetch(url).then(r => r.arrayBuffer()).then(b => ac.decodeAudioData(b)).catch(() => null));
  (P.sfx || []).forEach(c => load(c.url));
  if (mix.music) load(mix.music.url);
  // the bed plays as pieces on the reel's timeline (render.py music_pieces): pauses and cuts from the sound track.
  // Each piece is scheduled on the audio clock with the same fades as the render (in 0.6 / 0.05 s, out 1.2 / 0.1 s).
  let beds = [], bedGain = ac.createGain();
  bedGain.connect(master);
  const pieces = () => P.music_pieces && P.music_pieces.length ? P.music_pieces : (P.music ? [[0, 0, P.dur]] : []);
  async function startBed() {
    stopBed();
    if (!mix.music || !playing) return;
    const buf = await load(mix.music.url);
    if (!buf || !playing) return;
    const now = ac.currentTime, list = pieces();
    list.forEach(([o, pos, ln], i) => {
      const end = o + ln;
      if (end <= t) return;
      const from = Math.max(t, o), when = now + (from - t), stopAt = now + (end - t);
      const src = ac.createBufferSource(), g = ac.createGain();
      src.buffer = buf; src.loop = true; src.connect(g); g.connect(bedGain);
      const fin = Math.min(i === 0 ? 0.6 : 0.05, ln / 3), fout = Math.min(i === list.length - 1 ? 1.2 : 0.1, ln / 3);
      const inT = from - o;   // already this far into the piece
      g.gain.setValueAtTime(inT < fin ? inT / fin : 1, when);
      if (inT < fin) g.gain.linearRampToValueAtTime(1, when + (fin - inT));
      g.gain.setValueAtTime(1, Math.max(when, stopAt - fout));
      g.gain.linearRampToValueAtTime(0, stopAt);
      src.start(when, (pos + inT) % buf.duration);
      src.stop(stopAt + 0.02);
      beds.push(src);
    });
  }
  function stopBed() { beds.forEach(b => { try { b.stop(); } catch (e) {} b.disconnect(); }); beds = []; }
  (P.tracks || []).forEach(tr => load(tr.url));
  async function startTracks() {   // extra audio tracks: each plays its part of the file at its place, with its fades
    const now = ac.currentTime;
    for (const tr of P.tracks || []) {
      if (tr.e <= t) continue;
      const buf = await load(tr.url); if (!buf || !playing) continue;
      const from = Math.max(t, tr.s), when = ac.currentTime + (from - t), ln = tr.e - tr.s, into = from - tr.s;
      const src = ac.createBufferSource(), gn = ac.createGain(); src.buffer = buf; src.connect(gn); gn.connect(master);
      const G = db(tr.gain_db ?? -6), fi = Math.min(tr.fade_in ?? 0.05, ln / 2), fo = Math.min(tr.fade_out ?? 0.3, ln / 2);
      gn.gain.setValueAtTime(into < fi ? G * into / fi : G, when);
      if (into < fi) gn.gain.linearRampToValueAtTime(G, when + fi - into);
      gn.gain.setValueAtTime(G, Math.max(when, when + (ln - into) - fo)); gn.gain.linearRampToValueAtTime(0, when + (ln - into));
      src.start(when, (tr.offset || 0) + into); src.stop(when + (ln - into) + 0.02); beds.push(src);
    }
  }
  const speaking = x => P.speech.some(([s, e]) => x >= s - 0.03 && x < e + 0.05);
  function bedLevel() {
    if (!mix.music) return;
    const base = db(mix.music.gain_db), duck = mix.music.duck !== false && speaking(t) ? db(-5) : 1;
    bedGain.gain.setTargetAtTime(base * duck, ac.currentTime, duck < 1 ? 0.01 : 0.12);   // ~25 ms attack, ~350 ms release
  }
  async function cue(c) { const buf = await load(c.url); if (!buf || !playing) return;
    const s = ac.createBufferSource(), gn = ac.createGain(); s.buffer = buf; gn.gain.value = db(c.gain_db); s.connect(gn); gn.connect(master); s.start(); }

  // ---------- the colour look: the same numbers as the render's ffmpeg eq + colorchannelmixer, as an SVG filter ----------
  // per segment (the reel's look + its clip's grade): each channel through the same curve as render.py look_filter,
  // sampled into a 33-step table, then the saturation
  const lookIds = {}, segFilter = [];
  (P.seg_looks || []).forEach((L, i) => {
    if (!L || L.still) { segFilter.push('none'); return; }
    const key = JSON.stringify(L);
    if (!lookIds[key]) {
      const id = 'pvlook' + Object.keys(lookIds).length;
      const tab = c => Array.from({ length: 33 }, (_, k) => { const v = k / 32, v1 = (v - 0.5) * L.c + 0.5 + L.b;
        return Math.pow(Math.min(1, Math.max(0, v1 * L.gain[c] + L.lift[c] * (1 - v1))), 1 / L.gamma[c]).toFixed(4); }).join(' ');
      document.body.insertAdjacentHTML('beforeend', `<svg width="0" height="0" style="position:absolute"><filter id="${id}" color-interpolation-filters="sRGB">
        <feComponentTransfer><feFuncR type="table" tableValues="${tab(0)}"/><feFuncG type="table" tableValues="${tab(1)}"/><feFuncB type="table" tableValues="${tab(2)}"/></feComponentTransfer>
        <feColorMatrix type="saturate" values="${L.s}"/></filter></svg>`);
      lookIds[key] = `url(#${id})`;
    }
    segFilter.push(lookIds[key]);
  });

  // ---------- the speaker layers (render.py: cut_pass + the composite filter) ----------
  const smooth = x => x * x * (3 - 2 * x), clip = x => Math.min(1, Math.max(0, x)), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const inAny = (list, x) => list.some(([s, e]) => x >= s && x < e);
  function crop(v) {
    const sw = v.videoWidth, sh = v.videoHeight;
    if (P.crop) { const r = sw / P.video.origW; return [P.crop[0] * r, P.crop[1] * r, P.crop[2] * r, P.crop[3] * r]; }
    let [fx, fy] = P.focus;
    if (P.reframe_pts) {   // auto reframe: the crop follows his face (render.py reframe_points)
      const pts = P.reframe_pts; fx = pts.at(-1)[1];
      for (let i = 0; i < pts.length - 1; i++) if (t < pts[i + 1][0]) { const [a, fa] = pts[i], [b, fb] = pts[i + 1]; fx = fa + (fb - fa) * Math.max(0, t - a) / (b - a); break; }
    }
    if (sw / sh > 9 / 16) { const cw = Math.floor(sh * 9 / 16); return [(sw - cw) * fx, 0, cw, sh]; }
    const ch = Math.floor(sw * 16 / 9); return [0, (sh - ch) * fy, sw, ch];
  }
  function moveAt(x) {   // zoom / pan moves (render.py move_exprs)
    let z = 1, mx = 0, my = 0;
    for (const m of P.moves || []) {
      if (x < m.s || x > m.e) continue;
      const u = clip((x - m.s) / Math.max(0.05, m.e - m.s)), E = m.ease === 'none' ? 0 : m.ease === 'linear' ? u : smooth(u);
      z += m.z0 + (m.z1 - m.z0) * E - 1; mx += m.x0 + (m.x1 - m.x0) * E; my += m.y0 + (m.y1 - m.y0) * E;
    }
    return [z, mx, my];
  }
  function draw(v) {
    if (v.readyState < 2) return;
    let R = 0;
    for (const [s, e] of P.popouts) { const x = clip((t - s) / 0.5) * clip((e - t) / 0.4); R += smooth(x); }
    let z = 1 + 0.22 * R;
    for (const p of P.punches) if (t >= p.s && t <= p.e) z += p.scale - 1;
    const [mz, mx, my] = moveAt(t);
    z *= mz;
    const [sx, sy, sw, sh] = crop(v), Wz = W * z, Hz = H * z;
    const ox = clamp((Wz - W) / 2 + mx * Wz, 0, Wz - W), oy = clamp((Hz - H) * (0.4 + 0.45 * R) + my * Hz, 0, Hz - H);
    zg.filter = segFilter[seg] || 'none';
    zg.drawImage(v, sx, sy, sw, sh, -ox * K, -oy * K, Wz * K, Hz * K);
    zg.filter = 'none';
    if (inAny(P.bgOn, t)) {   // blurred, slightly darker copy behind card / split / b-roll
      g.filter = `blur(${25}px) brightness(.92) saturate(1.1)`;
      g.drawImage(zc, -40, -40, W * K + 80, H * K + 80);
      g.filter = 'none';
    } else g.drawImage(zc, 0, 0);
    const sp = P.split.find(b => t >= b.s && t < b.e);
    if (sp) {
      const [bx, by, bw, bh] = P.box, ch = Math.floor(W * bh / bw / 2) * 2;
      const f = sp.focus ?? P.split_focus;
      g.save(); g.beginPath(); g.roundRect(bx * K, by * K, bw * K, bh * K, 44 * K); g.clip();
      g.drawImage(zc, 0, (H - ch) * f * K, W * K, ch * K, bx * K, by * K, bw * K, bh * K);
      g.restore();
    }
  }

  // ---------- b-roll clips inside beats follow the beat clock ----------
  function ovVideos() {
    document.querySelectorAll('video.ov-vid').forEach(c => {
      const o = OV.find(x => x.id === c.dataset.ov), on = o && t >= o.s && t < o.e;
      if (!on) { if (!c.paused) c.pause(); return; }
      const want = Number(c.dataset.from || 0) + (t - o.s);
      if (playing) { if (c.paused) { c.currentTime = want; c.play().catch(() => {}); } else if (Math.abs(c.currentTime - want) > 0.3) c.currentTime = want; }
      else { if (!c.paused) c.pause(); if (Math.abs(c.currentTime - want) > 0.04) c.currentTime = want; }
    });
  }
  function brolls() {
    ovVideos();
    document.querySelectorAll('video.pv-clip').forEach(c => {
      const beat = DATA.beats.find(b => b.id === c.dataset.beat), on = beat && t >= beat.s && t < beat.e;
      if (!on) { if (!c.paused) c.pause(); return; }
      const want = Number(c.dataset.from || 0) + (t - beat.s);
      if (playing) { if (c.paused) { c.currentTime = want; c.play().catch(() => {}); } else if (Math.abs(c.currentTime - want) > 0.3) c.currentTime = want; }
      else { if (!c.paused) c.pause(); if (Math.abs(c.currentTime - want) > 0.04) c.currentTime = want; }
    });
  }

  function frame() {
    draw(A);
    if (!editing && !capHold) window.seek(Math.min(t, P.dur - 1e-3));
    brolls();
    if (selected) { if (selected.isConnected && selected.offsetParent !== null) showRing(selected); else { selected = null; showRing(null); } }
  }

  // ---------- touch to edit: text becomes editable in place; anything else is selected for "Ask Claude" ----------
  const ring = document.createElement('div');
  ring.style.cssText = 'position:absolute;z-index:9999;pointer-events:none;border:4px solid #fffdd0;border-radius:14px;box-shadow:0 0 0 4px rgba(0,0,0,.45);display:none';
  document.body.appendChild(ring);
  // the round handle on a selected overlay or graphic: drag it to scale and rotate (Shift: scale only)
  const knob = document.createElement('div');
  knob.style.cssText = 'position:absolute;z-index:10000;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;background:#fffdd0;'
    + 'box-shadow:0 0 0 5px rgba(0,0,0,.5);display:none;cursor:nwse-resize;touch-action:none';
  knob.title = 'Drag to resize and rotate (hold Shift to only resize)';
  document.body.appendChild(knob);
  let editing = null, selected = null, capHold = false, pending = null, drag = null, lastTap = { id: null, at: 0 };
  const beatOf = el => beats.find(b => b.el.contains(el));
  const ownText = el => [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
  function textLeaf(el) {   // the nearest element that holds the words you touched
    for (let x = el; x && x !== document.body; x = x.parentElement) {
      if (x.closest('svg') && x.tagName !== 'text') continue;
      if (ownText(x)) return x;
      if (x.classList && (x.classList.contains('beat') || x.classList.contains('frame'))) break;
    }
    return null;
  }
  function pieceOf(el) {   // the visual piece you touched: a window, card, icon, chart, image...
    let best = el;
    for (let x = el; x && !x.classList?.contains('frame'); x = x.parentElement) {
      if (x.matches && x.matches('i[data-icon],img,svg,video,[class*="lb-"],[class*="wn-"],.glass,.ui-card,.ticket,.pill,.stat,[class*="lbx-"]')) best = x;
      if (x.matches && x.matches('.wn-win,.lb-chart,.lb-fork,.lb-map,.lb-doc,.lb-shot,.ui-card,.ticket,.glass,img,video')) return x;
    }
    return best.closest('svg') ? best.closest('svg').parentElement : best;
  }
  // the element of the scene's own html (numbered data-k by the Studio) that a drag moves
  const movable = el => { const m = el && el.closest('[data-k]'); return m && !m.classList.contains('frame') ? m : null; };
  function showRing(el) {
    if (!el) { ring.style.display = 'none'; knob.style.display = 'none'; return; }
    const r = el.getBoundingClientRect();
    Object.assign(ring.style, { display: 'block', left: r.left - 8 + 'px', top: r.top - 8 + 'px', width: r.width + 16 + 'px', height: r.height + 16 + 'px' });
    const can = el.closest('#ov .ov') || movable(el);
    Object.assign(knob.style, { display: can ? 'block' : 'none', left: r.right + 8 + 'px', top: r.bottom + 8 + 'px' });
  }
  function clean(el) {   // the element as the studio should describe it to Claude (no generated SVG bulk)
    const c = el.cloneNode(true);
    c.querySelectorAll('svg').forEach(x => x.replaceWith('[svg]'));
    return c.outerHTML.slice(0, 1800);
  }
  function stopEditing(commit) {
    if (!editing) return;
    const { el, before, kind, beat, word, ov } = editing;
    const after = el.innerText.replace(/\s+/g, ' ').trim();
    el.contentEditable = 'false'; editing = null;
    if (!commit || !after || after === before) { if (!commit) el.innerText = before; window.seek(t); return; }
    if (kind === 'caption') send({ type: 'capEdit', s: word.s, before, after });
    else if (kind === 'overlay') send({ type: 'ovText', ov, text: el.innerText.trim() });
    else send({ type: 'textEdit', beat, before, after });
  }
  function startEditing(ed) {
    editing = ed;
    const el = ed.el;
    el.contentEditable = 'true'; el.focus();
    const r = document.createRange(); r.selectNodeContents(el); const sl = getSelection(); sl.removeAllRanges(); sl.addRange(r);
  }
  function capWordAt(el) {   // a caption word on screen -> its timing (output seconds)
    const txt = el.innerText.trim(), ws = DATA.captions.flatMap(c => c.words);
    let best = null;
    for (const w of ws) if (w.w.replace(/<[^>]+>/g, '').trim() === txt && (!best || Math.abs(w.s - t) < Math.abs(best.s - t))) best = w;
    return best;
  }
  const ovOf = el => { const e = el && el.closest('#ov .ov'); return e ? OV.find(o => o.id === e.dataset.ov) : null; };
  const ovEditWhich = {};   // per overlay: which state a drag changes ("from" or "to"), set by the Studio
  const which = o => ovEditWhich[o.id] || (o.to && (t - o.s) > (o.e - o.s) / 2 ? 'to' : 'from');
  function ovStateNow(o) { const st = window.ovState(o, Math.max(0, t - o.s)); if (o.kf && o.kf.length) return st; return which(o) === 'to' && o.to ? { ...st, ...o.to } : which(o) === 'from' ? { ...st, x: o.x ?? 540, y: o.y ?? 760, scale: o.scale ?? 1, rot: o.rot ?? 0 } : st; }
  const parseTr = el => { const m = (el.style.translate || '').match(/(-?[\d.]+)px\s+(-?[\d.]+)px/); return m ? [+m[1], +m[2]] : [0, 0]; };

  // pointerdown, not click: captions are redrawn every frame, so the word under the finger is gone by the time a
  // click would fire. Grabbing it on press (and pausing) keeps it on screen. A press that moves becomes a drag.
  document.addEventListener('pointerdown', e => {
    if (editing && editing.el.contains(e.target)) return;
    e.preventDefault();
    stopEditing(true);
    if (playing) pause();
    const X = e.clientX, Y = e.clientY;
    if (e.target === knob && selected) {   // scale + rotate the selected overlay or graphic around its centre
      const o = ovOf(selected), r = selected.getBoundingClientRect(), cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2;
      const st = o ? ovStateNow(o) : null, el = o ? null : movable(selected);
      drag = { kind: 'knob', o, el, cx, cy, d0: Math.hypot(X - cx, Y - cy) || 1, a0: Math.atan2(Y - cy, X - cx),
        s0: o ? st.scale : parseFloat(el.style.scale || 1) || 1, r0: o ? st.rot : parseFloat(el.style.rotate || 0) || 0, st };
      return;
    }
    const capEl = e.target.closest('#cap span, #cap .w, #cap .big, #cap .sm span');
    if (capEl) { capHold = true; pending = { kind: 'cap', el: capEl, X, Y, y0: parseFloat(document.getElementById('cap').style.top) || 1260 }; return; }
    const o = ovOf(e.target);
    if (o) {
      selected = o.el; showRing(selected);
      send({ type: 'ovSelect', ov: o.id });
      const dbl = lastTap.id === o.id && performance.now() - lastTap.at < 380;
      lastTap = { id: o.id, at: performance.now() };
      if (dbl && o.kind === 'text') { startEditing({ el: o.el.querySelector('.ov-box'), before: o.text || '', kind: 'overlay', ov: o.id }); return; }
      pending = { kind: 'ov', o, X, Y, st: ovStateNow(o) };
      return;
    }
    const b = beatOf(e.target);
    if (!b) { selected = null; showRing(null); send({ type: 'select', none: true }); return; }
    pending = { kind: 'beat', b, target: e.target, X, Y };
  });
  document.addEventListener('pointermove', e => {
    const X = e.clientX, Y = e.clientY;
    if (pending && !drag && Math.hypot(X - pending.X, Y - pending.Y) > 14) {   // ~4 screen px at the Studio's size
      const p = pending; pending = null;
      if (p.kind === 'cap') drag = { kind: 'cap', y0: p.y0, Y0: p.Y };
      else if (p.kind === 'ov') drag = { kind: 'ov', o: p.o, X0: p.X, Y0: p.Y, st: p.st };
      else if (p.kind === 'beat') {
        const el = movable(pieceOf(p.target)) || movable(p.target);
        if (!el) return;
        selected = el; const [tx, ty] = parseTr(el);
        drag = { kind: 'el', el, b: p.b, X0: p.X, Y0: p.Y, tx, ty };
      }
    }
    if (!drag) return;
    if (drag.kind === 'cap') { window.CAP_DRAG_Y = Math.round(Math.max(260, Math.min(1400, drag.y0 + Y - drag.Y0))); window.seek(t); }
    else if (drag.kind === 'ov') {
      window.OV_FREEZE = { id: drag.o.id, x: drag.st.x + X - drag.X0, y: drag.st.y + Y - drag.Y0, scale: drag.st.scale, rot: drag.st.rot };
      window.seek(t); showRing(drag.o.el);
    } else if (drag.kind === 'el') { drag.el.style.translate = `${Math.round(drag.tx + X - drag.X0)}px ${Math.round(drag.ty + Y - drag.Y0)}px`; showRing(drag.el); }
    else if (drag.kind === 'knob') {
      const s = Math.max(0.15, Math.min(6, drag.s0 * Math.hypot(X - drag.cx, Y - drag.cy) / drag.d0));
      const r = e.shiftKey ? drag.r0 : Math.round((drag.r0 + (Math.atan2(Y - drag.cy, X - drag.cx) - drag.a0) * 180 / Math.PI) * 10) / 10;
      drag.s = s; drag.r = r;
      if (drag.o) { window.OV_FREEZE = { id: drag.o.id, x: drag.st.x, y: drag.st.y, scale: s, rot: r }; window.seek(t); showRing(drag.o.el); }
      else { drag.el.style.scale = s.toFixed(3); drag.el.style.rotate = r + 'deg'; showRing(drag.el); }
    }
  });
  document.addEventListener('pointerup', e => {
    if (drag) {
      const d = drag; drag = null; capHold = false;
      if (d.kind === 'cap') send({ type: 'capMove', y: window.CAP_DRAG_Y });
      else if (d.kind === 'ov' || (d.kind === 'knob' && d.o)) {
        const f = window.OV_FREEZE || {};
        send({ type: 'ovMove', ov: d.o.id, which: which(d.o), local: +(t - d.o.s).toFixed(3), x: Math.round(f.x), y: Math.round(f.y), scale: +(+f.scale).toFixed(3), rot: +(+f.rot).toFixed(1) });
      } else if (d.kind === 'el' || d.kind === 'knob') {
        const el = d.el, [tx, ty] = parseTr(el), b = beatOf(el);
        send({ type: 'elMove', beat: b && b.id, k: +el.dataset.k, tx, ty, scale: +(parseFloat(el.style.scale || 1) || 1).toFixed(3), rot: parseFloat(el.style.rotate || 0) || 0 });
      }
      return;
    }
    const p = pending; pending = null;
    if (!p) return;
    if (p.kind === 'cap') {   // a tap on a caption word: retype it
      const w = capWordAt(p.el);
      if (!w || !p.el.isConnected) { capHold = false; return; }
      startEditing({ el: p.el, before: p.el.innerText.trim(), kind: 'caption', word: w });
      capHold = false;
      return;
    }
    if (p.kind !== 'beat') return;
    const b = p.b, leaf = textLeaf(p.target), piece = pieceOf(p.target);
    selected = leaf || piece;
    showRing(selected);
    send({ type: 'select', beat: b.id, note: b.note, text: leaf ? leaf.innerText.trim() : '', element: clean(piece), kind: leaf ? 'text' : 'element' });
    if (leaf) startEditing({ el: leaf, before: leaf.innerText.trim(), kind: 'text', beat: b.id });
  });
  document.addEventListener('keydown', e => {
    if (editing) {
      if (e.key === 'Enter' && !(editing.kind === 'overlay' && e.shiftKey)) { e.preventDefault(); stopEditing(true); }
      else if (e.key === 'Escape') { e.preventDefault(); stopEditing(false); }
      e.stopPropagation(); return;
    }
    send({ type: 'key', key: e.key, code: e.code, meta: e.metaKey || e.ctrlKey, shift: e.shiftKey, alt: e.altKey });   // shortcuts still work in the studio
    if (e.key === ' ' || e.key.startsWith('Arrow')) e.preventDefault();
  }, true);

  // ---------- transport ----------
  async function seekTo(x) {
    const was = playing; pause(true);
    t = Math.max(0, Math.min(P.dur - 1e-3, x)); seg = segOf(t); prevT = t;
    A.currentTime = srcAt(seg, t); A.playbackRate = segs[seg].hold ? 1 : segs[seg].rate;
    prepB();
    await landed(A);
    frame(); report();
    if (was) play();
  }
  function play() {
    if (playing) return;
    if (t >= P.dur - 0.05) { seekTo(0).then(play); return; }
    ac.resume(); playing = true;
    if (segs[seg].hold) { holdWall = performance.now(); holdT = t; } else A.play().catch(() => {});
    startBed(); startTracks(); report();
  }
  function pause(quiet) { playing = false; A.pause(); B.pause(); stopBed(); brolls(); if (!quiet) report(); }
  function report() { send({ type: 'time', t, playing, dur: P.dur }); }

  function enter(i) {   // start segment i: keep playing the same player if the footage continues, else hand over
    seg = i; const s = segs[i];
    if (jump[i]) { [A, B] = [B, A]; B.pause(); }
    if (s.hold) { A.pause(); holdWall = performance.now(); holdT = off[i]; }
    else { A.playbackRate = s.rate; if (A.paused) A.play().catch(() => {}); }
    prepB();
  }
  // the handover runs on its own ~4 ms timer, not on animation frames, so a late frame never lets a
  // sliver of cut footage (or its sound) through; drawing stays on animation frames
  function advance() {
    if (!playing) return;
    const s = segs[seg];
    let done;
    if (s.hold) { t = holdT + (performance.now() - holdWall) / 1000; done = t >= off[seg] + s.hold - 0.004; }
    else { const ct = A.currentTime; done = ct >= s.e - 0.008 * s.rate; t = off[seg] + Math.max(0, ct - s.s) / s.rate; }
    if (done) {
      if (seg + 1 < n) { enter(seg + 1); t = off[seg]; }
      else { t = P.dur - 1e-3; pause(); return; }
    }
    for (const c of P.sfx) if (c.t > prevT && c.t <= t) cue(c);
    prevT = t;
  }
  setInterval(advance, 4);
  let lastReport = 0;
  function loop(now) {
    if (playing) {
      advance(); bedLevel();
      if (now - lastReport > 50) { report(); lastReport = now; }
    }
    frame();
    requestAnimationFrame(loop);
  }

  addEventListener('message', async e => {
    const m = e.data || {};
    if (m.cmd === 'play') play();
    else if (m.cmd === 'pause') pause();
    else if (m.cmd === 'deselect') { stopEditing(true); selected = null; showRing(null); }
    else if (m.cmd === 'seek') seekTo(m.t);
    else if (m.cmd === 'volume') { mix.volume = m.volume; setMaster(); }
    else if (m.cmd === 'mix') {   // music changes apply live, without rebuilding the page
      const changed = JSON.stringify(m.music?.url) !== JSON.stringify(mix.music?.url);
      mix.music = m.music; if (m.music) load(m.music.url);
      if (changed) startBed(); else bedLevel();
    } else if (m.cmd === 'focus') {   // speaker framing slider: redraw the split box on the spot
      const sp = P.split.find(b => b.id === m.id); if (sp) sp.focus = m.focus; if (!playing) frame();
    } else if (m.cmd === 'gsize') {   // "Graphics size" sliders: scale / move a scene's graphics on the spot
      const b = beats.find(x => x.id === m.id), fr = b && b.el.querySelector('.frame');
      if (fr) { fr.style.scale = m.gscale; fr.style.translate = `${m.gx}px ${m.gy}px`; }
    } else if (m.cmd === 'ovEdit') {   // the Studio picked which state of an overlay a drag changes
      if (m.which) ovEditWhich[m.ov] = m.which; else delete ovEditWhich[m.ov];
    } else if (m.cmd === 'selectOv') {
      const o = OV.find(x => x.id === m.ov); selected = o && o.el.style.display !== 'none' ? o.el : null; showRing(selected);
    }
  });

  window.__pv = { ac, get t() { return t; }, get playing() { return playing; }, get mix() { return mix; } };   // for debugging
  Promise.all([meta(A), meta(B), window.ready]).then(async () => {
    cv.style.display = 'block';
    await seekTo(P.start || 0);
    requestAnimationFrame(loop);
    send({ type: 'ready', dur: P.dur });
    if (P.autoplay) play();
  });
})();
