#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")" && pwd)
tag_sheet=$1
night_sheet=$2
shift 2
if (( $# < 1 || $# > 3 )); then
  echo "Pass one to three building IDs in column order." >&2
  exit 1
fi
output=${FZ1_SPRITE_DIR:-"$root/sprites"}
mkdir -p "$output"
column=0
for id in "$@"; do
  for state in tag nacht; do
    sheet=$tag_sheet
    y=0
    if [[ $state == nacht ]]; then
      sheet=$night_sheet
      y=512
    fi
    if [[ $tag_sheet != "$night_sheet" ]]; then y=0; fi
    magick "$sheet" -crop "512x512+$((column * 512))+$y" +repage \
      -shave 16x16 +repage -alpha on -fuzz 23% -transparent '#ff00ff' \
      -gravity center -background none -extent 512x512 -resize 256x256 \
      -depth 8 "PNG32:$output/$id-$state.png"
  done
  column=$((column + 1))
done
