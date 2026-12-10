#!/usr/bin/env bash
# Build a Nebulull long video from a 240 s video loop + a 1200 s audio loop.
# Timeline: 0-4 min title fades in/out, 4-12 min bright, 12-16 min slowly dims to 45 %, then dim to the end
# (easier on the eyes while falling asleep). Audio fades in 8 s and out 30 s.
# Usage: channel4/build_episode.sh LOOP240.mp4 TITLE.png AUDIO1200.wav OUT.mp4 [total_seconds=10800]
set -euo pipefail
LOOP=$1; TITLE=$2; AUD=$3; OUT=$4; TOTAL=${5:-10800}
WD=$(mktemp -d "$(dirname "$OUT")/build.XXXX")
ENC=(-c:v libx264 -preset slow -crf 23 -r 24 -g 240 -keyint_min 240 -sc_threshold 0 -pix_fmt yuv420p -an)
ff() { ffmpeg -y -loglevel error "$@"; }

ff -i "$LOOP" -loop 1 -t 240 -i "$TITLE" -filter_complex \
  "[1]format=rgba,fade=in:st=3:d=3:alpha=1,fade=out:st=24:d=4:alpha=1[t];[0][t]overlay=format=auto,format=yuv420p" -frames:v 5760 "${ENC[@]}" "$WD/s_title.mp4"
ff -i "$LOOP" "${ENC[@]}" "$WD/s_bright.mp4"
ff -i "$LOOP" -f lavfi -i "color=black:s=1920x1080:r=24:d=240" -filter_complex \
  "[1]format=rgba,fade=in:st=0:d=240:alpha=1,colorchannelmixer=aa=0.55[k];[0][k]overlay=format=auto,format=yuv420p" "${ENC[@]}" "$WD/s_trans.mp4"
[ "$TOTAL" -gt 960 ] && ff -i "$LOOP" -f lavfi -i "color=black:s=1920x1080:r=24:d=240" -filter_complex \
  "[1]format=rgba,colorchannelmixer=aa=0.55[k];[0][k]overlay=format=auto,format=yuv420p" "${ENC[@]}" "$WD/s_dim.mp4"

N=$(( TOTAL / 240 ))
{ echo "file 's_title.mp4'"; echo "file 's_bright.mp4'"; echo "file 's_bright.mp4'"; echo "file 's_trans.mp4'"
  for ((i=4; i<N; i++)); do echo "file 's_dim.mp4'"; done; } > "$WD/list.txt"

LOOPS=$(( (TOTAL + 1199) / 1200 - 1 ))
ff -f concat -safe 0 -i "$WD/list.txt" -stream_loop "$LOOPS" -i "$AUD" -map 0:v -map 1:a -c:v copy \
  -af "afade=t=in:st=0:d=8,afade=t=out:st=$((TOTAL-30)):d=30" -c:a aac -b:a 192k -ar 44100 \
  -t "$TOTAL" -movflags +faststart "$OUT"
rm -rf "$WD"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
