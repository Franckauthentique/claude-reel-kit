# Text animation + sound pairings

A text animation lands harder when a sound hits on the exact frame it lands. Pick the pairing from what the text does.
Source: @viewcci reel (Instagram DexrhhquL1J, saved Oct 25 2026 in reel-style/refs/viewcci-sfx-pairings/).
His own pack of these four sounds is sent to people who comment "SFX" on that reel; we use the closest sounds in our kit.

## Built pieces (shared, in reel-editor's stage: any style can use them)
Wrap the word in `.kin` and give it `data-at="<source time of the word>"`. `sound cues <reel> --write` adds the paired
sound at the right time on its own. Tested Oct 25 2026 (Claude Records/kanim_test_20261025_reel).

| Class | What you see | Sound (sfx/custom/) | Cue time |
| --- | --- | --- | --- |
| `k-cycle` | hidden until its word, then swaps font 5 times (Didot, Courier, Futura, Impact, Georgia, 0.12 s each), settles in its own font at 0.6 s | font-cycle-clicks (6 clicks, 0.12 s apart) | the word, -14 dB |
| `k-flash` | dim grey, then flashes bright white with a glow at 0.35 s, keeps a soft glow | camera-flash (peak 0.21 s) | word + 0.14 s, -12 dB |
| `k-blur` | slides in from the left with a blur trail, reads as landed at ~0.17 s | fast-whoosh (peak 0.24 s) | word - 0.07 s, -14 dB |
| (typed title, windows pack) | types in with a cursor | typing (kit) or typing-keyboard | from the first letter, -5 dB under his voice |

Use sparingly (the creator approved them Oct 25 2026: "dont use it all the time"): at most ONE of these per reel, only on the
word that carries the point (a hook word, an option, a verdict, a myth's « FAUX »). Most reels need none; never on every line.
- Night steps, Moody yellow, Moody glow: blur slide for a title or an option, flash for a big number or a verdict.
- Font cycle: a hook word or a myth reveal, once per reel at most.

## Where each Mr.Biss sound peaks (place the peak on the landing: `at` = landing time - peak)
Measured Oct 25 2026 (onset = 30% of the peak level).
- One-shots: camera-click onset 0.38 / peak 0.64, camera-flash 0.15 / 0.21, fast-whoosh 0.15 / 0.24,
  cinematic-whoosh 0.26 / 0.45, counter 0.01 / 0.44, bicycle-chain 0 / 0.50, riser 1.30 / 1.79 (rest is tail),
  shine 0.94 / 1.31, text-click-1/2/3, typewriter, nextel-chirp, night-vision, font-cycle-clicks: at 0.
- Beds (start them on the first action, trim with the cue): typing-keyboard (22.9 s), clock-ticking (10 s),
  digital-text (8.7 s, loudest at 7.25), 8bit-talk (3.7 s).
