# Render final frames for every set group, 3 Blender jobs at a time.
# Usage: powershell -File render_groups.ps1 -Story <story folder> -Groups harbor,sea,lake [-Frames <dir>] [-Shots "13,20b2"] [-Jobs 3]
# -Frames defaults to <frames_root from setup>\<story name>\frames (a big non-C drive when there is one).
# Existing PNGs are skipped, so re-running only fills gaps. Run it in the background.
param([string]$Story, [string[]]$Groups, [string]$Frames = '', [string]$Shots = '-', [int]$Jobs = 3)
. "$PSScriptRoot\common.ps1"
if (-not $Frames) { $Frames = Join-Path $FramesRoot ((Split-Path $Story -Leaf) + '\frames') }
New-Item -ItemType Directory -Force $Frames | Out-Null
$env:BEAN_FRAMES = $Frames
"frames -> $Frames"
$t0 = Get-Date; $run = @()
foreach ($g in ($Groups -split ',')) {
    while (@($run | Where-Object { -not $_.HasExited }).Count -ge $Jobs) { Start-Sleep 5 }
    $log = Join-Path $Story "r_$g.txt"
    # cmd /c with 2>&1 keeps Blender's stderr out of PowerShell's NativeCommandError noise
    $run += Start-Process cmd -ArgumentList '/c', "`"`"$Blender`" -b -P `"$Story\story.py`" -- $g 100 1 $Shots > `"$log`" 2>&1`"" -WindowStyle Hidden -PassThru
}
$run | ForEach-Object { $_.WaitForExit() }
"render minutes: $([math]::Round(((Get-Date)-$t0).TotalMinutes,1))"
Get-ChildItem (Join-Path $Story 'r_*.txt') | ForEach-Object { Select-String -Path $_.FullName -Pattern 'Traceback|line \d+, in|Error:' | Select-Object -First 4 | ForEach-Object { "$($_.Filename): $($_.Line)" } }
