# Reel Kit for Claude

Works on **macOS** (Apple Silicon) and **Windows 10/11**.

Turn a raw talking-head video into a finished vertical reel (9:16) by talking to Claude: tight cuts, word-by-word
captions, animated UI graphics, sound effects, an original music bed and a loudness master. Everything runs on your
computer; only the "design it with Claude" steps use your Claude plan.

## The fastest way to install
Open Claude Code (the terminal app, or the Code tab in the Claude desktop app) and send it this message:

> Install the Reel Kit from https://github.com/Franckauthentique/claude-reel-kit: clone it, then follow CLAUDE-INSTALL.md.

Claude checks your computer, explains what it will download, installs the tools, makes the skills yours and runs a first edit
with you. Plan 20 to 40 minutes, mostly downloads.

## What you need
- **Mac:** Apple Silicon (M1 or newer), 16 GB of memory, about 25 GB free, and Homebrew (https://brew.sh): Claude tells
  you when to install it, since it asks for your Mac password.
- **Windows 10/11:** 16 GB of memory, about 25 GB free, winget (built in; "App Installer" in the Microsoft Store) and Git
  for Windows (Claude Code needs it anyway). An NVIDIA GPU is needed for the local music generator to be practical; everything
  else runs on any PC. See [WINDOWS.md](WINDOWS.md) for what differs.
- Claude Code with a paid Claude plan.

## What gets installed
| Piece | What it does | From |
|---|---|---|
| 8 Claude skills (`~/.claude/skills/`) | `capcut` (the director that runs the others), `reel-story`, `reel-editor`, `reel-style`, `reel-sound`, `script3-0`, `script2-0`, `motion-design` | this repo |
| ffmpeg | cutting, joining, encoding, loudness | Homebrew / winget |
| whisper.cpp + large-v3-turbo model | word-level transcription, on your computer | Homebrew / GitHub release, Hugging Face |
| yt-dlp | downloads an inspiration reel to build a style from it | Homebrew / winget |
| Python 3.12 + numpy, Pillow, Playwright (Chromium) | renders the HTML motion graphics frame by frame | Homebrew / uv, PyPI |
| Node | motion-design renders | Homebrew / winget |
| Apple Vision helpers (Mac, built with `swiftc`) / MediaPipe (Windows) | cut-outs, tracking, face position | this repo; MediaPipe from PyPI |
| ACE-Step 1.5 (optional) | original music generated on your computer | github.com/ACE-Step/ACE-Step-1.5 |
| earshot (optional) | lets Claude measure and describe audio, since it can't hear | github.com/Leonxlnx/earshot |
| Content Principles | the writing principles Script 3.0 follows | github.com/aiwithremy/content-principles |

Manual install, if you prefer:
- Mac: `git clone` this repo, run `./install.sh` (options: `--no-music`, `--no-earshot`, `--skills-only`), then `./doctor.sh`.
- Windows: `git clone` this repo, run `powershell -ExecutionPolicy Bypass -File install.ps1` (options: `-NoMusic`,
  `-NoEarshot`, `-SkillsOnly`), then `doctor.ps1` the same way.

On Windows, MediaPipe stands in for the Mac's Apple Vision (cutting you out over graphics, following your face), and
whisper.cpp comes from its GitHub release instead of Homebrew.

## Using it
- Say **"capcut"** or **"edit my video"** and give Claude the path of a video.
- Or open the Reel app: `~/.claude/skills/capcut/app open` (http://localhost:8765).
- **"Write my script"** before filming (Script 3.0). **"Make a style like this video"** with an inspiration reel.

Finished reels land in `~/Documents/Claude Records/`.

## Credits
See [NOTICE.md](NOTICE.md). Written by Franck for his own reels.
