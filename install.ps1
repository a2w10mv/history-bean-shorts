# Copies this skill into %USERPROFILE%\.claude\skills\history-bean-shorts so Claude Code finds it,
# then shows what the PC still needs (nothing is installed until setup.ps1 -Install is run after a yes).
$src = $PSScriptRoot
$dst = Join-Path $env:USERPROFILE '.claude\skills\history-bean-shorts'
if ((Resolve-Path $src).Path -ne $dst) {
    New-Item -ItemType Directory -Force $dst | Out-Null
    Copy-Item (Join-Path $src '*') $dst -Recurse -Force
    "skill copied to $dst"
} else { "skill already in $dst" }
& (Join-Path $dst 'scripts\setup.ps1') -Check
