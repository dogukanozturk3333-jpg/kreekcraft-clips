#!/usr/bin/env bash
# Vertical 30 s Short from a Nebulull look + an audio loop.
# Usage: NEB_SEED=.. NEB_PAL=.. NEB_MOON=.. channel4/make_short.sh AUDIO.wav OUT.mp4 "LINE1" "LINE2" "LINE3"
set -euo pipefail
AUD=$1; OUT=$2; D=$(dirname "$0"); WD=$(mktemp -d "$(dirname "$OUT")/short.XXXX")
NEB_W=1080 NEB_H=1920 python3 -I "$D/sleep_video.py" loop "$WD/v.mp4" 240 30.5
NEB_W=1080 NEB_H=1920 python3 -I "$D/sleep_video.py" short "$WD/card.png" "$3" "$4" "$5"
ffmpeg -y -loglevel error -i "$WD/v.mp4" -loop 1 -t 30 -i "$WD/card.png" -ss 120 -t 30 -i "$AUD" -filter_complex \
  "[1]format=rgba,fade=in:st=0.3:d=1:alpha=1[t];[0][t]overlay=format=auto,format=yuv420p[v];[2]afade=t=in:st=0:d=1.5,afade=t=out:st=27.5:d=2.5[a]" \
  -map "[v]" -map "[a]" -t 30 -c:v libx264 -preset slow -crf 20 -r 24 -c:a aac -b:a 192k -movflags +faststart "$OUT"
rm -rf "$WD"; echo ok "$OUT"
