#!/usr/bin/env bash
# Placeholder cube faces + sprites, so the sandbox runs before any AI image exists.
set -euo pipefail
cd "$(dirname "$0")/.."
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf

face() { # scene face c0 c1
  local scene=$1 f=$2 c0=$3 c1=$4
  mkdir -p "panos/$scene"
  local gf="gradients=s=1024x1024:c0=$c0:c1=$c1:d=1"
  if [ -f "$FONT" ]; then
    gf="$gf,drawtext=fontfile=$FONT:text='$f':fontcolor=white@0.9:fontsize=72:x=(w-tw)/2:y=(h-th)/2"
    gf="$gf,drawtext=fontfile=$FONT:text='$scene':fontcolor=white@0.5:fontsize=40:x=(w-tw)/2:y=(h-th)/2+110"
  fi
  ffmpeg -y -loglevel error -f lavfi -i "$gf" -frames:v 1 -q:v 3 "panos/$scene/$f.jpg"
}

# hue-coding: front warm, right/left cooler, back purple, top light, bottom dark
face atrium front  '#3d2f1f' '#6b4a2a'
face atrium right  '#1f2a3d' '#2a4a6b'
face atrium left   '#1f2a3d' '#2a4a6b'
face atrium back   '#2a1f3d' '#4a2a6b'
face atrium top    '#3b4552' '#8fa3b8'
face atrium bottom '#0d1116' '#1b232c'

face hall front  '#1f3d2f' '#2a6b4a'
face hall right  '#1f2a3d' '#2a4a6b'
face hall left   '#1f2a3d' '#2a4a6b'
face hall back   '#2a1f3d' '#4a2a6b'
face hall top    '#3b4552' '#8fa3b8'
face hall bottom '#0d1116' '#1b232c'

mkdir -p sprites
sprite() { # name bg border
  local n=$1 bg=$2 bd=$3
  ffmpeg -y -loglevel error -f lavfi -i "color=c=$bg:s=256x256,format=rgba" \
    -vf "drawbox=x=28:y=28:w=200:h=200:color=$bd@1:t=6" -frames:v 1 "sprites/$n.png"
}
sprite box-green '#22c55e' '#86efac'
sprite box-amber '#f59e0b' '#fcd34d'
sprite box-blue  '#3b82f6' '#93c5fd'

echo "ok: $(ls panos/*/*.jpg | wc -l) faces, $(ls sprites/*.png | wc -l) sprites"
