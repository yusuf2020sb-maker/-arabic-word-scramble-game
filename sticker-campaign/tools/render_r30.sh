#!/bin/bash
# Render r30 shots: HQ capture (2x supersampled, 60fps) then a 2-pass encode to keep each file small.
# usage: tools/render_r30.sh 01 02 03 ...
set -e
C="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$C/r30"
for n in "$@"; do
  node "$C/tools/rec_hq.js" "$C/src/r30_$n.html" 60 8 "$C/.frames/r30_$n.wav" "$C/.frames/r30_${n}_raw.mp4" loudnorm
  d="$C/.frames/p_r30_$n"; mkdir -p "$d"; cd "$d"
  ffmpeg -y -v error -i "$C/.frames/r30_${n}_raw.mp4" -c:v libx264 -preset slow -b:v 14M -pass 1 -an -f null /dev/null
  ffmpeg -y -v error -i "$C/.frames/r30_${n}_raw.mp4" -c:v libx264 -preset slow -b:v 14M -maxrate 24M -bufsize 36M -pass 2 -pix_fmt yuv420p -movflags +faststart -c:a copy "$C/r30/shot_$n.mp4"
  cd "$C"; rm -f "$d"/ffmpeg2pass*; rmdir "$d"; rm -f "$C/.frames/r30_${n}_raw.mp4"
  echo "done $n $(du -h "$C/r30/shot_$n.mp4" | cut -f1)"
done
