---
name: live-glow
description: Live UI v2 x Studio Glow (approved by him Nov 8 2026 on v26). Live UI v2's structure (split with the sand edge, the box with his head breaking out, C punch-ins, obsidian dotted background, ALL CAPS mono captions above his head on a soft shadow, the typed hook) in Studio Glow's materials (smoked-glass cards with a thin khaki glow, real pages in glass frames lit in khaki, one big Instrument Serif number). One accent, khaki. First reel - v26 (no tax on overtime).
---
# live-glow (approved Nov 8 2026)

The combination he asked for on Nov 8 2026 ("a style that's a combination of both"). Builder: `Claude Records/v26_20261108_liveglow_reel/build_v26.py`.

## What comes from where
- **Live UI v2 (all of the structure):** formats A / B / C / graphic only, the proportions, the sand edge, the box and its clean cutout
  edge, the obsidian background with the reflective dots, the captions (JetBrains Mono caps, white, soft shadow, held just above his
  head per shot), the typed hook, the cut, the sounds. Build with `live-ui-v2/standard/lu_helpers.py` (`beat()`, `finish()`), then set
  `"style": "live-glow"`.
- **Studio Glow (the materials):** `.sg-card` smoked glass with the thin khaki glow for every mockup, `.lg-page` real page screenshots in a
  glass frame with khaki highlight marks on his words, the one big number per idea in Instrument Serif italic (`.lg-big`), khaki as the
  only accent (the hook's bracket line and 2-3 caption words in `lu-caps` as `y` glow khaki). Studio Glow's pieces (`sg-bars`, `sg-graph`,
  `sg-swarm`, `sg-funnel`...) all work here.
- Data colours stay meaningful: red for what's taken from him, khaki for what he gets.

## Don't
Studio Glow's full-frame-only rule and chest captions (this is Live UI v2's layout), green or yellow accents next to khaki, more than one big
number on screen at once, pills that repeat his words.

## Approved (Nov 8 2026)
He picked it over Live UI v2 and Studio Glow on the same clip ("I'll go with the live glow, I actually like the hybrid"). Final:
`Final Reels/v26_20261108_liveglow_reel.mp4`. Use `"style": "live-glow"`; start a new reel from `v26_20261108_liveglow_reel/build_v26.py`.
- Box shots: the cutout edge comes from `reel-editor/scripts/popedge.py` (Nov 8 rewrite: wall = the local background colour, a thin rim only
  where Vision is unsure, room pieces Vision grabs for a few frames, like a jacket on the door, go; moving hands stay).
- **His framing from Nov 8:** he films a little further back so he doesn't look too zoomed in. Keep the box at full size; measure his face on
  each take (`lu-face`) and only punch C shots in as far as that take needs.
- **Cutout check (his rule, Nov 8 2026):** any shot with his cutout over graphics gets `reel-editor/scripts/cutcheck.py <reel>` after the final and before sending (flicker and holes, sheet in `check/cutout.jpg`), plus a full-size look at his head, hands and shoulders; fix and re-render until clean.
- **Box sides (Nov 8 2026, his note on shoulders glitching):** only the box's top edge is broken out of. Below it his cutout stops at the box's side margins (stage.html trims it when `pop.side` is set), so his shoulders and arms never flicker over the graphics; his head and a raised hand still come out above the box.

## Logos and card art
- **Official logos and card art: the brand-assets library first** (his rule, Nov 19 2026): `~/.claude/skills/reel-style/brand-assets/` (`index.json` + `preview.png`). Copy what the reel needs into its own `assets/`; fetch online only what is missing and add it to the library the same turn. **A credit card in general = the Amex Gold card** (`cards/amex-gold.png`) unless he names another card.
- **No overlaps (his rule, Nov 19 2026)**: elements that aren't meant to touch never overlap (labels, bars, dials, pills, cards, captions). Run `reel overlapcheck <_reel>` after every render and fix until clean.
