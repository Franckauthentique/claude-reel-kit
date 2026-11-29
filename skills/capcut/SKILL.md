---
name: capcut
description: the creator's one-stop video editing kit, with Claude as his director - every edit uses his default style live-ui (dark UI mockups, real names and pages) unless he names another, and it sends the finished reel, running his four reel skills in order (reel-story, reel-editor, reel-style, reel-sound) plus local AI music generation (ACE-Step 1.5). Use when he says "capcut", "use capcut", "edit my video(s)", drops footage to be made into a reel, or asks for music, a beat, a sound bed, generated sound or musical inspiration for a video.
---

# capcut

> **Read first, every edit:** `~/.claude/skills/capcut/PLAYBOOK.md` (his one-page playbook merging capcut + reel-editor + the live-ui look, Oct 29 2026). Where this file and the playbook disagree, the playbook wins; detail lives here.

One entry point for editing the creator's videos. It does not replace the four reel skills: it runs them in
order, so every tool is on the bench for every edit, and it adds music generation on this Mac.
**At each stage, read that skill's SKILL.md in full before using it.** Those files are the source of truth
for how each stage works; this file only says when each one comes in. His standing taste lives in
`~/.claude/skills/reel-editor/taste.md` and outranks anything here.

The name is the creator's. The edit runs in the local reel pipeline, not inside the CapCut app.
CapCut.app is installed in /Applications if he wants to finish something by hand: the rendered
`<name>_reel.mp4` imports into it like any clip.

## The Reel app (his front door for every edit, Oct 21 2026)
One local app on his Mac, http://localhost:8765, opened by the **Reel App** icon (`~/Applications/Reel App.app`,
linked on the Desktop; he can drag it to the Dock). Server `~/.claude/skills/reel-editor/scripts/app.py`, page
`reel-editor/templates/app.html`, version log `reel-editor/CHANGELOG.md`. Command (written `app` below):
`~/.claude/skills/capcut/app open | start | stop | restart | status | install | log | test`.
The flow: **New reel** (drop, choose, paste a path, or a recent iMessage video; copied into Claude Records, transcribed; several clips at once = one reel from his takes, joined in name order)
→ **pick a look** from the Style Menu, read live from menu.json (or "Show me the storyboard") → **free look**: hook,
big words, Render (draft, final, `reel check`, a clipped last word fixed automatically), no Claude at all; **Claude
look**: "Design it with Claude" sends ONE request to headless `claude -p` (this skill, a short tool list, in the reel
folder), or "Copy request" gives him the message to paste → **the Studio** inside the app (`/studio/<project>/`)
→ **Validate** (final, Final Reels, the look's `finals` or a new recipe, menu page rebuilt).
What costs credits: only Claude looks (one request per reel) and the Studio's Ask Claude / make-a-sound boxes.
Transcribing, the storyboard, free looks, every render, the check, the Studio and Validate are free.

**Edit requests go through the app:**
- He asks for an edit in a look whose menu entry has `"claude": false` (a free recipe): tell him in one line to drop
  the clip in the Reel app and pick it (no credits). Do it yourself only if he insists.
- A request that starts "This request comes from the creator's Reel app": he already picked the look in the app. Skip the
  storyboard, ask nothing, run the edit to the end (draft, final, check), finish with the three-line summary. Don't
  open the Studio or send files: the app takes over.
- Anything you edit in a chat keeps its `<name>_reel` folder next to the video in Claude Records, so it shows in the
  app. `reel studio` opens the reel inside the app when the app is running.
- After he validates in the app, `menu.json` has `"pending_web_publish": true`: republish the claude.ai menu from
  `Claude Records/Style Menu/style-menu-web.html` (reel-style, "The style menu") and set it back to false.

### Adding a feature to the Reel app
Every new capcut / reel feature is wired into the app **in the same session** it is built, so he never has to ask.
- **Where:** server routes in `app.py` (`route_get`, `route_post`, `project_action`; jobs run in threads with
  `new_job` / `run_logged` and one render at a time via `take_render`); the page in `templates/app.html`
  (`drawProject`, `lookCard`, `makeCard`, `resultCard`, `showHelp`); Studio features stay in `review.py` /
  `review.html` (the app serves that Studio, so they show up there by themselves).
- **No app change needed** for new looks, recipes, taste or sounds: all read live. A new free recipe = a menu entry with
  `"claude": false` + `recipes/<id>.json` whose beats use `{hook}`-style fields and `<first word + 3.7>` times.
- **Version:** bump `VERSION` in app.py (1.0.0 → 1.1.0 for a feature, 1.0.1 for a fix) and add a line to
  `reel-editor/CHANGELOG.md`. Add or extend a scenario in `reel-editor/tests/app_e2e.py`.
- **Re-test:** `app test` (every scenario in a sandbox, about 20 min; `app test --only free,bad` for a quick pass;
  `--real-claude` runs the Claude path for real and costs credits). It must pass before you tell him it's done.
- **Ship:** `app restart` (or he clicks Restart on the bar the app shows when the version on disk changed).
  Icon broken or missing: `app install`.

## The bench
| stage | skill (read its SKILL.md) | command |
|---|---|---|
| script (before filming, FR/EN) | `~/.claude/skills/script3-0/` (Script 3.0, the default) | none |
| story of a recording: the hook, three openings, open loops, the beat sheet, the scorecard | `~/.claude/skills/reel-story/` | `story script`, `story` |
| cuts, captions, motion beats, render, self-check, studio, learning his taste | `~/.claude/skills/reel-editor/` | `reel` |
| the look: style packs, previews, new styles from a reference | `~/.claude/skills/reel-style/` | `style` |
| sound effects (kit + real CC0 recordings from Openverse, chosen with earshot), cues, music bed, loudness master | `~/.claude/skills/reel-sound/` (full SFX pass on motion films: `real-sfx`) | `sound`, `earshot`, `real-sfx` |
| original music, generated locally | this skill | `~/.claude/skills/capcut/music` (written `music` below and in the packs) |
| motion design rules for every graphic; ads, promos and logo animations made without his footage (brief → storyboard → 4K) | `~/.claude/skills/motion-design/` (rules: `references/style-rules.md`) | `node scripts/render.mjs`, `mix.py` |

## The director (every edit starts here)
the creator's call (Oct 19 2026): in capcut you are his director, editor, animator and song designer, and you send
a finished reel as the **first result**, every time. Then you work from his notes.
**Style: `live-ui` by default** (his call, Oct 28 2026, replacing "storyboard first"): every video he sends to
edit gets `live-ui` (`reel-style/styles/live-ui/style.md`) unless he names another style. No storyboard round for it.
The storyboard is still there when he asks to compare looks ("show me the storyboard"):
```
~/.claude/skills/capcut/storyboard <_reel> --hook "<the hook title>" [--emph <word>] [--styles windows,lab,...]
```
One image, one row per style, three frames each over his real footage. Writes `<_reel>/storyboard.jpg`.

1. **The style:** `live-ui`, unless he names one (a style he names always wins). The other packs (windows, lab,
   story, review, sky, night, franck...) and the pick rule in the vault note
   `~/.claude/skills/capcut/REEL-STYLES.md` are for when he asks for another look.
2. **Read that pack's `style.md` in full** (`~/.claude/skills/reel-style/styles/<pack>/`). It owns the
   layouts, captions, motion language, the Don't list and the pack's **Sound** section (the music brief).
3. **Generate the bed** from the pack's Sound section (`franck` has none: write a brief with reel-sound's
   mood rule). No asking: the bed goes in the first result every time (his call, Oct 19 2026). Start it in
   the background right away, since it takes ~5 min:
   `music gen "<the pack's brief>" --bpm <pack bpm> --duration 60 --out "<_reel>/music"`
   60 s covers most reels; reel-sound loops a shorter bed. **Never render while it runs**: 16 GB can't hold
   ACE-Step and the renderer at once. If it fails, render without a bed and say so in the one line.
4. **Edit and animate** in that pack (stages 4 to 7 below), put the bed in the edl at the pack's `level`,
   render the final, run every check.
5. **Send the first result** with one line on top:
   `Style: lab, because it teaches three steps. Cut 14 s of retakes and filler. Bed: dark sub-bass, 86 BPM,
   11 dB under you (seed 1879568916).`
   Then open the studio and work from his notes. "New beat" = same brief, new seed; "no music" = drop it.

New inspo he sends goes to reel-style (extract, then join an existing pack or become a new one, approved
by him), gets a row in the Reel Styles inspo log, and the pick rule is updated there if a new pack joins.

## Before filming: the script
**Script 3.0 writes every script (his call, Nov 22 2026, after it won his blind test 3 out of 3):** "write my script" /
"écris-moi un script" / hooks go to the `script3-0` skill (`~/.claude/skills/script3-0/SKILL.md`: read it and its
PRINCIPLES.md in full). No points and no rounds: the principles shape the writing silently. Script 2.0 writes only
when he names it, and "with both" runs the two blind. Script 2.0 keeps its place in edits (step 4 below).

## A full edit (footage in, reel out)
1. **Taste**: read reel-editor's `taste.md`.
2. **Transcribe**: `reel transcribe` (reel-editor §1).
3. **Direct**: write the hook; read the `live-ui` pack (or the one he named) and start the bed generating
   (the director, above).
4. **Story**: `story plan`, fill STORY.md; `story script <_reel>` for the dance, rhythm and last line of what he
   actually said; compare openings with `story openings` (reel-story §1-2). Then **Script 2.0** (`script2-0` skill):
   `script2 score <_reel>` on the cut (the SCRIPT side), use its cut moves (start on the plot line, cut the flat
   pre-conflict stretch, end on the last dab), and after the render score again for the EDIT side; play rounds until
   the EDIT score is 85+ and put the board in the delivery line (`Script 2.0: SCRIPT 71 · EDIT 90 UNSKIPPABLE`).
5. **Cut**: `reel mistakes`, then the keep list (reel-editor §2). Say what you cut and why.
6. **Animate**: set `"style"` in the edl and design the beats from the pack's recipes (reel-editor §3), following the
   **Motion design rules** (playbook): every scene transforms into the next, subject dead centre, always something moving,
   no direction reversals, fast then slow, text word by word with no bounces or scale pops; check stills of each transition.
7. **Sound** (last, once the picture is locked): `sound cues` for effects (reel-sound). Music bed: the generated take from stage 3 (wait for it
   to finish), or his own track when he gives one.
8. **Render and check** (fast path, Nov 2 2026): `reel precut <_reel>` in the background right after transcribing; lock the cut (whisper the joins from cut.mp4) before the first render; no drafts: render the final once, iterate with `reel-style/styles/live-ui/standard/preview.py` frames and `remix.py` for sound-only changes; then `reel check`, `story check`, `sound measure`.
   Fix until clean. This render is the first result: send it with the director's one line.
9. **Direct the rounds**: open `reel studio`; "apply my review notes" is reel-editor §7.
10. **Learn**: notes that are about him, not this reel, go into `taste.md` (reel-editor §8).
11. **Menu**: when he validates the reel, add it to its look in the style menu, or save it as a recipe if it's a
    new variation (reel-style, "The style menu"), then `style menu`. A new inspo video he sends goes in the same way.

Run only the stages the request needs. "Just add music" is stage 7. Feedback on a reel already made
starts at stage 9. "What's my hook?" is stage 4 alone. "Which style would this be?" is stage 3 alone.

## Music generation (ACE-Step 1.5)
Original music made on this Mac: free, nothing uploaded, MIT code and weights. Installed at
`~/ACE-Step-1.5`, models in its `checkpoints/` (2B turbo DiT + 1.7B planner LM, running on MPS + MLX).
```
music gen "calm lo-fi hip hop, warm piano, soft drums, background for a talking video" --duration 30
music gen "dark confident trap beat, 808s, sparse" --bpm 140 --key "F minor" --n 3
music gen "upbeat acoustic pop about saving money" --vocals --duration 60     # the model writes lyrics
music gen "..." --lyrics ~/lyrics.txt                                         # his lyrics, [Verse]/[Chorus]
music gen "..." --seed 1234                                                   # repeat a take exactly
```
Output: `~/Music/ACE-Step/<date>_<slug>/<slug>_<n>.wav` plus `prompt.json` (prompt, seeds, settings), or
`--out <folder>` (use the reel's `_reel/music/` folder when it is for a specific reel). Default is
instrumental, 30 s, 1 take. Trailing silence is trimmed automatically (the model often ends early, and
a silent tail would leave a hole every time reel-sound loops the bed), so a take can come out shorter.

**When:** automatically for every capcut first result (the director, step 3), and whenever he asks for
music, a beat, a bed, generated sound, or inspiration for a vibe. Say where the takes are and what each
was asked for, and let him listen. His ears are the gate: a
waveform proves length and level, not that it feels right.
**Into a reel:** the director's bed goes in without asking (reel-sound's rule, updated Oct 19 2026);
anything else he picks. In edl.json: `"music": {"file": "<path>/<slug>_1.wav", "level": -11, "duck": true}` and reel-sound handles
the level, loop, fades and ducking under his voice.
**Writing the prompt:** genre, mood, instruments, tempo, energy, and what it sits under ("background for a
talking video" keeps it out of the voice's way). Pick the mood the reel-sound way: darker and confident
for claims and news, lo-fi or chill groove for methods. Describe the sound, never "in the style of
<artist>" or a known song: the output has to be original.
**Not for sound effects.** Taps, clicks, whooshes and hits come from reel-sound's kit (sounds you could
touch). ACE-Step makes music.
**Speed:** the first call loads the models (see the timing line below). Memory is 16 GB shared with the
GPU, so close heavy apps if a long track (over ~3 min) fails.

Timing on his M4 (verified Oct 19 2026, 20 s instrumental, other apps open): models load in ~2.5 min,
the take generates in ~2 min, ~5 min per call in total. More takes in one call (`--n 2`+) is untested
on 16 GB: try it, and fall back to separate calls if it runs out of memory.
Memory fix baked into the command: ACE-Step loads the decoder twice on Macs (PyTorch fp32 + MLX);
`music gen` frees the unused PyTorch copy after the MLX conversion. Without that it ran out of memory,
and ACE-Step's own CPU offload thrashed swap for minutes per step. Don't switch either back on.

Update: `cd ~/ACE-Step-1.5 && git pull && uv sync`. Re-download models: `uv run acestep-download`.
Other things it can do (Gradio UI `uv run acestep` at localhost:7860): covers from a reference track,
repainting one section, stem separation, accompaniment under a vocal. Use those only when he asks.
