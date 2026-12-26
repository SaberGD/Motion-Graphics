#!/bin/bash
# Renders and edits both ads. Finished frames are kept, so it can be stopped and run again.
#   bash blender/render_all.sh check     one small frame of every shot, then a test edit (a few minutes)
#   bash blender/render_all.sh           everything -> out/banner_ad.mp4 and out/not_a_number_ad.mp4
# Options (environment): BLENDER=path  PY=python with numpy + opencv  GPU=1|0  SAMPLES=48  SCALE=150 (150 = 1080x1920)
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT="$PWD"; MODE="${1:-all}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"; GPU="${GPU:-1}"; SAMPLES="${SAMPLES:-48}"; SCALE="${SCALE:-150}"
OUT="$ROOT/out"; [ "$MODE" = check ] && OUT="$ROOT/out/check"; mkdir -p "$OUT"
[ -x "$BLENDER" ] || { echo "Blender not found: $BLENDER"; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg not found"; exit 1; }
if [ -z "${PY:-}" ]; then PY="$ROOT/.venv/bin/python"; [ -x "$PY" ] || { python3 -m venv "$ROOT/.venv"; "$PY" -m pip install -q numpy opencv-python-headless; }; fi
"$PY" -c "import cv2, numpy"
bl() { "$BLENDER" -b --python-exit-code 1 --python "$@" 2>&1 | grep -v "EGL Error" | grep -E "^GPU|^T |^FRAME|^DONE|Error|line [0-9]|no GPU" || true; }
if [ "$MODE" = check ]; then SAMPLES=4; SCALE=30; fi

echo "== 1/4 ad: not a number"
for s in A B C D E; do
  if [ "$MODE" = check ]; then bl blender/ad_number/film.py -- --shot $s --frames 60 --samples $SAMPLES --scale $SCALE --gpu $GPU --out "$OUT/film"; [ -f "$OUT/film/${s}_0060.jpg" ] || { echo "FAILED shot $s"; exit 1; }
  else bl blender/ad_number/film.py -- --shot $s --samples $SAMPLES --scale $SCALE --gpu $GPU --out "$OUT/film"; fi
done
echo "== 2/4 ad: banner on the building"
if [ "$MODE" = check ]; then bl blender/ad_banner/scene.py -- --frames 120 --samples $SAMPLES --scale $SCALE --gpu $GPU --out "$OUT/banner_cg"; "$PY" blender/ad_banner/comp.py "$OUT/banner_cg" "$OUT/banner" 120
  "$PY" blender/ad_number/post.py "$OUT/film" "$OUT/banner" "$OUT/final" 60 135 210 330 465
  "$PY" blender/ad_number/sound.py "$OUT/mix.wav" >/dev/null; ls "$OUT/final" "$OUT/banner"; echo "CHECK OK"; exit 0; fi
bl blender/ad_banner/scene.py -- --samples $SAMPLES --gpu $GPU --out "$OUT/banner_cg"

n() { ls "$1" 2>/dev/null | grep -cE "$2" || true; }
[ "$(n "$OUT/film" '^[A-E]_[0-9]{4}\.jpg$')" = 486 ] || { echo "Missing film frames: $(n "$OUT/film" '^[A-E]_[0-9]{4}\.jpg$') of 486. Run again."; exit 1; }
[ "$(n "$OUT/banner_cg" '^cg_[0-9]{4}\.png$')" = 240 ] || { echo "Missing banner frames: $(n "$OUT/banner_cg" '^cg_[0-9]{4}\.png$') of 240. Run again."; exit 1; }

echo "== 3/4 compositing, captions, sound"
"$PY" blender/ad_banner/comp.py "$OUT/banner_cg" "$OUT/banner"; (cd blender/ad_banner && "$PY" sound.py "$OUT/banner.wav")
"$PY" blender/ad_number/post.py "$OUT/film" "$OUT/banner" "$OUT/final"; "$PY" blender/ad_number/sound.py "$OUT/mix.wav"
echo "== 4/4 encoding"
enc() { ffmpeg -v error -y -framerate 30 -i "$1" -i "$2" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$3"; }
enc "$OUT/banner/ad_%04d.jpg" "$OUT/banner.wav" "$OUT/banner_ad.mp4"; enc "$OUT/final/f_%04d.jpg" "$OUT/mix.wav" "$OUT/not_a_number_ad.mp4"
for f in banner_ad not_a_number_ad; do ffprobe -v error -show_entries format=duration:stream=width,height,nb_frames -of csv=p=0 "$OUT/$f.mp4"; done; echo "DONE: $OUT"
