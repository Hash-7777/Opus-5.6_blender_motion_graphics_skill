#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# Renders Blender shots from the film's own folder: every third frame of each shot first, so the
# motion can be judged early, then the rest. Stop it and start it again at any time: frames already
# on disk are kept. One at a time, because there is one graphics chip.
#
#   cd <film folder>; CLIP=1 <skill>/scripts/render_shot.sh lamp:120 courtyard:120
#
# Each name is scenes/<name>.py and its number of frames; frames land in frames/<name>/. The seconds
# each frame took go to out/render.log.
#   ENGINE=eevee   (the default) the graphics chip draws each frame at once: quick and light on memory
#   ENGINE=cycles  follows every ray: for a still, or a shot whose glass or bounced light needs it
#   CLIP=1         as soon as a shot is whole it becomes clips/<name>.mov (BITRATE, FPS), the clip is
#                  counted, and only then are its frames removed, so the disk holds one shot at a time
#   STEPS=1        no early look, each shot straight through
#   SPP=auto       (the default) each shot is measured on this computer first and gets the least work that
#                  still looks clean (scripts/plan_render.py); a number instead sets it by hand
#   JOBS=2         frames drawn side by side; without it the planner measures whether that is quicker here
#   MINUTES=60     fit the whole render into this time, giving up as little as possible and saying what
# Also RES, NOISE, BOUNCES, PACE (see blender/bl_kit.py) and BLENDER for the program's place.
# Runs on macOS, Linux and Windows (in the Bash that comes with Git); clips are made by the system's
# own encoder on a Mac and by ffmpeg anywhere else.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; export KIT="$HERE/../blender" ENGINE="${ENGINE:-eevee}" RES="${RES:-1920x1080}" NOISE="${NOISE:-0.13}" BOUNCES="${BOUNCES:-5}" PACE="${PACE:-1}"; export SPP="${SPP:-auto}"
PY="$(command -v python3 || command -v python)"; B="${BLENDER:-$(command -v blender || true)}"
for b in /Applications/Blender.app/Contents/MacOS/Blender "/c/Program Files/Blender Foundation/Blender "*/blender.exe /snap/bin/blender; do [ -z "$B" ] && [ -x "$b" ] && B="$b"; done
[ -x "$B" ] || { echo "Blender was not found: set BLENDER to the program"; exit 1; }; export BLENDER="$B"
[ $# -gt 0 ] || { echo "usage: render_shot.sh name:frames ..."; exit 1; }
mkdir -p out; ok=0
clip() {  # clip <name> <frames>: the frames go only when the clip holds every one of them
  mkdir -p clips      # frames drawn smaller to save time are enlarged here
  BITRATE="${BITRATE:-60000000}" OUT_W="${RES%x*}" OUT_H="${RES#*x}" "$HERE/clip.sh" "frames/$1" "${FPS:-30}" "clips/$1.part.mov" > /dev/null || return 1
  local n; n="$(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "clips/$1.part.mov" | tr -dc 0-9)"
  [ "$n" = "$2" ] || { echo "$1: the clip holds ${n:-no} frames, $2 wanted; frames kept"; return 1; }
  mv "clips/$1.part.mov" "clips/$1.mov"; echo "$2" > "out/clip-$1"; rm -rf "frames/$1"; echo "$1: clips/$1.mov"
}
if [ "$SPP" = auto ]; then
  "$PY" "$HERE/plan_render.py" "$@" ${MINUTES:+--minutes "$MINUTES"} || exit 1
  [ "$(sed -n 's/^ "engine": "\(.*\)",$/\1/p' out/fit.json | tr -d '\r')" = cycles ] && export ENGINE=cycles      # no graphics chip fit for the quick one
  [ "${JOBS:-auto}" = auto ] && JOBS="$(sed -n 's/^ "jobs": \([0-9]*\),$/\1/p' out/fit.json | tr -d '\r')"
fi; [ "${JOBS:-auto}" = auto ] && JOBS=1; JOBS="${JOBS:-1}"
for step in ${STEPS:-3 1}; do for shot in "$@"; do
  name="${shot%%:*}"; last="${shot##*:}"; [ -f "scenes/$name.py" ] || { echo "no scenes/$name.py here"; exit 1; }
  [ -n "${CLIP:-}" ] && [ -e "clips/$name.mov" ] && { [ "$step" = 1 ] && echo "$name: clips/$name.mov is there already; move it away to render again"; continue; }
  for j in $(seq 1 "$JOBS"); do      # each takes every JOBS-th frame; frames on disk are kept
    nice -n 5 "$B" -b --factory-startup --python "scenes/$name.py" -- frames $((1 + (j - 1) * step)) "$last" $((step * JOBS)) 2>&1 | grep -E --line-buffered "^SHOT|Error|Traceback|Shadow buffer full" | tee -a out/render.log &
  done; wait
  [ "$step" = 1 ] || continue
  have="$(ls "frames/$name" 2>/dev/null | grep -cE '^[0-9]+\.png$')"
  if [ "$have" -lt "$last" ]; then echo "$name: only $have frames on disk, $last wanted"; ok=1; elif [ -n "${CLIP:-}" ]; then clip "$name" "$last" || ok=1; fi
done; done
[ "$ok" = 0 ] && echo "all frames rendered"; exit "$ok"
