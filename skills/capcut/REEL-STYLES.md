---
status: active
project: financial-literacy
type: reference
---
# Reel Styles

The one-page rules for every edit (flow, live-ui, facts, sound) are in Video Editing Playbook.

The editing styles for my reels, built from creators whose editing I like, and the rule for which style a video gets. When I send footage to edit, the capcut kit (`~/.claude/skills/capcut`) asks me which style I want, with its recommendation (my call, Oct 20 2026: "ask me every time"), renders it as the first result, and we work from there. It is step 3 of Batch-Film and Post Content.

**The visual menu:** online at (the creator's claude.ai artifact, if any) (private, works on my phone, stills only), and on the Mac at `~/Documents/Claude Records/Style Menu/index.html` (plays the reels). In any session, say "open my style menu". It shows every look with its inspo videos and the reels I validated in it (registry: `~/.claude/skills/reel-style/menu.json`). Tap "Use this" and paste "Edit this in <id>" with a clip. New inspo videos join it, and a validated reel in a new look joins it as a recipe The same menu is step 2 of the Reel App.

## The pick rule
**Every video I send gets `live-ui`.** On Nov 1 2026 I cleared the menu to make room for new styles: live-ui is the only look left. When a new style joins the menu, the rule for choosing between them goes here.
- **A ranking reel (top 3, top 5, a tier list) → `tier-board`** (approved Nov 5 2026), or when I name it. Everything else stays live-ui.

## Named facts on screen (my rule, Oct 28 2026)
Whenever I name something checkable online (a card, a bank, a broker, a website, a rate, a fee):
- **Name it on screen** with its real name, never a generic stand-in. If I don't say the name out loud and it can't be read in the footage, Claude asks me which one; it never guesses.
- **Use the real thing:** the real card images and logos (from the issuer's own site, saved in the reel's `assets/` folder), and a page of the real info (the issuer's page, the actual earning rates or terms) animated in a window of the style, with the real URL in the bar. Read the page the day of the edit and quote it as written.
- My own B-roll goes in when I send it; on top of that, Claude adds animations and motion graphics wherever they help, built with HeyGen, Remotion or its own HTML, inspired by the reels I send.
- **Official logos:** anything I mention that has an official logo (a bank, an app, Google, a broker) gets that logo on screen.
- **My questions get typed into Google:** when I state a question as what people ask me or wonder (not a rhetorical hook), it is typed live into a Google search window (the official logo, light mode now and then so it isn't monotone), the typed text being my actual question, with Google's real suggestions only.
- **A motion graphics library:** I'll keep one for Claude to draw from when it helps (path to come).
- If the page contradicts what I say, Claude flags it to me before posting (it doesn't change my words or hide it).

## The styles
| style | from | what it looks like | use it for |
|---|---|---|---|
| **live-ui** (my default) | Liam Johnston (Oobit ad, Oct 28) | Charcoal with film grain; clean dark UI mockups (browser windows with the real URL, iPhone screens, checkouts) acted out by cursors with name tags; small white mono captions (JetBrains Mono), no shadow, no highlight. Two formats alternate: **A** graphic on top, caption under it, me full width below, my footage fading in at its top edge only; **B** a big rounded box at the bottom with a clean edge, my head breaking out above it into the graphic (my cutout is drawn over the graphics, so titles can sit behind me). Short me-only breathers, graphic-only for the proof moments, the ending loops to the opening graphic | showing how a product, card or app works; anything with named, checkable facts |
| **tier-board** | QOVES (tier list reel, Nov 5) | Me cut out on one flat dusty-blue ground (#a3b9be); a calm pastel board on the left (rose to lime rank badges, frosted lanes) that fills as I name things; the #1 kept as a breathing "?" until the reveal; each contender on a paper tile with a measuring callout and its real line (a ceiling, a fee, a rate, with the source); a cursor drags it into its row and the lane flashes; a slider wipe to the next one; the #1 stamps in, the rest dims; the full board centred at the end without me. My mono captions, the emphasis word in serif italic, no music | ranking reels: top 3, top 5, S to D tier lists of real named things |

Packs live in `~/.claude/skills/reel-style/styles/<name>/` (style.md = the full rules, preview.jpg = the approval sheet). The references are saved in `~/.claude/skills/reel-style/refs/` (video, frames, transcript per reel).

## What I measured on the references (Oct 19 2026)
| | Kallaway (4) | Ajené (3) |
|---|---|---|
| pace | 3.7 to 4.0 words/s | 3.5 to 4.3 words/s |
| pauses | none (every pause cut) | none |
| hard cut | every 3.7 to 5 s, graphics change every 1 to 2 s inside | every ~3 s |
| captions | 1 word at a time, white, at the seam | 1 to 3 words, white, one accent colour |
| sound | steady bass-heavy bed, ~86 BPM (estimated), 10 to 13 dB under the voice | voice-first, little or no bass, light bed |
| loudness | -14 LUFS | -14 LUFS |
| CTA | "Comment WORD" + the free thing | follow / a question to the viewer |

Sound figures come from signal analysis (levels, bass, beat periodicity), not from listening.

## How the references are written (structure)
- **Kallaway:** a bold promise plus a named framework in the first 6 seconds, numbered steps (each = a title, a metaphor object, one example), a contrast moment, a recap of the whole map, then "Comment WORD".
- **Ajené story:** the "since then" promise, chronological beats each with proof (age, date, place, number), the low point, the turn, the proof of the turn, a warm sign-off.
- **Ajené review:** the claim and time in use, why I got it, what went wrong, what works, a verdict on a scale, where it fits and where it doesn't, a question to the viewer.

## Storytelling method
Kallaway's techniques (the dance, rhythm, tone, direction, story lens, visual hook, the loops) live in kallaway-storytelling.

## Notes on my footage
- My framing is a low-angle phone shot with my face in the lower half and the ceiling light above. All three styles keep the top of the frame for graphics, so it works, but the references are shot at eye level with lighting in front. Camera at eye level and a light in front of me will lift every style more than any edit can.
- Text over the top of my frame needs a dark surface behind it (the ceiling light); the review hook has one built in.

## Status
- **live-ui: my default UI format, locked Oct 30 2026 on v8** ("4 meilleures cartes de crédit": "perfect, this is it"). All its rules are in one file, `~/.claude/skills/reel-style/styles/live-ui/style.md`; every edit starts from `standard/build_v8.py`.
- **Nov 1 2026:** removed every other look from the style menu (windows, typed hook + captions, night, sky, sky glow, lab, lab V2, story, review, house style, and the library looks aurora-glass, collage, editorial-paper, flat-vector, isometric), to make room for new styles. Their packs went to the macOS Trash (`reel-style-<name>`); reels already made in them stay in Final Reels but can no longer be re-rendered.
- live-ui history: built and approved Oct 28 2026 on v6 (Amex Gold / Platinum), three rounds: the reference's two formats, then real cards and pages, then a white cursor that lands on its targets, a one-knob iOS toggle and my question typed in Google. **My default style.** Pack: `~/.claude/skills/reel-style/styles/live-ui/` (the exact grade of my footage is written there; keep it).
- Video b-roll inside beats (my phone clips) is not supported by the engine yet: stills only for now.

- **Nov 3 2026: Studio glow (Sky Tan)**, my second style, approved Nov 3 2026: my own footage colour (no grade, no tint) under its neutral black vignette overlay, accent khaki (my colour; Sky uses lime green). Breakdown of his whole look (footage, grade, rhythm, captions, type, colour, 21 graphic components, motion, sound, scripts, covers): `~/.claude/skills/reel-style/refs/skytan-library/ANALYSIS.md`, frames of every component in the same folder. Pack: `~/.claude/skills/reel-style/styles/studio-glow/`.
- **Nov 5 2026: Tier board (QOVES)**, my third style, approved Nov 5 2026 from its preview sheet (not yet used on a real reel). For ranking reels. Every beat with me needs my cutout (`reel precut`) on the flat ground; the reference has no music and no UI sounds, so it stays voice-first. Breakdown and rules: `~/.claude/skills/reel-style/styles/tier-board/style.md`; reference frames in `refs/qoves-DfTeuSYK23y/`.

## Inspo log
All from Instagram. New inspo gets a row here and either joins a style or becomes a new one.

| date | creator | reel | style |
|---|---|---|---|
| 2026-11-05 | QOVES | [Tier list (facial hair)](https://www.instagram.com/reel/DfTeuSYK23y/) | tier-board (approved) |
| 2026-11-03 | Sky Tan | [his whole profile: 12 latest posts + 7 earlier reels](https://www.instagram.com/realskytan/) | studio-glow (approved) |
| 2026-10-19 | Kallaway | [Dopamine loop](https://www.instagram.com/reel/DaiCxAkOpNb/) | lab |
| 2026-10-19 | Kallaway | [Claude /analyze](https://www.instagram.com/reel/DZU1D_8OI62/) | lab (paper) |
| 2026-10-19 | Kallaway | [Modern story arc](https://www.instagram.com/reel/DY2BBsIuFcC/) | lab |
| 2026-10-19 | Kallaway | [Triple loop](https://www.instagram.com/reel/DeaG6ajs8Mf/) | lab |
| 2026-10-19 | Ajené Pinnock | [Reintroduce myself](https://www.instagram.com/reel/DTL5xzJjHF1/) | story |
| 2026-10-19 | Ajené Pinnock | [Robot vacuum, 1 year](https://www.instagram.com/reel/DecgtVVIFDW/) | review |
| 2026-10-19 | Ajené Pinnock | [Software gem ep. 2](https://www.instagram.com/reel/DepMD_EILin/) | review |
| 2026-10-20 | (floating-windows creator) | [Claude editing workflow](https://www.instagram.com/reel/DehTCEzo3RV/) | windows (new) |
| 2026-10-28 | Liam Johnston | [Oobit: AI pays for you](https://www.instagram.com/reel/De_62UdG5x8/) | live-ui (new) |
