#!/usr/bin/env bash
# Conform a landscape recording for a long-form build: 1920x1080, CFR fps (default 30), H.264 (as shot: no grade),
# voice loudness-normalized to -16 LUFS (two-pass loudnorm), like ghost-editor's prep.sh but 16:9.
#   prep_landscape.sh <recording> <cut-dir> [fps]   ->  <cut-dir>/assets/talk.mp4, plate.mp4 (video only), voice.wav
set -euo pipefail
src="$1"; out="$2"; fps="${3:-30}"
mkdir -p "$out/assets" "$out/build"
th=$(cat "$GHOST_EDITOR/scripts/X264_THREADS")
m=$(ffmpeg -hide_banner -nostats -i "$src" -vn -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$m" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
af="loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -v error -y -i "$src" -vf "scale=1920:1080:flags=lanczos,fps=$fps,format=yuv420p" -af "$af,aresample=48000" \
  -c:v libx264 -threads "$th" -preset medium -crf 14 -g "$fps" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k "$out/assets/talk.mp4"
ffmpeg -v error -y -i "$out/assets/talk.mp4" -an -c:v copy "$out/assets/plate.mp4"
ffmpeg -v error -y -i "$out/assets/talk.mp4" -vn -ac 2 -ar 48000 -c:a pcm_s16le "$out/assets/voice.wav"
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of compact "$out/assets/talk.mp4"
ffmpeg -hide_banner -nostats -i "$out/assets/voice.wav" -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1
