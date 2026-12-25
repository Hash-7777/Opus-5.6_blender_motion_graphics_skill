#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# clip.sh <framesDir> <fps> <out.mov|mp4> [sound.wav]
# Joins numbered frames (00001.png, f00001.jpg ...) into one H.264 clip on any computer: with the
# system's own encoder on a Mac, with ffmpeg everywhere else or when CLIP_WITH=ffmpeg.
# BITRATE (bits a second) and OUT_W, OUT_H as in encode.swift; smaller or larger frames are resized cleanly.
set -euo pipefail
FRAMES="$1"; FPS="$2"; OUT="$3"; SOUND="${4:-}"; HERE="$(cd "$(dirname "$0")" && pwd)"
if [ "$(uname)" = Darwin ] && [ "${CLIP_WITH:-}" != ffmpeg ] && command -v swiftc > /dev/null; then
  [ -x "$HERE/encode" ] && [ "$HERE/encode" -nt "$HERE/encode.swift" ] || swiftc -O -o "$HERE/encode" "$HERE/encode.swift"
  if [ -n "$SOUND" ]; then W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; afconvert -f m4af -d aac -b 320000 "$SOUND" "$W/s.m4a"; "$HERE/encode" "$FRAMES" "$FPS" "$OUT" "$W/s.m4a"; else "$HERE/encode" "$FRAMES" "$FPS" "$OUT"; fi
  exit
fi
first="$(ls "$FRAMES" | grep -E '^[a-z]*[0-9]+\.(png|jpg)$' | sort | head -1)"; [ -n "$first" ] || { echo "no numbered frames in $FRAMES"; exit 1; }
stem="${first%.*}"; num="${stem##*[a-z]}"; name="${stem%"$num"}%0${#num}d.${first##*.}"
size=""; [ -n "${OUT_W:-}" ] && [ -n "${OUT_H:-}" ] && size="$OUT_W:$OUT_H:"
rate=(-crf 12); [ -n "${BITRATE:-}" ] && rate=(-b:v "$BITRATE" -maxrate "$((BITRATE * 3 / 2))" -bufsize "$((BITRATE * 2))")
sound=(); [ -n "$SOUND" ] && sound=(-i "$SOUND"); tail=(); [ -n "$SOUND" ] && tail=(-c:a aac -b:a 320k)
ffmpeg -nostdin -v error -y -framerate "$FPS" -start_number "$((10#$num))" -i "$FRAMES/$name" ${sound[@]+"${sound[@]}"} -vf "scale=${size}flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -preset medium "${rate[@]}" -color_primaries bt709 -color_trc bt709 -colorspace bt709 ${tail[@]+"${tail[@]}"} -movflags +faststart "$OUT"
