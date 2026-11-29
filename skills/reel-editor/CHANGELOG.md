# Reel app changelog

The Reel app is `scripts/app.py` (server) + `templates/app.html` (page), with the Studio (`review.py`, `review.html`)
inside it. Every change: bump `VERSION` in app.py, add a line here, run `~/.claude/skills/capcut/app test`,
then `~/.claude/skills/capcut/app restart` (or the creator clicks Restart on the bar the app shows).

## 1.5.2 (2026-11-25)
- "Design it with Claude" runs `claude -p` with his own login: the environment a parent Claude session leaves behind (session ids, host auth) is dropped, which made it say "not logged in" when the server was started from Claude Code or Reel Desk.

## 1.5.1 (2026-11-22)
Motion design rules (PYNK Society's Motion Design skill, installed as `~/.claude/skills/motion-design/`, his call): text
overlays now come in **word by word**, each word fading up from blurred to sharp with a small rise (0.075 s apart) and
leaving the same way (stage.html `anim: "words"`, the new default for text; the Studio's text entrances no longer offer
Pop, since the rules ban scale pops on text). The text templates use it, in sentence case. The rules themselves live in
the Video Editing Playbook and in every video skill's SKILL.md.
Same day, a renderer fix (`render.py`, no app change): the first frame after a graphics-only (broll) scene could still show
his footage blurred, e.g. a blurred box on the first frame of a pop beat. The blurred background (and the split box) now
switches on the same frame as the page: the speaker bake converts the cut to the page's frame rate first and judges the
layouts on those frames, start included, end excluded (in drafts `-r 15` takes each frame from ~0.1 s earlier, so the
old check, made on footage time and with the end included, ran a frame late). Live-ui's box fade-in used to hide it;
the new shape morph doesn't. Backup `scripts/render.py.bak_blurcut`.

## 1.5.0 (2026-11-19)
The overlap check, his rule ("always check that elements that are not meant to overlap don't overlap, and fix if they do, to
promote a cleaner interface", after the dial sat under "TA LIMITE" at 0:22 on v43): after the cutout check, every render runs
`reel overlapcheck` (`scripts/overlapcheck.py`). It seeks the reel's stage.html every 0.2 s and reports text on text, text on a
graphic and two separate graphics overlapping, with their times, in `check/overlaps.json`. Designed overlaps are left alone
(things nested in their parent, page highlights and rings, cursors, badges, coins, chart grids, anything marked `data-ok`).
The reel's page shows "Layout: nothing overlaps" or the first overlap to fix; the stepper has an Overlap check step; requests
sent to Claude from the app include the check and the fix. Tests: new `overlap` scenario; `free` checks the app ran it.

## 1.4.0 (2026-11-08)
The cutout check, his rule ("check and correct glitches like this whenever you do an overlay thing"): after the self-check, every
render runs `reel cutcheck` (`scripts/cutcheck.py`). It compares every frame where his cutout sits over graphics (a `pop` box, a
`front` beat) with the 9 around it: pieces of the room that flash in (a jacket on the door), bites out of his head, blinking
hands, holes. The reel's page shows "Cutout: clean" or the frames to look at, with a **Cutout frames** sheet; the stepper has a
Cutout check step. Requests sent to Claude from the app now include the check and the fix. Same day, the box edge cleaner
(`popedge.py`) was rebuilt: wall = the local background colour, a thin rim only where Apple Vision is unsure, still-room pieces
Vision grabs for a few frames go, moving hands stay. In a box with side margins (`pop.side`, live-ui) only the top edge is
broken out of now: below it his cutout stops at the box's sides (stage.html), so a shoulder or arm past them is never drawn
over the graphics. Tests: new `cutout` scenario; `free` checks the app ran the cutout check.

## 1.3.1 (2026-10-29)
Fix: the Studio refused reels that use the "pop" layout (lab-v2, live-ui's format B): "unknown layout pop" on every
preview and save, so nothing could be edited. `pop` is now a known layout (review.py LAYOUTS, and in the Studio's layout
picker). Fix: the Live view could stay on "UPDATING" for looks with pictures (live-ui card art): the stage waited for every
image's decode(), which never settles for a picture in a scene that isn't on screen inside the hidden preview frame; each
wait is now capped at 2 s (stage.html window.ready).

## 1.3.0 (2026-10-28)
Studio v2, from the creator's "make it more like CapCut, easier to navigate": the Studio is rebuilt in CapCut's layout and the
features he asked for are added. Simpler: the Original view, the script modes, the several-scenes request, the scene word
trim and the word nudges are gone (the timeline does all of it now).
- **Layout:** library on the left (Media, Text + templates, Stickers + shapes + images, Effects, Transitions, Filters, Audio,
  Captions, Transcript, Notes, Help), the video in the middle, the settings of what is selected on the right (nothing
  selected = the whole reel: format, colour, voice), one timeline below with a drag grip for its height. Export menu
  (Export the reel / quick preview), History button, Ask Claude bar.
- **Timeline in edited time** (what plays), lanes Overlays / Graphics / Video / Voice / Music / Audio / Sounds. Clips sit side
  by side with thumbnails (`/filmstrip`), speed bars, freeze stripes and keyframe diamonds.
- **Bring back cut footage:** drag a clip's yellow end outwards: a ghost shows the words you get back; the new edge goes in
  edl `locks` so the render never snaps it back into the pause (`common.snap_keep(locks=)`). A ✂ between two clips opens
  the cut: bring it all back, one word back, or a transition. The clip inspector lists the cut footage before / after it.
- **History:** every final export is kept with its edit in `<_reel>/versions/` (newest 10, `render.keep_version`) next to the
  20 saves in `backups/`; the History window shows them and "Use this edit" loads one (one undo step).
- **Graphics size:** a scene's graphics scale and move as a whole (beat `gscale`, `gx`, `gy`, live while dragging the sliders).
- **Keyframes with curves:** clips (`fkf`: zoom / pan keyframes, sampled into short moves by `render.footage_keyframes`) and
  overlays (`kf`), CapCut's rule (◆ adds one; with keyframes a change adds one at the playhead), eases linear / in / out /
  in-out / bounce / hold or a custom bezier drawn in a curve editor (`render.ease_at`, the same maths in stage.html).
- **Colour:** lift / gamma / gain wheels, adjust sliders, filters, per clip (`clip_looks`) on top of the reel's look; one
  formula in the render (`lutrgb` + `eq`, per segment in cut_pass) and the Live view (a 33-step table per channel);
  ✨ Auto adjust (levels + gentle white balance) and Match (every clip to the one under the playhead), `/color/*`.
- **Multi-track:** video overlays (b-roll / picture in picture from imported clips, frames pulled like a scene's video),
  extra audio tracks (`audio_tracks`, mixed by `audio.master(tracks=)`), media import (`/upload-media`, `<_reel>/media/`).
- **Transitions** between clips (`transitions`: flash, dip to black, zoom punch, blur whip, shake) and more effects (glow,
  spotlight, confetti, snow). **Format:** 9:16, 4:5, 1:1 (fill: a window that follows his face, draggable; or fit on a
  blurred copy), 16:9 (fit) via `render.format_pass`. **Auto reframe** of wide footage follows his face (`tools/track`,
  Apple Vision, cached; `reframe: "auto"`).
- The Ask Claude bar knows all the new fields.

## 1.2.0 (2026-10-28)
CapCut's editing features in the Studio, built from a feature survey of CapCut 9.5 on his Mac (its interface labels and
built-in agent skills, read with REA); our own code, nothing of CapCut's is copied. the creator asked for: overlay effects and
moving objects, texts and graphics by clicking and dragging, clip tools + movement, timeline + shortcuts, look + audio polish.
- **Clips lane:** the kept parts as clips. Speed 0.25x-4x per clip (pitch kept: `atempo`; Live: `playbackRate`), freeze
  frames (`freeze`, silent hold), split (Cmd+B, Studio-only `splits`), delete left / right of the playhead (Q / W), ripple
  delete. The engine turns keep + speed + freeze into segments (`common.make_segments`, `TimeMap(keep, segs)`); cut_pass,
  splice_filter, the Live player (two players, holds on a wall clock), check.py and notes.py all follow them.
- **Zoom lane:** zoom / pan moves (`moves`, ffmpeg expressions in cut_pass, the same maths in preview.js), presets punch in,
  slow push, pull out, close-up, with start / end zoom and pan sliders.
- **Overlays:** text (6 presets), stickers (the icon set), shapes, images (uploaded to `overlays/`), effects (vignette, grain,
  light leak, flash, cinema bars, scanlines, sparkles, dim), drawn by stage.html's `#ov` layer, entrance / exit animations
  and an optional start-to-end glide (`to`). In Live: drag to move, a round handle to scale and rotate, double-click to
  retype. Scene graphics drag the same way (the preview numbers each tag `data-k`; the Studio writes CSS translate /
  scale / rotate on that tag), and captions drag up or down (`caption_y`).
- **Look tab:** 8 filters with strength + brightness, contrast, saturation, temperature, vignette (ffmpeg eq +
  colorchannelmixer in the render, the same numbers as an SVG filter in Live; the vignette is a stage layer).
- **Captions:** `caption_anim` (pop, rise, word by word, bounce, highlight) and Highlight keywords. **Voice:** noise reduction
  and enhance (`voice`, audio.voice_chain) with a before / after listen. **Music:** beat marks (numpy onset + tempo), snapping.
- **Timeline:** markers (M), snapping to words, beats, markers, edges and the playhead (N toggles), Up / Down jump between
  edit points, arrows step frames, Cmd+=/- zoom, copy / paste overlays and attributes, Cmd+D duplicate.
- **Ask Claude bar** (Cmd+K): any edit in plain words, answered as new edl field values, one undo step (`/ai-command`).
- Tests: engine checked on a scratch copy of v5 sky (speed, freeze, moves, look, overlays, voice, caption animation:
  draft renders, frame checks), Studio checked in the browser (lanes, tabs, drags, voice sample, beats, Ask Claude).

## 1.1.0 (2026-10-27)
Two ideas taken from Marc's video-edit skill (github.com/tenfoldmarc/video-edit-skill), written in our own code:
- **Several clips, one reel:** drop or choose several videos at once (New reel). The page sorts them by name and
  uploads each (`/api/stage-clip`), then `/api/new-takes` keeps them in `<first>_takes_clips/` and `reel transcribe`
  joins them into `<first>_takes.mp4` (fitted to the first clip's size, 30 fps, sound and picture the same length).
  `clips.json` and clip marks in the transcript; `reel mistakes` pairs each line with its takes in other clips and
  proposes keeping the last one. A set with a bad clip (no sound, not a video) is refused and leaves nothing behind.
  Each line now gets one retake proposal (its closest match) instead of one per look-alike.
- **Instagram safe zone:** the render measures every caption, text, card and window against Instagram's UI (top 220,
  bottom 1470, 35 px sides, the button column x > 980 from y 1155) and `reel check` lists what sits under it;
  `reel render --draft --safe` shades those areas red. Captions moved up to clear the bottom row: `card` and `popout`
  centre at y 1400 (were 1500 and 1560), the card frame is a bit smaller and higher (600x1066 at y 230, was 640x1140
  at y 300) so its caption fits under it, and the Studio's caption height slider stops at 1400 (was 1560).
- Tests: new `takes` scenario; `free` checks the safe-zone measurement ran.

## 1.0.0 (2026-10-21)
- First version, built from the creator's "BUILD IT" (Oct 21 2026): one local app on http://localhost:8765, opened by the
  **Reel App** icon (`~/Applications/Reel App.app`, linked on the Desktop).
- Home: every `<name>_reel` project in Claude Records, newest first, with a thumbnail and draft / final status.
  New reel: drop a video, choose one, paste a path, or tap a recent iMessage video. Copied into Claude Records,
  transcribed in the background with live progress. Same name twice: open the existing reel or start `<name>_2`.
  Bad files (not a video, a photo, no sound) are refused in plain words.
- Look picker: the Style Menu read live from reel-style/menu.json (packs, recipes, inspo videos, validated reels,
  sample-beat sheets) + "Show me the storyboard" (capcut storyboard with his hook).
- Free looks (menu entries with `"claude": false`, like windows-minimal): hook + sub line + tapped big words, the
  edl built from the recipe, draft, final, `reel check`, and the clipped-last-word fix (widen the last keep, snap off)
  done automatically. No Claude call.
- Claude looks: "Design it with Claude" sends one ready-made request to headless Claude (`claude -p`, capcut skill,
  tools limited to Bash on the skills + ffmpeg, Read/Write/Edit/Glob/Grep/Skill, in the reel folder), streamed into
  the page with its cost; or "Copy request" for the one message to paste.
- The Studio inside the app at `/studio/<project>/` (back link + Validate). `reel studio` hands the reel to the app
  when the app holds port 8765. One render at a time across the app and its Studios.
- Validate: marks the reel final, keeps it in Final Reels, adds it to its look's `finals` in menu.json or saves a new
  recipe, rebuilds the Style Menu page and its claude.ai copy (`Style Menu/style-menu-web.html`), and sets
  `pending_web_publish` for the next Claude session to republish.
- Engine changes for it: review.py split into `make_studio()` (same Studio alone or in the app), review.html uses
  relative URLs, render.py and reel-style/menu.py read `REEL_FINALS` / `REEL_RECORDS` / `REEL_MENU` (test sandbox only).
- Tests: `tests/app_e2e.py` (10 scenarios in a sandbox, headless Chrome).
