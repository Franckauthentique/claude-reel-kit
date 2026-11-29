#!/bin/zsh
# Reel Kit installer for macOS (Apple Silicon). Safe to run again: every step skips what is already there.
#   ./install.sh                 everything
#   ./install.sh --no-music      skip ACE-Step (local AI music, ~10 GB of models)
#   ./install.sh --no-earshot    skip earshot (lets Claude "listen" to audio, ~2 GB)
#   ./install.sh --skills-only   only copy the skills (no downloads)
set -e
KIT="${0:A:h}"
SKILLS="$HOME/.claude/skills"
MUSIC=1; EARSHOT=1; ONLY=0
for a in "$@"; do
  case "$a" in
    --no-music) MUSIC=0 ;; --no-earshot) EARSHOT=0 ;; --skills-only) ONLY=1 ;;
    *) echo "unknown option: $a"; exit 1 ;;
  esac
done
step() { print -P "\n%F{green}==>%f $1"; }
warn() { print -P "%F{yellow}!!%f $1"; }

[[ "$(uname)" == "Darwin" ]] || { echo "This kit runs on macOS only."; exit 1; }
[[ "$(uname -m)" == "arm64" ]] || warn "Not an Apple Silicon Mac: editing works, local music (ACE-Step) will be very slow or fail."

# 1. Skills ------------------------------------------------------------------------------------------
step "Copying the skills to $SKILLS"
mkdir -p "$SKILLS"
for s in "$KIT"/skills/*(/); do
  name="${s:t}"
  if [[ -d "$SKILLS/$name" && ! -f "$SKILLS/$name/.reel-kit" ]]; then
    warn "$SKILLS/$name already exists and is not from this kit: kept, copy saved as $SKILLS/$name.reel-kit"
    rsync -a "$s/" "$SKILLS/$name.reel-kit/"
    continue
  fi
  # update the code, never overwrite the user's own taste, menu or recipes
  rsync -a --exclude=taste.md --exclude=taste.json --exclude=menu.json --exclude=recipes "$s/" "$SKILLS/$name/"
  for keep in reel-editor/taste.md reel-editor/taste.json reel-style/menu.json; do
    [[ "$keep" == "$name"/* && ! -f "$SKILLS/$keep" ]] && cp "$KIT/skills/$keep" "$SKILLS/$keep"
  done
  touch "$SKILLS/$name/.reel-kit"
done
chmod +x "$SKILLS"/capcut/{app,app-mac,music,storyboard} "$SKILLS"/reel-editor/reel "$SKILLS"/reel-style/style \
         "$SKILLS"/reel-sound/sound "$SKILLS"/reel-story/story "$SKILLS"/script2-0/script2 2>/dev/null || true
mkdir -p "$HOME/Documents/Claude Records/Final Reels"
(( ONLY )) && { step "Skills copied (--skills-only)."; exit 0; }

# 2. Command-line tools ------------------------------------------------------------------------------
step "Command-line tools (Homebrew: ffmpeg, whisper-cpp, yt-dlp, node, python 3.12, uv)"
if ! command -v brew >/dev/null; then
  echo "Homebrew is missing. Install it first (it asks for your Mac password), then run this again:"
  echo '  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  exit 1
fi
for f in ffmpeg whisper-cpp yt-dlp node python@3.12 uv git; do
  brew list --formula "$f" >/dev/null 2>&1 || brew install "$f"
done
xcode-select -p >/dev/null 2>&1 || { warn "Apple's command line tools are missing: run 'xcode-select --install', then run this again."; exit 1; }

# 3. Python environment for the editor ----------------------------------------------------------------
step "Python environment for the editor (numpy, pillow, playwright + its Chromium)"
VENV="$SKILLS/reel-editor/.venv"
[[ -x "$VENV/bin/python" ]] || uv venv --python 3.12 "$VENV"
uv pip install --python "$VENV/bin/python" -q numpy pillow playwright
"$VENV/bin/python" -m playwright install chromium

# 4. Speech-to-text model -----------------------------------------------------------------------------
step "Whisper model (large-v3-turbo, ~1.6 GB)"
MODELS="$SKILLS/reel-editor/models"; mkdir -p "$MODELS"
[[ -s "$MODELS/ggml-large-v3-turbo.bin" ]] || curl -L --fail -o "$MODELS/ggml-large-v3-turbo.bin" \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin

# 5. Small Mac tools (Apple Vision: cut-outs, tracking, face position) ---------------------------------
step "Building the Apple Vision helpers"
T="$SKILLS/reel-editor/tools"
for t in cutout track; do [[ -x "$T/$t" ]] || swiftc -O "$T/$t.swift" -o "$T/$t"; done
for d in "$SKILLS"/reel-style/styles/*/standard(N/); do
  [[ -f "$d/face.swift" && ! -x "$d/face" ]] && swiftc -O "$d/face.swift" -o "$d/face"
done

# 6. Script 3.0's principles (third-party, downloaded from their own repo) -----------------------------
step "Script 3.0 principles (Remy Gaskell's content-principles)"
P="$SKILLS/script3-0/PRINCIPLES.md"
[[ -s "$P" ]] || curl -L --fail -o "$P" https://raw.githubusercontent.com/aiwithremy/content-principles/main/SKILL.md \
  || warn "Could not download PRINCIPLES.md: Script 3.0 will work from its SKILL.md only."

# 7. Local AI music (ACE-Step 1.5) --------------------------------------------------------------------
if (( MUSIC )); then
  step "ACE-Step 1.5 (local AI music; models download on first use, ~10 GB)"
  ACE="$HOME/ACE-Step-1.5"
  [[ -d "$ACE/.git" ]] || git clone https://github.com/ACE-Step/ACE-Step-1.5.git "$ACE"
  (cd "$ACE" && uv sync)
else
  warn "Skipped ACE-Step: reels get no generated music bed (you can still use your own track)."
fi

# 8. earshot (Claude can't hear; this measures and describes audio for it) -----------------------------
if (( EARSHOT )); then
  step "earshot (audio analysis for Claude)"
  E="$HOME/earshot"
  [[ -d "$E/.git" ]] || git clone https://github.com/Leonxlnx/earshot "$E"
  [[ -x "$E/.venv/bin/python" ]] || uv venv --python 3.12 "$E/.venv"
  uv pip install --python "$E/.venv/bin/python" -q torch --index-url https://download.pytorch.org/whl/cpu
  uv pip install --python "$E/.venv/bin/python" -q -e "$E[mcp]"
  if command -v claude >/dev/null; then
    claude mcp list 2>/dev/null | grep -q '^earshot' || \
      claude mcp add earshot --scope user -e EARSHOT_THREADS=3 -- "$E/.venv/bin/python" -m earshot mcp
  else
    warn "The claude CLI is not on PATH: add earshot later with
  claude mcp add earshot --scope user -e EARSHOT_THREADS=3 -- $E/.venv/bin/python -m earshot mcp"
  fi
else
  warn "Skipped earshot: Claude picks sounds by name and measurements only."
fi

# 9. The Reel app icon --------------------------------------------------------------------------------
step "Reel app icon (~/Applications/Reel App.app)"
"$SKILLS/capcut/app" install || warn "Icon not built: run '~/.claude/skills/capcut/app install' later."

step "Done. Check everything with: $KIT/doctor.sh"
