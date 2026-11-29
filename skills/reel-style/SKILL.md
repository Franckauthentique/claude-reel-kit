---
name: reel-style
description: Create, preview and manage visual styles (design systems) for the creator's reels, and his Style Menu (the visual menu of every look with its inspo videos and validated reels). Use when he says "open my style menu", "show me the menu", "style menu", "which styles do I have", sends an inspo video, wants a new look ("make a style like this video", "turn this reel / site / screenshot into a style"), or wants to change or approve a style. Rendering a reel itself is reel-editor's job.
---

# reel-style

A style pack is a design system the reel editor can wear: colours, type, surfaces, motion language and
ready-made beats. Packs stop Claude falling back on its generic defaults (the "AI slop" look): every reel
picks a pack by name, and the beats come from that pack's vocabulary.
Command: `~/.claude/skills/reel-style/style` (written `style` below). Packs live in `styles/<name>/`.

## Packs (style list)
Which pack a reel gets: the pick rule in reel-editor's `taste.md` (lab / story / review by what the video is,
`franck` as the fallback). A pack he names himself always wins.

| pack | feel |
|---|---|
| `lab-v2` | **Teaching, Kallaway pop.** Graphics fill the frame, he stands in a box at the bottom and his cutout breaks out over them; full-screen cuts on key lines |
| `lab` | **Teaching.** Black void, glowing diagrams that build on his words, him boxed below, one word of caption at a time (Kallaway refs) |
| `story` | **His own story.** Him full frame, small captions with one warm word, montage of his real photos, B&W low point (Ajené ref) |
| `review` | **One named thing.** Hook + label box, product on top, price tags, verdict widgets, comment box (Ajené refs) |
| `franck` | **House style, the fallback.** Forest, ivory, gold, liquid glass, Montserrat, clean letters |
| `aurora-glass` | night gradient, drifting aurora, glowing orb, frosted glass |
| `isometric` | 2.5D blocks and towers on a lavender ground, floating stat cards |
| `flat-vector` | bold flat colours, big uppercase type, icon discs, simple flat character |
| `editorial-paper` | newspaper paper, red pencil circles, highlighter, receipts, stamps |
| `collage` | aged paper, cut-out photos with sticker edges, one cobalt focus, hand-drawn arrows, stop-motion |

To use one in a reel: `"style": "<name>"` in the reel's edl.json (the taste file defaults to `franck`).

## What a pack contains
- `style.md`: front matter `name` and `description` (shown by `style list`), then tokens, type, surfaces and
  pieces, motion language, beat recipes and a Don't list. This is the contract: follow it when writing beats.
- `style.css`: tokens as CSS variables plus the pack's classes, prefixed (`fr-`, `au-`, `iso-`, `fv-`, `ep-`)
  so packs never collide with the base stage classes. `__STYLE__` in it expands to the pack folder (for
  fonts or images stored there).
- `style.js` (optional): builds SVG from simple markup, e.g. isometric scenes, the flat character, pencil marks.
- `samples.json`: 4 to 8 example beats (`note`, `layout`, `html`, optional `say`, `caption`, `bg_filter`, `dur`).
  They are the recipes to adapt and the input of the preview.
- `preview.jpg`: the approval sheet.

## Rules every pack follows (the creator's taste, see reel-editor/taste.md)
- **Montserrat only**: hierarchy through weight, size, case and tracking, never through other typefaces.
- **No edges on letters**: no outline, stroke or text-shadow. Contrast comes from the surface behind the text.
- Text sizes for a phone: body 36px and up, titles 80px and up, one idea per beat.
- No em-dashes in on-screen text. No recreated brand logos: write the brand name instead.
- **No overlaps (his rule, Nov 19 2026)**: elements that aren't meant to touch never overlap (labels, bars, dials, pills, cards, captions). Run `reel overlapcheck <_reel>` after every render and fix until clean.
- **Official logos and card art: the brand-assets library first** (his rule, Nov 19 2026): `~/.claude/skills/reel-style/brand-assets/` (`index.json` = every file with its source and the background it suits, `preview.png` = all of them). Copy what the reel needs into its own `assets/`. Only fetch online what isn't there, and add it to the library the same turn (file + index entry + `reel-style/scripts/brand_sheet.py`). **A credit card in general = the Amex Gold card** (`cards/amex-gold.png`) unless he names another card.
- Use the shared SVG icon set (`<i data-icon="bank">`, list in the cheat sheet) instead of emoji.
- Glass (`.glass`, `.glass.dark`, `.tint-forest`, `.tint-ivory`) is available to every pack in glass mode.
- **Every element gets a verb** (slams, cascades, counts up, melts in, docks, crosses out). A pack's motion
  language says which verbs it owns. A number never floats alone: give it a bar, a shape or a fill.
- **Motion design rules (every pack, Nov 22 2026)**: the playbook's "Motion design rules"
  (`~/.claude/skills/motion-design/references/style-rules.md`) are the motion language under every pack. A pack's own
  motion language adds its verbs on top but never breaks them: shots transform into each other (no cross dissolves; the
  `"in"` / `"out"` presets are fallbacks, `zoom` / `iris` first), always something moving, no direction reversals, fast then
  slow, word-by-word blur-rise on graphic text with no bounces or scale pops. Word marks stay available to every pack
  (`mk-circle`, `mk-under`, `mk-highlight`, `mk-burst`, `mk-strike`, colour `--mk`, timing `--delay`).
- Avoid the lazy defaults: a purple/blue gradient on white, one big rounded card per beat,
  emoji, the same fade-up on every element, text that says what the caption already says. (The subject of each shot
  sits dead centre: Motion design rules.)

## The style menu (his visual menu of looks, Oct 21 2026)
`menu.json` (this folder) lists every look he can pick: packs, and **recipes** (validated variations of a pack,
saved from a final reel in `recipes/<id>.json`). Each entry has its inspo folders (`refs/`) and the final reels he
validated in it (`~/Documents/Claude Records/Final Reels/`). `style menu` rebuilds the page
`~/Documents/Claude Records/Style Menu/index.html` (cards with the look, its inspo videos, its validated reels and a
"Use this" button that copies "Edit this in <id>"). capcut's `storyboard` draws one row per menu entry.
Keep it current, without being asked:
- **Every inspo video he sends** is extracted (`style extract`) and goes in the menu the same turn: into the
  `inspo` list of the look it matches, or, if it's a look the menu doesn't have, as a new pack (built and previewed
  the usual way; add the entry with `"status": "pending"` until he approves it, then drop the status).
- **Every final reel he validates** ("keep it", "good as is", "post it") goes into its look's `finals`. If the reel
  is a variation no entry covers (a different opener, no graphics, no music, a different caption treatment...),
  save it as a recipe: `recipes/<id>.json` = the edl's style, the beats as templates (`{hook}`-style fields for
  content), sfx and music rules, plus an `_about` saying when to use it; add a `"kind": "recipe"` entry with a
  plain name and a one-line "use". Tell him in one line that it joined the menu.
- Then rebuild both copies and republish the online one (same URL, never a new artifact):
  ```
  style menu --web "<scratchpad>/style-menu.html"
  ```
  then the Artifact tool, publish, `url` = `web_url` in menu.json (read it first if this session hasn't), `file_path` = that file.
"Edit this in <id>" from him means: use that entry (a recipe = its pack + the recipe's beats and rules).

**The Reel app reads this menu live** (capcut's SKILL.md, "The Reel app"): every entry shows up as a look he can
pick, with no code change. Two fields are the app's:
- `"claude": false` on a recipe entry = a **free look**: the app builds the edl from `recipes/<id>.json` itself and
  renders it with no Claude call. Only for recipes that need no design (fields like `{hook}` / `{sub}` in the beats,
  times like `"<first word + 3.7>"`). Every other entry needs Claude (the app sends one request).
- `"pending_web_publish": true` (top level) = he validated a reel in the app, so the claude.ai copy is out of date.
  The app already rebuilt both pages; the web one is `~/Documents/Claude Records/Style Menu/style-menu-web.html`.
  Next session: publish that file to `web_url` (Artifact tool, publish with `url`), then set the flag to false.
**Validating happens in the app** (the Validate button): it does the `finals` / new-recipe step above, keeps the reel
in Final Reels and rebuilds the menu. When he validates in a chat instead, do the same by hand.
**"Open my style menu"** (any session): give him both, the online page (`web_url` in menu.json, opens on his phone
too) and the Mac copy (`style menu --open`, plays the validated reels). Rebuild first so it's current.

## Making a new style from a reference
1. `style extract "<url or video>" --name <slug>`: downloads the link (YouTube, Instagram, X, TikTok...) and
   writes contact sheets to `refs/<slug>/`: one frame per second, plus a frame at every scene change.
   Images work too: `style extract a.png b.png --name <slug>`. A Refero-style DESIGN.md can simply be read.
2. Read every sheet (and single frames for close-ups). Write down what defines the look: palette (pick the
   real colours), type behaviour, surfaces, how things enter and leave, pacing, what it never does.
3. Translate it into a pack: `style.md`, `style.css`, `samples.json`, and `style.js` only if it needs
   generated SVG. Keep the creator's rules above (Motion design rules included), even when the reference breaks them. Take the principles, not the
   pixels: never copy the reference's logos, characters or exact layouts.
4. `style preview <slug>` (add `--bg <frame.jpg>` to preview over his real footage). Read `preview.jpg`.
   Fix overflow, contrast and anything off-brief, then show the creator the sheet and the list of beats.
5. He approves or gives notes. Iterate until he says yes. A pack is not done until he has approved its preview.
6. Put it in the style menu (above): a new entry, or the ref added to the look it matches. Run `style menu`.

## Changing a pack
Edit the files, re-run `style preview <name>`, show him the new sheet. When a note is really about his taste
in general (for example "never use pink"), put it in reel-editor's `taste.md` too.

## Credits
Transition-by-meaning, marker modes and the anti-slop list are adapted from the HyperFrames skills (Apache-2.0)
and Nate Herk's Herk Edit Kit (MIT). Packs, CSS and samples are our own; see reel-editor/NOTICE.md.

## Where to find looks
- Refero Styles: design systems from real sites, packaged as DESIGN.md files (copy one, then build a pack from it).
- Carat's Opus 5.5 prompt gallery: motion graphics examples with their prompts.
- github.com/chrismccoy/claude-design-styles: 53 style specs (bento, art deco, sci-fi HUD, clay...).
- Anything on X or Instagram: `style extract <link>`.
