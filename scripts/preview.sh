#!/usr/bin/env bash
# Quick previews on Linux:
#   bash preview.sh <story_folder> <group> [shots|-] [pickframes] [pct]
# PNGs land in <story>/prev (frame-numbered).
set -euo pipefail
STORY="$1"
GROUP="$2"
SHOTS="${3:--}"
PICKS="${4:-}"
PCT="${5:-30}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
export BEAN_ENGINE="${BEAN_ENGINE:-$SKILL_DIR/engine}"
BLENDER="${BLENDER:-blender}"
LOG="$STORY/p_${GROUP}.txt"

ARGS=("$GROUP" "$PCT" "0" "$SHOTS")
if [[ -n "$PICKS" ]]; then
  ARGS+=("$PICKS")
fi

"$BLENDER" -b -P "$STORY/story.py" -- "${ARGS[@]}" > "$LOG" 2>&1 || true
grep -E 'Traceback|line [0-9]+, in|Error:' "$LOG" | head -n 8 || true
ls -lt "$STORY/prev/"*.png 2>/dev/null | head -n 12 || echo "No preview PNGs generated; check $LOG"
