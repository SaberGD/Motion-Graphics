# Same Moon: 39 s, 9:16 animated short

`same-moon_9x16.mp4` (1080×1920, 24 fps). Every frame is drawn in code on a 2D canvas: no image or video generation.

| Time | Shot |
|---|---|
| 0:00 | Girl alone; she looks at the moon, then the call lights her face |
| 0:06.9 | Close-up of the boy, her face in the phone inset |
| 0:13.7 | Stacked split-screen; the panels meet, a needle stitches the seam, each wraps up in the same blanket |
| 0:24 | The seam turns upright into a side-by-side split, one moon across it |
| 0:30.9 | The moon holds still while the city appears; tilt down to his lit window |

- `src/engine.js`: palette, pencil lines, gouache and paper-grain textures
- `src/characters.js`: the two rigs and the shared blanket
- `src/scenes.js`: rooms, seam, shots, timing (cuts sit on bars at 70 BPM)
- `audio/score.py`: piano score and ambience mix

Open `index.html` to preview without sound. To rebuild:

```bash
node src/render.js /tmp/frames
(cd /tmp && npm pack @audio-samples/piano-velocity5 @audio-samples/piano-velocity7 && for f in *piano-velocity*.tgz; do mkdir -p piano/$f && tar xzf $f -C piano/$f; done)
python3 audio/score.py /tmp/piano /tmp/score.wav   # needs numpy, scipy, ffmpeg
ffmpeg -framerate 24 -i /tmp/frames/%05d.jpg -i /tmp/score.wav -vf format=yuv420p -c:v libx264 -b:v 14M -maxrate 22M -bufsize 28M -c:a aac -b:a 256k -t 39 same-moon_9x16.mp4
```

Piano samples: Salamander Grand Piano V3 by Alexander Holm (via `@audio-samples`). Room tone, city and fabric sounds: ElevenLabs sound effects.
