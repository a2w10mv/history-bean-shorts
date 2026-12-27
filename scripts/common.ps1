# Dot-source this: . "$PSScriptRoot\common.ps1"   -> sets $Blender, $env:BEAN_ENGINE, $FramesRoot
$SkillDir = Split-Path $PSScriptRoot -Parent
$env:BEAN_ENGINE = Join-Path $SkillDir 'engine'
$cfgPath = "$env:USERPROFILE\.history-bean-shorts.json"
$cfg = if (Test-Path $cfgPath) { Get-Content $cfgPath -Raw | ConvertFrom-Json } else { $null }
$Blender = if ($cfg -and $cfg.blender -and (Test-Path $cfg.blender)) { $cfg.blender } else {
    (Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe', "$env:LOCALAPPDATA\Programs\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1).FullName }
if (-not $Blender) { throw 'Blender not found: run scripts\setup.ps1 -Check' }
$FramesRoot = if ($cfg -and $cfg.frames_root) { $cfg.frames_root } else { 'D:\BeanShortsRender' }
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ";$env:LOCALAPPDATA\Microsoft\WinGet\Links"
