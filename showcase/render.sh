#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# Draws the showcase clips, one after another. Finished pictures are kept, so it can be stopped and started again.
#   showcase/render.sh                 all of them, 1920x1080
#   showcase/render.sh banner          the wide loop at the top of the page, 1920x600
#   showcase/render.sh pins neon       only these;  RES=640x360 SPP=8 for a quick look
cd "$(dirname "$0")" || exit 1
export KIT="$PWD/../blender" GPU_MAX="${GPU_MAX:-90}"; SIZE="${RES:-}"
BLENDER="${BLENDER:-$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)}"; OUT_ROOT="${FRAMES:-$PWD}"
care() { case $1 in pins|sand) echo 12;; watch) echo 20;; globe) echo 24;; *) echo 16;; esac; }
pool() { case $1 in flat|pins) echo 512;; *) echo 1536;; esac; }
for clip in ${@:-flat pins sand paper watch neon globe silk}; do
  case $clip in banner) export RES="${SIZE:-1920x600}";; *) export RES="${SIZE:-1920x1080}";; esac
  mkdir -p "$OUT_ROOT/$clip/frames"; log="$OUT_ROOT/$clip/render.log"
  for try in 1 2 3; do
    [ "$(find "$OUT_ROOT/$clip/frames" -name '?????.png' | wc -l)" -ge 150 ] && break
    (cd "$clip" && SPP="${SPP:-$(care $clip)}" POOL="$(pool $clip)" OUT="$OUT_ROOT/$clip/frames" nice -n 5 "$BLENDER" -b --factory-startup --python scene.py -- frames 1 150) >> "$log" 2>&1
  done
  n=$(find "$OUT_ROOT/$clip/frames" -name '?????.png' | wc -l | tr -d ' '); echo "$clip: $n of 150 pictures, $(grep -c 'buffer full' "$log") shadow warnings"
done
