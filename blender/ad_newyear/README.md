# New Year promo: the airship over Egypt
24 s, 9:16, 24 fps. Eight real photos (no AI images or video), our 3D airship with the «سنة سعيدة» design on the banner.
Two cuts: `VER=near` (big readable banner, default) and `VER=far` (more of the place).

1. `shot.py`: shots, light, airship path as (column, row, distance) at the start and the end.
2. `VER=near SHOT=giza blender -b --python scene.py -- --samples 12 --out CG/giza` (7-10 s a frame on 4 cloud cores; under 1 s with `--gpu 1` on an M4 Pro)
3. `VER=near SHOT=giza LAYER=1 python comp.py CG/giza F/giza` → JPG frames, and `F/giza_layer` with the airship alone (transparent)
4. `python sound.py audio mix.wav` → mix, `_music` and `_fx` stems

Photos: pxhere.com, all marked CC0 (free for commercial use), 1200 px public version: 1050356 aurora, 821492 Giza, 1254226 Sphinx,
1281962 Sultan Hassan and Al-Rifa'i, 1160768 Karnak, 1098401 Nile, 595538 Hurghada, 1347050 Giza (turned to night in `comp.py`).
Sound: ElevenLabs music, effects and voices, edited to the cuts.

Lessons
- A photo becomes a shot with: hand-held homography, grain, moving water, birds or snow, and cuts under 3 s.
- Extend the sky with a smooth clean gradient; mirrored sky only near the join, otherwise it smears into stripes.
- Check how wide the banner is in the frame first: under half the width nobody reads it on a phone.
- Put cuts on the music's beat grid (here 9 frames); choose shot lengths after measuring it.
