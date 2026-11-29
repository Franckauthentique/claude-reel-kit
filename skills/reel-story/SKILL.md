---
name: reel-story
description: the creator's story skill for a recording, in French or English. It plans the story of what he filmed (the reason to keep watching in the first 3 seconds, three openings, open loops, a beat sheet where every element has a verb), checks the words he actually said (`story script`) and scores the story after the edit. Scripts written before filming go to the script3-0 skill (Script 3.0, his default since Nov 22 2026); §0 here is the older Kallaway method, kept for reference. Use when he says "what's my hook" (on a recording), "plan this reel", "is the story working", or before designing visuals for a new recording. Cutting and rendering are reel-editor's job.
---

# reel-story

The edit can't rescue a reel nobody has a reason to finish. This skill is the planning layer that runs
between transcription and design, and the scorecard after the render.
Command: `~/.claude/skills/reel-story/story` (written `story` below). Works on a `<video>_reel/` folder.

## The first gate (above everything else)
**In the first 3 seconds, is someone convinced they need to watch until the end?** Write down the specific
benefit, the question the viewer now holds, the evidence on screen by 3 s, and where the reel pays it off.
The first line names the plot (no opaque teaser), and a visual that confirms the topic is on screen in the
first second: show while you tell.
"That looked cool" is not a reason to stay. Never manufacture a claim, a failure or a number for a hook:
the promise has to be one this recording actually keeps. If the recording has no hook, say so: the fix is
re-recording the first line, not decorating it.

## 0. Write the script (before he films)
**Scripts are written with Script 3.0 now (Nov 22 2026):** `~/.claude/skills/script3-0/` is his default script writer
(it beat Script 2.0 3 out of 3 in his blind test). This section is the older Kallaway method, kept for reference and
for `story script` on a recording; use it to write only when he asks for it.
The method the creator studied from Kallaway: "How To Become A Master Storyteller" (11 min) and the full course
"How to Master Storytelling (Beginner to Advanced)" (67 min), both Oct 20 2026; notes in the vault:
`05 - Marketing/kallaway-storytelling.md`, sources in `reel-style/refs/kallaway-master-storyteller*`. It works in French and English; his content is often French, so
every rule below has its French form. Write in his voice, plain words, no em-dashes.

**Order of work: lens, then the two ends, then the middle.**
1. **Story lens (your angle).** A good topic isn't enough: dozens of people cover it. List the common lens
   (what everyone says), a less common one (a prediction, a consequence), and the rare one only he can take.
   His natural category of one: a French speaker building money from zero in the US, working nights.
   Pick the rarest lens the recording can honestly carry.
2. **Direction: write the last line first ("the last dab").** Decide where the viewer ends up and the last
   thing they hear: memorable enough that someone would share that line alone. In a looping reel the last line
   also sets up the first one on replay. Then write the first line, leave space, and fill the middle.
3. **The hook (first lines).** Order the facts **what + why first, then who + how, then when + where** ("lead
   with the cake, not the icing"): "Ta banque te vole 3 % par an. Un ex-banquier me l'a confirmé. C'était hier,
   à Houston." Never open on the scene ("Hier, j'étais à...", "Il y a un an...", "It was a cold night...").
   Every viewer has an invisible timer: if they don't know what's in it for them before it hits zero, they leave.
   The first line is as punchy and as indicative of the plot as possible: say what it's about
   ("Voici les 3 erreurs qui plombent ton score de crédit", "Ta banque te paye 1 %, l'inflation est à 3,7 %").
   Never an opaque teaser ("Attends de voir ça", "Tu vas pas croire", "Wait till you see this").
   **Show while you tell:** write the visual for the first second next to the line, `[montrer : ...]` /
   `[show: ...]`. Eyes read faster than ears hear; a visual hook beats a talking mouth with captions.
   **Build it as a triple hook** (Kallaway's "triple hook method", his call Oct 27 2026; notes in the vault's
   `05 - Marketing/kallaway-storytelling.md`), in 2 to 4 short lines:
   1. **Context, immediately:** line 1 names the topic, said, shown and written on screen (all three when you
      can). Pushing it even to the back half of the first sentence raises the skip rate.
   2. **Lean:** a reason to lean in, in one direction: a stat that backs the claim, a pain they have, a benefit
      they want, or something unexpected. Test: read the first one or two lines alone. Is the topic clear, and
      do you want more?
   3. **Contrarian snapback:** a "mais / sauf que" that pulls them the other way, still on topic and logical:
      « Tout le monde dit X. Mais X, c'est pas ce qui compte. Ce qui compte, c'est Y. »
   Name the method when there is one ("les 5 étapes", "la règle des 30 %"), so the viewer gets a thing to own.
   In the edit, each part gets its own visual, and the snapback is the biggest visual change of the opening.
4. **The dance (the middle).** Stories alternate context and conflict. Between beats use **BUT** (a complication)
   or **THEREFORE** (a consequence), never AND THEN (a pile of details). Conflicts open loops, context closes
   them. French: mais / sauf que / pourtant / en fait / et là / la vraie question (but-family);
   donc / du coup / résultat / c'est pour ça que / ça veut dire que (therefore-family);
   avoid chains of et / et puis / après / ensuite / en plus. Aim for 3+ turns in the first 30 s.
   Step-by-step reels (frameworks, listicles) move on numbered steps; put the turns inside each step.
5. **Rhythm.** One sentence per line in the script. Mix short punches, medium lines and, once the viewer is
   with you, one long building sentence. Three same-length lines in a row drone; the right edge of the script
   should look jagged. French runs long by habit (relative clauses, "qui... que..."): split them.
6. **Tone.** Talk WITH one friend, not AT an audience. Write it like a voice note to one person: **tu**,
   never vous (unless he decides a video is formal); no "les gars", "tout le monde", "you guys". Spoken
   French is fine ("c'est pas", "on"). On camera: picture one friend behind the lens.

7. **The addiction loop (run it on every story, on repeat).** Dopamine fires on prediction, not reward: a
   vending machine (same result every time) is boring, a slot machine (uncertain) is addictive. Each loop:
   - **Stakes:** a character to root for (him, a client, "toi") + something at risk (a consequence if it goes
     wrong) + urgency, the multiplier ("en 48 heures", "avant vendredi" beats "un jour"). Not life or death:
     personally relevant to the ideal viewer. Before the story starts the viewer must know who, what's at risk,
     and why now.
   - **Big question:** specific enough that the viewer can make a prediction. Vague teasers ("il s'est passé un
     truc de fou", "tout allait changer", "something crazy happened") give nothing to predict, so nothing to
     surprise. Tactic: right before an important reveal, stop, back up and give the context that lets them guess.
     Ask it out loud, or imply it with details. Load the biggest question early: the dopamine drips until it's answered.
   - **Head fake:** work out what a normal viewer predicts from what's been said, then reveal something that
     contrasts with it AND clicks as logical (the magician shows the empty hat first). A random surprise is cheap
     and only confuses.
   - **Re-hook:** the moment a loop closes is the danger zone. Open the next one in the same breath, no dead air.
     Connective phrases: "ce qui aurait été parfait, sauf que...", "mais le problème, c'est que...", "et c'est là
     que j'ai compris...", "et c'est exactement pour ça que..." / "which would have been great, except",
     "but here's the problem", "and that's when I realized", "which is exactly why".
   Test: tell the story flat (what happened, in order) then with the loop; if the loop version doesn't make you
   lean in, a step is missing.
8. **The dopamine ladder (check the whole reel climbs it).**
   1. *Stimulation* (first 1-2 s): color, motion, brightness, contrast that differ from the feed. Visual only;
      his own palette (his style packs) so the feed doesn't desensitize it.
   2. *Captivation*: a curiosity question pops in the viewer's head. Two tests: is it the most curiosity-inducing
      question about this topic? Does it map to what his viewer cares about (French speakers building money in
      the US)? Strongest triggers: a known thing vs an unknown one, or a premise they've never heard.
   3. *Anticipation*: give clear facts so they can guess the answer; the peak is just before the answer. Then
      answer, or head-fake away and reset. Confusing or stray facts kill it.
   4. *Validation*: close the loop with a non-obvious payoff. In education that is the actual tip, the number,
      the step. Never leave the main loop open (no cliffhanger as the ending).
   5. *Affection* (the messenger): vibe, posture, a real smile, and above all solving his viewer's problem.
   6. *Revelation*: across videos, he becomes the dependable source of non-obvious money help; that is the
      Pavlovian goal (his face alone triggers "this will help me"). Education gets there faster than entertainment.
9. **The 7 mistakes to check before filming.**
   1. A slow traditional arc. Modern arc: open at 70/100, spike to 90 early (first conflict or contrast), release,
      then peak again; in a reel the peaks come every 10 to 20 s.
   2. Jumbled W's (see 3: what + why first).
   3. No re-buy: after solving the first problem, open a new one ("mais même avec un bon taux, ton argent dort si
      tu ne fais pas ça"). Three or four closed loops make him feel like he solved four problems.
   4. No villain: hero vs nothing is flat. Name the antagonist: the bank paying 0,01 %, hidden fees, the credit
      card company, "le système". Frame "eux, ils font ça; toi, tu fais ça". Never defame a named person or
      company with a claim he can't back.
   5. Nothing to root for: build common ground so the viewer sees themself as the hero ("tu bosses, tu payes
      tout, et il te reste rien").
   6. No atomic shareability: the idea must fit in one passable line after one watch (Paul Revere: "the British are
      coming"). Simple words, simple idea, punchy sentences. For a complex point, say it twice: once like to a
      colleague, then again with a metaphor a kid would get.
   7. Not painting the picture: every point gets a visual; words alone cost comprehension.
10. **The buyer check (WavyWorld classroom, Oct 25 2026; notes in `05 - Marketing/wavyworld-classroom.md`).**
    Before writing, fill four lines:
    - **Pain:** the money problem his viewer has right now (a French speaker in the US).
    - **Baseline:** what they do about it today.
    - **His fix:** what he knows that is less obvious (better, faster or cheaper). No non-obvious fix = not a video yet.
    - **Walkaway step:** what they can do alone after watching.
    Then place the idea on a ring: core (credit and money for francophones in the US), inner (the same for any
    immigrant), outer (US personal finance in general), max (general money motivation: never). Aim for
    2 core, 2 inner, 1 outer a week. Last test: would one French speaker in the US send it to another?
    If not, sharpen the fix or the hook.
11. **Comprehension pass.** Read every line and ask whether it can be understood two ways ("l'IA pour les
    dauphins" vs "l'IA qui permet aux humains de parler aux dauphins"). Rewrite until each sentence has one
    meaning. Retention charts are comprehension charts.
12. **After the last line: the follow ask.** The last dab stays the last idea. Then, in under 2 s, ask for the
    follow, tied to the next episode when the reel is part of a series: « Abonne-toi, demain je te montre comment
    le négocier. » In a series, open with a callback to the previous episode when it helps (« La semaine dernière
    je t'ai montré... »). On a reel built to loop, put the ask in the caption instead.
13. **Two spare hooks for trial reels.** Under the script, write hooks B and C (same body, a different first line
    and first visual). He films them at the end of the session. The best one goes out as the main reel; the
    others go out as Instagram trial reels (shown only to non-followers, not on his grid).

**Script format** (one sentence per line, cues in brackets):
```
[montrer : son relevé, la ligne "intérêts 1 %"] Ta banque te paye 1 % pendant que l'inflation est à 3,7 %.
Donc chaque mois, ton argent perd de la valeur.
Sauf que personne te le dit.
...
C'est combien ton argent te paye pendant que tu dors.
```
**Check it** (on a draft, or later on the recording itself):
```
story script <script.txt> [--topic "..."] [--lang fr|en]    # hook, dance, rhythm, tone, ending
story script <_reel>                                          # the same checks on what he actually said (only the words the edl keeps, on the reel's clock, when there is an edl.json)
```
It reports opaque or long openers, a scene-setting open (jumbled W's), vague teasers anywhere, the stakes
signals (risk + urgency) in the first third, turns in the first 30 s, runs of beats with no turn, re-hook phrases
in the second half, sentence-length spread with a jagged-edge chart, crowd vs one-friend address, the last line
next to the first, a missing follow ask at the end, and the checklist only a human can answer (villain, root-for,
atomic line, ladder, buyer, ring, peer share, comprehension). These are diagnostics, not law: a long hold or an even run can be right; say why.

If the synced `short-video-script` skill is used for the package format (hooks, CTAs), this section still
governs how the script is written.

## 1. Plan
```
story plan "<_reel>"          # after reel transcribe; writes STORY.md + OPEN-LOOPS.json (never overwrites)
```
STORY.md opens with the facts (every line with source times, pace in words/s, pauses, hook candidates,
list markers, numbers, named things). Then fill its sections, in order:
1. **The promise**: benefit, question, evidence by 3 s, payoff time, CTA.
2. **Three openings**: the same true speech opened three different ways: problem first, result glimpse,
   recognition ("tu..."). Different first frames, not three fonts.
3. **Open loops** (also OPEN-LOOPS.json, output seconds): one main loop, at most one secondary open at once.
   Each has the question, the planted object (something visibly incomplete), setup, updates (the
   incompleteness shrinks), closure (before the CTA), and the spoken line that earns it. A thing that just
   reappears is a callback, not a closed loop. The CTA must never be the only answer.
4. **Beat sheet**: one row per beat: spoken anchor, on-screen idea, **a verb** (slams, cascades, counts up,
   melts in, docks, crosses out...), layout, callback. If you can't name the verb, the beat isn't designed.
   Each list item gets its own shot. Graphics show the example, the relationship or the consequence; the
   captions already carry the words, so don't make a third copy of the sentence as a headline.
5. **Cut notes**: retakes kept or cut (`reel mistakes` proposes them), repeats removed and why.

## 2. Compare openings
Write `<_reel>/openings.json`:
```json
{"variants": {"A": {"note": "problem first", "patch": {"beats": [...]}},
              "B": {"note": "result glimpse", "patch": {"keep": [[...]], "beats": [...]}}}}
```
`patch` replaces those edl keys for that variant only. Then:
```
story openings "<_reel>"      # renders the first 3.5 s of each (draft), plus openings/compare.jpg
```
Read compare.jpg (one row per variant, a frame every 0.5 s) and watch the clips. Judge: is the topic clear
at once, does it work muted, is there a reason to stay by 3 s, does it lead into the same speech? Record
the choice and the reason in STORY.md, then copy the winning patch into edl.json.

## 3. After the render: the scorecard
```
story check "<_reel>"         # reads render.json, edl.json, OPEN-LOOPS.json; writes story-check.json
```
- **Pacing**: first visual change (house 0.4-1.2 s, on the first charged word), average shot (house
  ~1.1-1.4 s), any stretch over ~2.8 s with nothing new.
- **Presence**: the speaker on screen (house ~45%) and the longest absence (house max ~3.5 s).
- **Loops**: planted, advanced, closed before the CTA; the opening has evidence by 3 s and a payoff.
These are diagnostics from measured top reels, not law. A long hold that is earned (a conviction beat, a
reveal landing) is right; say why in STORY.md. the creator's own numbers go in reel-editor's `taste.json`
under `"story"` (e.g. `"presence": [0.5, 0.85]`) and override the house ones.

## 4. Entertainment review
Watch the render start to finish once, as a viewer, and write `ENTERTAINMENT-REVIEW.md`: timestamps where
attention would drop, predictable runs (same mechanism twice in a row), unanswered promises, reading
overload. Fix the weakest sequence first. Say honestly what you could and couldn't perceive (frames and
signal analysis are not the same as watching with sound). Never invent retention numbers.

## Rules
Truth first: no fabricated results, numbers or failures. Name real things with real assets (or plain text).
No em-dashes on screen. The story serves what the creator actually said.
