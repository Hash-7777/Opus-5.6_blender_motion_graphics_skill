#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# A live bar for render_shot.sh, run in a second terminal from the film's folder: shot_bar.sh <total frames>
T="$1"; S="$(date +%s)"; count() { echo $(( $(ls frames/*/*.png 2>/dev/null | grep -vc part) + $(cat out/clip-* 2>/dev/null | awk '{s+=$1} END{print s+0}') )); }; n0="$(count)"; clear
while :; do
  n="$(count)"; e=$(( $(date +%s) - S )); d=$((n - n0)); left="..."; [ "$d" -gt 2 ] && left="$(( e * (T - n) / d / 60 )) min left"
  k=$((n * 26 / T)); printf '\r%-26s %3d/%d %3d%%  %-14s' "$(printf '#%.0s' $(seq 1 $((k > 0 ? k : 1))))" "$n" "$T" "$((n * 100 / T))" "$left"
  [ "$n" -ge "$T" ] && { echo; echo Done; break; }; sleep 4
done
