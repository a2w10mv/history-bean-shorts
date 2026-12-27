# Quick previews: powershell -File preview.ps1 -Story <folder> -Group jail -Shots 13,20b2 [-Picks 1200,1300] [-Pct 30]
# PNGs land in <story>\prev (frame-numbered). Then tile them into one sheet and look at it.
param([string]$Story, [string]$Group, [string]$Shots = '-', [string]$Picks = '', [int]$Pct = 30)
. "$PSScriptRoot\common.ps1"
$log = Join-Path $Story "p_$Group.txt"
$arg = "-- $Group $Pct 0 $Shots"; if ($Picks) { $arg += " $Picks" }
cmd /c "`"$Blender`" -b -P `"$Story\story.py`" $arg > `"$log`" 2>&1"
Select-String -Path $log -Pattern 'Traceback|line \d+, in|Error:' | Select-Object -First 6 -Expand Line
Get-ChildItem (Join-Path $Story 'prev\*.png') | Sort-Object LastWriteTime -Descending | Select-Object -First 12 Name
