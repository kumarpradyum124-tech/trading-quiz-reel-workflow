#!/usr/bin/env bash
# Render a finished trading-quiz reel (video + soundtrack) from a config.
# Usage: make_reel.sh path/to/config.json path/to/out.mp4
set -euo pipefail
CFG="$(realpath "$1")"
OUT="$(realpath -m "$2")"
HERE="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

QUIZ_CONFIG="$CFG" python3 "$HERE/render.py" video "$TMP/silent.mp4"
QUIZ_CONFIG="$CFG" AUDIO_OUT="$TMP/audio.wav" python3 "$HERE/audio.py"
ffmpeg -y -loglevel error -i "$TMP/silent.mp4" -i "$TMP/audio.wav" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart \
  "$TMP/final.mp4"
mv "$TMP/final.mp4" "$OUT"
echo "wrote $OUT"
