# Checks that everything the Reel Kit needs on Windows is in place. Exit code 1 if something is missing.
$S = Join-Path $HOME ".claude\skills"; $bad = 0
function Ok($m) { Write-Host "ok    $m" -ForegroundColor Green }
function Miss($m, $fix) { Write-Host "MISS  $m  ->  $fix" -ForegroundColor Red; $script:bad = 1 }
function Opt($m, $fix) { Write-Host "opt   $m  ->  $fix" -ForegroundColor Yellow }
function Has($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }

foreach ($s in "capcut", "reel-editor", "reel-style", "reel-sound", "reel-story", "script2-0", "script3-0", "motion-design") {
  if (Test-Path "$S\$s\SKILL.md") { Ok "skill $s" } else { Miss "skill $s" "install.ps1 -SkillsOnly" }
}
foreach ($b in "git", "ffmpeg", "ffprobe", "whisper-cli", "yt-dlp", "node", "uv") {
  if (Has $b) { Ok $b } else { Miss $b "install.ps1 (then open a new terminal)" }
}
if (Test-Path "$env:ProgramFiles\Git\bin\bash.exe") { Ok "Git Bash" } else { Miss "Git Bash" "winget install Git.Git" }
$Py = "$S\reel-editor\.venv\Scripts\python.exe"
$pyok = $false
if (Test-Path $Py) { & $Py -c "import numpy, PIL, playwright, mediapipe" 2>$null; $pyok = ($LASTEXITCODE -eq 0) }
if ($pyok) { Ok "editor python (numpy, pillow, playwright, mediapipe)" } else { Miss "editor python" "install.ps1" }
if (Test-Path "$env:LOCALAPPDATA\ms-playwright\chromium*") { Ok "playwright chromium" } else { Miss "playwright chromium" "$Py -m playwright install chromium" }
if (Test-Path "$S\reel-editor\models\ggml-large-v3-turbo.bin") { Ok "whisper model" } else { Miss "whisper model" "install.ps1" }
if ((Get-ChildItem "$S\reel-editor\tools\models\*.tflite" -ErrorAction SilentlyContinue).Count -ge 2) { Ok "vision models" } else { Miss "vision models" "install.ps1" }
if (Test-Path "$S\script3-0\PRINCIPLES.md") { Ok "script3-0 principles" } else { Opt "script3-0 principles" "install.ps1" }
if (Test-Path "$HOME\ACE-Step-1.5\.venv\Scripts\python.exe") { Ok "ACE-Step (music)" } else { Opt "ACE-Step (music)" "install.ps1" }
if (Test-Path "$HOME\earshot\.venv\Scripts\python.exe") { Ok "earshot" } else { Opt "earshot" "install.ps1" }
if (Test-Path "$HOME\Documents\Claude Records") { Ok "Documents\Claude Records" } else { Miss "Claude Records folder" "install.ps1 -SkillsOnly" }
exit $bad
