# the creator's taste

Read this before every edit. It is what he has asked for, in his words where possible. Machine defaults
live in `taste.json`; this file holds the reasons and the rules that are not numbers.
When he gives feedback that is about taste in general (not just one reel), add it to the log below with the
date, and update the rules or `taste.json` to match. Ask first if a new note contradicts an old one.

## Look
- **Typeface: Montserrat** for every piece of text (Oct 18 2026: "a different police for texts, like montserrat").
  One exception (Oct 20 2026, his call): in the `windows` style, the big caption emphasis word is **Didot italic**, cream.
- **No visible edges on text**: no outline, no stroke, no text-shadow on letters (Oct 18 2026). Legibility comes from
  the panel behind the text (glass, tint, paper) or, for kinetic text, from dimming the footage under it
  (`bg_filter`), never from an edge around the letters.
- **Liquid glass** in the animations: real refraction of the footage, rim light, sheen (Oct 18 2026).
- Liked the editorial reference look: forest green, ivory paper, gold accent words, tickets. Framed title cards only on request (see next rule).
- **Kinetic text over his footage instead of full-screen title cards** (Oct 18 2026, his call). Key questions
  and statements build word by word over him (`.kin` + `k-rise` / `k-punch` / `k-slide`, synced with `data-at`),
  with the footage dimmed via `bg_filter` if needed, never a background box. He stays on screen. A
  full-screen card (`broll`) only when he asks for one, or for something that can't sit over him (a chart, a screen).
- **Storyboard first, every video** (Oct 21 2026, his call: "create a storyboard with the different styles and
  allow me to choose, so we save tokens on back and forth editing"; builds on the Oct 20 "ask me every time").
  After transcribing, write the hook, run capcut's `storyboard` (one image: each style's opener with his hook,
  a typical graphic, its captions on his words), send it, recommend one pack in a line using the pick rule in the
  vault note `03 - Financial Literacy/Reel Styles.md`, and wait for his pick before any full edit.
  A style he names in his request skips the storyboard.
- **His new direction (Oct 20 2026): he stays full frame, graphics come in windows.** "The motion graphics take
  more space than me." Windows open and close over the free parts of the frame (the `windows` pack), and
  captions come in two tiers (small white words + one big cream serif italic word). His colours: white,
  #00441B, #fffdd0, **for captions only** (Oct 20, round 2): graphics keep Kallaway's bright neon, in windows that
  are black, black grid, white, white grid (a bit glowy) or Claude grey. Graphics only from his chest up (Instagram's
  name and description cover the bottom), never over the caption. Caption lines must never touch each other.

## Captions
- Glass pill at chest height (`caption_y` 1400 for his usual framing), current word highlighted in gold.
  That is the house (`franck`) caption. The inspo packs carry their own bare captions (lab: one word at a time;
  story / review: 1 to 3 words, one accent colour), contrast-checked on his footage.
- Correct misheard words with `fix`. **Never guess a word on screen: ask him** (he caught "high 5,50", which
  was "high-yield à 5,50%").
- No em-dashes in any on-screen text.

## Pace
- **Tight**: pauses capped at 0.25 s, last clean take of a retake, filler cut (euh, um, genre, so yeah).
- Cut verbal stumbles and restarts ("ton argent, ta banque" became "ta banque").
- Repeated points get cut down to the strongest version. Say what you cut and why, so he can veto.

## Content
- Talks in French (sometimes English). Finance and money topics for a US-based French-speaking audience.
- Mock UIs over line art: show real-looking screens, accounts, charts. Use the SVG icon set, not emoji.

## Sound
- **Every first result ships with a generated music bed** (Oct 19 2026, his call). The style's brief (its
  pack's Sound section) is generated locally with ACE-Step via capcut's `music gen` and placed in the edl
  without asking. He swaps the beat ("new beat" = same brief, new seed) or drops it in his notes.

## Delivery
- **Every finished reel goes to `~/Documents/Claude Records/Final Reels/`** (Oct 20 2026, his call). `reel render`
  copies each final there automatically (same file name, a re-render replaces it); drafts and test renders don't.

## Feedback log
- 2026-10-18: Montserrat for all text. No outlines on text. Liquid glass. Tight pace. "high-yield à 5,50%".
- 2026-10-18: Kinetic text over footage is the default; no full-screen title cards (review note on the 4 s title card).
- 2026-10-19: Pick the best-fit style per video and render it first (his instruction). Inspo: Kallaway (lab), Ajené (story, review).
- 2026-10-19: Generated music bed goes in every first result automatically (his instruction); paid sound generation still asks.
- 2026-10-20: Wants to stay full frame with graphics in opening/closing windows (ref: floating-windows reel), two-tier captions with a big italic serif word, colours white / #00441B / #fffdd0. Ask him which style on every video.
- 2026-10-20 (round 2): his colours are for captions only; graphics in Kallaway neon inside black/white/grid/Claude-grey windows; graphics chest-up only; captions stacked cleanly, never touching.
- 2026-10-20: Final reels are collected in Claude Records/Final Reels (automatic on every final render).
- 2026-10-21: Storyboard of all styles before every edit; he picks, then one full edit (saves rounds and tokens).
- 2026-10-21: Style menu: every inspo video and every validated reel in a new look joins the menu (reel-style/menu.json, page in Claude Records/Style Menu). "Edit this in <id>" picks a look from it.
- 2026-10-21: Night: no sparkles, no dark shade behind captions or titles (validated cashback reel). No `$` words in serif emphasis (Didot reads "3 $" as "3S").
- 2026-10-21 (later): Night captions get a dark rounded box behind the line (the light made them hard to read). This replaces the earlier "no shade" note for captions.
- 2026-10-21 (later): Night step titles get the same dark box as the captions, and progress dots replace the stars (one per step; past steps filled, the current one lights up) to build expectation until every step is out.
- 2026-10-21 (later): Every night step box gets a small motion graphic on its bottom-right corner that acts out the step (wallet opening for spending, coin + return arrow for cashback, growing bars for interest).
- 2026-10-21 (later): For steps, prefer motion graphics of a pictogram figure acting the step out (paying, getting a cashback notification, an account growing) over windows of words. Refs: Pinterest stick figures + black/green glowing money motion. He also keeps the first validated card version: a new take renders to a new file, never over a validated reel.
- 2026-10-21 (later): Night step titles show only the action ("Tu dépenses", "Cashback"), no "Étape 1 :", in Montserrat (not the serif).
- 2026-10-23: Graphics must illustrate exactly what he is saying at that moment (his thought, beat by beat), not a generic summary or framework recap. Richer animation is welcome, as long as it shows his point.
- 2026-10-25: He saved the Mr.Biss Sfx pack for future videos. 18 real recorded sounds in reel-sound/sfx/custom/ (48 kHz WAV, leading silence trimmed, peak -6 dBFS like the kit; cue them by full path): text-click-1/2/3, typewriter, typing-keyboard (23 s, trim with the cue), digital-text, camera-click, camera-flash, fast-whoosh, cinematic-whoosh, riser (builds to its end: place the end on the landing), shine, counter, clock-ticking, bicycle-chain, nextel-chirp, night-vision, 8bit-talk. Prefer these recorded sounds over the synth kit when one fits the action on screen.
- 2026-10-25 (later): Pair each text animation with a sound that hits on its landing frame (see reel-sound/pairings.md, from the @viewcci reel): font cycle + quick clicks, flash + camera shutter, typing cursor + typing, blur slide + deep whoosh. Use these pairings when they fit the beat; not on every line.
- 2026-10-25 (later): Built k-cycle, k-flash and k-blur as shared kinetic pieces, each with its paired sound auto-cued by `sound cues` (see reel-sound/pairings.md). Test render: Claude Records/kanim_test_20261025_reel. A sound cue goes by its measured PEAK, not the file start (camera-flash peaks at 0.21 s, fast-whoosh at 0.24 s).
- 2026-10-25 (later): He approved k-cycle, k-flash and k-blur with their sounds, but "dont use it all the time": at most one of them per reel, only on the word that carries the point; most reels get none.
- 2026-10-25 (later): Studio: he wants to change several scenes in one Claude request (tick scenes or Cmd-click on the timeline) and to trim inside a scene, giving back cut words or trimmed pauses when a cut is too tight. Pauses he gives back live in the edl's `keep_pauses`: never trim those again on a re-cut.
- 2026-10-28/29: **live-ui is his default style** (no storyboard round); the vault note `Video Editing Playbook` merges capcut + reel-editor + live-ui and wins over older rules here. Live-ui captions: JetBrains Mono, white; on bright backgrounds a barely-there text shadow (replaces "no text-shadow" for live-ui). Real names, card art, logos and pages for anything checkable; the window carries the exact line while he keeps it short. Scene edges on cuts, captions glide between formats. Songs he gives are the bed.
- 2026-10-29: **v7 ("3 cartes de crédit à éviter") is the standard for every live-ui edit**: its builder and settings are in reel-style/styles/live-ui/standard/, the checklist at the top of that pack's style.md. Zoom-blur between formats A and C, scene edges on cuts, caption glide, glowing red/green/yellow emphasis words, the typed hook with the real thing landing on its word, a "?" silhouette for what's saved for the end.
- 2026-10-30: **live-ui as in v8 is the default UI format** ("perfect, this is it"): rules rewritten in one place (reel-style/styles/live-ui/style.md), builder standard/build_v8.py. New on v8: tight locked cuts from his words (max_pause 0.15), him-only shots centred on his face (pack zoom, no edl punch: the renderer's punch-in crops from the top-left), textured charcoal, flat-bottom box, the card tray ("?" cards that reveal one by one), action buttons inside their line, interest flowing left / cashback right, his own card image when he gives one.
- 2026-10-30: v9 (5 steps, "comment bien utiliser ta carte de crédit") validated ("perfect, save that"): step titles say what the step is in a few words, infinitive + present ("Payer ta carte à 100 %", never "Payé"); the crowd lights up on "tout le monde"; never cut a "pourcent" (whisper ends "30%" after "trente").
- 2026-10-31: The typing sound under the typed hook was almost as loud as his voice at -5 dB; now -17. His voice must sit clearly on top of every effect. He also found the ambient bed too chill: he wants beds that grab and hold attention, playing with rhythm all the way through (afro house, trap, afro trap).
- 2026-10-31: v11-v13 (his old v1-v3 recordings redone in live-ui) with no music, voice + effects only, at his request; v10 also ended with no bed. Builders share standard/lu_helpers.py (exec'd with WD and A set). Watch percent words: whisper ends "24%" / "8%" after the number, so "pour cent" gets clipped at a cut; measure loudness and extend the word (v12).
- 2026-11-01: v14/v15 (Nov 1 recordings) in live-ui, no music. He drags words out, so whisper's word ends run early and tight cuts clipped syllables ("Ameri-", "neuf" of 900, "rien"): standard/pct_fix.py extends %/$ words, and finish(edl, tail=0.35) in lu_helpers runs each cut edge to the real silence. Re-whisper every flagged join after the final. Accuracy calls made from the issuers' pages: wrong takes dropped (Freedom Rise has no intro APR; Savor does have 0% for 12 months; Amex bonus is $2,000 in 6 months; Disney credit, not Netflix).
- 2026-11-05: Fed reel notes (v19 picked). Never a dark pool / band behind captions on any video: the subtle letter shadow only (v18's). "pourcent" was clipped again (a pause before "pour cent" stops pct_fix at the silence): check every % word by ear. Money dots go from payer to payee. He wants more of himself in the shot (A: footage 190 px down, panel ending above his cap with his cutout over its edge; C: 1.04 instead of 1.2). Obsidian panels (#0a0a0c, no light grain) on v19; ask before making that the default.
- 2026-11-06: Tried the Kallaway box proportions (A and B as one box at y 1408) and he had it put back: the sizes of his video against the graphics stay as they were (v19 keeps its Nov 5 framing). What stays from that reel is the dot grid: faint on plain black, lit by the glows near it (reflective, never bright and still).
- 2026-11-06 (later): "We are losing the plot": live-ui now reproduces Liam Johnston's Higgsfield reel exactly (refs/liamjohnston-higgsfield; numbers in live-ui style.md, Proportions): full-size footage, split fade 975-1175, box 936 wide from 1398, no zoom on him-only shots, ALL CAPS white mono captions with no coloured words, crossfades, tablet windows. Kept: the reflective dotted obsidian background.
- 2026-11-06 (v23): send a quick 720 draft for his notes before the long final (1080 + 4K). Captions always just above his head (tracked from the cutout, `live-ui/standard/head_track.py`), under the graphics, never on his chest. The split's edge is sand (fine grain), not a smooth blur fade (Liam's reel). Far-back recordings punch in on the him-only shots (`data-cz` / `data-fy` on #lu-face).
- 2026-11-07: the sand edge must be subtle (amp .16, 0.55 was "too gross and obvious"); graphics background darker: #050506, and the frame grain overlay soft-light (normal blend lifted black ~18 levels).
- 2026-11-07 (later): captions hold still per shot (the highest his head gets in it), never riding along with his head. Box shots: no rim of wall around his breaking-out head (`scripts/popedge.py` cleans the cutout edge; mask frames picked like the footage frames so the 15 fps draft stays in sync).
- 2026-11-07: **v23 validated as Live UI v2** ("Great, render and save this as v2 of live ui"): frozen pack `reel-style/styles/live-ui-v2` (builder `standard/build_v23.py`, `"style": "live-ui-v2"`), first in the Style Menu as the default format; the old entry is "Live UI v1". `live-ui` keeps evolving from v2.
- 2026-11-08: **live-ui v2 is THE standard live-ui** ("save this as our standard live UI now"): the live-ui pack = v23 (builder `standard/build_v23.py`), kept in step with the frozen `live-ui-v2`. Captions get a subtle soft dark shadow in every shot (`0 2px 5px` .5 + 16 px haze .38), never an outline; this overrides the old "no text-shadow" for live-ui.
- Nov 8 2026 (v26): Live Glow (live-glow pack: Live UI v2's layouts in Studio Glow's khaki glass, real pages lit in khaki, one big serif number) is his pick and joins the Style Menu. He films a little further back from now on so he doesn't look too zoomed in: re-measure his face per take, punch C shots only as far as the take needs. Box cutout: popedge rewritten (local background colour, unsure rim only, still-room pieces Vision grabs for a few frames go, moving hands stay).
- Nov 8 2026, his rule: "check and correct glitches like this whenever you do an overlay thing". Every reel with his cutout over graphics (box / pop, front beats, any head-over-graphics effect) runs `scripts/cutcheck.py <_reel>` after the final and before sending, plus a full-size look at his head, hands and shoulders on a few frames; fix in popedge.py (bump the edgeN pop_key) and re-render until clean. Never send a reel with a flashing or bitten cutout.
- 2026-11-18: Reaction videos: he stays in front (his cutout over everything), the clip he reacts to plays behind him and pauses while he answers. Never retype what he says as on-screen text (no "Shout out aux créateurs" card, no pills that repeat his line): a graphic must illustrate (motion, drawing, logo, real page) or be an emphasis he really wants seen. Real logos whenever he names something official (banks, FICO...), and the real official web page whenever a claim can be verified online.
- 2026-11-19: Every credit card he talks about is illustrated with the real Amex Gold card (not a drawn generic card). Official logos and card art live in one library, `reel-style/brand-assets/` (index.json + preview.png): look there first, add anything new you fetch. Labels on a bar never sit on another label (the "30 %" over "UTILISATION" on v43), and when a limit shrinks, the whole bar and its "limite" end shrink with it.
- 2026-11-19 (later): "Always check that elements that are not meant to overlap don't overlap, and fix if they do, for a cleaner interface" (the dial under "TA LIMITE" at 0:22 on v43). New check `scripts/overlapcheck.py` runs after every render; annotations on a chart (a −6,3 % pill, a sale tag, dates) go in the card's header instead of floating over it.
