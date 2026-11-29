---
name: reel-editor
description: Edit raw talking-head footage into a finished vertical reel (9:16) with tight cuts, word-by-word captions and HTML motion graphics, all locally. Use when the creator drags in footage and says "edit this", "use my editor", "make this a reel", gives feedback on a reel ("hold longer on X", "faster hook"), or says "apply my review notes". New looks and style packs are reel-style's job.
---

# Reel editor

> **Read first, every edit:** `~/.claude/skills/capcut/PLAYBOOK.md` (his one-page playbook merging capcut + reel-editor + the live-ui look, Oct 29 2026). Where this file and the playbook disagree, the playbook wins; detail lives here.

Raw footage in, a finished 1080x1920 reel out, all on this Mac. Free: Whisper runs locally, nothing gets uploaded.
The pipeline: **taste → transcribe → decide → design → render → self-check → direct → learn.**
The command is `~/.claude/skills/reel-editor/reel` (written as `reel` below).

**His front door is the Reel app** (Oct 21 2026): http://localhost:8765, the **Reel App** icon. It runs this
pipeline for him (transcribe, a free recipe look with no Claude, or one request to Claude for a designed look, the
Studio, Validate). Its code is here: `scripts/app.py`, `templates/app.html`, `CHANGELOG.md`, `tests/app_e2e.py`.
Edit requests go through it; how, and how to add a feature to it, is in capcut's SKILL.md ("The Reel app").
Requests that come from the app say so in their first line: do the edit to the end without asking.

## 0. Read his taste first
Read `taste.md` (in this folder) before every edit. It holds the creator's standing preferences: Montserrat only,
no edges on letters, liquid glass, tight pace, how captions sit, what to never guess. `taste.json` supplies
the machine defaults to every edl (style `franck`, glass on, glass captions, `max_pause` 0.25); anything set
in the edl wins. Pauses he gives back in the Studio's scene trim go in `keep_pauses` (`[s, e]` keeps that pause whole,
`[s, e, air]` keeps `air` seconds of it); respect them when re-cutting. Creative notes he gives for a specific reel ("show a sniper scope in the hook") outrank
everything else.

Inputs: one video file, or a camera file plus a separate mic file (`--audio`, auto-synced). Everything is
written to `<video folder>/<video name>_reel/`, next to his footage.

## 1. Transcribe
```
reel transcribe "<video>" [--audio "<mic.wav>"] [--lang en|fr]
reel transcribe "<clip1>" "<clip2>" ... [--into "<joined.mp4>"]   # takes filmed as separate clips
```
Prints `transcript.txt` (lines like `L07 [12.40 - 15.90] text`) and writes `words.json`: every word with real
start and end times (Whisper DTW alignment, snapped to the silence map) and the silences. The silence
threshold adapts to the room's noise. Trust these times over your own guesses.
**Several clips** (Oct 27 2026, from Marc's video-edit skill): they're joined in the order given into one video
(`<first clip>_takes.mp4` next to the first, or `--into`), each fitted to the first clip's upright size at 30 fps
with sound and picture trimmed to the same length, so nothing drifts. `clips.json` gives each clip's start and end
on the joined timeline and `transcript.txt` marks `== clip 2: <name> (starts 63.20s) ==`. Everything after works
on the one joined video. The originals are only read. The Reel app does this when he drops several videos at once.

## 2. Decide what stays (editorial pass)
Read the whole transcript before cutting anything. For a reel, plan the story first with **reel-story**
(`story plan`: the promise, three openings, open loops, the beat sheet). Then:
```
reel mistakes "<_reel>"       # proposes stutters, retakes, false starts, fillers (FR + EN); flags joins inside phrases
```
It only proposes: emphasis ("jamais, jamais") looks like a stutter. Review each in context.
- **Hook first.** The first 1.5 s carries the promise or the tension. **Show while you tell:** a visual that
  names the topic (the object, the screen, the number) is on screen in the first second, not just his mouth
  and captions; eyes read faster than ears hear (Kallaway, Oct 20 2026). Cuts keep their original order, so if
  the strongest line comes later, open on a hook visual or say it should be re-recorded.
- **Retakes:** keep the last clean take unless an earlier one is clearly better; say which. With several clips,
  `reel mistakes` also pairs a line with its takes in other clips ("take 1 of 3 (clip 1) -> keep take 3 (clip 3)");
  each line gets one proposal, its closest match, so look-alike lines aren't paired twice.
- **Cut** false starts, filler (um, uh, euh, genre, so yeah), production chatter, verbal stumbles and restarts,
  and repeated points (keep the strongest version). Pauses: the renderer trims every pause longer than
  `max_pause` automatically, so you only cut words.
- **Never cut mid-word.** Use `words.json` times. A boundary that lands inside a word moves to that word's
  nearer edge, so put boundaries on word edges to say exactly which words go.
- **Cut between phrases, never inside one.** A phrase is one breath. Remove dead air between phrases, keep the
  natural beat after a comma or "Premièrement,". Drop a filler only when there's a pause on both sides of it; a
  filler that runs straight into the next word stays, because cutting it clips its neighbours (heard as a
  muted or stuttered word). Fewer cuts at real pauses beat many cuts inside phrases. Never speed the voice up.
- Say what you cut and why so he can veto. Ask, rather than guess, when meaning is unclear.

## 3. Design the beats (in a style)
Pick the style pack with the pick rule in `taste.md` and set `"style"` in the edl (fallback `franck`). Read its `style.md` in
`~/.claude/skills/reel-style/styles/<name>/` and build beats from its pieces and its `samples.json` recipes.
Follow its motion language and its Don't list. Generic Claude defaults are what make reels look like AI slop:
stay inside the pack. `style list` shows the packs; new looks come from the reel-style skill.

Layouts (the `layout` of a beat):
| layout | what you see | use it for |
|---|---|---|
| `full` | speaker full frame; beat HTML floats on top | stat cards, punch words, small UI |
| `card` | blurred speaker background, a phone-shaped card holding the HTML | the hook, product or app shots |
| `split` | HTML on top (1000x860), speaker in a rounded box underneath | explaining while on camera |
| `broll` | HTML fills the whole screen; the voice keeps going | title cards, full-screen visuals |
| `popout` | camera pushes in on the speaker (eased 1.22x, framing slides down), a panel owns the top 700px | a glass card or stat while he stays big on screen |
| `front` (a beat flag, any layout `full`) | his cutout drawn over that beat's graphics, in place, light shadow | a window behind him, his head in front of its edge; uses the cached clip cutout (`reel precut`) |
| `pop` | graphics fill the frame, his footage in a rounded box at the bottom, his cutout breaking out of it over the graphics (lab-v2) | teaching with big diagrams while he stays big; glass mode only. Tuning: edl `"pop"` {scale, box_top, cut_y, eye_drop, cap_y}; the box edge and caption height are found automatically from his head. The cutout (`tools/cutout`, Apple Vision, on this Mac) is cached per cut, ~2.5 s per second of video |

**Motion design rules (his standard since Nov 22 2026):** every graphic follows the playbook's "Motion design rules"
(source `~/.claude/skills/motion-design/references/style-rules.md`, problems in `references/pitfalls.md`): shots transform
into each other, the subject dead centre, always something moving, no direction reversals, fast then slow for longer,
shapes keep their shape, one light source and shallow depth of field in 3D, real UI cleaned up, a clear ending. Before the
final render, look at stills of every transition at 3-4 points on one contact sheet.

Design to the story's loop (reel-story §0, items 7-9): **stimulation** in the first 1-2 s (motion, a saturated
color, brightness or contrast the feed doesn't have, in his own style pack, never a borrowed look); show **the big
question** on screen when it should pop (lab `.lb-ask`); land the **head fake** as the reel's biggest visual change
(hard cut, a new layout, the payoff number); open each **re-hook** with a new visual right as the old loop closes,
no settle-in shot between loops; give **every point a visual** (mistake 7) and a definition the first time a jargon
word comes up (`.lb-def`); if there's a **villain**, show it (`.lb-vs`).
Storytelling moves worth reaching for (from his Kallaway study, see reel-story §0): a chapter card per step of a
list, a running tally when a pattern repeats, a read-along when he reads fine print or a quote, framed clips with
the source written under them, a visual beat on every BUT/THEREFORE turn so the conflict is seen as well as heard.
French reels: captions and graphics in French, keep US money terms as he says them ("high-yield", "credit score").
Rhythm: something changes every 2 to 4 s. Alternate layouts; keep some plain `full` moments so it stays human.
One job per beat. Key text holds at least 1.2 s after it lands. Jump cuts get an automatic alternate 1.1x
punch-in (`"auto_punch": false` to stop).

Base building blocks (in `templates/stage.html`, every style can use them):
- Glass: `.glass` `.glass.dark` `.tint-forest` `.tint-ivory` `.glass-pill` `.glass-pad` `.lens`. Over bright
  spots (lamps, windows) use dark or tinted glass; clear glass disappears there.
- Text and boxes: `.headline` `.title` `.body` `.kicker` `.serif` (italic emphasis) `.ui-card` `.pill` `.stat`
  `.label` `.row` `.col` `.fill` `.center` `.pad` `.ticket` `.ornate`. Placement in `full`: `.at-top` `.at-mid` `.at-low`.
- **Icons (SVG):** `<i data-icon="bank"></i>` takes the text colour and font-size; add class `a-draw` to draw
  it in (delay with `style="--delay:.4s"`). Names are in the cheat sheet. Use these, not emoji. For a custom
  illustration, write inline SVG so it stays editable and animatable.
- Motion (time 0 = beat start): `a-pop` `a-up` `a-down` `a-left` `a-right` `a-fade` `a-melt` `a-blob`
  `a-wipe` `a-shake` `a-zoom` `a-scope` `a-sheen` `a-draw`, staggered with `.d1`-`.d8` (0.1 s steps).
- **Kinetic text (word-synced):** bare words over the footage, wrapped in `.kin`, each with `data-at="<source time of that
  word>"` from words.json. **Default `k-rise`** (Motion design rules: each word fades up from blurred to sharp with a small
  rise, 0.06-0.09 s apart, and leaves the same way). **No bounces or scale pops on text**: `k-punch`, `k-cycle`, `k-flash` and
  `a-pop` / `a-blob` / `a-shake` on text are retired (Nov 22 2026); `k-blur` / `k-slide` only for a word that genuinely
  travels. The renderer turns `data-at` into the right delay on the edited timeline, so words land on his voice even when
  pace cuts fall inside the beat. Works on any animated element. No background allowed? Use the beat's `bg_filter` (e.g.
  `brightness(.6)`) for legibility, and keep text off bright spots in the frame.
- **Transitions** (per beat, Motion design rules, Nov 22 2026; replaces "pick a transition by meaning"): every change of
  scene **transforms**: a shape in the outgoing beat (a card, a circle, a window) grows to fill the frame, floods with the
  next beat's background and becomes it; no cross dissolves. The `"in"` / `"out"` presets (`push-up`, `push-left`, `blur`,
  `zoom`, `wipe`, `iris`, `flash`, `blocks`; out `up` `down` `left` `blur` `zoom`) are fallbacks only when there is no shape
  to carry over: then `zoom` / `iris` (they keep the eye in the same place), never the same fade on every beat. Build the
  morph in the beat html (the outgoing element scales to cover the frame in the last ~0.3 s, the next beat starts on that
  colour and eases in 93% → 100%). Hard cuts stay fine for disruption.
- **Marks on words** (any style): `<span class="mk-circle">`, `mk-under`, `mk-highlight`, `mk-burst`, `mk-strike`
  (cross out the old idea); colour `--mk:#e5432f`, timing `--delay:.8s` (land it after the word is readable).
- **Every element gets a verb**: slams, cascades, counts up, melts in, docks, crosses out. If you can't name
  how it moves, it isn't designed yet. A number never floats alone: give it a bar, a shape or a fill.
- Counters: `<span data-count="0:3.7" data-dur="1" data-dec="1" data-loc="fr-FR" data-suf=" %"></span>`.
- Media: `<img class="shot" src="file:///absolute/path.png">`. Use his real screenshots when he gives them.
  Video b-roll: `<video class="shot" src="file:///absolute/clip.mov" data-from="12.5"></video>` plays from that second
  of the clip at the beat start, frame-exact and silent (the renderer extracts its frames into `frames/video/` and
  turns the tag into an `<img>`, so a pack's `img` rules apply); its last frame holds if the beat runs longer.
- Extra CSS: the edl's `"css"` field. Any CSS animation works; frames are seeked exactly.

Rules: phone-legible (body 36px+, titles 80px+), real-looking mock UIs, no recreated brand logos (write the
name), no em-dashes on screen, nothing on letters (no outline, stroke or shadow).
**Instagram safe zone (hard rule, Oct 27 2026):** Instagram's own UI covers the top 220 px (header), everything
below y 1470 (username, caption, audio row), 35 px on each side, and x > 980 from y 1155 down (like / comment /
share). Keep every caption, text, card and window of ours out of those areas. A one-line glass caption is ~120 px
tall, so its centre (`caption_y`) goes no lower than 1400. The render measures it (below) and `reel check` lists
anything under Instagram's UI; `reel render --draft --safe` shades the areas red to place things by eye.

## 4. Write `edl.json` (in the `_reel` folder)
```json
{
  "keep": [[0.29, 6.66], [17.10, 20.44]],
  "style": "franck",
  "emphasis": ["réellement", "3,7%"],
  "fix": [{"at": 2.36, "w": "high-yield"}],
  "split_focus": 0.7,
  "beats": [
    {"note": "hook", "start": 0.29, "end": 4.32, "layout": "full", "html": "<div class='at-top'>...</div>"}
  ]
}
```
- All times are **source** times from `words.json`; the renderer maps them to the edited timeline.
- `fix`: caption corrections for misheard words (`at` = the word's start in words.json). Never guess a word: ask.
- `split_focus`: how far down the frame the split speaker box crops (0 top, 1 bottom; default 0.3). A beat's own
  `focus` overrides it for that scene (the studio's framing slider writes it).
- `focus` [x, y] or `crop` [x, y, w, h]: the 9:16 crop of landscape footage.
- `bg_filter` on a beat (e.g. `grayscale(1) contrast(1.1)`): recolours the footage for that beat.
- `caption: "top" | "hide"` on a beat; `caption_y` moves captions; `badge` adds a pill; `max_pause` overrides pace.
- `glass`, `caption_style`, `style`, `max_pause` default from `taste.json`.
- `anchor` on a beat: the exact spoken phrase it illustrates; the check fails it if it lands after the word or
  more than 1 s before it.
- `in` / `out` on a beat: transitions (above). `sfx` and `music`: sound (see the **reel-sound** skill), e.g.
  `"sfx": [{"at": 11.10, "file": "tap", "gain_db": -13}]`, `"music": {"file": "...", "level": -11}`.
- **CapCut-style tools** (Oct 28 2026; the Studio writes them, you can too; all times source seconds):
  `speed` [{start, end, rate 0.25-4}] (pitch kept) and `freeze` [{at, dur}] make the timeline segments
  (`common.make_segments`; render.json keeps `segs` + `offsets`); `moves` [{start, end, from {z, x, y}, to {z, x, y},
  ease smooth|linear|none}] zoom/pan the footage (z >= 1, x / y shift the view by that fraction of the zoomed frame);
  `look` {filter warm|golden|cool|film|moody|vivid|clean|mono, strength, brightness, contrast, saturation,
  temperature (-50..50), vignette 0-100} (render.py `FILTERS` / `look_values`); `voice` {denoise 0-100, enhance}
  (audio.py `voice_chain`); `overlays` [{id, kind text|sticker|shape|image|effect, start, end, x, y (centre px), scale,
  rot, opacity, anim pop|fade|up|slide|type|none, out fade|none, to {x, y, scale, rot, opacity}}] drawn by the stage's
  `#ov` layer (text: text, preset title|sub|pill|tag|number|quote, color, size; sticker: icon; shape: arrow|ring|box|
  underline|dot|bar; image: src, w; effect: vignette|grain|light-leak|flash|letterbox|scanlines|sparkles|dim, amount);
  `caption_anim` pop|rise|type|bounce|highlight|none; `markers` [{at, label, color}] and `splits` [t] are the Studio's
  own (the render ignores them). A graphic he drags in a scene gets CSS `translate` / `scale` / `rotate` on that
  element in the beat html: keep them when you redesign the scene unless he asks otherwise.
- **Studio v2 fields** (Oct 28 2026): `locks` [t] clip edges he set by hand (never snapped: keep them, add yours when you
  move an edge on purpose); `fkf` [{at, z, x, y, ease, bez}] footage keyframes (they hold inside their clip); overlay `kf`
  [{t, x, y, scale, rot, opacity, ease, bez}]; beat `gscale` / `gx` / `gy` (the scene's graphics as a whole); `look.wheels`
  {lift|gamma|gain: {x, y, l}}; `clip_looks` [{start, end, look}] (a clip's grade on top of `look`); `transitions`
  [{at, type flash|dip|zoom|blur|shake, dur}]; `audio_tracks` [{id, file, start, end, offset, gain_db, fade_in, fade_out}];
  overlay kind `video` {src, from, w}; `format` 9:16|4:5|1:1|16:9 + `format_mode` fill|fit + `format_y`; `reframe` auto.
  Every final render is kept in `<_reel>/versions/` (History).

## 5. Render
```
reel render "<_reel>/edl.json" --draft   # 15 fps, quick look
reel render "<_reel>/edl.json"           # final: <name>_reel.mp4 (about 70 s per 40 s of reel)
reel render "<_reel>/edl.json" --4k      # 4K export (his call Nov 5 2026): <name>_reel_4k.mp4, 2160x3840, page drawn at 2x
                                          # (sharp text, windows, screen recordings), footage upscaled (lanczos + light sharpen),
                                          # 60 Mbps cap; glass mode only; ~9 min per minute of reel; its own frames4k/ cache.
                                          # Real detail on his face needs a sharp source: ask for the phone original (AirDrop,
                                          # "All Photos Data") when the clip came in compressed (a 1080p clip at ~4 Mbps did, Nov 4).
```
A final render is also copied to `~/Documents/Claude Records/Final Reels/` (his delivery folder; drafts,
`--until` and `--work` renders are not). It prints the snapped cuts, the pauses trimmed by pace, the style, the final length and the audio master.
It deletes nothing of his. Audio: joins are equal-power crossfades (35 ms) into the room's own tone; voice +
bed + cues are normalized in two passes to -14 LUFS / -1.5 dBTP and measured on the delivered file.
`--until 3.5` renders just the opening, `--out` names the file, `--work <dir>` keeps a trial render's files
away from the main reel (reel-story's `story openings` uses all three). `--safe` (drafts only) shades Instagram's
covered areas red; a final refuses it.

## 6. Self-check (never skip)
```
reel check "<_reel>/edl.json"
```
- **word match**: re-transcribes the reel against what you meant to keep. A difference near a cut may be a
  clipped word: confirm by ear-proxy (re-transcribe a longer window, compare loudness) before changing cuts.
  Whisper drops small words and restarts, so not every miss is real.
- **length**: video and audio must both match the plan. **dead_air**: surviving pauses over 0.45 s.
- **contrast**: measured during the render on the real frames: every visible text element against the pixels
  just outside it (WCAG 4.5:1, or 3:1 for large text). Text has no edges by rule, so a fail means: darken or tint
  the surface behind it (`.glass.dark`, `.tint-forest`), or dim the footage (`bg_filter`).
- **safe_zone**: measured during the render at the same sample frames as contrast, in every mode: each caption,
  text, card or window of ours that sits under Instagram's UI, once per element and area, with the fix ("move it
  above y 1470"). Full-frame layers (backgrounds, dims, b-roll) and his footage are ignored.
- **anchor**: beats with an `anchor` phrase must land on their word. **dead_zone**: more than 3 s with nothing
  new on screen. **inside_phrase**: joins with no real pause around them (listen to each).
- **strips**: `check/cuts.jpg` (8 contiguous frames across every cut: pops, freezes, flashes live between
  single frames) and `check/opening.jpg` (the first 3 s every 0.25 s: nothing over the mouth, a reason to stay).
- **cutout (his rule, Nov 8 2026: "check and correct glitches like this whenever you do an overlay thing")**: every reel where his
  cutout is drawn over graphics (a `pop` box, a `front` beat, any 3D head-over-graphics effect) gets
  `reel cutcheck <_reel>` after the final, before anything is sent (the Reel app runs it after every render since 1.4.0). It compares every cutout frame with the
  9 around it (pieces that flash in or out: a jacket on the door, a bite out of his beanie, a blinking hand) and finds holes inside
  him, then writes `check/cutout.jpg` with the flagged frames. Read it, and also look at his breakout at full size on a few frames
  (head, hands, shoulders at the box edges). A real glitch gets fixed (the edge cleaner `scripts/popedge.py`, then bump the
  `"edgeN"` tag in render.py's `pop_key` so the masks are cleaned again) and re-rendered, then the check runs again until clean.
  `--masks <frames>/pop/raw` shows what Apple Vision gave before cleaning; `--all` adds every 5th cutout frame to the sheet.
- **overlaps (his rule, Nov 19 2026: "always check that elements that are not meant to overlap don't overlap, and fix if they do")**: every reel, after every render and before anything is sent: `reel overlapcheck <_reel>` (the Reel app runs it after every render since 1.5.0). It seeks the reel's stage.html every 0.2 s and reports text on text ("30 %" on "UTILISATION"), text on a graphic ("TA LIMITE" on the dial) and two separate graphics overlapping (a pill on a chart card), with output times and boxes, in `check/overlaps.json`. Fix every one (move it, or put an annotation inside its card's header so it belongs to it), render, run it again until `clean`. Designed overlaps it leaves alone: things nested in their own parent, page highlights and rings, cursors, check / cross badges, coins, chart grids; mark any other deliberate one `data-ok`. It needs a full render's stage.html (draft or final; an `--until` render only holds the first scenes).
- **contact sheet**: Read `check/sheet.jpg` frame by frame: overflow, overlaps, contrast, empty boxes, the
  face cropped out in splits, wrapped numbers.
Fix, render, check until clean. Then delete `<_reel>/frames/` (the regenerable glass frame cache, ~100 MB).

## 7. Direct: the Reel Studio
Send him the reel, then open the studio (run it in the background; stop it when he's done):
```
reel studio "<_reel>/edl.json"      # http://localhost:8765  (same as: reel review)
```
When the Reel app is running (it owns port 8765), this opens the reel inside the app instead, at
`http://localhost:8765/studio/<name>_reel/`: the same Studio, with a back link to the app and a Validate button.
`review.py` builds the Studio with `make_studio()` so both work; `review.html` must keep relative URLs (`'state'`,
never `'/state'`) or it breaks inside the app.
What he can do there without you:
- **Live view** (default, toggle "Live / Last render" above the player): the reel redrawn in the browser from the
  current, unsaved edit, so every change shows in about a quarter second without a render: cuts, layouts, framing,
  beats, captions, music and cues. It plays a light H.264 proxy of the footage (`preview/proxy.mp4`, made when the
  studio starts) through the same `plan()` timing math as `reel render`; two players hand over at each cut. Glass is
  simpler than in the render, so the final render stays the real check. Notes are pinned in "Last render".
- **Original view** ("Live / Original / Last render"): the live preview of his whole recording (keep = everything,
  no pace trimming), with captions and graphics in place, so he can find what to bring back. On the timeline every
  cut has red edges he drags (snap to words, Alt for free) and a dark strip he clicks to restore the whole part.
  Beats, captions, cues and music pauses live on the source timeline, so they follow any new cut.
- **Captions tab:** every caption line (the preview's chunks joined into phrases). Retyping a line rewrites its words
  as `fix` entries (extra words go on the last word, removed words become `""` and are skipped); word chips toggle
  the big word per occurrence (`emph_at` / `plain_at`, source seconds, on top of the `emphasis` list); look:
  `captions` on/off, `caption_y`, `caption_look` {size, small, big} (colours from white / #fffdd0 / #00441B; the
  windows pack reads them as CSS variables).
- **Fix a caption word** (Script tab mode): click a word, type, Enter: saved as a `fix` (the script shows fixed words
  in gold, the heard word on hover). Tapping a caption word on the video in Live does the same.
- **Touch to edit (Live):** pressing text in a graphic or a caption makes it editable in place (caught on
  pointerdown: captions are redrawn every frame, so a click would lose its target; nothing in a pack may set
  `pointer-events: none` on beat content) (Enter saves: graphic
  text is rewritten in the beat's `html`, caption words become a `fix`). Tapping anything else selects it; the Scene
  tab's "Ask Claude" box sends the beat, the touched element, his request and the style pack to `claude -p` (no tools,
  ~15-60 s) and swaps in the new beat html (+ optional css appended to the edl's `css`). Undo reverts it.
- **Sound track lanes** (bottom of the timeline): the music bar (drag its ends = `music.start` / `music.end`, source
  seconds; the bed loops as far as needed), beat pauses and cuts (`music.drops`: `{start, end, mode: "pause" | "mute"}`,
  pause = the beat stops and resumes where it left off, mute/"cut" = silent but keeps time), `music.offset` (start
  the track N s in), and effect markers (drag = `sfx[].at`, click to swap the sound, set volume or delete).
  The render lays the bed out with `music_pieces()` and builds it into its own wav before the mix.
- **Sound tab:** swap the music bed (beds of this reel, uploads, the ACE-Step library), Listen alone or Use it under
  his voice live, level slider and ducking (heard while dragging), No music, upload his own track
  (`music/uploads/`), or generate a new beat (capcut `music gen`, ~5 min, into `music/gen_<stamp>/`, applied
  automatically when ready). Generating and rendering refuse to run at the same time (16 GB).
- **Scenes:** click a scene on the timeline, then in the Scene tab change its name, layout, captions, colour or
  B&W, and (for Split scenes) the **speaker framing** slider, saved as the beat's `focus`. Drag scene edges or
  the whole block on the timeline (snaps to words; Alt for free). Split at the playhead (X), merge with the
  next, duplicate, delete, add a scene at the playhead or from a script selection.
- **Script:** click words to cut or restore them (rebuilds `keep`). Double-click a word to jump to it.
- **Ask Claude:** a per-scene text box saved as the beat's `todo`, for things he wants you to design.
- **Studio v2 (Oct 28 2026, CapCut layout):** library left, video centre, the selection's settings right, a timeline in
  edited time; he trims clips by dragging their ends (cut footage comes back), and has History, keyframes with curves,
  colour wheels with auto adjust / match, transitions, media import, extra audio tracks and formats. Details: CHANGELOG 1.3.0.
- **CapCut tools (Oct 28 2026):** a Clips lane (speed, freeze frames, split with Cmd+B, delete left / right with Q / W,
  ripple delete), a Zoom lane (moves), an Overlays lane and the **Text & FX** tab (texts, stickers, shapes, images,
  effects he drags, resizes and rotates on the video; drag a scene's graphics and the captions the same way), the
  **Look** tab (filters + adjust), caption animations and Highlight keywords, voice polish with a before / after
  listen, beat marks and markers on the timeline, copy / paste attributes and CapCut shortcuts (Help tab). The
  **Ask Claude bar** (top, Cmd+K) sends his words, the playhead, the selection and the edit's fields (not the scene
  designs) to `claude -p`, which answers with new field values applied as one undo step (`review.py ai_command`).
- **Notes:** click the video to pin a note (time, spot, scene, caption, priority, "always do this", frame grab).
- **Save** (Cmd+S) writes edl.json and backs up the previous version to `<_reel>/backups/` (20 kept).
  **Render preview** / **Render final** run the renderer from the page (final also self-checks).
Your edl stays the single source of truth: his studio edits ARE edl edits. Before you change the edl
yourself, re-read it from disk; he may have edited it since. When he says "apply my review notes":
```
reel notes "<_reel>/edl.json"       # scene requests (todo) first, then pinned notes, most urgent first
```
Look at each frame grab. Build what each `todo` asks for from the style's recipes, then delete that `todo`.
Fix notes must-fix first, render, check, tell him what changed per note, then `reel notes ... --clear`.
New scenes he adds have empty `html`: design them. Split halves share one design until you differentiate them.

## 8. Learn
Taste compounds. After each round of feedback, ask yourself which notes are about him, not just this reel.
Notes flagged "always do this", or anything he repeats, go into `taste.md` (rules + dated log line) and into
`taste.json` if it's a number or default. When a note contradicts an existing rule, ask before overwriting.
Over time the first render should need fewer notes. That's the measure.

## Taste still matters
Would the first second stop a scroll? Does every beat earn its place? If the script is weak, tell him
straight. A brilliant edit can't rescue a dull hook.

## Troubleshooting
- "no audio track": ask for the mic file, pass it with `--audio`. Weak sync warning: check the first cut.
- Whisper model missing: `reel transcribe` prints the download command (about 1.6 GB into `models/`).
- One beat renders wrong: open `<_reel>/stage.html` in a browser and run `seek(t)` in the console.
- Fonts: Montserrat ships in `fonts/` (OFL) and is preloaded before the first frame.

## Related skills
- **reel-story**: the plan before the edit and the editorial scorecard after (`story plan`, `story openings`, `story check`).
- **reel-sound**: the sound kit, cues on visible actions, the music bed, the master (`sound kit`, `sound cues`, `sound measure`).
- **reel-style**: the looks (style packs, previews, making a style from a reference).

## Credits
Several working methods here (phrase-boundary cutting, crossfaded joins, the mistake finder's categories, the
contrast and beat-timing gates, the first-3-seconds gate, house pacing numbers) are adapted from Nate Herk's
Herk Edit Kit (MIT licence) and the HyperFrames skills by HeyGen (Apache-2.0). Our code and text are our own;
see NOTICE.md.
