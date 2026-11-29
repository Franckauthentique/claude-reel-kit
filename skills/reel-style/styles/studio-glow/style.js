/* studio-glow: builds the generated pieces from simple markup.
   <div class='sg-swarm' data-n='26' data-on='9' data-r='230' data-hollow='0.4' style='left:..;top:..;width:..;height:..'></div>
     -> dots scattered in an ellipse; the first data-on light up in the accent (their animation-delay can be set per beat).
   <div class='sg-graph' data-pts='0,90 20,85 45,60 70,25 100,5' data-w='760' data-h='300' data-dash='0' data-x='Day 1|Day 2|Day 3'></div>
     -> axes + a line that draws itself (points in 0-100 space, y down). */
(function () {
  function rand(seed) { let s = seed % 2147483647; if (s <= 0) s += 2147483646; return () => (s = s * 16807 % 2147483647) / 2147483647; }
  function build(root) {
    root.querySelectorAll('.sg-swarm[data-n]:not([data-done])').forEach((el, k) => {
      const n = +el.dataset.n, on = +(el.dataset.on || 0), hollow = +(el.dataset.hollow || 0);
      const w = el.offsetWidth || 600, h = el.offsetHeight || 400, r = rand(97 + k * 31 + n);
      const delay = parseFloat(el.dataset.delay || 0), onAt = parseFloat(el.dataset.onAt || 0);
      for (let i = 0; i < n; i++) {
        const a = r() * Math.PI * 2, d = Math.sqrt(r());
        const d0 = document.createElement('i');
        d0.style.left = (w / 2 + Math.cos(a) * d * w / 2 - 11) + 'px';
        d0.style.top = (h / 2 + Math.sin(a) * d * h / 2 - 11) + 'px';
        d0.style.animationDelay = (delay + i * 0.025) + 's';
        if (i < on) { d0.classList.add('on'); if (onAt) { d0.style.animationDelay = (onAt + i * 0.04) + 's'; } }
        else if (r() < hollow) d0.classList.add('o');
        el.appendChild(d0);
      }
      el.dataset.done = 1;
    });
    root.querySelectorAll('.sg-graph[data-pts]:not([data-done])').forEach(el => {
      const W = +(el.dataset.w || 760), H = +(el.dataset.h || 300);
      const pts = el.dataset.pts.trim().split(/\s+/).map(p => p.split(',').map(Number));
      const P = pts.map(([x, y]) => [40 + x / 100 * (W - 60), 10 + y / 100 * (H - 50)]);
      let d = `M${P[0][0]} ${P[0][1]}`;
      for (let i = 1; i < P.length; i++) {   // smooth curve through the points
        const [x0, y0] = P[i - 1], [x1, y1] = P[i], cx = (x0 + x1) / 2;
        d += ` C${cx} ${y0} ${cx} ${y1} ${x1} ${y1}`;
      }
      const xs = (el.dataset.x || '').split('|').filter(Boolean);
      const lbl = xs.map((t, i) => `<text class='lbl' x='${40 + (i + .5) * (W - 60) / xs.length}' y='${H}' text-anchor='middle'>${t}</text>`).join('');
      const dash = el.dataset.dash === '1' ? ' dash' : '';
      el.innerHTML = `<svg width='${W}' height='${H + 10}'><path class='ax' d='M40 6 V${H - 40} H${W - 10}'/>` +
        `<path class='ln${dash}' pathLength='1' d='${d}'/>${lbl}</svg>` + el.innerHTML;
      const end = P[P.length - 1];
      el.dataset.done = 1;
      const ln = el.querySelector('.ln');   // the draw starts with the graph (its data-delay / data-delay-out / animation-delay)
      ln.style.animationDelay = (el.dataset.delayOut || el.dataset.delay || parseFloat(el.style.animationDelay) || 0) + 's';
      el.style.setProperty('--ex', end[0] + 'px'); el.style.setProperty('--ey', end[1] + 'px');
    });
  }
  const run = () => build(document);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
  const prev = window.seek;
  if (typeof prev === 'function') window.seek = function (t) { run(); return prev.apply(this, arguments); };
  else setTimeout(() => { const p2 = window.seek; if (typeof p2 === 'function') window.seek = function (t) { run(); return p2.apply(this, arguments); }; }, 0);
})();
