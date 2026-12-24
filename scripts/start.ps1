# Windows without Git Bash: installs Git for Windows (Windows may ask for permission), then runs scripts/start.sh with it.
#   powershell -ExecutionPolicy Bypass -File scripts\start.ps1
Set-Location (Join-Path $PSScriptRoot "..")
function Find-Bash {
  foreach ($p in "$env:ProgramFiles\Git\bin\bash.exe", "$env:LOCALAPPDATA\Programs\Git\bin\bash.exe") { if (Test-Path $p) { return $p } }
}
if (-not (Find-Bash)) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "FAILED  Git is missing. Install it from https://git-scm.com/download/win with the default choices, then run this again."; exit 1
  }
  winget install -e --id Git.Git --accept-source-agreements --accept-package-agreements
}
$bash = Find-Bash
if (-not $bash) { Write-Host "FAILED  Git didn't install. Get it from https://git-scm.com/download/win, then run this again."; exit 1 }
& $bash scripts/start.sh @args
exit $LASTEXITCODE
