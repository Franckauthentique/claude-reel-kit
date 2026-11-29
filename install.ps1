# Reel Kit installer for Windows 10/11. Safe to run again: every step skips what is already there.
#   powershell -ExecutionPolicy Bypass -File install.ps1               everything
#   ... -NoMusic        skip ACE-Step (local AI music; needs an NVIDIA GPU to be usable, ~10 GB of models)
#   ... -NoEarshot      skip earshot (lets Claude "listen" to audio, ~2 GB)
#   ... -SkillsOnly     only copy the skills (no downloads)
param([switch]$NoMusic, [switch]$NoEarshot, [switch]$SkillsOnly)
$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12   # Windows PowerShell 5.1
$Kit = $PSScriptRoot
$Skills = Join-Path $HOME ".claude\skills"
function Step($m) { Write-Host "`n==> $m" -ForegroundColor Green }
function Warn($m) { Write-Host "!!  $m" -ForegroundColor Yellow }
function Refresh-Path { $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User") }
function Has($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }

# 1. Skills ------------------------------------------------------------------------------------------
Step "Copying the skills to $Skills"
New-Item -ItemType Directory -Force $Skills | Out-Null
foreach ($s in Get-ChildItem (Join-Path $Kit "skills") -Directory) {
  $dst = Join-Path $Skills $s.Name
  if ((Test-Path $dst) -and -not (Test-Path (Join-Path $dst ".reel-kit"))) {
    Warn "$dst already exists and is not from this kit: kept, copy saved as $dst.reel-kit"
    $dst = "$dst.reel-kit"
  }
  # update the code, never overwrite the user's own taste, menu or recipes once they exist
  robocopy $s.FullName $dst /E /NFL /NDL /NJH /NJS /NP /XF taste.md taste.json menu.json /XD recipes | Out-Null
  foreach ($keep in "reel-editor\taste.md", "reel-editor\taste.json", "reel-style\menu.json") {
    if ($keep.StartsWith($s.Name + "\") -and -not (Test-Path (Join-Path $Skills $keep))) {
      Copy-Item (Join-Path $Kit "skills\$keep") (Join-Path $Skills $keep)
    }
  }
  New-Item -ItemType File -Force (Join-Path $dst ".reel-kit") | Out-Null
}
$Records = Join-Path $HOME "Documents\Claude Records\Final Reels"
New-Item -ItemType Directory -Force $Records | Out-Null
if ($SkillsOnly) { Step "Skills copied (-SkillsOnly)."; exit 0 }

# 2. Command-line tools (winget) ----------------------------------------------------------------------
Step "Command-line tools (winget: Git, ffmpeg, yt-dlp, Node, Python 3.12, uv)"
if (-not (Has winget)) { throw "winget is missing: install 'App Installer' from the Microsoft Store, then run this again." }
$pkgs = @{ "Git.Git" = "git"; "Gyan.FFmpeg" = "ffmpeg"; "yt-dlp.yt-dlp" = "yt-dlp"; "OpenJS.NodeJS.LTS" = "node";
           "Python.Python.3.12" = "py"; "astral-sh.uv" = "uv" }
foreach ($id in $pkgs.Keys) {
  if (-not (Has $pkgs[$id])) {
    winget install --id $id -e --silent --accept-package-agreements --accept-source-agreements
    Refresh-Path
  }
}

# 3. whisper.cpp (speech to text) ---------------------------------------------------------------------
Step "whisper.cpp (whisper-cli.exe)"
$WDir = Join-Path $env:LOCALAPPDATA "whisper.cpp"
if (-not (Has whisper-cli)) {
  $rel = Invoke-RestMethod "https://api.github.com/repos/ggml-org/whisper.cpp/releases/latest" -Headers @{ "User-Agent" = "reel-kit" }
  $asset = $rel.assets | Where-Object { $_.name -eq "whisper-bin-x64.zip" } | Select-Object -First 1
  if (-not $asset) { throw "No whisper-bin-x64.zip in the latest whisper.cpp release: download it by hand from github.com/ggml-org/whisper.cpp/releases" }
  $zip = Join-Path $env:TEMP $asset.name
  Invoke-WebRequest $asset.browser_download_url -OutFile $zip
  Expand-Archive $zip $WDir -Force
  $exe = Get-ChildItem $WDir -Recurse -Filter whisper-cli.exe | Select-Object -First 1
  $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
  if ($userPath -notlike "*$($exe.DirectoryName)*") {
    [Environment]::SetEnvironmentVariable("Path", "$userPath;$($exe.DirectoryName)", "User")
  }
  Refresh-Path
}

# 4. Python environment for the editor ----------------------------------------------------------------
Step "Python environment for the editor (numpy, pillow, playwright + Chromium, mediapipe)"
$Venv = Join-Path $Skills "reel-editor\.venv"
$Py = Join-Path $Venv "Scripts\python.exe"
if (-not (Test-Path $Py)) { uv venv --python 3.12 $Venv }
uv pip install --python $Py -q numpy pillow playwright mediapipe
& $Py -m playwright install chromium

# 5. Speech model --------------------------------------------------------------------------------------
Step "Whisper model (large-v3-turbo, ~1.6 GB)"
$Models = Join-Path $Skills "reel-editor\models"
New-Item -ItemType Directory -Force $Models | Out-Null
$M = Join-Path $Models "ggml-large-v3-turbo.bin"
if (-not (Test-Path $M)) {
  curl.exe -L --fail -o $M "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin"
}

# 6. Vision models (cut-outs, tracking, face position: MediaPipe stands in for Apple Vision) -----------
Step "Vision models (MediaPipe, ~17 MB)"
& $Py -c "import sys; sys.path.insert(0, r'$Skills\reel-editor\tools'); import vision; vision.model('segment'); vision.model('face')"

# 7. Script 3.0's principles (third-party, downloaded from their own repo) -----------------------------
Step "Script 3.0 principles (Remy Gaskell's content-principles)"
$P = Join-Path $Skills "script3-0\PRINCIPLES.md"
if (-not (Test-Path $P)) {
  curl.exe -L --fail -s -o $P "https://raw.githubusercontent.com/aiwithremy/content-principles/main/SKILL.md"
  if ($LASTEXITCODE -ne 0) { Remove-Item $P -ErrorAction SilentlyContinue; Warn "Could not download PRINCIPLES.md: Script 3.0 will work from its SKILL.md only." }
}

# 8. Local AI music (ACE-Step 1.5) --------------------------------------------------------------------
if (-not $NoMusic) {
  Step "ACE-Step 1.5 (local AI music; models download on first use, ~10 GB)"
  if (-not (Has nvidia-smi)) { Warn "No NVIDIA GPU found: music generation will run on the CPU and take a very long time." }
  $Ace = Join-Path $HOME "ACE-Step-1.5"
  if (-not (Test-Path (Join-Path $Ace ".git"))) { git clone https://github.com/ACE-Step/ACE-Step-1.5.git $Ace }
  Push-Location $Ace; uv sync; Pop-Location
} else { Warn "Skipped ACE-Step: reels get no generated music bed (you can still use your own track)." }

# 9. earshot ------------------------------------------------------------------------------------------
if (-not $NoEarshot) {
  Step "earshot (audio analysis for Claude)"
  $E = Join-Path $HOME "earshot"
  if (-not (Test-Path (Join-Path $E ".git"))) { git clone https://github.com/Leonxlnx/earshot $E }
  $EPy = Join-Path $E ".venv\Scripts\python.exe"
  if (-not (Test-Path $EPy)) { uv venv --python 3.12 (Join-Path $E ".venv") }
  uv pip install --python $EPy -q torch --index-url https://download.pytorch.org/whl/cpu
  uv pip install --python $EPy -q -e "$E[mcp]"
  if (Has claude) {
    if (-not ((claude mcp list 2>$null) -match "^earshot")) {
      claude mcp add earshot --scope user -e EARSHOT_THREADS=3 -- $EPy -m earshot mcp
    }
  } else { Warn "The claude CLI is not on PATH: add earshot later with  claude mcp add earshot --scope user -e EARSHOT_THREADS=3 -- $EPy -m earshot mcp" }
} else { Warn "Skipped earshot: Claude picks sounds by name and measurements only." }

# 10. Reel app shortcut -------------------------------------------------------------------------------
Step "Reel app shortcut (Desktop and Start menu)"
$Bash = Join-Path $env:ProgramFiles "Git\bin\bash.exe"
& $Bash -lc "~/.claude/skills/capcut/app install"

Step "Done. Check everything with: powershell -ExecutionPolicy Bypass -File `"$Kit\doctor.ps1`""
Write-Host "Open a NEW terminal (or restart Claude Code) so the updated PATH is picked up."
