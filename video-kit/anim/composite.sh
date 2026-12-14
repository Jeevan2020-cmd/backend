#!/bin/bash
# Composite the animated overlay (anim/frames) over the cut, pad the end card, normalise loudness.
set -e
cd "$(dirname "$0")/.."
OUT="../final/2026-12-14 - why you feel behind with AI - FINAL.mp4"
LN=$(python3 -c "import build; print(build.loudnorm_filter())")
# 1) loudness on the speech, then pad picture (frozen last frame) and sound (silence) for the end card
ffmpeg -v error -y -i roughcut.mov -vf tpad=stop_mode=clone:stop_duration=1.8 -af "$LN,apad=pad_dur=1.8" \
  -c:v libx264 -crf 12 -preset veryfast -c:a pcm_s16le roughcut_padded.mov
# 2) overlay the animation frames
ffmpeg -v error -y -i roughcut_padded.mov -framerate 30000/1001 -i anim/frames/%05d.png \
  -filter_complex "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]" \
  -map "[v]" -map 0:a -t 84.48 -c:v libx264 -crf 18 -preset veryfast -r 30000/1001 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
echo "wrote $OUT"
