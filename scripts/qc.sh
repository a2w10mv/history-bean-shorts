#!/usr/bin/env bash
# Final QC checks on Linux:
#   bash qc.sh <final.mp4> <contact_sheet.jpg>
set -euo pipefail
VIDEO="$1"
SHEET="$2"

mkdir -p "$(dirname "$SHEET")"
ffprobe -v error -show_entries format=duration,size -of compact "$VIDEO"
ffmpeg -hide_banner -i "$VIDEO" -vf "blackdetect=d=0.05,freezedetect=n=0.0005:d=0.6" -af "ebur128=framelog=quiet:peak=true" -f null - 2>&1 \
  | grep -E 'black_start|freeze_start|freeze_dur|I:|Peak:' || true
ffmpeg -y -v error -i "$VIDEO" -vf "fps=1,scale=180:-1,tile=12x7" -frames:v 1 "$SHEET"
echo "sheet: $SHEET"
