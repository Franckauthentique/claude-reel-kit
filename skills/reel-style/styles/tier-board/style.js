/* tier-board: types the mono spec labels.
   <div class='tb-spec' data-type data-delay='.3' data-cps='40'>LIVRET A<small>PLAFOND 22 950 €</small></div>
     -> every letter becomes an <i> that appears in turn (data-cps letters a second; the start is data-at's delay,
        or data-delay). */
(function () {
  function build(root) {
    root.querySelectorAll('.tb-spec[data-type]:not([data-done])').forEach(el => {
      const t0 = parseFloat(el.dataset.delayOut || el.dataset.delay || 0), step = 1 / +(el.dataset.cps || 40);
      let k = 0;
      const walk = node => {
        for (const n of [...node.childNodes]) {
          if (n.nodeType === 3) {
            const f = document.createDocumentFragment();
            for (const ch of n.textContent) {
              const i = document.createElement('i');
              i.textContent = ch;
              i.style.animationDelay = (t0 + k++ * step).toFixed(3) + 's';
              f.appendChild(i);
            }
            n.replaceWith(f);
          } else if (n.nodeType === 1) walk(n);
        }
      };
      walk(el);
      el.dataset.done = 1;
    });
  }
  const run = () => build(document);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
  const prev = window.seek;
  if (typeof prev === 'function') window.seek = function (t) { run(); return prev.apply(this, arguments); };
  else setTimeout(() => { const p2 = window.seek; if (typeof p2 === 'function') window.seek = function (t) { run(); return p2.apply(this, arguments); }; }, 0);
})();
