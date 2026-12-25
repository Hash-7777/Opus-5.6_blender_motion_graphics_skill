#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# How far the showcase is: showcase/bar.sh [clip ...]
cd "$(dirname "$0")" || exit 1; T0=$(date +%s); clips="${*:-flat pins sand paper watch neon globe silk}"; all=0; for c in $clips; do all=$(( all + 150 )); done
count() { for c in $clips; do find "${FRAMES:-.}/$c/frames" -name '?????.png' 2>/dev/null; done | wc -l | tr -d ' '; }
C0=$(count); while :; do
  n=$(count); now=$(( $(date +%s) - T0 )); done_=$(( n - C0 )); left='...'; [ $done_ -gt 5 ] && left="$(( (all - n) * now / done_ / 60 + 1 )) min left"
  full=$(( n * 40 / all )); line=$(printf '%*s' $full '' | tr ' ' '#')$(printf '%*s' $(( 40 - full )) '' | tr ' ' '.')
  each=''; for c in $clips; do k=$(find ${FRAMES:-.}/$c/frames -name '?????.png' 2>/dev/null | wc -l | tr -d ' '); [ "$k" -gt 0 ] && [ "$k" -lt 150 ] && each="now: $c $k/150"; done
  printf '\r\033[K[%s] %3d%% %d of %d, %s %s' "$line" $(( n * 100 / all )) "$n" $all "$left" "$each"
  [ "$n" -ge $all ] && { printf '\nAll pictures are ready.\n'; exit 0; }; sleep 3
done
