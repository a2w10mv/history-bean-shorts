# Final checks on the finished MP4. Usage: powershell -File qc.ps1 -Video <final.mp4> -Sheet <contact.jpg>
# Prints duration/size, any black or frozen stretch, loudness (target about -14 to -15.5 LUFS, peak below -1 dBFS)
# and writes a 1-frame-per-second contact sheet: open it with Read and look at every tile before delivering.
param([string]$Video, [string]$Sheet)
ffprobe -v error -show_entries format=duration,size -of compact $Video
cmd /c "ffmpeg -hide_banner -i `"$Video`" -vf blackdetect=d=0.05,freezedetect=n=0.0005:d=0.6 -af ebur128=framelog=quiet:peak=true -f null - 2>&1" | Select-String 'black_start|freeze_start|freeze_dur|I: |Peak:'
ffmpeg -y -v error -i $Video -vf "fps=1,scale=180:-1,tile=12x7" -frames:v 1 $Sheet
"sheet: $Sheet"
