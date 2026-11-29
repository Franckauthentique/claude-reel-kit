---
name: tier-board
description: His ranking style (top 3 / top 5 / S to D tier lists), from a QOVES tier-list reel (Nov 5 2026). His cutout on one flat dusty-blue studio ground, a calm pastel board on the left that fills on his words (rose to lime heat ramp, frosted lanes), the #1 kept as a breathing "?" until the reveal, each contender on a paper tile with a measuring callout, a cursor that drags it into its row, a slider wipe to the next one, the full board centred at the end. His mono captions, the emphasis word in serif italic. Approved Nov 5 2026.
---
# tier-board

From one QOVES reel (`refs/qoves-DfTeuSYK23y/`, 37 s, a tier list of facial hair styles on one face). The breakdown is below.
Our own pieces: no copied layout, logo, title or asset.

## Use it when
A **ranking**: "top 3 / top 5 / my tier list of X": several real named things (cards, banks, savings products, apps,
brokers) placed one by one on a board, with the #1 held back to the end. live-ui stays his default; this is the look he
picks by name ("Edit this in tier-board") or when the whole reel is a ranking. A single named thing is live-ui's job; a
framework is studio-glow's.

## What the reference does (Nov 5 2026 breakdown)
- **One flat cool ground** (#a5bdc1 dusty steel blue) with the subject cut out on it, a soft shadow: clinical, calm, editorial.
- **The board** sits left, beside and behind the head: 5 rows, a rounded colour badge (S #d77782 rose, A #e5c288 sand,
  B #f2e78d butter, C #f9ff8c lemon, D #d2ff8a lime, dark letters) + a frosted translucent lane with a thin light edge.
  It builds in the first 3 s (rows cascade, the badge colours fill top to bottom).
- **A small uppercase mono label** under the board (who/what this is), typed in with a scramble.
- **Each item**: the subject changes to the variant (a face morph), a thin white measuring bracket + ring + leader points at
  the feature with a two-line fact label, then a **cursor drags a small square thumbnail into its row**. One item every ~4-5 s.
- **Order**: items land in the order he talks about them (B, C, A, D, B), **S stays empty until the very end**: the #1
  is the last reveal. One wipe (a vertical line with a knob) sweeps across the face to the next variant.
- **Finale**: the subject leaves, the full board glides to the centre and grows, then a typed search-bar CTA (theirs; we don't copy it).
- **Captions**: small white serif italic, 2-4 words, centred on the chest.
- **Sound** (earshot, Nov 5): voice-over only, **no music** (AudioSet music 0.00-0.01), no beat grid, -14.3 LUFS. The
  transients at the drops read as speech (AudioSet speech 0.75, the UI-pop match is weak, z 2.1): no clear UI sounds. So the
  board moves in near silence; the voice carries it.

## The checklist (with his reel pipeline)
1. Copy and transcribe as usual (`reel transcribe`), **`reel precut <reel>` right away**: every beat with him uses his cutout.
2. Grade: the live-ui grade (`live-ui/style.md`, step 2) on his footage; the ground replaces his room, so only he shows.
3. List the ranked things with their real names and **one real line each** from their own page (a ceiling, a fee, a rate,
   read that day, with the source in the spec label). Ask him for anything he doesn't name or the page doesn't say.
4. Cut the live-ui way (tight, locked, word-safe: `lu_helpers.finish`, `pct_fix`, lock the cut before the first render).
5. Build the beats from the pieces below. **Every beat with him: `<i class='tb-ground'></i>` first in the html and
   `"front": true`**, so his cutout stands on the ground in front of the board. The finale beat has the ground and no
   `front` (he's gone). The board is one markup repeated beat to beat with `.still` (it never re-enters); only the
   newest piece animates.
6. Final render, check, preview scenes with `live-ui/standard/preview.py`, send.

## edl settings
```json
{"style": "tier-board", "glass": true, "max_pause": 0.15, "caption_style": "plain", "caption_anim": "none",
 "caption_y": 1400, "auto_punch": false}
```
Captions on his chest: ~1400 when his head top is ~y 930 (his v17 framing); measure it per reel (the render log prints it),
always ≥ 40 px under the board and above y 1470.

## The look
- **Ground**: `--tb-ground` #a3b9be, a touch lighter behind his head (`.tb-ground`). `.tb-sand` (#cfc6b8) as the one alternative.
  One ground per reel.
- **Heat ramp** (top row to bottom): `--tb-1` #e07a86 rose, `--tb-2` #e8c48c sand, `--tb-3` #f0e391 butter, `--tb-4` #f3f59a
  lemon, `--tb-5` #cdf29a lime (`--tb-6` #b9e8c4 for a 6th row). Ink #14222a for all text on the ground, paper #f7f8f6 for tiles.
- **Fonts**: Inter (`TBSans`) for names and facts, his JetBrains Mono (`TBMono`) for rank badges, spec labels and captions,
  Instrument Serif Italic (`TBSerif`) only for the contender's name on its tile and the caption's emphasis word.
- **Sizes**: badges 104 px, chips 38 px (32 on tier boards), callout facts 40 px, mono labels 28-30 px, tile names 92 px.
- **Where things go** (1080 x 1920, his head top ~930): board x 70-630, y 280-860; contender tile x 650-1010, y 280-~520,
  its callout under it; spec label left of his head (x 70-380, y ~970); caption on his chest. Nothing above y 240 or below
  y 1470; nothing right of x 980 below y 1155. The board never covers his face: with `front` his head and cap sit over it.

## The pieces (style.css, style.js)
| piece | markup | ref |
|---|---|---|
| ground | `<i class='tb-ground'></i>` first in the beat, with `"front": true` | the flat studio ground |
| board | `<div class='tb-board'>` > `.tb-row` > `<b>#1</b><div>lane</div>` (`.still` on later beats, `.tier` for S-D boards, 2-3 items a row) | the tier board |
| item chip | `<span class='tb-chip'>LDDS</span>` (`<img>` for real logo art, `.sq` for a square tile) | thumbnails |
| drop | `.tb-chip.drop` with `--fx / --fy` (px from where it comes, e.g. the tile's centre) + the lane `<div class='hit'>`, same delay | cursor drags it in |
| "?" | `<span class='tb-q'>?</span>` in the #1 row until the reveal | S kept empty |
| reveal | `.tb-q.gone` + `.tb-chip.reveal` + `<b class='win'>`, all the same delay; other rows `.dim`; later beats `<b class='won'>` | the last placement |
| spec label | `<div class='tb-spec' data-type style='top:968px'>LINE<small>SOURCE</small></div>` (types in; plain on later beats) | mono label |
| contender | `<div class='tb-hero'><small>KIND</small><b>Name</b></div>` (`<img>` for the real art); `.go` + `--tx / --ty` to fly into its row | the subject |
| next one | `<div class='tb-hero wipe'><div>old</div><div>new</div><i></i></div>` | the slider wipe |
| callout | `<div class='tb-call d' style='--x;--y;--len'><i></i><s></s><span><em>LABEL</em>fact</span></div>` (`.l` leader to the left, default to the right) | measuring callout |
| bracket | `<i class='tb-brk' style='left;top;width;height'></i>` around the thing the fact is about | jaw bracket |
| finale | `.tb-board.centre` (`--cx / --cy / --cs`), the ground, no `front` | the board takes the stage |

Timing: `data-at` (source time of the word) on each timed piece, like live-ui; the follow-up pieces (the lane flash, the
reveal stamp, the badge glow, the callout's leader and label) wait inside their own keyframes, so they take the same `data-at`.

## Motion language
Rows cascade in from the left and the badges fill with colour; the "?" breathes; a contender tile rises in with its
blur clearing, its bracket draws, the callout's ring pops and the leader draws to the fact; the tile shrinks toward its
row as the cursor drags the chip in, the chip settles and the lane flashes its row colour; a slider sweeps one contender
into the next; the "?" folds away and the #1 stamps in with a white ring while the badge glows and the rest dims; the
board glides to the centre. **Primary transition: none** (one continuous board; cuts between his takes stay invisible on
the flat ground). Accent: `blur` in on the finale only. One gesture every ~3-5 s, on the word that names the thing.

## Beat recipes
- **Hook** (0-3 s): the board builds on his first words with every lane empty and the "?" in #1; the spec label types
  the category and the source. The open loop is the "?": he says what's ranked, the board says the #1 is hidden.
- **Each contender** (one per item, from the last place up): tile + bracket + callout with its real line, then the drop
  into its row on the word that ranks it ("en troisième"). Next contender by the slider wipe, or a fresh tile.
- **The #2 → #1 build-up**: the board full except the "?"; a beat on him with only the "?" breathing; then the reveal on
  the name (its tile can come first, as a teaser, with the name hidden until the stamp).
- **The end**: the finale beat (full board centred and bigger, him gone), his last line as a caption.
- **Tier list instead of a top N**: `.tier` board, letters S A B C D, items grouped, S still last.

## Sound
His rules first: no music (Oct 31 / Nov 1; the reference has none either). Effects as live-ui, quiet: `bubble-tap` when a
chip lands, `pop` on the callout ring, a soft `ping` on the #1 stamp, `whoosh2` -22 on the slider and the finale glide.

## Don't
A title or header that repeats his words (the spec label is a fact line: category + source, never his sentence), invented
numbers, more than one ground colour, colours outside the heat ramp, the #1 shown before the reveal, two drops at once,
graphics over his face, z-index on any piece (it would cover his cutout), emoji, em-dashes.

## Logos and card art
- **Official logos and card art: the brand-assets library first** (his rule, Nov 19 2026): `~/.claude/skills/reel-style/brand-assets/` (`index.json` + `preview.png`). Copy what the reel needs into its own `assets/`; fetch online only what is missing and add it to the library the same turn. **A credit card in general = the Amex Gold card** (`cards/amex-gold.png`) unless he names another card.
- **No overlaps (his rule, Nov 19 2026)**: elements that aren't meant to touch never overlap (labels, bars, dials, pills, cards, captions). Run `reel overlapcheck <_reel>` after every render and fix until clean.
