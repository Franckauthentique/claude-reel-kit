# Reel Kit for Claude

Turn a raw talking-head video into a finished vertical reel (9:16) by talking to Claude: tight cuts, word-by-word
captions, animated UI graphics, sound effects, an original music bed and a loudness master. Everything runs on your
Mac; only the "design it with Claude" steps use your Claude plan.

## The fastest way to install
Open Claude Code (the terminal app, or the Code tab in the Claude desktop app) and send it this message:

> Install the Reel Kit from https://github.com/Franckauthentique/claude-reel-kit: clone it, then follow CLAUDE-INSTALL.md.

Claude checks your Mac, explains what it will download, installs the tools, makes the skills yours and runs a first edit
with you. Plan 20 to 40 minutes, mostly downloads.

## What you need
- A Mac with Apple Silicon (M1 or newer), 16 GB of memory, about 25 GB free.
- Claude Code with a paid Claude plan.
- Homebrew (https://brew.sh). Claude tells you when to install it: it asks for your Mac password, so you run it yourself.

## What gets installed
| Piece | What it does | From |
|---|---|---|
| 8 Claude skills (`~/.claude/skills/`) | `capcut` (the director that runs the others), `reel-story`, `reel-editor`, `reel-style`, `reel-sound`, `script3-0`, `script2-0`, `motion-design` | this repo |
| ffmpeg | cutting, joining, encoding, loudness | Homebrew |
| whisper-cpp + large-v3-turbo model | word-level transcription, on your Mac | Homebrew, Hugging Face |
| yt-dlp | downloads an inspiration reel to build a style from it | Homebrew |
| Python 3.12 + numpy, Pillow, Playwright (Chromium) | renders the HTML motion graphics frame by frame | Homebrew, PyPI |
| Node | motion-design renders | Homebrew |
| Apple Vision helpers (built with `swiftc`) | cut-outs, tracking, face position | this repo, compiled on your Mac |
| ACE-Step 1.5 (optional) | original music generated on your Mac | github.com/ACE-Step/ACE-Step-1.5 |
| earshot (optional) | lets Claude measure and describe audio, since it can't hear | github.com/Leonxlnx/earshot |
| Content Principles | the writing principles Script 3.0 follows | github.com/aiwithremy/content-principles |

Manual install, if you prefer: `git clone` this repo, run `./install.sh` (options: `--no-music`, `--no-earshot`,
`--skills-only`), then `./doctor.sh`.

## Using it
- Say **"capcut"** or **"edit my video"** and give Claude the path of a video.
- Or open the Reel app: `~/.claude/skills/capcut/app open` (http://localhost:8765).
- **"Write my script"** before filming (Script 3.0). **"Make a style like this video"** with an inspiration reel.

Finished reels land in `~/Documents/Claude Records/`.

## Credits
See [NOTICE.md](NOTICE.md). Written by Franck for his own reels.
