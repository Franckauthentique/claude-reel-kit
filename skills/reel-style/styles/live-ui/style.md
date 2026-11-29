---
name: live-ui
description: the creator's STANDARD UI format for every edit, now v2 (his call Nov 8 2026 on v23, "save this as our standard live UI"). Liam Johnston's Higgsfield proportions, a subtle sand edge between the graphics and his footage, a near-black reflective dotted background, real card art / logos / pages, ALL CAPS white mono captions on a soft dark shadow that hold still just above his head, his head breaking out of the box with a clean edge, format changes that transform (shape morphs, no crossfades). Standard builder - standard/build_v23.py.
---
# live-ui: the default UI format

**The standard is v2 (Nov 8 2026): v23** (`Final Reels/v23_20261106_live_reel.mp4`, Amex Blue Cash Everyday), project
`Claude Records/v23_20261106_live_reel/`, builder `standard/build_v23.py`. Start every edit from that builder. The same look
is frozen in `styles/live-ui-v2/`. Where the older notes below (v7, v8) disagree with the Nov 6-8 rules further down, the
Nov 6-8 rules win. Captions sit on a soft dark shadow in every shot (Nov 8, his call).

**Every edit uses this unless he names another style** (no storyboard round). It's the result of v6 → v8 and every note he
gave on them (Oct 28-30 2026). **The reference is v8**: `Final Reels/v8_20261030_live_reel.mp4` ("4 meilleures cartes de
crédit", 18 s), project `Claude Records/v8_20261030_live_reel/`. v7 (`v7_20261029_live_reel.mp4`, "3 cartes à éviter",
2:05) is the long-form reference. Origin: Liam Johnston's Oobit ad (`refs/liamjohnston-oobit/`), his brief
`~/Documents/style-brief-liamjohnston-oobit.md`; toggle and search refs in `refs/pins/`.

## How to make one (the checklist, in order)
1. **Copy and transcribe**: the clip into `~/Documents/Claude Records/<vN_date_name>.mov`, `reel transcribe <clip> --lang fr`.
2. **Grade** (his exact approved look, never changed): write `<reel>/<name>_graded.mov` and point `words.json` "video" at it:
   `ffmpeg -i <clip> -vf "eq=contrast=0.92:saturation=0.86:brightness=0.01,colorchannelmixer=rr=0.97:gg=0.99:bb=1.03" -c:v hevc_videotoolbox -b:v 16M -tag:v hvc1 -fps_mode passthrough -c:a copy <reel>/<name>_graded.mov`
3. **Precut in the background right away**: `reel precut <reel>` (cuts him out of the whole clip once, ~2.6 s per second of
   clip, while you read the words and design). Every render after that slices it per cut in seconds instead of re-running
   Apple Vision (the step that made re-cuts cost 7-50 min, Nov 2 2026). No music by default now; if he asks for a bed, generate
   it before or after a render, never during one (16 GB can't hold ACE-Step and the renderer).
4. **Read the words**: re-whisper unclear spots on their own (in English for English names), map loudness at joins, measure
   his face (`standard/face <dir of jpgs>`, a frame every 0.5 s, average x / y) and his look-aways (head pose, |yaw| ≥ 22° or
   |pitch| ≥ 18°). Never guess a word on screen: ask, or cut it.
5. **Cut** (step 6 below has the method): retakes (keep the clean, complete take), stumbles, false starts, hesitations,
   self-corrections, look-aways, repeated points. Never clip a word (numbers with their unit: "325 dollars").
6. **Named things**: real name, real card art / logo from the issuer's own site into `<reel>/assets/`, the page's exact line
   in a window with the real URL, read that day. If he doesn't name it and it can't be read in the footage, ask.
7. **Build** from `standard/build_v8.py`: copy it, change `WD`, the assets, the rough keep list, the beats, `CAPS`, `TRAY`,
   `lu-face`; keep everything else. Run it with `~/.claude/skills/reel-editor/.venv/bin/python` (it writes the edl, tightens
   and locks the cuts, snaps the scene edges).
8. **Lock the cut before the first render** (his speed rule, Nov 2): `standard/pct_fix.py`, `finish(edl, tail=0.35)` for slow
   speech, then make only `cut.mp4` (render's `cut_pass`, ~30 s) and re-whisper every join from it; fix word edges until it
   is clean. A cut that moves after the final means another cutout, so settle it first.
9. **No drafts**: render the **final** once (~7-12 min with the precut), then check layouts with `standard/preview.py` +
   `standard/scene_times.py` (a frame of every scene, seconds, from the final's baked frames), fix, and re-render (an
   unchanged cut reuses cut.mp4, the cutout and the baked frames: ~5-6 min). Sound-only changes: `standard/remix.py`
   (seconds, no render). `reel check`, re-whisper spots a sound effect might mask, send, open the Studio.
10. **One round = one render**: batch all his notes, preview every changed scene, then render once.
11. **Memory**: renders crawl when the Mac swaps (Nov 2: 8.3 GB of swap made the same render take 58 min instead of 7).
    Keep Docker (Colima) at 4 GB, don't run Chrome previews, whisper or earshot during a render, stop old Studio servers.

## Default edl settings
```json
{"style": "live-ui", "glass": true, "max_pause": 0.15, "locks": "<every keep edge, from tight()>",
 "caption_style": "mono", "caption_anim": "none", "caption_y": 952, "auto_punch": false,
 "pop": {"scale": 1.0, "box_top": 1398, "side": 72, "bottom": 0, "radius": 30, "eye_drop": 98, "cap_y": 1250},
 "overlays": [{"id": "grain", "kind": "effect", "effect": "grain", "start": "<first>", "end": "<last>", "amount": 15}],
 "music": {"file": "<his song, or the generated bed>", "level": -16, "duck": true}}
```
No edl `punch` (the renderer's punch-in crops from the top-left and pushes him off-centre; the pack zooms C itself).
In the first beat's html (hidden data elements the pack reads):
`<i id='lu-caps' data-map='{...}'>` caption colours · `<i id='lu-face' data-x='.535' data-y='.531'>` his face ·
`<i id='lu-tray' data-cfg='{...}'>` the card tray (list reels).

## The cut (his "tight" rule, Oct 30)
- Edges come from his words, not the silence map: `tight()` groups words with no gap over 0.15 s; each range starts 0.06 s
  before its first word and ends just after its last (never past the silence start + 0.03); every edge goes in `"locks"`,
  so the renderer's snap (which adds ~0.2 s of air at every cut) leaves it alone. `"max_pause": 0.15`.
- Hold the very last shot ~0.3 s after his last word.
- Word-safe (v9, Oct 30): a word that **starts** inside a range is kept whole (a rough cut from an older edit can end
  mid-word: v5's list cut "crédit" in half), and an edge never starts inside the word before or ends inside the word
  after (`prev_e` / `next_s` in `tight()`). After the final, re-whisper any join the check flags as near a cut.
- Whisper stretches words over retakes and pauses ("de" 108.28-109.44 swallowed "les cartes de"): shorten the stretched
  word in words.json before cutting. Fix captions with `fix` (misheard names: "Goldman & Sex" → "Goldman Sachs.").
- **Scene edges sit exactly on cuts** (`snap()` in the builder): in a cut → the next range's start; within 0.45 s of a
  range edge → that edge; each beat's end = the next beat's start. No flash of bare footage, no sliver of the next clip.


**Proportions (Nov 6 2026, his call: reproduce Liam Johnston's Higgsfield reel exactly, `refs/liamjohnston-higgsfield`).** Measured on that reel and now the standard, overriding the numbers in the table below where they differ:
- **A split:** his footage at full size, 320 px down, under the panel; the panel fades into the footage over **y 950-1200 as sand** (Nov 6, his call from Liam's reel: the panel's edge breaks into a fixed fine grain, `assets/sand-mask.png` from `standard/sand_mask.py`; never a smooth blur fade); caption just above his head (below).
- **B box:** him at **full size (1.0)**, cropped by a box **936 px wide (72 px margins), top at y 1398**, radius 30, flat bottom; his head breaks out ~100 px above it (cutout); graphics up to ~1180; caption **1250**.
- **Captions above his head (Nov 6, his call):** wherever he is visible the caption sits just above his head and **holds still for the whole shot** (Nov 7, his call: it never rides along with his head), at the highest his head gets in that shot (`standard/head_track.py` reads the cutout after a first render, writes `head.json`; `finish()` embeds it while the cut matches; `style.js` maps it per format: A floor 930, B floor 1190 so it stays under the graphics, C free up to the safe zone). Never on his chest. Graphic-only shots keep 1478.
- **Cutout edge (box shots, Nov 7):** his breaking-out head never carries a rim of wall. `reel-editor/scripts/popedge.py` cleans every mask frame (wall-coloured pixels that touch the outside go, holes inside him such as the logo on his cap are filled, a 3-frame median drops mask glitches) and the mask frames are picked like the footage frames, so the draft no longer runs a frame off.
- **No overlaps (his rule, Nov 19 2026)**: elements that aren't meant to touch never overlap (labels, bars, dials, pills, cards, captions). Run `reel overlapcheck <_reel>` after every render and fix until clean.
- **Cutout check (his rule, Nov 8 2026):** any shot with his cutout over graphics gets `reel-editor/scripts/cutcheck.py <reel>` after the final and before sending (flicker and holes, sheet in `check/cutout.jpg`), plus a full-size look at his head, hands and shoulders; fix and re-render until clean.
- **Box sides (Nov 8 2026, his note on shoulders glitching):** only the box's top edge is broken out of. Below it his cutout stops at the box's side margins (stage.html trims it when `pop.side` is set), so his shoulders and arms never flicker over the graphics; his head and a raised hand still come out above the box.
- **C him only:** **no punch-in (1.0)**. Exception: a recording where he sits far back (room and ceiling fan in frame, e.g. the Nov 1 Amex take, v23) punches in per reel with `<i id='lu-face' data-x data-y data-cz='1.5' data-fy='860'>` (zoom, and where his face lands); he finds wide full-screen shots too zoomed out.
- **Graphic only:** caption **1478**.
- **Captions:** JetBrains Mono 500, **38 px, ALL CAPS, letter-spacing .06em, plain white**: no coloured emphasis words (the reference has none). A subtle soft dark shadow behind them in every shot (Nov 8, his call: `0 2px 5px` .5 + a 16 px haze .38; never an outline).
- **Format changes:** they **transform** (Motion design rules, Nov 22 2026, replacing the 0.25 s crossfade): the outgoing shot's key object (the box, a window, a card, a circle) grows to fill the frame, floods with the next shot's background, and becomes the next shot. No crossfade, no zoom-blur, no slide. **Built in `style.js` (Nov 22 2026)**, details under "Moves between formats" below; check stills of each change at 3-4 points.
- **Windows:** a tablet: the page inside a dark rounded bezel (12 px, radius 36) with a faint rim.
- **Background:** obsidian, near-black since Nov 7 (#050506, sheen .035, grain2 .11, the frame grain in soft-light so black stays black) with the reflective dot grid (the one thing he kept from before).

## The formats (alternate every 2-5 s)
| format | how | when |
|---|---|---|
| **A** graphic over him | layout `full` + `<div class='fmtA'></div>`. His footage sits 370 px lower under a textured charcoal panel that fades in over y 1000-1230 (top edge only). Graphic y 240-880, caption 960. | default |
| **B** the box | layout `pop` (glass). A clean box, rounded top corners, **flat bottom on the base of the screen**, no shadow; his cutout drawn over the graphics, so his head breaks out above the box (3D) and titles can sit behind him. Graphic y 240-1150, caption 1212 (`pop.cap_y`). | the graphic needs room (phones, windows, card + chips) |
| **C** him only | layout `full` + `<i class='fmtC'></i>`. The pack zooms 1.2x **centred on his face** (x 540, y 1210; from `lu-face`, or better from that shot's own measured face: `<i class='fmtC' data-x='..' data-y='..'>`, since he leans; v10 `FACES`), never showing an edge. Caption 960, white with a barely-there shadow (`0 1px 2px rgba(0,0,0,.38), 0 0 9px rgba(0,0,0,.22)`) on bright walls / shirts, clear of his face and anything in front of him. **≥ ~0.8 s**, or it's all transition: fold shorter ones into the scene around them. | breathers, the end shot |
| **graphic only** | layout `broll`, textured charcoal. Caption 1380. | proof moments: a stat, a page, a reveal, a flow |

**Background (Nov 6 2026):** every graphics background (the box scenes, graphic only) carries a **silver dot grid**, 19 px apart, ~3 px dots, from Kallaway's "content formats" reel. The dots are **barely there on plain black** (7.5 %, `--lu-dots`) and **catch the light**: style.js puts a blurred copy of each scene's graphics behind them, seen only through the grid (`.lu-dotlight`), so they glow in the colour of the windows, titles and glows nearby and follow them as they move. Never bright, still dots (his note).

**Moves between formats** (pack JS, on the stage clock, so the render and the Studio match; Nov 22 2026, replacing the
0.25 s crossfade and the zoom-blur): only when the format changes (A, B, C, graphic only; two scenes of the same format still
swap on the cut). Over the last 0.36 s of the outgoing shot its **key object** squashes 8 % (0.12 s), then grows to fill the
frame (0.24 s, accelerating into the cut) while the obsidian floods it from its centre (a soft-edged disc, never an opacity
dissolve). The key object: **B** the box (its 72 px margins, top at `box_top`, rounded top corners; the box and his cutout
squash with it); **A / graphic only** the scene's biggest window, card or panel (the biggest child of `.ui`, the real element
squashes with it); **C** a circle on his face. On the cut the next shot (footage, panel, scene, box, cutout, all in `#lu-shot`)
eases in from 93 % to 100 % over 0.55 s (ease-out), its corners squaring from 44 px, over the same obsidian (`#lu-under`).
Short shots shrink the morph (at most 40 % of the outgoing shot, 60 % of the incoming). The footage, the panel and the box are
never blended between shots; the box no longer fades in. Captions glide between format heights over 0.35 s and, like the card
tray and the overlays, stay outside the morph. Tunables at the top of the morph block in `style.js` (`M_OUT`, `M_IN`,
`SQUASH`, `IN_FROM`, `IN_R`); backup of the old code `style.js.bak_morph`.

## Motion rules
Every animated graphic in this pack follows the **Motion design rules** (Video Editing Playbook, and
`~/.claude/skills/motion-design/references/style-rules.md`): shots transform into each other, the subject dead centre,
always something moving, no direction reversals, fast then slow, word-by-word blur-rise on graphic text with no bounces or
scale pops, stills of every transition checked before the render. The pack's own specifics below win where they are
specific (captions, proportions, colours).

## The look
- **Textured charcoal** `#141414` on every graphics surface (pack CSS: fine grain + soft mottle + light vignette), plus the
  animated film grain overlay (amount 15).
- **Captions**: JetBrains Mono 40 px, white, sentence case, no highlight on the spoken word, they just swap.
  **Glowing emphasis words** (`CAPS`, keys = the word's source start, 2 decimals): **red** `r` a cost / bad thing / no /
  negation (fees, "intérêts", "jamais", "la pire", "pas"), **green** `g` a gain / good thing / yes ("payer" when the bank
  pays him, "points", "plus intéressant"), **Moody yellow** `y` #ffe31a plain emphasis (card and brand names, "uniquement").
  About one every 3-4 s, never a whole line.
- **Mockups** (pack CSS + builder): `win()` browser window with the real URL (`.win.light` for a light scene now and then),
  `card()` real card art (glow in its colour, name tag, shine, `mystery` silhouette), `chips()` reward lines that pop in
  on his words (big green rate + the page's line + its fine print), `.flow` money flow with travelling coins (green to
  him = he gets paid, red to the bank = he pays, cut and crossed out on the word), `.flip` a "?" card that flips into the
  real one on its name, `.rkb` rank numbers (#1 … with the brand under it), `phone()` iPhone, `note()` notification from
  the top, `.fee0` pills ("No annual fee"), `x_mark()`, `.earn` stat rows, `rank()` ranking board with a "?" #1.
- One accent `#3BE08A` (good, his side), red `#FF5A4E` (bad), real brands in their own colours (logos, glows, tags).
- **Cursor**: a plain white macOS arrow, no tag, aimed by the pack at its target (`data-aim`), arriving 0.7 s after it starts,
  pressing with a ring on the click; the state changes ~0.1 s later. An action button (e.g. "Activate") sits **inside the
  line it belongs to**, never floating under a list.
- **Toggle**: iOS, one knob that slides while the track turns green: `<div class='tg'><i data-at='T'></i><b data-at='T'></b></div>`.
- Motion: `.in` (fade + blur + 95 % → 100 %), state changes on his words (`data-at`), something moves every second, dim
  what's no longer the point.
- **Show it, don't echo it** (his rule, Nov 1 on v15): never a pill or button that just repeats the words he says ("moi
  j'aime bien", "beaucoup de flow", "voyages"). Turn the idea into a motion graphic instead (`standard/lu_helpers.py`):
  a like `heart()` for "j'aime", a light sweep (`.shw .sh`) + `aura()` (glowing ∞ with "AURA" in gold) for flow / style,
  `SUITCASE` + a `.fly` plane for travel, `CART_FULL` with items dropping in and `PUMP` with a swinging nozzle for groceries /
  gas, `calendar()` (iPhone calendar tile, months flipping) for "chaque année", `coins()` stacking for a cash bonus, a green
  `.chk` for "je te conseille". Icons draw themselves in (`ipop_svg()`), then sit still. Facts and data (not his words) can
  stay as text.
- **His emphasis, quoted**: when a phrase is the point ("sous-cotée"), type it in big quotes, `quote()`: « sous-cotée »,
  growing a little as it types. Large characters, never a button.
- **Bar charts sit on a grid**: a faint `chart_floor()` grid with a bottom line, so the space is never empty before the bars
  rise ("?" bars included). No metal bases under the bars (he found them heavy, Nov 1).
- **No empty space** (his rule, Nov 1): any free area about the size of the space under a window (a few hundred px) gets a
  motion graphic of what he is saying right then, e.g. a statement with "+1.5%" rows for "cashback sur tous les achats", 12
  months lighting up for "0% pendant 12 mois", a `coin_bag()` for cash back, `thumbs_up()` (big, white, glowing) for
  "très gros avantage", `spend_fx()` (cash from a wallet into a card terminal) for spending, `crowd()` (people icons, most
  turning green) for "taux d'approbation élevé", `rising_hearts()` (white, from the blur line at the sides, fading on the
  card) for "j'aime", his own icons (`LUGGAGE_IMG`, `plane_fx()` bobbing with air lines) for travel. Never overlap the
  window, the caption, the tray or his head, unless it's a deliberate 3D effect.
- **Every brand he names gets its logo** on screen when he names it (Netflix, Disney+, …).
- **No button / pill texts** for his words, ever ("assez facile", "très gros avantage"): graphics instead.
- **Even spacing** (his rule, Nov 1): in each scene, lay the pieces out like a page: equal gaps between stacked elements
  (window → graphic → graphic), the group centred in the free area between the top (240) and the caption / tray, left
  edges on the 110 px margin, nothing touching. Check every scene with `standard/preview.py` + `scene_times.py` (a frame
  of every scene fully built) before the final.
- Fill the empty space under a window with the real thing it names: the services' logos (Disney+, Hulu, ESPN) under a
  streaming credit, never overlapping the window, the caption or his head (check with `standard/preview.py`).

## The intro (every reel)
Format A, his first line: **our typed hook** (`hook(title, line)` in `standard/lu_helpers.py`: white Montserrat 900 caps,
**sized by its length** (`hook_size()`: 86 px for short titles down to ~60 px for long ones, so it never looks heavy), a
little higher than before (top 250), typing itself in ~1.1-1.8 s from his first word; the second line in the yellow JetBrains
Mono (Moody yellow) **in tight square brackets** `[like this]` (no spaces inside), sitting **right under the title** (10 px
gap) and **flush with its left edge** (his rules, Nov 1, round 4: he tried a serif italic and no brackets and went back);
no glow on title words; sfx `typing` -17 dB, well under his voice) + a mono `[ ... ]` line in Moody yellow (`.sub.y`) + **the real
things small under it, landing on the word that names them** with the short ring (`assets/ring-short.wav` at -26 dB,
~10 dB under his voice; louder masks the word). Text, words and visual say the same thing in the first seconds (Kallaway's
aligned triple hook).
- **Keep them guessing**: anything saved for later shows as a blacked-out "?" silhouette (`mystery`).
- **List reels (the card tray)**: every item starts as a "?" in the hook; when the hook ends they glide down and shrink into
  a small row that stays on screen, each flipping to its real face (with a short green glow) on the word that names it, all
  revealed by the end. Pack JS; the reel gives `TRAY` (`w`, `gap`, per card `img`, `at` = source time of the naming word,
  `tag`, `from` = its spot in the hook). Spots, clear of his face / graphics / caption: A y 1045, B y 1126 at 77 %,
  graphic-only y 1220, C y 826; it glides between them. **Steps reels** (v9): the items are step tiles (SVG data images:
  number, icon, the step's word, `tile_svg()` in `standard/build_v9.py`), the scene that announces "en N étapes" draws them
  big as "?" at their `from` spots, and `"start"` (the source time of the first step's word) is when the row takes over;
  each tile flips on the word that opens its step.

## Facts on screen (his rule)
- **Official logos and card art: the brand-assets library first** (his rule, Nov 19 2026): `~/.claude/skills/reel-style/brand-assets/` (`index.json` = every file with its source and the background it suits, `preview.png` = all of them). Copy what the reel needs into its own `assets/`. Only fetch online what isn't there, and add it to the library the same turn (file + index entry + `reel-style/scripts/brand_sheet.py`). **A credit card in general = the Amex Gold card** (`cards/amex-gold.png`) unless he names another card.
- Real names, real card art and logos (issuer's site), and **the page's exact line** in a window with the real URL, read the
  day of the edit. He keeps it short when he speaks; the window carries the precise line. Flag only a real contradiction.
- Issuers change: read, don't remember (v8: Discover is now "Discover by Capital One"; Apple Card still says Goldman Sachs
  Bank USA). If he gives an image of a card, use his image.
- **His questions typed into Google** (`.gs`, official logo, light mode now and then) only when he states a question as what
  people ask him; real autocomplete only (suggestqueries.google.com). Never on a rhetorical hook.

## Sound
His song or the ambient bed at -16, ducked. Effects quiet and on visible actions: `typing` -17 (hook; his call Oct 31: -5 was almost as loud as him), ring -26 (hook
landing), `pop` -19/-20 (a card lands), `tap`/`tap2` -20/-21 (a line or chip appears), `click` -18/-20 (cursor click,
toggle), `tone` -21/-22 (notification, "No fees"), `stop` -19/-21 (a cross-out), `whoosh2` -20/-22 (a flip, a card
shine), `impact` -18 (the big reveal, once).
- **A bar filling** (progress bars, chart bars rising, a spend meter): `FILL` / `FILL_LONG` (`assets/fill-pour*.wav`, a
  bottle filling up) at -21/-23, on the frame the bar starts (his call Nov 1).
- **Any money he gains** (a cash bonus, a match, a credit paid for him): the register ding `REGISTER`
  (`reel-sound/sfx/custom/register-ding.wav`) at -24, on the amount (his call Nov 1). Re-whisper the word after: louder masks it.
- **Money up** (cash back, a bonus, a match, a credit, anything he gains): the cash register (`COINS` = `REGISTER`,
  `reel-sound/sfx/custom/cash-register-short.wav`: a real recording, Freesound 209578 by Zott820, CC0; earshot: cash register
  z 4.25, p_real 0.997; its bell peaks 0.41 s in, so cue it 0.3 s before the money word) at -23/-24, "simple", and his money bag `coin_bag()` (a white line-art hand
  holding a $ bag, coins flipping into it, rebuilt from his anicon.studio pick) **only in free space under a window or
  row**, never above or beside a bar or a window; no space under it: no bag, just the sound (his calls Nov 1, rounds 3-4).
- A soft `PING` (`assets/ping.wav`) for a glow / reveal like AURA (not a whoosh); soft `BUBBLE` taps (`assets/bubble-tap.wav`,
  -27) for little things rising or popping, like the hearts.
- A card shine: `SHINE` (`reel-sound/sfx/custom/shine.wav`) at -20. A quote typing: `text-click-2` at -21.
- No music by default lately (his calls Oct 31 / Nov 1: "no background music, just effects and my voice"); ask before adding a bed.

## Don't
A slide between formats, gradients on the sides or bottom of his footage, shade bands behind captions, dark or coloured
caption text (except the emphasis glow), a coloured or tagged cursor, two-circle toggles, a floating action button,
generic stand-ins for named things, made-up numbers, emoji, an edl `punch`, a C shot under 0.8 s, air left at cuts,
pills that repeat his words, an empty chart area, graphics overlapping the caption or each other.

## Instagram safe zone
Nothing of ours above y 240 or below y 1470; graphics left of x 980 below y 1155.

## His library
He'll keep a library of motion graphics; when he gives its path, read it and note it here. Use his B-roll when he sends it,
and build extra animation (HTML here, Remotion, HeyGen) where it helps, inspired by the reels he sends.

## Files
- `style.css` / `style.js`: the look and every behaviour above (formats, moves, captions, cursor, tray, colours, box, texture).
- Sound-only changes: `standard/remix.py <reel> none 0 <out.mp4>` re-mixes voice + effects over the last final in seconds (no re-render).
- `standard/lu_helpers.py` + `standard/build_v15.py`: **start here** (every helper, exec'd by each builder with `WD`, `A` set; `finish(edl, tail=0.35)` for drawn-out speech); `standard/preview.py <reel> out.jpg t1 t2…` previews output times in seconds from the last final's frames (no full render); `standard/pct_fix.py` keeps "pour cent" / "dollars" whole. `standard/build_v8.py`: `build_v9.py` a 5-step reel (step tiles, gauges, FICO bars, radio options, word-safe cuts). `build_v7.py` long-form example (ranking board, real pages, phone
  screens), `build_v6.py` the first version. `standard/face(.swift)`: his face position (Apple Vision).
- `assets/`: JetBrains Mono, the short ring, Google logos. Reel-specific card art and logos go in each reel's `assets/`.
- History of the rules: `style.md.bak_*` (backups of the earlier versions of this file).
