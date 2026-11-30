#!/bin/bash
# Render voiced r30 shots (duration read from each page's DUR), then 2-pass encode.
# usage: tools/render_r30v.sh 01 02 03 ...
set -e
C="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$C/r30v"
for n in "$@"; do
  dur=$(grep -o '"DUR": [0-9.]*' "$C/src/r30v_$n.html" | grep -o '[0-9.]*$')
  node "$C/tools/rec_hq.js" "$C/src/r30v_$n.html" 60 "$dur" "$C/.frames/r30v_$n.wav" "$C/.frames/r30v_${n}_raw.mp4" loudnorm
  d="$C/.frames/p_r30v_$n"; mkdir -p "$d"; cd "$d"
  ffmpeg -y -v error -i "$C/.frames/r30v_${n}_raw.mp4" -c:v libx264 -preset slow -b:v 14M -pass 1 -an -f null /dev/null
  ffmpeg -y -v error -i "$C/.frames/r30v_${n}_raw.mp4" -c:v libx264 -preset slow -b:v 14M -maxrate 24M -bufsize 36M -pass 2 -pix_fmt yuv420p -movflags +faststart -c:a copy "$C/r30v/reel_$n.mp4"
  cd "$C"; rm -f "$d"/ffmpeg2pass*; rmdir "$d"; rm -f "$C/.frames/r30v_${n}_raw.mp4"
  echo "done $n ${dur}s $(du -h "$C/r30v/reel_$n.mp4" | cut -f1)"
done
