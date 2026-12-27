#!/usr/bin/env bash
# Render final frames for every set group on Linux (parallel jobs).
#   bash render_groups.sh <story_folder> <g1,g2,...> [frames_dir] [shots|-] [jobs]
set -euo pipefail
STORY="$1"
GROUPS_CSV="$2"
FRAMES="${3:-$STORY/frames}"
SHOTS="${4:--}"
JOBS="${5:-2}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
export BEAN_ENGINE="${BEAN_ENGINE:-$SKILL_DIR/engine}"
export BEAN_FRAMES="$FRAMES"
BLENDER="${BLENDER:-blender}"

mkdir -p "$FRAMES"
echo "frames -> $FRAMES"
T0=$(date +%s)
IFS=',' read -ra GROUPS <<< "$GROUPS_CSV"

PIDS=()
for g in "${GROUPS[@]}"; do
  while (( $(jobs -r | wc -l) >= JOBS )); do
    sleep 3
  done
  LOG="$STORY/r_${g}.txt"
  "$BLENDER" -b -P "$STORY/story.py" -- "$g" 100 1 "$SHOTS" > "$LOG" 2>&1 &
  PIDS+=($!)
done

for pid in "${PIDS[@]}"; do
  wait "$pid" || true
done

T1=$(date +%s)
echo "render seconds: $((T1 - T0))"
grep -HnE 'Traceback|line [0-9]+, in|Error:' "$STORY"/r_*.txt 2>/dev/null | head -n 12 || echo "no errors in render logs"
