# Instructions for Claude: install and set up the Reel Kit

You were given this repository's link by someone who wants to edit videos with Claude the way its author does.
Follow these steps in order. Talk to them in plain words, one step at a time, and say what each step is for.

## 0. Check the machine
- **Windows?** Read `WINDOWS.md` first, then follow the same steps with `install.ps1` / `doctor.ps1`
  (`powershell -ExecutionPolicy Bypass -File ...`, options `-NoMusic`, `-NoEarshot`, `-SkillsOnly`) instead of the `.sh`
  scripts. Homebrew and xcode-select don't apply; winget and Git for Windows must be present. Without an NVIDIA GPU,
  recommend `-NoMusic`.
- **Mac:** macOS on Apple Silicon (M1 or newer), 16 GB of memory or more, about 25 GB free disk. On an Intel Mac or less
  memory, everything except the local music works; say so and plan to install with `--no-music`.
- Claude Code (CLI or the desktop app's Code tab). The skills live in `~/.claude/skills/`.

## 1. Get the files
```bash
git clone <this repository's URL> ~/claude-reel-kit
```
Read `README.md`, then read `install.sh` (`install.ps1` on Windows) in full before running it, and tell them in two lines what it will
install and download (Homebrew packages, a Python environment, a 1.6 GB speech model, optionally ACE-Step ~10 GB
and earshot ~2 GB).

## 2. Install
- If Homebrew is missing, they must install it themselves (it asks for their Mac password). Give them the one
  command from https://brew.sh and wait.
- If `xcode-select -p` fails, ask them to run `xcode-select --install` and wait.
- Then run `~/claude-reel-kit/install.sh` (add `--no-music` / `--no-earshot` if they chose to skip those). It takes
  10 to 30 minutes, mostly downloads: run it in the background and report progress.
- Run `~/claude-reel-kit/doctor.sh`. Fix every `MISS` line before going on. `opt` lines are optional.
- If earshot was installed, tell them to restart Claude Code so its tools load.

## 3. Make it theirs
The skills were written for their author and refer to "the creator". Ask, in one short message:
1. Their first name, and how they want to be referred to (he / she / they).
2. The language(s) they film in, and their niche (what their videos are about).
3. Whether they already have a look they like (send a reel or an Instagram link) or want to start from the
   included `live-ui` style.

Then:
- In `~/.claude/skills/*/SKILL.md`, `capcut/PLAYBOOK.md`, `capcut/REEL-STYLES.md` and `reel-editor/taste.md`, replace
  "the creator" with their name and fix pronouns to match their answer. Keep every rule; only the person changes.
- `reel-editor/taste.md` is the author's editing taste. Keep it as the starting point, and tell them it learns
  from their notes as they go (reel-editor §8).
- Rebuild the style previews over a frame of THEIR footage once they send a first video:
  `~/.claude/skills/reel-style/style preview <style> --bg <a 1080x1920 frame of theirs>`.
- The style "franck" is the author's house look (a name, not a person to imitate). Offer to rename it after them.

## 4. First edit (the test)
Ask them for a short talking-head video (vertical, 20 to 60 seconds). Then say `capcut` / "edit my video" and follow
the `capcut` skill from the top: read its SKILL.md and PLAYBOOK.md in full first. The Reel app opens with
`~/.claude/skills/capcut/app open` (http://localhost:8765) if they prefer clicking to chatting.

## What is not included (and how to get it)
- **Logos and card images** (`reel-style/brand-assets/`): only the index of sources ships. Download official logos
  from each brand's own site when a reel needs one, as `reel-style/brand-assets/README.md` describes.
- **Third-party sound packs**: not included. `~/.claude/skills/reel-sound/sound fetch --starter` downloads free CC0
  recordings from Openverse; the synthesized kit in `reel-sound/sfx/` works offline.
- **Inspiration videos** behind each style: not included (copyrighted). The styles' `style.md` files describe
  everything needed to rebuild the look.
