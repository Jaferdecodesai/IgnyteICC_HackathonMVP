#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
frame_dir="$(mktemp -d)"
trap 'rm -rf "$frame_dir"' EXIT

say -v Tara -r 218 -o Boundary-Narration.aiff -f demo_narration.txt
pdftoppm -f 1 -l 8 -r 72 -png Boundary-Walkthrough-Frames.pdf "$frame_dir/frame" >/dev/null 2>&1

ffmpeg -hide_banner -loglevel error -y \
  -loop 1 -framerate 12 -t 18 -i "$frame_dir/frame-1.png" \
  -loop 1 -framerate 12 -t 14 -i "$frame_dir/frame-2.png" \
  -loop 1 -framerate 12 -t 14 -i "$frame_dir/frame-3.png" \
  -loop 1 -framerate 12 -t 10 -i "$frame_dir/frame-4.png" \
  -loop 1 -framerate 12 -t 12 -i "$frame_dir/frame-5.png" \
  -loop 1 -framerate 12 -t 10 -i "$frame_dir/frame-6.png" \
  -loop 1 -framerate 12 -t 12 -i "$frame_dir/frame-7.png" \
  -loop 1 -framerate 12 -t 18 -i "$frame_dir/frame-8.png" \
  -i Boundary-Narration.aiff \
  -filter_complex '[0:v][1:v][2:v][3:v][4:v][5:v][6:v][7:v]concat=n=8:v=1:a=0,format=yuv420p[v]' \
  -map '[v]' -map 8:a -c:v libx264 -preset medium -crf 25 -r 24 -c:a aac -b:a 160k \
  -movflags +faststart -shortest Boundary-Demo.mp4
