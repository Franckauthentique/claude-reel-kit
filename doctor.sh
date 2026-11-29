#!/bin/zsh
# Checks that everything the Reel Kit needs is in place. Prints one line per item; exit code 1 if something is missing.
S="$HOME/.claude/skills"; bad=0
ok()   { print -P "%F{green}ok%f    $1"; }
miss() { print -P "%F{red}MISS%f  $1  ->  $2"; bad=1; }
opt()  { print -P "%F{yellow}opt%f   $1  ->  $2"; }

for s in capcut reel-editor reel-style reel-sound reel-story script2-0 script3-0 motion-design; do
  [[ -f "$S/$s/SKILL.md" ]] && ok "skill $s" || miss "skill $s" "./install.sh --skills-only"
done
for b in ffmpeg ffprobe whisper-cli yt-dlp node uv swiftc; do
  command -v $b >/dev/null && ok "$b" || miss "$b" "./install.sh"
done
PY="$S/reel-editor/.venv/bin/python"
[[ -x "$PY" ]] && "$PY" -c "import numpy, PIL, playwright" 2>/dev/null && ok "editor python (numpy, pillow, playwright)" || miss "editor python" "./install.sh"
ls ~/Library/Caches/ms-playwright/chromium* >/dev/null 2>&1 && ok "playwright chromium" || miss "playwright chromium" "$PY -m playwright install chromium"
[[ -s "$S/reel-editor/models/ggml-large-v3-turbo.bin" ]] && ok "whisper model" || miss "whisper model" "./install.sh"
for t in cutout track; do [[ -x "$S/reel-editor/tools/$t" ]] && ok "tool $t" || miss "tool $t" "./install.sh"; done
[[ -s "$S/script3-0/PRINCIPLES.md" ]] && ok "script3-0 principles" || opt "script3-0 principles" "./install.sh (downloads it)"
[[ -x "$HOME/ACE-Step-1.5/.venv/bin/python" ]] && ok "ACE-Step (music)" || opt "ACE-Step (music)" "./install.sh"
[[ -x "$HOME/earshot/.venv/bin/python" ]] && ok "earshot" || opt "earshot" "./install.sh"
command -v claude >/dev/null && { claude mcp list 2>/dev/null | grep -q '^earshot' && ok "earshot MCP registered" || opt "earshot MCP" "see install.sh step 8"; }
[[ -d "$HOME/Documents/Claude Records" ]] && ok "~/Documents/Claude Records" || miss "Claude Records folder" "./install.sh --skills-only"
exit $bad
