#!/bin/bash
# clips.sh VER WORKDIR : every shot of a finished cut as its own video, with its part of the mix (run after finish.sh)
V=$1; D=$2; cd "$(dirname "$0")"; export VER=$V; mkdir -p $D/clips_$V; i=0; at=0
for n in arctic giza sphinx cairo karnak aswan hurghada finale; do
  i=$((i+1)); N=$(SHOT=$n python3 -c "import shot; print(shot.N)"); T=$(python3 -c "print($N/24)"); ss=$(python3 -c "print($at/24)")
  ffmpeg -v error -y -framerate 24 -i $D/$V-f/$n/f_%04d.jpg -ss $ss -t $T -i $D/mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=in:d=0.08,afade=t=out:st=$(python3 -c "print($T-.25)"):d=0.25" -ar 48000 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -t $T $D/clips_$V/${i}_${n}_$V.mp4
  at=$((at+N)); echo "$n $N $(stat -c %s $D/clips_$V/${i}_${n}_$V.mp4)"
done
