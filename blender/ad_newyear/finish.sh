#!/bin/bash
# finish.sh VER WORKDIR PYTHON : composite every shot of one cut as its CG completes, then encode the film and the transparent layer
V=$1; D=$2; PY=$3; cd "$(dirname "$0")"; O="arctic giza sphinx cairo karnak aswan hurghada finale"; export VER=$V LAYER=1; F=$D/$V-f; mkdir -p $F
for n in finale arctic giza cairo karnak hurghada sphinx aswan; do
  N=$(SHOT=$n python3 -c "import shot; print(shot.N)")
  until [ $(ls $D/$V/$n/cg_????.png 2>/dev/null | wc -l) -ge $N ]; do sleep 5; done
  SHOT=$n J=2 $PY comp.py $D/$V/$n $F/$n
done
rm -rf $F/all $F/lay; mkdir -p $F/all $F/lay; i=0
for n in $O; do for p in $F/$n/f_*.jpg; do i=$((i+1)); k=$(printf %04d $i); ln $p $F/all/$k.jpg; ln $F/${n}_layer/l_${p##*f_}.png $F/lay/$k.png 2>/dev/null || ln $F/${n}_layer/l_$(basename $p .jpg | cut -c3-).png $F/lay/$k.png; done; done
ffmpeg -v error -y -framerate 24 -i $F/all/%04d.jpg -i $D/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest $D/new_year_$V.mp4
echo "$i frames"; ls -la $D/new_year_$V.mp4
