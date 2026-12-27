# PC setup for history-bean-shorts (Windows 10/11).
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -Check     -> lists what is present / missing (changes nothing)
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -Install   -> installs only what is missing (run ONLY after the user said yes)
# Installs with winget from the official publishers: Blender (Blender Foundation), Python 3.12 (Python Software
# Foundation), FFmpeg (Gyan.FFmpeg build), then pip packages numpy, opencv-python, pillow, faster-whisper.
# Writes %USERPROFILE%\.history-bean-shorts.json with the Blender path and the drive for frames.
param([switch]$Check, [switch]$Install)
$ErrorActionPreference = 'Continue'
function Refresh-Path { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ";$env:LOCALAPPDATA\Microsoft\WinGet\Links" }
function Find-Blender {
    $c = @(Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe', "$env:LOCALAPPDATA\Programs\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object { [version](($_.Directory.Name -replace '[^\d.]', '') + '.0') } -Descending)
    if ($c.Count) { return $c[0].FullName }
    $g = Get-Command blender -ErrorAction SilentlyContinue; if ($g) { return $g.Source }; return $null
}
function Find-Python { foreach ($n in 'python', 'py') { $g = Get-Command $n -ErrorAction SilentlyContinue; if ($g -and $g.Source -notmatch 'WindowsApps') { return $g.Source } }; return $null }
function Status {
    Refresh-Path
    $s = [ordered]@{}
    $b = Find-Blender; $s.blender = $b
    $s.blender_version = if ($b) { ((& $b -b --version 2>$null | Select-Object -First 1) -replace 'Blender ', '').Trim() } else { $null }
    $p = Find-Python; $s.python = $p
    $s.ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
    $s.pip_ok = $false
    if ($p) { & $p -c "import numpy, cv2, PIL, faster_whisper" 2>$null; $s.pip_ok = ($LASTEXITCODE -eq 0) }
    $s.winget = [bool](Get-Command winget -ErrorAction SilentlyContinue)
    $s.gpu = (Get-CimInstance Win32_VideoController | Select-Object -Expand Name) -join ', '
    $s.drives = (Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Free -gt 0 } | ForEach-Object { "$($_.Name): $([math]::Round($_.Free/1GB)) GB free" }) -join ', '
    return $s
}
$s = Status
"--- current state ---"; $s.GetEnumerator() | ForEach-Object { "{0,-16} {1}" -f $_.Key, $_.Value }
$missing = @()
if (-not $s.blender) { $missing += 'Blender (about 400 MB)' }
if (-not $s.python) { $missing += 'Python 3.12 (about 30 MB)' }
if (-not $s.ffmpeg) { $missing += 'FFmpeg (about 100 MB)' }
if (-not $s.pip_ok) { $missing += 'Python packages numpy, opencv, pillow, faster-whisper (about 300 MB, plus a 500 MB speech model on first use)' }
"--- missing ---"; if ($missing) { $missing } else { 'nothing, ready' }
if ($Check -or -not $Install) { return }

if (-not $s.winget -and ($missing | Where-Object { $_ -notmatch 'packages' })) { 'winget is not available: install "App Installer" from the Microsoft Store, then run again.'; return }
$wg = @('--accept-package-agreements', '--accept-source-agreements', '--silent', '-e')
if (-not $s.blender) { "installing Blender..."; winget install --id BlenderFoundation.Blender @wg }
if (-not $s.python) { "installing Python 3.12..."; winget install --id Python.Python.3.12 @wg --scope user }
if (-not $s.ffmpeg) { "installing FFmpeg..."; winget install --id Gyan.FFmpeg @wg }
Refresh-Path
$p = Find-Python
if (-not $p) { $p = (Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue | Select-Object -First 1).FullName }
if ($p -and -not $s.pip_ok) { "installing Python packages..."; & $p -m pip install --quiet numpy opencv-python pillow faster-whisper }

$s = Status
# frames go on the fixed drive with the most free space (not C: if another drive has 30 GB+)
$d = Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Free -gt 30GB -and $_.Name -ne 'C' } | Sort-Object Free -Descending | Select-Object -First 1
$root = if ($d) { "$($d.Name):\BeanShortsRender" } else { "$env:USERPROFILE\BeanShortsRender" }
$cfg = [ordered]@{ blender = $s.blender; python = $s.python; ffmpeg = $s.ffmpeg; frames_root = $root }
$cfg | ConvertTo-Json | Out-File -Encoding utf8 "$env:USERPROFILE\.history-bean-shorts.json"
"--- after install ---"; $s.GetEnumerator() | ForEach-Object { "{0,-16} {1}" -f $_.Key, $_.Value }
"frames_root      $root"
if ($s.blender -and $s.ffmpeg -and $s.pip_ok) { 'READY' } else { 'NOT READY: see the lines above; a new terminal or a restart may be needed for PATH changes.' }
