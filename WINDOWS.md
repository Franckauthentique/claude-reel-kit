# Running the Reel Kit on Windows (notes for Claude)

The skills were written on a Mac. The code runs on Windows 10/11 as well; read this once before the first edit there.

## What is the same
- Every command in the skills works as written (`~/.claude/skills/reel-editor/reel render ...`, `style`, `sound`,
  `story`, `script2`, `music`, `capcut/app`): they are bash scripts, and Claude Code on Windows runs Bash through Git Bash.
- Folders: reels in `~/Documents/Claude Records/` (C:\Users\<name>\Documents\Claude Records), skills in `~/.claude/skills/`.
- ffmpeg, whisper-cli, yt-dlp, Node and Chromium (Playwright) behave the same.

## What differs
| On a Mac (as the skills say) | On Windows |
|---|---|
| `.venv/bin/python` | `.venv/Scripts/python.exe` (the launchers pick the right one) |
| Apple Vision tools `tools/cutout`, `tools/track`, a pack's `standard/face` | `tools/vision.py cutout|track|face` (MediaPipe, same arguments and output). The renderer switches by itself. Edges around hair are a little softer: check `reel cutcheck` frames closely. Build scripts that call `standard/face` directly: call `python tools/vision.py face <dir>` instead. |
| `swiftc` builds | not needed |
| ACE-Step on Apple Silicon (MLX) | ACE-Step with PyTorch. Usable with an NVIDIA GPU (8 GB+ VRAM); on the CPU a 60 s bed can take an hour. Without a GPU, use their own track or a royalty-free one. |
| "Recent videos from iMessage" in the Reel app | not available (the card stays hidden); drop or pick the video instead |
| Reel App icon in ~/Applications | "Reel App" shortcut on the Desktop and in the Start menu (`capcut/app install`); server log in `%LOCALAPPDATA%\ReelApp\reel-app.log.err` |
| `open <file>` / Finder | the default browser / Explorer (handled in code) |
| `brew install ...` in any doc | `winget install ...` (see install.ps1 for the package ids) |

## Install
```powershell
git clone https://github.com/Franckauthentique/claude-reel-kit $HOME\claude-reel-kit
powershell -ExecutionPolicy Bypass -File $HOME\claude-reel-kit\install.ps1          # -NoMusic, -NoEarshot, -SkillsOnly
powershell -ExecutionPolicy Bypass -File $HOME\claude-reel-kit\doctor.ps1
```
Open a new terminal (or restart Claude Code) afterwards so the new PATH entries load.
