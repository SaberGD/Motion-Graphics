"""Single source for the clip plan. Writes 1-FLOW-AGENT-PROMPT.txt, 2-CLIPS/clip-XX.txt and src/timeline.json"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
STYLE = ("Flat 2D motion graphics, a premium UI-style promo for a design studio. Crisp vector shapes, perfectly sharp edges, "
 "generous empty space, everything centered. Two alternating worlds: LIGHT = soft blurry pale-pink silk gradient (#F9D3D1 to #F7E9E8); "
 "DARK = vertical gradient from near-black (#111111) at the top to muted red (#BF3B3C) at the bottom. Accents: pure red #FA0000, white, black. "
 "Rounded pills and circles. Clean modern sans-serif lettering like Inter Medium. Motion is snappy and elastic: elements accelerate fast, "
 "overshoot slightly, then settle.")
KEEP = ("Use the start frame and end frame exactly as given: same layout, colors, spelling and sizes. Single continuous shot, locked-off camera, no scene cuts. "
 "No photorealism, no 3D camera, no people, no hands. No extra text, no misspelled or morphing letters, no subtitles, no watermark. No music, no dialogue.")
# start key, end key, source in, source out, generated seconds, beats, sfx
C = [
("K01","K02",0.00,2.15,5,["[0-1.5s] The red dot slides along the black pill from left to right with a smooth ease, like a slider being dragged. The background stays still.",
  "[1.5-2.3s] When the dot reaches the right end, the black pill turns into a white search bar and a light-grey browser window with three tiny red dots unfolds around it.",
  "[2.3-4s] The words \"Designs that guide you right\" type into the search bar letter by letter from the left.",
  "[4-5s] A small glossy coral arrow cursor flies in from the lower right, lands on the red dot and clicks; the dot squeezes slightly."],"soft slider swipe, light keyboard ticks, one mouse click"),
("K02","K03",2.15,3.50,3,["[0-1s] The browser window is pushed up as a giant white rounded tile with a thick red up-arrow rises from the bottom and fills the whole frame.",
  "[1-2.2s] The giant tile shrinks quickly toward the center, revealing the dark gradient background behind it.",
  "[2.2-3s] As the tile lands small in the middle, a white pill \"Not just\" pops out to its left and a red pill \"work\" pops out to its right, with a tiny bounce."],"deep whoosh, then two soft pops"),
("K03","K04",3.50,4.60,3,["[0-0.7s] The row of three pills holds, barely drifting.",
  "[0.7-2.2s] The row swings from horizontal to vertical: \"Not just\" moves to the top, the arrow tile rotates clockwise from up to right in the middle, and the red pill moves to the bottom while its word flips from \"work\" to \"pixels\".",
  "[2.2-3s] The stack settles with a small overshoot and holds."],"quick mechanical click and swish"),
("K04","K05",4.60,5.87,3,["[0-1.8s] Two huge white circles enter from the upper-right and lower-left corners and orbit clockwise around the center, shrinking as they turn. The stack of pills shrinks with them.",
  "[1.8-2.6s] The pills shrink to nothing; the two white circles spiral into the center.",
  "[2.6-3s] A red four-point star spins open between the two small circles."],"rising swirl whoosh"),
("K06","K07",5.87,6.63,3,["[0-0.8s] The red star spins, turns into a thin red outline and vanishes.",
  "[0.8-2.2s] The black word \"Ideas\" appears letter by letter; each letter rises from below with a fade and a small bounce.",
  "[2.2-3s] Two small red four-point sparkles twinkle in, one at the upper left of the word and one at the lower right."],"bright sparkle chime"),
("K07","K08",6.63,7.50,3,["[0-1s] The sparkles fade out and the word \"Ideas\" slides off quickly to the left.",
  "[1-2.4s] The words \"That perform\" slide in from the right with letters fading in, slowing down as they reach the center.",
  "[2.4-3s] \"That perform\" holds still in the center."],"fast swish"),
("K08","K09",7.50,8.17,3,["[0-0.8s] The words \"That perform\" collapse into a small black rounded square in the center.",
  "[0.8-2.2s] The black square scales up quickly into a large rounded card, while tilted white website layouts slide diagonally inside it.",
  "[2.2-3s] The card overshoots slightly, settles, and the layouts keep drifting slowly."],"bassy pop"),
("K09","K10",8.17,9.77,4,["[0-1.5s] The card skews and tilts like a sheet of paper turning, and its picture fades to flat mid-grey.",
  "[1.5-2.2s] The grey shape grows until it nearly fills the width; a thin off-white selection box with square corner handles draws itself on top.",
  "[2.2-3.4s] The selection box stretches to the right as the words \"Saber Group\" type in letter by letter.",
  "[3.4-4s] Everything holds."],"paper flick, then soft typing ticks"),
("K10","K11",9.77,10.67,3,["[0-1.4s] The grey shape rotates back upright, shrinks and turns white, becoming a rounded portrait card; the selection box disappears.",
  "[1.4-2.4s] Small design thumbnails with tiny red labels fade in on the card and scroll slowly upward.",
  "[2.4-3s] A thick dark-red curved ribbon sweeps in behind the card from the left and stops."],"smooth whoosh"),
("K12","K13",10.67,12.77,4,["[0-1s] Red, white and grey rounded lines burst outward from the center in all directions, like a firework, starting short and growing long.",
  "[1-1.8s] The white words \"Motion that\" scale up from tiny in the center.",
  "[1.8-2.5s] A red pill grows open underneath and shows \"connects\".",
  "[2.5-4s] A small glossy coral arrow cursor glides in from the right and touches the bottom of the pill. The lines rotate very slowly."],"punchy impact at the start, soft click at the end"),
("K14","K15",12.77,13.60,3,["[0-0.8s] A thin black slider bar draws itself outward from its center near the lower third.",
  "[0.8-2.2s] A square picture card is revealed from right to left by a wave of blocky pixel squares, while thin black lines draw above and below it.",
  "[2.2-3s] A glossy coral arrow cursor lands on the small green dot at the right end of the slider."],"digital glitch ticks"),
("K15","K16",13.60,14.93,3,["[0-0.4s] Brief hold.",
  "[0.4-2.6s] The cursor drags the green dot from the right end of the slider to the left. In sync, the picture strip scrolls left: the laptop picture leaves, a black picture of a white isometric block city slides to the center and its blocks grow upward, and a white window card enters at the right edge.",
  "[2.6-3s] The strip eases to a stop."],"smooth drag sound with soft ratchet ticks"),
("K16","K17",14.93,16.90,4,["[0-0.8s] A circular mask closes toward the center, shrinking the whole pink gallery into a small white dot and revealing the dark gradient around it.",
  "[0.8-1.6s] The dot splits into a row of four white circles: a black star icon, two plain white, and black vertical sound bars.",
  "[1.6-2.4s] The row ripples like a wave and separates into two pairs, upper left and lower right.",
  "[2.4-4s] The plain circles stretch into white pills that read \"For creators\" and \"For businesses\". Tiny white sparkles twinkle."],"iris whoosh, four quick pops"),
("K17","K18",16.90,18.67,4,["[0-1.3s] The two icon circles fly in short arcs with slight motion blur around their pills and land on the opposite ends.",
  "[1.3-2.3s] Both pills shrink back into plain white circles while their words are erased.",
  "[2.3-4s] The four circles gather and spin around the center as a tight ring."],"two swishes, then a rising spin"),
("K14","K19",18.67,23.00,5,["[0-0.6s] The logo tile appears large in the center and scales down smoothly to its final size.",
  "[0.6-2s] The web address types in underneath, letter by letter.",
  "[2-5s] Everything holds, with the background gradient drifting very slowly. The logo stays perfectly sharp and undistorted."],"one deep final hit fading out"),
]
def clip(i, c):
    s,e,a,b,g,beats,sfx = c
    return (f"CLIP {i:02d} of {len(C)} | 9:16 | {g} seconds | START FRAME: {s}.png | END FRAME: {e}.png\n"
            f"STYLE: {STYLE}\n" + "\n".join(beats) + f"\nAUDIO: {sfx}. No music.\nKEEP: {KEEP}\n")
for i,c in enumerate(C,1):
    assert 3 <= c[4] <= 10 and f"-{c[4]}s]" in c[5][-1], i
    if i>1: assert c[2]==C[i-2][3], i
N=len(C); tot=sum(c[4] for c in C)
(R/"2-CLIPS").mkdir(exist_ok=True)
for i,c in enumerate(C,1): (R/"2-CLIPS"/f"clip-{i:02d}.txt").write_text(clip(i,c))
head=f"""Create a vertical motion-graphics video as {N} separate clips. The attached images K01.png to K19.png are finished keyframes. Each clip animates from one keyframe to another.

SETTINGS FOR EVERY CLIP
- Model: Omni Flash. Mode: Frames to Video (start frame + end frame). Aspect ratio: 9:16. One output per clip.
- Use the exact length written in each clip ({min(c[4] for c in C)} to {max(c[4] for c in C)} seconds, {tot} seconds in total).
- Use the attached keyframes as they are. Do not redraw, restyle or replace them.

HOW TO WORK
1. Do not merge, shorten, reorder or rewrite the clips.
2. Generate CLIP 01 only, then STOP and show it to me.
3. After I approve, generate the remaining clips and name them clip-01 to clip-{N}.
4. If you cannot set a start frame and an end frame yourself, tell me before generating anything.
5. If a clip fails, or its text or layout drifts from the keyframes, tell me and ask before generating it again.
6. Do not add music and do not join the clips. I will edit them myself; the motion is slower than final on purpose because I speed it up in editing.

"""
(R/"1-FLOW-AGENT-PROMPT.txt").write_text(head+"\n".join("="*60+"\n"+clip(i,c) for i,c in enumerate(C,1)))
(R/"src/timeline.json").write_text(json.dumps([dict(clip=f"clip-{i:02d}",start=c[0],end=c[1],t0=c[2],t1=c[3],gen=c[4]) for i,c in enumerate(C,1)],indent=1))
print(N,"clips",tot,"s generated")
