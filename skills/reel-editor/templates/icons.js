// Shared SVG icon set. Write <i data-icon="bank"></i> in beat HTML; it becomes an inline SVG that
// takes the text colour (currentColor) and its size from font-size (1em). Add class "a-draw" on the
// <i> to have the strokes draw themselves in (delay with style="--delay:.4s"). Original line icons, 24x24 grid, 1.8 stroke.
(function () {
  const P = {
    bank: 'M3 10 12 4l9 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18',
    wallet: 'M4 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a1 1 0 0 1-1-1V7zM4 7l11-3v3M16 13.5h2',
    coin: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM14.5 9.2c-.6-.8-1.5-1.2-2.5-1.2-1.4 0-2.5.8-2.5 2s1.1 1.7 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2c-1 0-1.9-.4-2.5-1.2M12 6.5V8M12 16v1.5',
    'chart-up': 'M3 20h18M5 16l4-5 4 3 6-8M15 6h4v4',
    'chart-down': 'M3 20h18M5 7l4 5 4-3 6 8M15 17h4v-4',
    'arrow-up': 'M12 20V4M5 11l7-7 7 7',
    'arrow-down': 'M12 4v16M5 13l7 7 7-7',
    'arrow-right': 'M4 12h16M13 5l7 7-7 7',
    check: 'M4 12.5 9.5 18 20 6',
    cross: 'M6 6l12 12M18 6 6 18',
    phone: 'M8 3h8a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM11 18h2',
    house: 'M4 11 12 4l8 7M6 9.5V20h12V9.5M10 20v-5h4v5',
    card: 'M3 6h18v12H3zM3 10h18M6.5 14.5h4',
    piggy: 'M5 11c0-3 3-5 7-5 3.5 0 6 1.6 6.8 4H21v4h-2.2c-.5 1-1.3 1.8-2.3 2.4V20h-3v-1.6h-3V20h-3v-2.6C6 16.4 5 14.4 5 11zM10 6V4.5M16 10.5h.01',
    percent: 'M19 5 5 19M7 5a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM17 15a2 2 0 1 0 0 4 2 2 0 0 0 0-4z',
    clock: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3.5 2',
    calendar: 'M4 6h16v14H4zM4 10h16M8 3.5v4M16 3.5v4',
    bulb: 'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.4 1.1 2.2h5c0-.8.4-1.6 1.1-2.2A6 6 0 0 0 12 3z',
    warning: 'M12 4 2.5 20h19L12 4zM12 10v4.5M12 17.5h.01',
    sparkle: 'M12 3c.8 4.2 2.8 6.2 7 7-4.2.8-6.2 2.8-7 7-.8-4.2-2.8-6.2-7-7 4.2-.8 6.2-2.8 7-7zM19 3v3M17.5 4.5h3',
    user: 'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4.5 20c1-3.6 4-5.5 7.5-5.5s6.5 1.9 7.5 5.5',
    chat: 'M4 5h16v10H9l-5 4V5z',
    play: 'M7 4.5v15l12-7.5-12-7.5z',
    lock: 'M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3',
    globe: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c2.5 2.6 3.7 5.6 3.7 9s-1.2 6.4-3.7 9c-2.5-2.6-3.7-5.6-3.7-9S9.5 5.6 12 3z',
    fire: 'M12 21c-3.9 0-6.5-2.6-6.5-6.2 0-3.2 2.2-5.3 3.6-7.6.5 1.6 1.4 2.6 2.4 3.1C11.6 7 13 4.6 15.2 3c-.2 2.8.8 4.6 2 6.3.9 1.4 1.3 2.8 1.3 4.6C18.5 18.2 15.9 21 12 21z',
    target: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7.5a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9zM12 11.2a.8.8 0 1 0 0 1.6.8.8 0 0 0 0-1.6z',
    trophy: 'M8 4h8v5a4 4 0 0 1-8 0V4zM8 6H5c0 2.5 1.2 4 3.2 4.3M16 6h3c0 2.5-1.2 4-3.2 4.3M12 13v4M8.5 20h7M10 17h4',
    flag: 'M5 21V4M5 4h11l-2 4 2 4H5',
    gift: 'M4 10h16v4H4zM5.5 14h13v6h-13zM12 10v10M12 10c-1.5-3.5-5-3.5-5-1.5S10 10 12 10zM12 10c1.5-3.5 5-3.5 5-1.5S14 10 12 10z',
    plane: 'M3 13.5 21 5l-6 15-3.5-6.5L3 13.5zM11.5 13.5 21 5',
    receipt: 'M6 3h12v18l-2-1.5-2 1.5-2-1.5-2 1.5-2-1.5L6 21V3zM9 8h6M9 12h6M9 16h4'
  };
  window.ICON_NAMES = Object.keys(P);
  window.ICON_PATHS = P;   // the Reel Studio draws its sticker picker from these
  document.querySelectorAll('i[data-icon]').forEach(el => {
    const d = P[el.dataset.icon];
    if (!d) { el.textContent = '?'; return; }
    const sw = el.dataset.stroke || 1.8;
    el.style.display = 'inline-block'; el.style.width = el.style.height = '1em'; el.style.lineHeight = 0;
    el.innerHTML = `<svg viewBox="0 0 24 24" width="100%" height="100%" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"><path pathLength="1" d="${d}"/></svg>`;
  });
})();
