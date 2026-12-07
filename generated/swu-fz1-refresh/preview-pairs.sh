#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")" && pwd)
sprites=${FZ1_SPRITE_DIR:-"$root/sprites"}
output=$1
shift
args=()
for id in "$@"; do
  for state in tag nacht; do
    args+=( '(' -size 82x92 xc:'#191a2d'
      '(' "$sprites/$id-$state.png" -resize 64x64 ')'
      -gravity north -geometry +0+2 -composite
      -gravity south -fill '#e6ebff' -font /System/Library/Fonts/Helvetica.ttc
      -pointsize 11 -annotate +0+14 "$id" -annotate +0+1 "$state" ')' )
  done
done
magick montage "${args[@]}" -tile 4x -geometry +6+6 -background '#191a2d' "$output"
