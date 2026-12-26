# Flow pack: red UI promo (23 s, 9:16, 130 BPM)

15 clips, 3-5 s each, 53 s generated in total. Each clip runs from one keyframe to the next.

1. In Google Flow, turn on Agent, attach `keyframes/K01.png` to `K19.png`, and paste `1-FLOW-AGENT-PROMPT.txt`.
2. Check clip 01, then approve the rest.
3. If the agent cannot set start and end frames: choose Video > Frames, add the two keyframes named in the clip's first line, and paste that clip from `2-CLIPS/`.
4. Save the results as `clip-01.mp4` to `clip-15.mp4` in one folder and run:
   `python3 assemble.py FOLDER --music song.mp3 -o final.mp4`

`assemble.py` speeds each clip up to the original cut times. Beat = 0.4615 s; the music drop is at about 7 s.
Music brief: original upbeat electronic track, 130 BPM, light plucky intro, full beat from 7 s, one final hit near 21.5 s.

To change text or artwork: edit `src/keyframes.html`, run `node src/render-keyframes.js`, change the same words in `src/build.py`, run `python3 src/build.py`.
