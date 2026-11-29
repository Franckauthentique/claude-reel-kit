---
name: reel-sound
description: Sound design and the final mix for the creator's reels - a sound-effect kit made locally plus real CC0 recordings fetched from Openverse and chosen by listening with earshot, cues placed on visible actions, an optional music bed ducked under his voice, and the loudness master measured on the delivered file. Use when he asks for sound effects, music, "make it sound better", "the music is too loud", or before delivering a reel. Rendering is reel-editor's job; this skill decides what is heard.
---

# reel-sound

Commands: `~/.claude/skills/reel-sound/sound` (written `sound` below). The mix itself runs inside every
`reel render` (voice + bed + cues, two-pass loudness), so sound is part of the edl, not a separate file.

## The palette (sound kit)
```
sound kit            # synthesizes reel-sound/sfx/*.wav locally (original, free, no downloads)
```
tap, tap2, click, click2, paper, whoosh, whoosh2, pop, ceramic, tone, stop, impact, typing (synth). All peak-normalized to
-6 dBFS, so a gain means the same on every file. The rule: sounds of things you could touch. Soft taps,
dry clicks, paper, air, one warm tone. **No laser zaps, no pitch-drop plops, no sci-fi chirps. Whooshes only for
movement** (a camera move, a slide); a cut or a shape turning into the next gets a pop, tick or soft hit (Motion design
rules, Nov 22 2026). No bells, hums or typing sounds except his signatures: the keyboard on the typed hook, the cash
register when he gains money, the notification tone. The cheat sheet (`reel vocab`) plays every sound so the creator can ask for one by name.

## Made-to-order sounds (synth)
```
sound synth recipes/typing.json        # recipe (JSON layers: noise/tones, envelopes, filters, repeats) -> sfx/<name>.wav
```
`scripts/synth.py` is a small local synthesizer (numpy, free, -6 dBFS like the kit). `typing` (a title typing
itself, ~10 keys/s, 1.25 s) is built this way from `recipes/typing.json`. In the Reel Studio's Sound tab the creator
types a description ("cash register", "coin drop"): Claude writes a recipe (`claude -p`, no tools), the synth
renders it to `sfx/custom/<name>.wav` (+ its recipe), and it joins his list for every reel. Cues on a custom
sound store its full path.
Volumes: each cue's `gain_db`, plus `"sfx_level"` in the edl (dB) to move all effects at once. A cue that plays
while he talks needs about -5 dB to be heard (the typing intro); cues in gaps sit at -12 to -16.

## Real recorded sounds (Openverse library, earshot, real-sfx; added Nov 1 2026)
the creator asked for these on every sound-effects job. Use them alongside the kit, not instead of its rules: sounds of
things you could touch, on visible actions, the voice always on top.
```
sound fetch "cash register" [--n 6] [--cat cash-register]   # CC0 recordings from openverse.org -> the library
sound fetch --starter                                        # refill the 20 starter folders (whoosh, click, keyboard, coin...)
earshot rank "a soft dry mouse click" ~/Music/SFX\ Library/openverse/click/*.wav   # pick by listening, not by name
earshot describe FILE  |  earshot find FILE "a single key press"  |  earshot realness FILE
real-sfx setup check  |  real-sfx build_index              # the real-sfx skill's scripts (ffmpeg-full on PATH)
```
- **Library:** `~/Music/SFX Library/openverse/<kind>/*.wav`, 48 kHz, peak -6 dBFS like the kit (so `gain_db` means the
  same). Each folder's `credits.json` holds title, creator, licence and source page. CC0 by default, no credit needed;
  `--license cc0,by` adds CC-BY, and any CC-BY sound used in a reel needs its credit line in the caption.
  Openverse's API is anonymous and slow at times (~60 s a search); the fetch retries by itself.
- **A real sound in a reel:** a cue's `file` takes a full path:
  `{"at": 11.10, "file": "~/Music/SFX Library/openverse/coin/coin_....wav", "gain_db": -13}`.
  The recordings don't all hit at 0: find the audible hit with `earshot find` or `earshot timeline` and offset `at`
  by it (align the hit, not the file start).
- **Choosing (Claude can't hear):** never pick from file names alone. `earshot rank` the candidates against a plain
  description, `earshot describe` the winner, and say what was measured, not "it sounds great". After the render,
  `earshot timeline <reel>.mp4 --video <reel>.mp4` checks sync to the picture and `earshot critique` gives fixes.
  the creator's ears are still the final gate. earshot is also an MCP server (`earshot`, user scope); its CLI loads the
  models on every call (~20-40 s), so for many calls use the MCP tools or one Python script (`from earshot import api`).
- **earshot's code-made bank** (`earshot sfx list`, `earshot sfx render ID -o x.wav`): 252 sounds rendered in code,
  no models needed. Use it when the library has nothing fitting.
- **Full SFX pass on a motion render** (a HyperFrames/viral-cut film, a screen recording, a video with no voice): the
  `real-sfx` skill (`~/.claude/skills/real-sfx/SKILL.md`, read it in full, run its scripts with `real-sfx <script>`),
  library = the Openverse folder, plus its uisfx UI pack. For a talking-head reel keep this skill's cue rules and edl,
  and borrow the sounds only. `real-sound` (from earshot) is the long-form version for films: sourcing, music edit,
  mastering, credits.

## Cues: sound follows something you can see
```
sound cues "<_reel>"           # proposes cues from the edl's beats; --write puts them in edl.json
```
Rules it follows (and you keep when editing by hand). **Sound goes on last**, once the picture is locked (a changed
picture moves every beat), and cues come from the edit's own beat times (the beats' `data-at` / edl times), never placed
by ear alone (Motion design rules, Nov 22 2026):
- A cue lands on a **visible action**: a card arriving, a ticket sliding, a punch word landing, a pill
  appearing, a loss or an X, the payoff. Not on every cut. Let some layout changes pass in silence.
- Align the **audible hit**, not the file start (the kit files hit at 0). Within 2 frames of the landing.
- Vary repeats (tap / tap2, click / click2, pop / ceramic, and pitch / level) so a list doesn't sound like a drum loop;
  never one sample repeated identically.
- Score anticipation, contact and release separately; leave conviction beats quiet.
- `impact` once per reel, on the payoff; in a looped story the payoff is the head fake (the reveal that breaks the
  prediction), the biggest dopamine spike, so that's where it goes.
- Re-hooks get a short lift (`whoosh2` or `tone`) right where the new question opens, so the ear hears the next loop
  start; nothing in between loops (the dead air is the danger zone).

In edl.json:
```json
"sfx": [{"at": 11.10, "file": "tap", "gain_db": -13}, {"out": 3.2, "file": "whoosh", "gain_db": -16}]
```
`at` = source seconds (survives re-cuts, like beats); `out` = reel seconds. `file` = a kit name or a path.
Start around -12 to -18 dB; the voice always stays dominant.

## Music bed (a generated bed by default in capcut, or the creator's own licensed track)
```json
"music": {"file": "~/Music/bed.mp3", "level": -11, "duck": true}
```
- `level` = how far the bed sits under the voice (house 9-14 dB, ~11 typical). The renderer measures the
  voice and the track and sets the gain to hit it, loops the bed, fades it in and out, and ducks it a
  further few dB while he talks (sidechain), recovering in the gaps.
- Pick by mood: a darker, confident beat for claims and news; lo-fi or chill groove for methods.
- **Pauses and cuts in the bed** (`music.drops`, source seconds): `{"start", "end", "mode": "pause"}` stops the beat
  and picks it up where it left off (land a reveal or a key line in silence); `"mute"` (a cut) silences it but keeps
  time. `music.start` / `music.end` bound the bed, `music.offset` starts the track later. Use one or two pauses per
  reel, on the moments that matter most (the reveal, the question before the CTA), never on every beat.
- In the Reel Studio's **Sound** tab the creator swaps, levels, drops, uploads or generates the bed himself and hears it
  live under his voice before saving (reel-editor §7).
- "The music is too loud": lower `level` (e.g. -11 to -14) and re-render. Lowering the master is not a fix;
  the bed-to-voice gap is what matters.
- **Generated beds go in automatically** (his call, Oct 19 2026): in a capcut first result, the style's bed is
  generated locally with ACE-Step (`~/.claude/skills/capcut/music gen`, the brief in the pack's Sound section)
  and placed in the edl without asking. He swaps or drops it in his notes. Paid sound generation (any
  online service that costs money) still needs his explicit yes for that specific call.

## The master (every render)
Voice + bed + cues are normalized in two passes (measure, then linear) to **-14 LUFS**, with a limiter at
**-1.5 dBTP**, then measured again on the encoded file (render.json `audio`). Joins between kept ranges are
equal-power crossfades into the room's own tone, never digital silence.
```
sound measure "<_reel>"        # delivered loudness, true peak, and the real bed-to-voice gap
```
Never fade the last spoken word. If a check can only analyse the signal (levels, timing), say so: a
waveform proves timing and level, not that the music feels right. the creator's ears are the final gate.
