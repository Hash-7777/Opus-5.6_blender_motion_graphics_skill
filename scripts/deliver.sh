#!/bin/bash
# Copyright (c) 2026 Seif Hashish. MIT License.
# deliver.sh out/full/film.mov <name> [folder] : the files that go out, made from the finished film.
#   <name>.mov and <name>.mp4   the same pictures and sound, only the wrapping differs: nothing is encoded again
#   <name>-phone.mp4            720p and under 30 MB, for messages and a quick look on a phone
# A name that is taken is never written over. The MOV is made by ffmpeg's own MOV writer: one that was only renamed plays without sound on some phones.
set -euo pipefail
F="$1"; D="${3:-.}"; B="$D/$2"; mkdir -p "$D"
for x in "$B.mov" "$B.mp4" "$B-phone.mp4"; do [ -e "$x" ] && { echo "$x is there already: choose another name"; exit 1; }; done
ffmpeg -nostdin -v error -i "$F" -map 0:v:0 -map '0:a:0?' -c copy -movflags +faststart -f mov "$B.mov"; ffmpeg -nostdin -v error -i "$F" -map 0:v:0 -map '0:a:0?' -c copy -movflags +faststart -f mp4 "$B.mp4"
T="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")"; R="$(python3 -c "print(int(min(6000, 27.5 * 8000 / float('$T') - 160)))")"; P="$(mktemp -d)"; trap 'rm -rf "$P"' EXIT
O=(-vf "scale=720:720:force_original_aspect_ratio=increase:force_divisible_by=2:flags=lanczos" -c:v libx264 -preset medium -b:v "${R}k" -maxrate "$((R * 2))k" -bufsize "$((R * 3))k" -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -passlogfile "$P/pass")
ffmpeg -nostdin -v error -y -i "$F" "${O[@]}" -pass 1 -an -f null /dev/null; ffmpeg -nostdin -v error -i "$F" -map 0:v:0 -map '0:a:0?' "${O[@]}" -pass 2 -c:a aac -b:a 160k -movflags +faststart "$B-phone.mp4"
ls -lh "$B.mov" "$B.mp4" "$B-phone.mp4" | awk '{print $5, $NF}'
