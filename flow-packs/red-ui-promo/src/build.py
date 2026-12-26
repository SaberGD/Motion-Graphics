"""Reads plan.py (clip plan) and writes 1-FLOW-AGENT/, 2-CLIPS/ and timeline.json. Flow mode: Ingredients."""
import json, pathlib, shutil
from plan import STYLE, CLIPS, BATCHES, EXTRA_KEEP
R=pathlib.Path(__file__).resolve().parent.parent; N=len(CLIPS)
KEEP=("The ingredient images are finished designs. Rebuild each one exactly when its moment comes: same layout, colors, sizes and spelling. Show them full-frame, one after another, "
 "never side by side, never as pictures on a screen or in a collage. One continuous shot, locked-off camera. "+EXTRA_KEEP+
 " No extra text, no new objects, no live-action people, no subtitles, no watermark. No music, no dialogue.")
def clip(i):
    t0,t1,g,refs,opening,beats,ending,sfx=CLIPS[i-1]
    return (f"CLIP {i:02d} of {N} | Ingredients to Video | 9:16 | {g} seconds\nINGREDIENTS: "+"; ".join(f"@{k} = {v}" for k,v in refs)+
     f"\nSTYLE: {STYLE}\nOPENING: {opening}\n"+"\n".join(beats)+f"\nENDING: {ending}\nAUDIO: {sfx}. No music.\nKEEP: {KEEP}\n")
for i,(t0,t1,g,refs,_,beats,_,_) in enumerate(CLIPS,1):
    assert 3<=g<=10 and 1<=len(refs)<=6, i
    edges=[tuple(map(float,b[1:b.index("s]")].split("-"))) for b in beats]
    assert edges[0][0]==0 and edges[-1][1]==g and all(a[1]==b[0] for a,b in zip(edges,edges[1:])), (i,edges)
    assert i==1 or t0==CLIPS[i-2][1], i
    for k,_ in refs: assert (R/f"ingredients/{k}.png").exists(), k; assert any("@"+k in b for b in beats), (i,k)
for d in ("1-FLOW-AGENT","2-CLIPS"): shutil.rmtree(R/d,ignore_errors=True); (R/d).mkdir()
for i in range(1,N+1): (R/"2-CLIPS"/f"clip-{i:02d}.txt").write_text(clip(i))
for n,(a,b) in enumerate(BATCHES,1):
    use=list(dict.fromkeys(k for c in CLIPS[a-1:b] for k,_ in c[3]))
    part=f"This is part {n} of {len(BATCHES)} of one video. " if len(BATCHES)>1 else ""
    (R/"1-FLOW-AGENT"/f"message-{n}.txt").write_text(f"""{part}Create clips {a:02d} to {b:02d} of a vertical motion-graphics video, as {b-a+1} separate clips. I attached these {len(use)} images: {', '.join(use)}. They are finished designs to use as ingredients.

SETTINGS FOR EVERY CLIP
- Model: Omni Flash. Mode: Ingredients to Video. Aspect ratio: 9:16. One output per clip.
- Attach only the ingredients listed in that clip, in the listed order (never more than 6).
- Do not use start frames or end frames.
- Use the exact length written in each clip ({sum(c[2] for c in CLIPS[a-1:b])} seconds in total for this message).

HOW TO WORK
1. Do not merge, shorten, reorder or rewrite the clips. Do not redraw or restyle the images.
2. Generate CLIP {a:02d} only, then STOP and show it to me. Generate the rest after I approve.
3. Name the results clip-{a:02d} to clip-{b:02d}.
4. If a clip fails, or its text or layout drifts from the ingredients, tell me and ask before generating it again.
5. Do not add music and do not join the clips. I will edit them myself.

"""+"\n".join("="*60+"\n"+clip(i) for i in range(a,b+1)))
    print(f"message-{n}: attach {', '.join(use)}")
(R/"src/timeline.json").write_text(json.dumps([dict(clip=f"clip-{i:02d}",t0=c[0],t1=c[1],gen=c[2]) for i,c in enumerate(CLIPS,1)],indent=1))
print(N,"clips,",sum(c[2] for c in CLIPS),"s generated")
