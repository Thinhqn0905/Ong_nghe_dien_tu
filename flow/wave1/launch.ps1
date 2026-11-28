# Chạy một Codex worker wave 1: .\launch.ps1 -Profile .codex-A -Pkg fig5
param([Parameter(Mandatory)][string]$Profile, [Parameter(Mandatory)][string]$Pkg)
$root = 'E:\PROJECTS\ong_nghe_dien_tu'
$wt   = "E:\PROJECTS\ong_nghe_wt\$Pkg"
$logs = "$root\runs\_wave1_logs"
New-Item -ItemType Directory -Force $logs | Out-Null
$env:CODEX_HOME = "$HOME\$Profile"
$OutputEncoding = [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false  # PS 5.1 pipe mặc định ASCII làm hỏng tiếng Việt
$prompt = (Get-Content "$root\flow\wave1\COMMON.md" -Raw -Encoding utf8) + "`n`n" + (Get-Content "$root\flow\wave1\$Pkg.md" -Raw -Encoding utf8)
$prompt | codex exec -C $wt -s danger-full-access --skip-git-repo-check -o "$logs\$Pkg.last.md" - *> "$logs\$Pkg.log"
"exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 "$logs\$Pkg.log"
