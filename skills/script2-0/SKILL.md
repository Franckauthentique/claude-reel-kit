---
name: script2-0
description: Script 2.0, Kallaway's "How to Master Storytelling" rules (the 13 steps, the checklist and the 7 mistakes in RULES.md) played as a points game, scored /100 with levels (Skippable → Scrollable → Watchable → Unskippable → Kallaway tier). Since Nov 22 2026 Script 3.0 (script3-0) is his default script writer; this one writes only when he names it. Use when he says "script2.0", "script 2.0", "score my script", "is this unskippable", "play the game", and in every capcut / reel-editor edit to score the recording and the cut (the EDIT board) before sending.
---

# Script 2.0: the unskippable game

**Since Nov 22 2026, Script 3.0 writes his scripts** (`~/.claude/skills/script3-0/`: he picked it 3 out of 3 blind).
This game writes only when he asks for Script 2.0 by name, and keeps its job in edits: the SCRIPT and EDIT boards on a
recording, and the board in each reel's delivery line.

The rules are his file `RULES.md` (this folder; copy of `~/Documents/kallaway-unskippable-scripts.md`). Read it in full
the first time in a session. This skill turns it into a game so every script and every edit follows as many rules as
possible, and so he can see how close each one is.

Command (written `script2` below): `~/.claude/skills/script2-0/script2`
```
script2 score <script.txt>            # a written script (before filming): the SCRIPT score
script2 score <video>_reel/           # a recording: the SCRIPT score of what he said, + the EDIT score once rendered
          [--topic "carte de crédit minimum"] [--judge file.json] [--lang fr|en] [--hook identity]
```
The engine under it is reel-story's checker (`story script`): same French and English word lists for turns, teasers,
stakes, re-hooks, rhythm and tone. Results go to `<_reel>/script2-score.json` (or `<script>.score.json`).

## The board

**SCRIPT /100** (the words):
| section | pts | how it's scored |
|---|---|---|
| A. Lens & idea | 10 | JUDGE: rarest lens he can own (4), atomic one-line idea (3), solves a real non-obvious problem (3) |
| B. Hook | 20 | AUTO: plot in line 1, no teaser (5) · what + why first (4) · 14 words or fewer (3) · visual hook in the first second (4); JUDGE: a big relevant question by 3 s (4) |
| C. Stakes | 10 | JUDGE: who to root for (3); AUTO: risk in the first third (4), urgency (3) |
| D. The dance | 15 | AUTO: 3+ but / therefore turns in 30 s (6), turns beat and-then (4), no 4-beat run without a turn (5) |
| E. Addiction loop | 15 | JUDGE: predict → head fake that clicks (5), biggest question early (5); AUTO: a re-hook in the 2nd half (5) |
| F. Arc & characters | 10 | JUDGE: starts at 70, peaks several times (4), a villain (3), the viewer as hero (3) |
| G. Rhythm & tone | 10 | AUTO: jagged lengths (4), no flat triples (2), one friend not a crowd (2); JUDGE: hard point said twice (2) |
| H. Ending | 5 | JUDGE: the last dab: shareable alone, hands back to the first line |
| P. Paint the picture | 5 | AUTO: a [visual] cue on 80%+ of lines (script) / graphics coverage (recording) |

**EDIT /100** (the reel on screen, from Part 2 of RULES.md: how his own video proves the rules):
| section | pts | how it's scored |
|---|---|---|
| 1. Stimulation | 15 | AUTO: a visual change by 1.0 s, the opener carries a graphic (eyes before ears, ~200 ms) |
| 2. Promise by 3 s | 10 | JUDGE: muted, the topic and the payoff are clear by 3 s (he opens high with a clear promise) |
| 3. Cadence | 20 | AUTO: average shot ≤ 1.5 s (10), no stretch over 3 s with nothing new (10) ("a reel needs it every 1-3 s") |
| 4. Paint the picture | 15 | AUTO: graphics on screen for 50%+ of the reel |
| 5. Re-hooks | 10 | AUTO: every turn line (mais, sauf que, le piège...) gets a visual reset within 0.6 s: the baton passes while both runners move |
| 6. Intensity | 10 | AUTO: a peak (hit sound, accent word) at least every 15 s (the multi-peak arc, on screen) |
| 7. Show, don't repeat | 10 | JUDGE: visuals show the example or the consequence, never the caption again |
| 8. Theory, example, tactic | 5 | AUTO: a real example on screen (a page, a statement, a screenshot, a clip) |
| 9. People stay for people | 5 | AUTO: he is on screen 40-85% of the reel |

**Levels:** 0-59 SKIPPABLE · 60-74 SCROLLABLE · 75-84 WATCHABLE · **85-94 UNSKIPPABLE (the target)** · 95+ KALLAWAY TIER.

## Hooks: always offer options, and the identity hook when it wins (his call, Nov 17 2026)
**Default form = Script 2.0's plot-first hook** (RULES.md step 5): the plot in line 1, what + why first, 14 words or fewer,
a visual by the first second. Every script still follows all of Script 2.0.

**The identity hook (optional, not every time).** It touches who the viewer is or wants to be: a label they recognise
in themself, or the person they want to become. It comes from his first scripting skills: short-video-script's
relatability hook ("If you've ever [struggle], this is for you") and marketing-advisor's Identity Hook / identity gap
(current identity they fear → the identity they want).
French shapes:
- the label they live in: « Si tu payes juste le minimum, t'es exactement le client que ta banque préfère. »
- the person they want to be: « Les immigrants qui bâtissent leur crédit vite font tous ce truc. »
- their own words about themselves: « T'as l'impression d'être nul avec l'argent ? C'est pas toi, c'est ton relevé. »
**Use it only when it would beat the plot-first hook**, typically when the topic is a habit people build an image
around (paying the minimum, cashing out the 401k, "I'm bad with money", new in the US, first card) and the identity line
is what makes the viewer feel "that's me". Skip it when a plain fact or number is the stronger stop.
**Rules for it:**
- It still has to name the plot: line 1 is the identity line, line 2 states the plot (what + why). The scorer then judges
  plot-first and punchy over lines 1 + 2 together (`--hook identity`, or `"hook_form": "identity"` in the judge file).
- It attacks the habit or the label, never the person: no insults, no shame about poverty, origin or family. Warmth
  stays (RULES.md levels 5-6): the viewer must feel seen, then helped, never mocked.
- True: never put a label on the viewer that the video can't back ("le client que ta banque préfère" is backed by the
  interest she earns on a minimum-only balance).

**Hook options, every time he scripts:** offer 4-5 hooks for the same video, each a different form (plot-first fact,
question, bold claim, relatable / identity when it fits, result glimpse), each with its B. Hook score from
`script2 score` (one line per hook in a scratch file is enough) and a one-line why. Recommend one, and say plainly when
the identity hook is the pick and why it beats the plot-first one.
**Learn from his picks:** before offering, read the hook log in the vault, (the creator's notes) - Marketing/Hook
Bank.md`, and lean toward the forms and words he keeps choosing. When he picks (or rejects) a hook, append a row there
the same turn: date, topic, the form, the exact line, picked / passed, and his reason if he gives one. When a pattern
shows up (three picks the same way), write it as a rule at the top of that note.

## How to play (every time)
1. **Score.** Run `script2 score`. For every JUDGE item, write `script2.json` (in the _reel, or `<script>.script2.json`):
   `{"lens": [3, "rare: a French speaker building credit from zero in the US"], "villain": [0, "no antagonist named"], ...}`.
   Each judgement needs its evidence: a quote from the script or the second it happens. Be a strict referee: full points
   only when a cold viewer would clearly get it. When unsure, give half.
2. **Round 1 moves.** Take the BEST NEXT MOVES the scoreboard prints (most points first) and make the top three.
3. **Score again.** Repeat until both scores are 85+, or until the only points left need things you can't honestly add.
   Minimum two rounds. Never stop on a score you haven't re-measured.
4. **Show the board** to the creator in one compact block: `SCRIPT 88/100 UNSKIPPABLE · EDIT 91/100 UNSKIPPABLE`, the
   round-by-round gain (`62 → 79 → 88`), and the points left on the table with why.

**House rules (they beat points):**
- Truth first: never invent a fact, a number, a villain claim or a story to win points. A villain must be something he
  can back (fees, the bank's rate, "le système"), never a named person or company accused without proof.
- His words are his: on a recording, points that need new words go into "for the next video" notes, not into the captions.
- His taste rules still hold: no echo titles, no caption pool or band, no em-dashes on screen, every word checked by ear.
- Games are scored, not gamed: don't pile up "mais" or cues just to tick a box. If a move makes the reel worse, skip it
  and say so.

## Writing a script (before filming): moves that earn points
Follow RULES.md Part 3 in order (lens → last line first → atomic → stakes → hook → dance → loops → arc → villain →
rhythm → tone → visuals), in French with **tu**, one sentence per line, a `[montrer : ...]` cue next to every line.
Fastest points: a first line under 14 words that names the plot (+3/+5); a risk word and a ticking clock in the first
third ("chaque mois", "avant l'hiver") (+7); "mais / sauf que / donc" between beats, three in the first 30 s (+6);
a "le piège, c'est que..." re-hook after the halfway point (+5); a [visual] on every line (+5).
Deliver the script with its board and the "only a human can judge" answers written next to it.

## Editing a recording (capcut / reel-editor): moves that earn points
Run `script2 score <_reel>` twice: after the cut (SCRIPT side: what his words earn), and after the render (EDIT side).
The cut can raise the SCRIPT score without changing a word:
- **Hook:** start on the line that names the plot; cut a slow or scene-setting opener (what + why first, +4 to +8).
- **Dance:** cut "et puis / après / en plus" filler and repeats so turns land closer together (more turns in 30 s).
- **Arc:** cut the flat stretch before the first conflict so it spikes early ("start at 70").
- **Ending:** end on his strongest line (the last dab), then the sign-off.
The edit earns the EDIT score:
- **Stimulation:** the hook graphic (his words built big, the named thing on screen, an object flying in behind him) changes
  by 1.0 s; colour, motion and contrast that differ from the feed.
- **Cadence:** a new visual every 1-3 s; a reveal on each charged word; no 3 s stretch with nothing new.
- **Re-hooks:** each "mais / sauf que / le piège / en réalité" gets a visual reset (a new card, a strike, a stamp, a swap).
- **Peaks:** an accent word or a hit sound every 10-15 s.
- **Theory → example → tactic:** show the real example (his statement, the official page, the real app) before the tactic.
- **Flat vs loop:** when he contrasts two versions (minimum vs more, variable vs fixed), show both side by side so the
  viewer feels the difference.
- **Named frameworks:** when he names a method, give it an ownable on-screen name (only his words, never an echo of the caption).
In the delivery line of every reel, add the board: `Script 2.0: SCRIPT 71 (his words) · EDIT 92 UNSKIPPABLE`, and in
the closing message one line of "for the next video" moves that only re-filming can earn.

## Files
- `RULES.md`: his rules (the source of truth for this game).
- `score.py`: the scorer (AUTO points, reads the JUDGE file, writes the score JSON, prints the board and the best moves).
- `script2`: the launcher (uses reel-editor's Python).
- `examples/`: a played game (minimum payment, Nov 17 2026): round 1 scored 52 SKIPPABLE (even sentence lengths, nothing
  judged), round 2 scored 93 UNSKIPPABLE (jagged rhythm, 'presque le double' kept true to $3,284 / $1,784, the bank as a
  backed villain, a last dab that hands back to line 2). Its judge file shows the evidence style.
