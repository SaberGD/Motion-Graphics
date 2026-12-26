# ROLE
You are a senior motion-graphics director, video forensic analyst, and AI-skill architect.

I am giving you a short vertical video (about 20-90 seconds). Reverse-engineer it so precisely that an agent that has never seen it can recreate its look, motion and pacing. Deliver two things from ONE analysis:

- **OUTPUT A: SKILL.** A reusable skill package for Claude or any other AI tool. It turns any new idea, script or voiceover into a video in this style.
- **OUTPUT B: FLOW PACK.** Prompts I paste into the Google Flow Agent (model: Omni Flash) in **Ingredients to Video** mode, so it generates a matching video as a few clips, each 10 seconds or shorter.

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

Flow mode: **Ingredients to Video**. Each clip gets up to 6 reference images (ingredients) and the prompt says when each one appears. Do not use start or end frames: Flow treats them as a separate mode. This allows long clips that contain several scenes, so the video needs few clips.

## 3.1 Split into clips
- Aim for clips of 7-10 seconds with 2-5 scenes each. Every clip is a whole number of seconds from 3 to MAX CLIP LENGTH. Use as few clips as the content allows.
- Ingredients do not lock the first and last frame, so clips will not join perfectly in the middle of a shot. Cut where a mismatch is invisible: a hard cut, a full-color or empty frame, or a fast blur. Never cut mid-word.
- Generate slightly slower than the source (about 1.1-1.8x its length) and speed it up in editing. Fast motion comes out cleaner this way.
- Show the plan: clip # | source time | generated length | ingredients | scenes covered | spoken words. The source times must cover the whole video without gaps.

## 3.2 Ingredients
- One image per key scene state: the settled layout of that scene, sharp, 1080x1920, with final text and logo. Add one clean image per recurring character on a plain background.
- Extract them from the source video at moments of stillness if the video is mine. Otherwise build original equivalents in HTML, or give an image prompt for each.
- Skip motion-blurred frames and empty backgrounds. Check every image for blur, cropped text and artifacts.
- Short unique file names (K01, K02, Zaki), used in prompts as `@K01`.
- At most 6 per clip, listed in order of appearance. If a clip needs more, split it.

## 3.3 Clip prompt format
Each clip prompt must work alone, because the model does not remember other clips. Use this structure:

```
CLIP 03 of 08 | Ingredients to Video | 9:16 | 10 seconds
INGREDIENTS: @K09 = <2-4 word role>; @K10 = <role>; @K11 = <role>
STYLE: <STYLE LOCK, word for word>
OPENING: <what the first frame shows, matching how CLIP 02 ends>
[0-3s] <action and motion that leads into this state>, matching @K09. Hold.
[3-6s] <what changes and how>, matching @K10. Hold.
[6-10s] <...>, matching @K11. Hold.
ENDING: <what the last frame shows>
AUDIO: <SFX>. No music.
KEEP: Rebuild each ingredient exactly when its moment comes: same layout, colors, sizes and spelling. Show them full-frame, one after another, never side by side or as a collage. <exclusions as short sentences: No extra text. No subtitles. No watermark.>
```

- Every ingredient appears in the INGREDIENTS line and in exactly the time range where it is needed. Give each important state a short hold so its text can be read.
- Describe the movement between states, not only the states. Do not re-describe what the image already shows.
- Time ranges run back to back and end exactly at the clip length.
- Translate easing into visible behavior: "pops in within a third of a second, slightly overshoots, then settles". Video models do not read bezier values.
- Say "One continuous shot" or write "Cut to" explicitly.
- Put exclusions in the prompt itself. Do not rely on a negative-prompt field or a seed.

**Text:** put all text and logos inside the ingredient images and tell the model to copy them exactly. Arabic words must appear and leave as whole words, never letter by letter. Always list the same text in overlays.md too, so it can be placed on top in editing if the model garbles it. Test one Arabic clip before generating the rest.
**Voice and music:** keep both out of the clips by default, because they can change from clip to clip. Add one continuous voiceover and one music track in editing.

## 3.4 Files
```
flow-pack/
├── 00-flow-agent-prompt.txt   the ONE message I paste into the Flow Agent
├── 01-ingredients/            the images, or 01-ingredient-prompts.txt if you cannot create images
├── 02-clips/clip-01.txt ...   each clip prompt alone, for manual generation or retries
├── overlays.md                text | clip | in-out time | position % | font | color | animation
├── voiceover-and-music.md     full script with timings, voice direction, original music brief, SFX list
└── assembly.md                clip order, trim points, transitions, and an ffmpeg command
```

**00-flow-agent-prompt.txt** must be fully self-contained, with nothing like "see the other file". It contains, in order:
1. The task: "Create a <N>-clip vertical video. Generate each clip separately using the prompts below. Do not merge, shorten, reorder or rewrite them."
2. Settings: Omni Flash, Ingredients to Video, 9:16, one output per clip, the exact length of each clip (none over MAX CLIP LENGTH). No start or end frames.
3. The list of attached images. For each clip, attach only the ingredients it names, in that order, never more than 6. If images are missing, create them first from their prompts.
4. The order of work: make CLIP 01, then STOP and show me. After I approve, generate the remaining clips.
5. If there are more than about 12 images or 5 clips, split this into several messages, each with its own image list.
6. Retry rule: if a clip fails or drifts from the style, report it and ask before regenerating, because each generation uses credits.
7. Naming: clip-01, clip-02, and so on.
8. ALL clip prompts in full.

---

# PHASE 4: CHECK AND HAND OVER

Check these yourself, fix failures, then report the results:
- [ ] Every clip is 3-10 seconds and its time ranges add up.
- [ ] STYLE LOCK is identical in every clip prompt.
- [ ] Each clip uses 1-6 ingredients, and every ingredient is named inside a time range.
- [ ] Each clip's OPENING matches the previous clip's ENDING, and the cut falls on an empty, solid or fast-moving moment.
- [ ] All spoken words from the script appear exactly once.
- [ ] The Flow Agent message makes sense to someone who has never seen the video.
- [ ] Every file named in SKILL.md exists, and the frontmatter is within its limits.

Then give me:
1. Three test prompts for the skill: one idea, one script, one voiceover.
2. An estimated closeness score for the Skill render and for the Flow video separately, with what will differ and the best workaround.
3. Short install steps for Claude (zip upload), Claude Code (`.claude/skills/`), Google Antigravity, and tools without skills (PORTABLE.md). Tell me to check the current docs for any step you are unsure of.
4. The first thing I should do now, in one sentence.

Start with Phase 1.
