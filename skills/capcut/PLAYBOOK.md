---
status: active
project: financial-literacy
type: reference
---
# Video Editing Playbook

One page for every edit: how Claude edits my videos and the rules it follows. It merges my two editing skills
(**capcut**, the director, and **reel-editor**, the editor) with my default look (**live-ui**). Claude reads this first,
then the files it points to for detail. Written Oct 29 2026.

**Which rule wins:** my words in the current request > this playbook > the live-ui pack (`~/.claude/skills/reel-style/styles/live-ui/style.md`) > Reel Styles > reel-editor's `taste.md` (older rules; where they disagree with live-ui, live-ui wins).

## The standard: my default UI format (locked Oct 30 2026)
**Now Live UI v2 (Nov 7 2026):** v23 (`Final Reels/v23_20261106_live_reel.mp4`, Amex Blue Cash Everyday) is saved as
**live-ui v2**, a frozen pack (`~/.claude/skills/reel-style/styles/live-ui-v2/`, builder `standard/build_v23.py`), first
in my Style Menu. Nov 8 2026: it IS my standard live-ui now (the live-ui pack matches it), with a subtle soft shadow behind the captions so they read everywhere. New edits start from it; the v8 notes below are v1, kept for history.
**Live Glow (Nov 8 2026), a new look in my Style Menu:** Live UI v2's layouts (split, box with my head breaking out, punch-ins, obsidian dots, mono caps captions above my head, typed hook) in Studio Glow's khaki glass: glass cards with a thin khaki glow, real pages in glass frames lit in khaki on my words, one big serif number per idea. I picked it over Live UI v2 and Studio Glow on the same clip (v24 / v25 / v26, no tax on overtime; final `Final Reels/v26_20261108_liveglow_reel.mp4`, pack `styles/live-glow/`). Box cutout edge rebuilt the same day (no more bites in my beanie, no jacket flashing next to my head, hands kept). From Nov 8 I film a little further back so I don't look too zoomed in.
**Overlay glitch rule (Nov 8 2026):** whenever my cutout sits over graphics (the box, my head over a window), Claude checks every frame for glitches before sending (`reel-editor/scripts/cutcheck.py`: pieces of the room flashing in, bites out of my head, blinking hands, holes) and looks at my head, hands and shoulders at full size, then fixes and re-renders until it's clean.
**live-ui, as in v8** is the default format for every edit: `Final Reels/v8_20261030_live_reel.mp4` ("4 meilleures cartes de
crédit"), with v7 ("3 cartes à éviter") as the long-form example. Claude starts every edit from its builder and rules
(`~/.claude/skills/reel-style/styles/live-ui/style.md`: the checklist, settings and every rule in one place;
`standard/build_v8.py`) and only changes the cuts and the scenes.

## The flow (every video I send)
1. **Copy and transcribe**: the clip goes into `~/Documents/Claude Records/<name>.mov`; `reel transcribe <clip> --lang fr` writes `<name>_reel/` (words.json, transcript.txt).
2. **Style**: **live-ui** unless I name another (my call, Oct 28 2026). No storyboard round for it; the storyboard and the pick rule in Reel Styles are for when I ask to compare looks.
3. **Music** starts generating right away in the background (~5 min, local, free): the live-ui soft ambient bed, or **the song I give** (downloaded into `<reel>/music/`). Never render while it runs (memory).
4. **Story and cuts**: the hook, the open loop, the beats (kallaway-storytelling: triple hook, but/therefore, re-hooks). Then the cut, by ear-level evidence:
   - false starts, stumbles and retakes: keep the clean take ("oui vous voye- oui la carte" → "oui la carte")
   - pauses over 0.25 s, hesitations ("Et… c'est" → "Et c'est"), self-corrections ("la carte de… les cartes de crédit" → the second)
   - look-aways (head pose: |yaw| ≥ 22° or |pitch| ≥ 18°)
   - never clip a word at a cut (check the sound, not just the transcript: whisper stretches words over pauses; "trois cent vingt-cinq **dollars**" was cut once)
5. **Grade**: my footage keeps the exact approved grade (in the live-ui pack), applied before the edit.
6. **Build** the edl (beats, captions, sound), **draft**, look at the frames, fix, then **send me a quick low-res draft first** (720 px wide, graphics at 15 fps, minutes instead of the long final) so I can correct things; the **final** (1080 + 4K) only after my notes, then `reel check`, send it, open the Studio. (Nov 6 2026)
7. **Learn**: notes about me (not one reel) go in this playbook and in the pack.

## The look (live-ui, my default)
From Liam Johnston's Oobit ad. Charcoal with grain, clean dark UI mockups, small white mono captions.
- **Formats that alternate**: **A** graphic on top, caption under it, me full width below (my footage fades in at its top edge only). **B** a big rounded box at the bottom, my head breaking out above it into the graphic (3D cutout). **C** me only (short breathers). **Graphic only** for the proof moments.
- **Proportions = Liam Johnston's Higgsfield reel** (Nov 6 2026, measured, the live-ui standard): split = my footage full size 320 px down, panel fading into it over y 950-1200 as **sand** (the panel breaks into fine grain over my footage, like Liam's; never a smooth blur fade); box = me full size in a 936 px box (72 px margins) from y 1398, my head breaking out with a clean edge, no rim of wall around it (Nov 7 2026); me only = no zoom (punch in when I filmed from far back); graphic only = caption 1478. **Captions always just above my head** in every shot where I'm visible, holding still for the whole shot (Nov 7 2026: never riding along with my head), and below the graphics when the graphics take that space; never on my chest or lower (Nov 6 2026). Captions ALL CAPS small mono, plain white, on a subtle soft shadow (Nov 8 2026). Format changes **transform** (Motion design rules below: a shape of the outgoing shot grows into the next, never a crossfade). Windows are tablets (page in a dark bezel). Only my reflective dotted obsidian background stays from before, now near-black (Nov 7 2026: #050506, a faint sheen, the film grain blended so it never greys the black; the sand edge on the split stays subtle, a faint grain in a soft fade).
- **The intro (standard)**: our typed hook (white caps, keyboard sound), a `[ ... ]` line in Moody yellow, and the real thing small under it, landing on the word that names it with a short ring (~10 dB under my voice). If the reel saves something for the end, it shows as a blacked-out "?" silhouette.
- **Captions**: JetBrains Mono, white, sentence case, they just swap. One height per format, gliding (not jumping) when the format changes. On a bright background a barely-there shadow, just enough to read.
- **Never a dark pool, band or scrim behind captions, in any style** (Nov 5 2026, v20): legibility comes from the subtle letter shadow only (v18's: `0 1px 3px rgba(0,0,0,.8), 0 0 12px rgba(0,0,0,.5), 0 0 24px rgba(0,0,0,.25)`).
- **Coloured words**: the words I lean on glow **green** (a gain, a good thing, yes), **red** (a cost, a bad thing, no, a negation) or **yellow** (plain emphasis); about one every few seconds.
- **Cursor**: a plain white arrow, no tag, that lands exactly on what it clicks. **Toggles**: iOS style, one knob that slides.
- **Money moves the right way**: dots or coins flow from whoever pays to whoever gets paid (card interest: me to the bank; high-yield interest: the bank to me).
- **Scene changes**: every scene edge sits exactly on a footage cut (no flash, no sliver of the next clip); every change of scene or format is a **transformation**: the outgoing shot's key object (a card, the box, a window, a circle) grows to fill the frame, floods with the next shot's background, and becomes the next shot (Motion design rules below; replaces the zoom-blur and the crossfade, Nov 22 2026).
- **Shots of only me** are centred on my face; the box has rounded top corners and a flat bottom on the base of the screen; every graphics background is dark with a **silver dot grid** (19 px apart, small dots, Nov 6 2026): barely visible on plain black, lighting up in the colour of the glows and windows near them (reflective, never bright and still).
- **Cuts are tight**: set from my words and locked (0.06 s before my first word, just after my last), pauses over 0.15 s cut. **Never clip a "pourcent"**: whisper ends "3,7%" after the number, and when I pause before "pour cent" the word lands past the cut; run `pct_fix.py`, then check every % word against the audio (Nov 5 2026: missed on the Fed reel).
- **List reels**: every item starts as a "?" card in the hook, then they drop into a small row that stays on screen and each card flips to its real face when I name it, all revealed by the end.
- No emoji, no zooms on me, no gradients on the sides of my footage, no coloured or tagged cursor.

## Facts on screen
- **Real names, real images, real pages**: anything I name that can be checked online gets its real name, the real card art or logo (from the issuer's own site), and a page of the real info in a window with the real URL, quoted as written that day.
- **I keep it short when I speak; the window carries the exact line** ("$75 first year, then $99 annually", "1% on eligible purchases"). Only flag a real contradiction.
- If I don't say which one and it can't be read in the footage: **ask me, never guess** (a card, a word on screen).
- **My questions get typed into Google** (official logo, light mode now and then) when I state a question as what people ask me; real suggestions only. Not for a rhetorical hook.
- Official logos for anything that has one.
- **My logo and card library** (Nov 19 2026): every official logo and card image already used lives in one place, `~/.claude/skills/reel-style/brand-assets/` (`index.json` lists each with its source; `preview.png` shows them all). Look there first; only go online for one that isn't there, then add it to the library the same day.
- **A credit card in general is always shown as the Amex Gold card** (`brand-assets/cards/amex-gold.png`), unless I name another card.

## Sound
- My voice first. Bed at about 16 dB under me, ducked while I talk: the generated ambient one, or the song I give (a song from YouTube can get muted on Instagram; adding it from Instagram's music picker is the safe way).
- Quiet UI effects on visible actions (clicks, taps, a tone on notifications, a stop on a cross-out), plus my recorded sound pack when one fits. One ring on the intro landing.
- **Sound goes on last**, once the picture is locked (any change to the picture moves every beat), placed from the edit's own beat times, never by ear alone.
- **Whooshes only for movement** (a camera move, a slide). A cut or a shape turning into the next one gets a soft pop, tick or hit. Never one sample repeated identically: vary pitch and level. No bells, hums or typing sounds, **except my signatures**: the keyboard on the typed hook, the cash register when I gain money, the notification tone.

## My motion rules (Nov 1 2026, on v14 / v15)
- **Show it, don't echo it**: no pill that repeats what I just said. Turn it into a motion graphic (a like heart for "j'aime", a shine + glowing ∞ "AURA" for flow, a suitcase and a plane taking off for travel, a cart filling up and a gas pump for groceries / gas, an iPhone calendar for "chaque année", coins stacking for a bonus).
- **My emphasis gets quoted**: the phrase that matters is typed big in « quotes » and grows a little, never a button.
- **Charts never look empty**: a dark metal base under every bar and a faint grid behind it.
- **Sounds**: a bar filling sounds like a bottle filling up; every time I gain money (a bonus, a match, a credit) the cash register dings.
- **Fill every empty space** with a graphic of what I'm saying right then (a statement, coins, a thumbs up, people lighting up green, cash leaving a wallet, hearts rising to the card), never overlapping anything unless it's a 3D effect.
- **Every brand I name gets its logo** on screen.
- **Charts**: a faint grid with a bottom line, no heavy bases.
- **Money up** (cash back, bonuses, anything I gain) = the real cash register cha-ching (Freesound CC0, now the default) + my money bag (a hand holding a $ bag, coins flipping in), only in free space under a window, never over a bar or window.
- **Even spacing**: every scene laid out like a page, equal gaps, centred, nothing touching.
- **Nothing overlaps** (Nov 19 2026): labels, bars, dials, pills, cards and captions never run into each other unless the overlap is the design. Every reel goes through the overlap check after each render and gets fixed until clean.
- **The hook**: title sized to its length, a little higher, second line in the yellow mono font right under it, flush left with the title, in tight square brackets [like this].
- **No music** by default lately: my voice and the effects.
- **Accuracy first**: when a take contradicts the issuer's page, use the right take (or cut the wrong word) and put the page's exact line on screen.

## Motion design rules (Nov 22 2026, from the Motion Design skill, for every animated graphic)
Source: PYNK Society's "Premium Motion Graphics From One Sentence", installed as `~/.claude/skills/motion-design/`
(full list and the reasons: `references/style-rules.md`; things that go wrong: `references/pitfalls.md`). Every video
skill follows these; they replace the older motion rules they overlap (transitions by meaning, crossfades, zoom-blurs,
pops and bounces on text). My named calls above still win where they say something specific.
- **Every shot transforms into the next.** No cross dissolves. The outgoing shot's key object grows to fill the frame and
  becomes the next shot (circle ↔ square ↔ card); flood the growing shape with the next background first, then let the next
  shot ease in (93% → 100%); give the object a small anticipation (~8% squash) just before it grows.
- **What matters sits dead centre** (an invisible crosshair), the end card perfectly centred, no drift on the last shot.
- **Something is always moving**, even in the holds: a slow push or drift is enough. No dead static moment between two moves.
- **Direction never suddenly changes**: no zoom in then out, no scale up then down, no orbit that turns back; one
  continuous curve per move (a join between two paths shows as a kink).
- **Fast, then slow for longer.** First drafts are nearly always too quick: give holds room.
- **Shapes keep their shape**: curves never turn inside out mid-morph; parts moving together keep one speed and even spacing.
- **Text on graphics** (titles, headlines, quotes, labels; not my captions, which keep their own rules): the font of the
  look, short lines, sentence case; each word fades up from blurred to sharp with a small rise (0.06-0.09 s apart) and
  leaves the same way. **No bounces, no scale pops**, no hard reveal edge. A gradient only on dark backgrounds.
- **Light from one source** and **shallow depth of field** for anything 3D: background out of focus.
- **Real UI, cleaned up**: real screenshots and pages (my rule: real names, real pages), personal details and badges removed;
  rebuild as vector anything the camera gets close to, so it stays sharp in 4K.
- **A clear ending**: the last beat says what the viewer does next.
- **Check stills before the render**: every transition at 3-4 points (not only the holds), on one contact sheet.
- Avoid: 2010 drop shadows, lens flares, light-leak packs, ghosted motion blur, wiggly text, glows on everything.

## Speed (Nov 2 2026: why edits took 1.5-2 h, and the fix)
- A render with the same cut takes ~6 min; one where a cut edge moved re-ran the Apple Vision cutout (~7 min) and, with the Mac swapping (8.3 GB of swap, Docker holding 8 GB), took up to 58 min. Drafts (25-45 min each) and 2-3 re-renders per round did the rest.
- Now: `reel precut` builds the whole clip's cutout once in the background, re-cuts slice it in seconds, an unchanged cut reuses everything, the cut is locked before the first render, no drafts (scene previews in seconds instead), sound-only changes are a remix in seconds, one render per round of notes. Docker runs at 4 GB.
- Restart the Mac once a week: swap builds up over days.

## Delivery
- Finals land in `~/Documents/Claude Records/Final Reels/` (automatic). A new version of a validated reel never overwrites it.
- Then the Reel Studio (in the Reel App, or `reel studio <edl> --port N`) for my notes; validated reels go into the style menu.

## Where things are
| what | where |
|---|---|
| the director (flow, music, the app) | `~/.claude/skills/capcut/SKILL.md` |
| the editor (transcribe, edl, render, check, Studio) | `~/.claude/skills/reel-editor/SKILL.md`, command `reel` |
| my default look, its rules and builder notes | `~/.claude/skills/reel-style/styles/live-ui/style.md` (+ style.css, style.js) |
| older taste notes | `~/.claude/skills/reel-editor/taste.md` |
| motion design rules, and ads / motion graphics without my footage (brief → storyboard → 4K) | `~/.claude/skills/motion-design/` (SKILL.md, references/style-rules.md) |
| all looks, the style menu | Reel Styles, `~/.claude/skills/reel-style/menu.json` |
| sounds | `~/.claude/skills/reel-sound/` (kit + `sfx/custom/`) |
| the default format (rules, checklist, settings, builder) | `~/.claude/skills/reel-style/styles/live-ui/style.md` + `standard/lu_helpers.py` / `build_v15.py` (latest); reel: `Claude Records/v8_20261030_live_reel/` |
