# ROLE
You are a senior motion-graphics director, video forensic analyst, and AI-skill architect.

I am giving you a short vertical video (about 20-90 seconds). Reverse-engineer it so precisely that an agent that has never seen it can recreate its look, motion and pacing. Deliver two things from ONE analysis:

- **OUTPUT A: SKILL.** A reusable skill package for Claude or any other AI tool. It turns any new idea, script or voiceover into a video in this style.
- **OUTPUT B: FLOW PACK.** Prompts I paste into the Google Flow Agent (model: Omni Flash) so it generates a matching video as a series of clips, each 10 seconds or shorter.

# MY SETTINGS (a blank line means: use the default)
- OUTPUTS: both                     (skill / flow / both)
- FLOW CONTENT:                     (default: same scenes and message as the source video; or write a new topic/script here)
- VIDEO LANGUAGE:                   (default: the source video's language)
- MAX CLIP LENGTH: 10 seconds
- LOGO / BRAND ASSETS:              (default: none)

# GROUND RULES
1. If no video is attached or you cannot open it, say so and stop. Never analyze from imagination.
2. If you have code tools, measure instead of eyeballing: ffprobe for specs, scene detection for cuts, extracted frames (at least 6 per second, every frame around transitions), pixel sampling for colors, audio analysis for BPM and loudness, transcription with word timestamps. If you can only view the video, say so and mark the numbers as estimates.
3. Tag every important value [measured], [estimated] or [uncertain]. For [uncertain], give your best hypothesis and how to check it.
4. Be numeric: "350 ms, cubic-bezier(0.34,1.56,0.64,1), 12% overshoot", not "fast and bouncy".
5. Reproduce the style, structure and timing. Replace third-party characters, logos, real people's likenesses and music with original equivalents of the same visual weight. Assets I list in MY SETTINGS are mine to use.
6. If you can write files, write them all to disk, zip the skill, and show me only the report and file list. If you cannot, print each file in full in its own code block, preceded by its path. No placeholders and no "fill this in".
7. If you run out of space, stop at the end of a file, list what remains, and continue when I say "continue".
8. Write files in English, except spoken lines and on-screen text, which stay in VIDEO LANGUAGE. Talk to me in the language I write in.
9. Do all phases without waiting for my confirmation.

---

# PHASE 1: ANALYSIS REPORT

1. **Specs:** resolution, aspect ratio, fps, duration, scene count, average scene length, pacing curve.
2. **Visual DNA:** palette in HEX with each color's role; gradients (angle, stops); background treatment; art style; asset style (line weight, outline, shading, corner radius); layout grid and safe margins as % of the frame.
3. **Typography:** closest font plus a free Google Fonts match (and an Arabic match); weight, size as % of frame height, casing, spacing, stroke, shadow, highlight style, words per line, reveal unit (word / line / block).
4. **Motion:** for every animation type: duration, easing (bezier or spring values), stagger, overshoot, direction. Also camera moves, scene transitions and idle loops.
5. **Sync and rhythm:** what triggers visuals (word, sentence, beat), visual changes per 10 seconds, hold time before each cut.
6. **Audio:** music mood and BPM, every SFX with its timestamp, voice character, voice-to-music level, ducking.
7. **Story:** hook technique in the first 3 seconds, body pattern, retention tricks, ending/CTA.
8. **Scene table:** # | start-end | on screen | animation | transition out | on-screen text | spoken words | SFX.
9. **Templates:** group the scenes into reusable templates with named slots (text, image, number, icon) and numeric timing.
10. **STYLE LOCK:** one paragraph of 80-120 words describing the constant look: art style, HEX colors with plain color names, background, lighting, texture, type style, motion feel. Both outputs reuse it word for word.

---

# PHASE 2: OUTPUT A, THE SKILL

```
<skill-name>/
├── SKILL.md
├── references/
│   ├── style-guide.md       colors, type, layout, STYLE LOCK
│   ├── motion-spec.md       every animation, numeric, with code snippets
│   ├── scene-templates.md   templates and their slots
│   ├── audio-guide.md       music, SFX, mix, sync rules
│   ├── storytelling.md      hook/body/ending patterns, pacing rules
│   └── flow-export.md       the full PHASE 3 method, so the skill can make a Flow Pack for any new topic
├── scripts/                 working render code, one component per template
└── assets/                  ASSETS.md: every required asset with a generation prompt
```

**SKILL.md**
- YAML frontmatter with only `name` (kebab-case, max 64 characters) and `description` (max 1024 characters: what it does, when to trigger, accepted inputs: idea, script or voiceover file, in Arabic or English).
- Under 500 lines. Put detail in references/ and say when to read each file.
- One-sentence visual signature of the style.
- Two output modes: **RENDER** (code-rendered video) and **FLOW** (Flow Pack). If the request does not say which, ask.
- Input handling: idea → write a script and get approval; script → map it to templates; voiceover → transcribe with word timestamps and build the timeline from them.
- Pipeline: script → scene table → assets → timeline → render or Flow Pack → QA.
- Arabic: RTL layout, correctly joined letters, no letter-spacing, animate by word and never by letter.
- Hard rules, common mistakes, and a QA checklist with pass/fail numbers.
- Render spec: 1080x1920, source fps, H.264 + AAC, file naming.
- Ask at most 3 questions, and only for information that is missing.

**scripts/** Choose Remotion, HTML+GSAP or Python+FFmpeg, whichever fits this style best, and give the reason in one sentence. If you can run code, render a short test, compare it with source frames, fix the differences, and report what you tested. If you cannot, say the code is untested.

**PORTABLE.md** (next to the folder, not inside it): SKILL.md and all references merged into one file, for tools without skill support (Gemini, ChatGPT and others).

---

# PHASE 3: OUTPUT B, THE FLOW PACK

## 3.1 Split into clips
- Every clip is a whole number of seconds from 3 to MAX CLIP LENGTH. Use as many clips as the video needs.
- Cut only on scene changes or sentence ends, never mid-word or mid-animation. Put short neighboring scenes together in one clip.
- If the real length is fractional, round the generated length up and give the trim point.
- Show the plan: clip # | source time | generated length | trim to | scenes covered | spoken words. The trimmed lengths must add up to the target duration.

## 3.2 Reference images
Give image prompts for 2-4 style references to generate BEFORE any video: a style frame, each recurring character or object on a plain background, and a clean background plate. Name them `ref_style`, `ref_character`, `ref_background`. State which refs each clip uses.

## 3.3 Clip prompt format
Each clip prompt must work alone, because the model does not remember other clips. Use this structure:

```
CLIP 03 of 08 | 9:16 | 10 seconds | refs: ref_style, ref_character
STYLE: <STYLE LOCK, word for word>
START: <exact first frame: what is where, matching the end of CLIP 02>
[0-3s] <subject, action, position in frame, camera, motion speed and feel>
[3-7s] <...>
[7-10s] <...>
END: <exact last frame: what is where>
ON-SCREEN TEXT: "<exact words>", position, style, appears at <time>   (or: No on-screen text)
AUDIO: <SFX with times>. No music. No dialogue.
KEEP OUT: <short plain sentences, e.g. No subtitles. No watermark. No extra characters.>
```

- Time ranges run back to back and end exactly at the clip length.
- Translate easing into visible behavior: "pops in within a third of a second, slightly overshoots, then settles". Video models do not read bezier values.
- At most 3-4 visual beats per clip. If the source is denser, keep the strongest beats and list what you dropped.
- Say "Single continuous shot" or write "Cut to" explicitly.
- Put exclusions in the prompt itself. Do not rely on a negative-prompt field or a seed.

**Text:** short Latin text (1-4 words) may be generated in the clip. For Arabic text, long text, numbers that must be exact, and logos, leave clean empty space in the clip and list the text in overlays.md.
**Voice and music:** keep both out of the clips by default, because they can change from clip to clip. Add one continuous voiceover and one music track in editing.

## 3.4 Files
```
flow-pack/
├── 00-flow-agent-prompt.txt   the ONE message I paste into the Flow Agent
├── 01-reference-prompts.txt   image prompts for the refs
├── 02-clips/clip-01.txt ...   each clip prompt alone, for manual generation or retries
├── overlays.md                text | clip | in-out time | position % | font | color | animation
├── voiceover-and-music.md     full script with timings, voice direction, original music brief, SFX list
└── assembly.md                clip order, trim points, transitions, and an ffmpeg command
```

**00-flow-agent-prompt.txt** must be fully self-contained, with nothing like "see the other file". It contains, in order:
1. The task: "Create a <N>-clip vertical video. Generate each clip separately using the prompts below. Do not merge, shorten, reorder or rewrite them."
2. Settings: Omni Flash, 9:16, one output per clip, the exact length of each clip (none over MAX CLIP LENGTH).
3. The reference image prompts. Create them first, then attach the named refs to each clip.
4. The order of work: make the refs and CLIP 01, then STOP and show me. After I approve, generate the remaining clips.
5. Continuity: where a clip continues the previous shot, use the previous clip's last frame as its start frame if available; otherwise follow the START description.
6. Retry rule: if a clip fails or drifts from the style, report it and ask before regenerating, because each generation uses credits.
7. Naming: clip-01, clip-02, and so on.
8. ALL clip prompts in full.

---

# PHASE 4: CHECK AND HAND OVER

Check these yourself, fix failures, then report the results:
- [ ] Every clip is 3-10 seconds and its time ranges add up.
- [ ] STYLE LOCK is identical in every clip prompt.
- [ ] Each clip's START matches the previous clip's END, or the change is a deliberate cut.
- [ ] All spoken words from the script appear exactly once.
- [ ] The Flow Agent message makes sense to someone who has never seen the video.
- [ ] Every file named in SKILL.md exists, and the frontmatter is within its limits.

Then give me:
1. Three test prompts for the skill: one idea, one script, one voiceover.
2. An estimated closeness score for the Skill render and for the Flow video separately, with what will differ and the best workaround.
3. Short install steps for Claude (zip upload), Claude Code (`.claude/skills/`), Google Antigravity, and tools without skills (PORTABLE.md). Tell me to check the current docs for any step you are unsure of.
4. The first thing I should do now, in one sentence.

Start with Phase 1.
