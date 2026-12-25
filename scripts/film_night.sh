#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# film_night.sh : a full-size film while everybody sleeps. Draws what is missing, starts again when a shot breaks off,
# joins the pictures with the sound, checks the film and copies it to where it is wanted, never over an older file.
#
#   cd <film folder>; RES=2560x1440 GPU_MAX=90 <skill>/scripts/film_night.sh ~/Desktop/my-film.mov
#
# Ctrl-C stops it and nothing starts again by itself; the same command later goes on from the last picture. Edit nothing
# in the film folder or the kit while it runs. TRIES=8 how often, PYTHON=python3 which one, CRF=14 how fine the file is.
# In a second window: GPU_MAX=90 python3 <skill>/scripts/film_bar.py
K="$(cd "$(dirname "$0")" && pwd)"; PY="${PYTHON:-python3}"; T="$1"; [ -n "${RES:-}" ] && export RES; export GPU_MAX="${GPU_MAX:-90}" LANES="${LANES:-1}"
[ -n "$T" ] && [ -f cut.json ] || { sed -n '2,9p' "$0"; exit 2; }
[ -d "$(dirname "$T")" ] || { echo "there is no folder $(dirname "$T")"; exit 2; }
command -v caffeinate >/dev/null && caffeinate -i -w $$ &
mkdir -p frames out/full; rm -f frames/full.done; ok=no; try=0
while [ $try -lt "${TRIES:-8}" ]; do try=$((try + 1))
  "$PY" -B "$K/render_film.py" full; rc=$?; [ $rc -eq 130 ] && exit 130
  "$PY" -B "$K/render_film.py" check full > out/full/check.txt; c=$?; [ $rc -eq 0 ] && [ $c -ne 1 ] && { ok=yes; break; }          # 2: every picture is there, some want looking at
  echo "try $try broke off; going on in ${WAIT:-20} seconds"; sleep "${WAIT:-20}"
done
[ $ok = yes ] || { echo "NOT JOINED: look at out/full/check.txt and frames/full/log"; exit 1; }
CRF="${CRF:-14}" "$PY" -B "$K/render_film.py" join full || exit 1
"$PY" -B "$K/master_check.py" out/full/film.mov | tee out/full/master.txt
B="${T%.mov}"; n=1; while [ -e "$T" ]; do n=$((n + 1)); T="$B-$n.mov"; done
cp out/full/film.mov "$T" && cmp -s out/full/film.mov "$T" && touch frames/full.done && echo "FILM READY: $T" || { echo "the film is finished but could not be copied: out/full/film.mov"; exit 1; }
[ $c -eq 0 ] || echo "some pictures want looking at: out/full/check.txt"
