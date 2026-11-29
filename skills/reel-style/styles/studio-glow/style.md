---
name: studio-glow
description: His second style (from Sky Tan, 19 reels + 5 covers, Nov 3 2026). Him full frame with his own footage tint, smoked-glass cards with a thin glowing outline in ONE accent per reel (khaki by default, his colour; amber or Sky's lime green as alternatives) floating above his head, tiny white captions on his chest, a huge glowing keyword a few times per reel, graphs that draw, bars that fill, dot crowds, rings, a neon funnel. Approved by him Nov 3 2026: his own footage colour (no grade, no tint) under a neutral black vignette overlay.
---
# studio-glow

From Sky Tan's reels (content strategy for creators): the full breakdown, measured numbers and 37 frames of every
component are in `refs/skytan-library/` (`ANALYSIS.md`, `_library_sheet.jpg`). Our own pieces: no copied layouts,
logos or assets.

## Use it when
A framework, a list, a method, a teardown, a "why X is wrong": one idea taught step by step, with a serious and
premium feel. live-ui stays his default; this is the look he picks by name ("Edit this in studio-glow").

## The checklist (with his reel pipeline)
1. Copy and transcribe as usual (`reel transcribe`), `reel precut <reel>` in the background.
2. **His footage keeps its own colour** (his call, Nov 3 2026): the usual live-ui grade (`live-ui/style.md`, step 2), no extra filter or tint. The pack's overlay (neutral black vignette + darker top) stays.
3. **Pick the accent**: **khaki** (his colour, the default, Nov 3 2026), or amber (`.sg-amber`) / lime green (`.sg-green`) around a beat
   (`<div class='sg-amber'>`). One accent per reel.
4. Cut the live-ui way (tight, locked, word-safe: `lu_helpers.finish`, `pct_fix`, lock the cut before the first render).
5. Build the beats from the pieces below, **every beat `layout: full`** (him full frame the whole time; no box, no panel).
6. Final render, check, preview scenes with `live-ui/standard/preview.py`, send.

## edl settings
```json
{"style": "studio-glow", "glass": true, "max_pause": 0.15, "caption_style": "plain", "caption_anim": "none",
 "caption_y": 1180, "auto_punch": false}
```
Captions on his chest (~1180 on his usual framing; move them up only when a piece sits there). The keyword moment
from a caption word: `"emph_at": [<source time of the word>]` in the edl (2-4 per reel); it shows huge, heavy, glowing.

## The look
- No grade, no tint: his own footage colour. The overlay stays (`#stage::before`: a neutral black vignette and a darker top so the cards read), his call Nov 3.
- **Fonts**: Inter (`SGSans`, tight tracking) for everything; Instrument Serif Italic (`SGSerif`, `.sg-accent`,
  `.sg-serif`) for one or two words per reel. Both in `assets/` (free fonts).
- **Colours**: `--sg-acc` khaki #c9bd74 (default, his pick), amber #f39a1e (`.sg-amber`) or lime #7fe050 (`.sg-green`); data colours `--sg-yellow / -blue / -violet /
  -cyan / -red`; white text, grey labels.
- **Sizes for a phone** (Nov 3, first reel): Sky's labels run 20-28 px; ours are 30 px and up (list rows 40, pills 32,
  stat labels 34, doc text 38, titles 60). Don't shrink them back.
- **Captions** (his call, Nov 3): his live-ui mono (JetBrains Mono 500, 42 px, `SGMono`) with this style's effects (on his
  chest, swap, the huge glowing khaki keyword, also in mono). Legibility on his white tees: a light soft shadow on the letters only.
  Never a dark patch or box behind them.
- **No overlaps (his rule, Nov 19 2026)**: elements that aren't meant to touch never overlap (labels, bars, dials, pills, cards, captions). Run `reel overlapcheck <_reel>` after every render and fix until clean.
- **Cutout check (his rule, Nov 8 2026):** any shot with his cutout over graphics gets `reel-editor/scripts/cutcheck.py <reel>` after the final and before sending (flicker and holes, sheet in `check/cutout.jpg`), plus a full-size look at his head, hands and shoulders; fix and re-render until clean.
- **Him in front of a window** (Nov 3, widened Nov 4): `"front": true` on a beat draws his cutout over that beat's graphics, in place.
  Every big window (a real page, a tall card) reaches down behind his head so his head covers its bottom edge (head top ~y 840
  on his usual framing; measure it: the render log prints it), where the hidden part holds nothing key. When the caption would
  land on a white page, give that beat `"caption": "top"`. No `z-index` on the window (it would cover his cutout).
  `reel precut` first so it slices the cached cutout.
- **Money bag**: gold bag and coins, white hand, glowing (`coin_bag`); in empty space, never over or touching another graphic,
  and leave ~120 px clear above it for the falling coins.
- **No titles that repeat his words** (his call Nov 4, like his rule on buttons): a card shows facts (names, numbers, sources, the
  page) and motion, never a header, pill or button saying what he is saying. To stress a key line, build his whole phrase big,
  word by word on his voice (`.kw` in `standard/build_v18.py`), with that beat's caption hidden.
- **Where things go**: graphics in the top third (y 240-900), over the footage, never on his face; the caption owns
  his chest; the keyword moment sits on his chest too (`.sg-kin` at ~960-1050).

## Logos and card art
- **Official logos and card art: the brand-assets library first** (his rule, Nov 19 2026): `~/.claude/skills/reel-style/brand-assets/` (`index.json` = every file with its source and the background it suits, `preview.png` = all of them). Copy what the reel needs into its own `assets/`. Only fetch online what isn't there, and add it to the library the same turn (file + index entry + `reel-style/scripts/brand_sheet.py`). **A credit card in general = the Amex Gold card** (`cards/amex-gold.png`) unless he names another card.

## The pieces (style.css, style.js)
| piece | markup | his frame |
|---|---|---|
| glass card | `<div class='sg-card' style='top:250px'>` (`.plain` no glow) | 24, 28 |
| titles | `.sg-t` "2 Waves, `<b>`Not 1`</b>`" · `.sg-h` uppercase "SHIFTING `<b>`BELIEFS`</b>`" · `.sg-sub` | 08, 24 |
| step tag | `<span class='sg-tag'>05</span>` in a `.sg-row` | 28 |
| numbered list | `.sg-list` rows `<div><em>01</em>...</div>`, `.on` lit, `.dim` blurred | 01 |
| line graph | `<div class='sg-graph' data-pts='0,92 45,70 100,6' data-w='780' data-h='300' data-x='Mois 1\|Mois 12'>` (+ `data-dash='1'`) | 08, 09 |
| pill | `.sg-pill` (`.red`) | 08, 33 |
| bar list | `.sg-bars` > `.sg-bar` (`<span>label</span><i style='--w:80%;--c:#ffd23f'>`), `.sg-time` corner pill | 24 |
| dot swarm | `<div class='sg-swarm' data-n='34' data-on='22' data-hollow='.5' style='left;top;width;height'>` + `.sg-legend` | 04, 37 |
| ring | `.sg-ring` (`.acc`) + `.sg-core` icon tile | 20, 21 |
| venn | `.sg-venn` (`.meet` when they overlap) | 15 |
| example frames | `.sg-reels` > `.sg-reel` (`<b>title</b><div class='fr'><img></div><small>`) | 23 |
| play tile / avatar | `.sg-play` · `.sg-av` (`<img>`) + `.sg-who` | 12 |
| selection | `.sg-opts` options, `.on` gets the dashed accent frame | 30 |
| keyword moment | `.sg-kin` (`<small>line</small><b class='acc'>WORD</b>`, `.sg-dots` step progress) | 07, 09, 11 |
| B&W freeze | **off for now** (his call Nov 4: "it doesn't work well, we're gonna work on that"); was `bg_filter: grayscale(1)` + `.sg-serif` | 18, 29 |
| funnel | `.sg-funnel` > 3 divs with `--c` (blue, violet, then `var(--sg-acc)`) + `<small>` | 32 |
| stat | `.sg-stat` (icon + `<b>` + `<small>`) · `.sg-num` | 06 |
| doc | `.sg-doc` (`<h4>`, lines, `<mark>` highlights) | 17 |
Motion classes: `.sg-in` (rise + blur clears), `.sg-pop`, `.sg-fade`, `.sg-out` (blur out on a card change).
Timing: `data-at` (source time of the word) on any element, like live-ui.

## Motion language
Cards rise in with a blur that clears; dots, pills, tags and avatars pop; lines draw; bars fill; the current row
lights up; a card change is a blur cross-dissolve in the same spot; rings turn slowly; the keyword slams in from a
little bigger. Every element lands on the word that names it. Something changes every 3-5 s.

## Beat recipes
- **Hook**: his claim as a keyword moment (small line + huge accent word) or the first card of the framework already
  on screen, with the real thing (card art, number) in it.
- **A list / framework**: one glass card that stays, rows lighting one by one (`.sg-list` / `.sg-bars`), a new card
  cross-dissolving in for each section (`.sg-tag` 01, 02...).
- **A number that moves**: `.sg-graph` drawing + a `.sg-pill` at the end.
- **People / who gets what**: `.sg-swarm` + `.sg-legend`.
- **Options**: `.sg-opts` with the selection sliding on his words; or `.sg-reels` with three examples.
- **The turn**: no B&W freeze for now (his call Nov 4); his key line built big, word by word (`.kw`).
- **The end**: a short sign-off on him, no graphic.

## Sound
His rules first: no music unless he asks (Oct 31 / Nov 1). If he wants Sky's feel: a confident, light "corporate"
bed with vocal chops at -16, ducked. Effects as live-ui: `pop` / `bubble-tap` when cards, dots and pills land, (no `wasted-sting.wav` while the black-and-white turn is off, Nov 4),
`whoosh2` -22 on a card change, the cash register on money moments, a soft `ping` on the keyword moment.

## Don't
More than one accent, a box behind captions, coloured caption words (except the
keyword moment), graphics over his face, slides or spins, emoji, invented numbers (facts still come from the real
page, his rule).
