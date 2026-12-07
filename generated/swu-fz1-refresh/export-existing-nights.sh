#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")" && pwd)
sheet=$1
shift
if (( $# < 1 || $# > 6 )); then
  echo "Pass one to six existing FZ1 day files in sheet order." >&2
  exit 1
fi
mkdir -p "$root/sprites"
cell=0
for day in "$@"; do
  filename=${day##*/}
  id=${filename%%-*}
  read -r bounds offset < <(magick "$day" -alpha on -trim -format '%wx%h %X%Y\n' info:)
  magick -size 256x256 xc:none \
    \( "$sheet" -crop "512x512+$((cell % 3 * 512))+$((cell / 3 * 512))" +repage \
       -shave 16x16 +repage -alpha on -fuzz 23% -transparent '#ff00ff' \
       -trim +repage -resize "$bounds!" \) \
    -gravity northwest -geometry "$offset" -composite -depth 8 \
    "PNG32:$root/sprites/$id-nacht.png"
  cell=$((cell + 1))
done
