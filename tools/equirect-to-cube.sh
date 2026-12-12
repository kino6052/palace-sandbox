#!/usr/bin/env bash
# equirectangular (2:1) AI panorama -> 6 cube faces.
# Each face is a 90-degree rectilinear render, which is exactly a cube face,
# so there is no guessing about the c3x2 layout order.
#
# usage: tools/equirect-to-cube.sh input.jpg panos/<scene> [size]
set -euo pipefail
IN=${1:?input equirect jpg/png}
OUT=${2:?output dir, e.g. panos/atrium}
SZ=${3:-1024}
mkdir -p "$OUT"

# name yaw pitch
while read -r name yaw pitch; do
  ffmpeg -y -loglevel error -i "$IN" \
    -vf "v360=input=e:output=flat:yaw=${yaw}:pitch=${pitch}:h_fov=90:v_fov=90:w=${SZ}:h=${SZ}" \
    -frames:v 1 -q:v 3 "$OUT/$name.jpg"
  echo "  $OUT/$name.jpg"
done <<'FACES'
front 0 0
right 90 0
back 180 0
left -90 0
top 0 90
bottom 0 -90
FACES

echo "done"
