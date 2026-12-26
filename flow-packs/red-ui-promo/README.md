# Flow pack: red UI promo (23 s, 9:16, 130 BPM)

5 clips in Ingredients to Video mode, 38 s generated in total.

1. In Google Flow, turn on Agent. Open `1-FLOW-AGENT/message-1.txt`, attach the images named in its first paragraph from `ingredients/`, and paste the message.
2. Check the first clip, then approve the rest. Music brief: original upbeat electronic track, 130 BPM, light plucky intro, full beat from 7 s, one final hit near 21.5 s.
3. To do it by hand: Video > Ingredients, add the images listed in the clip, and paste that clip from `2-CLIPS/`.
4. Save the results as `clip-01.mp4`, `clip-02.mp4` ... in one folder and run: `python3 assemble.py FOLDER --music song.mp3 -o final.mp4`

`assemble.py` fits each clip to the original timing. To change the plan, edit `src/plan.py` and run `python3 src/build.py`.
