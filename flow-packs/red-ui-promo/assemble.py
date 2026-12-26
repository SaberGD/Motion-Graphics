#!/usr/bin/env python3
"""Fit clip-01.mp4, clip-02.mp4 ... to the original beat timing and join them.
Usage: python3 assemble.py CLIPS_FOLDER [--music song.mp3] [--sfx 0.5] [-o final.mp4]     (needs ffmpeg)
--sfx sets the volume of the clips' own sound (0 = off)."""
import argparse, json, pathlib, subprocess as sp, tempfile
a=argparse.ArgumentParser(); a.add_argument("folder"); a.add_argument("--music"); a.add_argument("--sfx",type=float,default=.5); a.add_argument("-o",default="final.mp4"); a=a.parse_args()
T=json.loads((pathlib.Path(__file__).resolve().parent/"src/timeline.json").read_text()); FPS=30
src=[pathlib.Path(a.folder)/(c["clip"]+".mp4") for c in T]
miss=[p.name for p in src if not p.exists()]
if miss: raise SystemExit("Missing: "+", ".join(miss))
def probe(p,sel,ent): return sp.run(["ffprobe","-v","error",*sel,"-show_entries",ent,"-of","csv=p=0",str(p)],capture_output=True,text=True,check=True).stdout.strip()
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d); names=[]
    for c,p in zip(T,src):
        n=round(c["t1"]*FPS)-round(c["t0"]*FPS); want=n/FPS; have=float(probe(p,[],"format=duration")); k=have/want
        tempo=[]; r=k
        while r>2: tempo.append("atempo=2"); r/=2
        while r<.5: tempo.append("atempo=0.5"); r/=.5
        tempo.append(f"atempo={r:.5f}")
        out=d/(c["clip"]+".mov"); names.append(out)
        cmd=["ffmpeg","-v","error","-y","-i",str(p)]
        has=probe(p,["-select_streams","a"],"stream=index")
        if not has: cmd+=["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
        cmd+=["-filter_complex",f"[0:v]setpts=(PTS-STARTPTS)/{k:.6f},fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1[v];"
              f"[{'0:a' if has else '1:a'}]{','.join(tempo) if has else 'anull'},volume={a.sfx},aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{want:.5f}[a]",
              "-map","[v]","-map","[a]","-frames:v",str(n),"-c:v","libx264","-crf","14","-preset","fast","-c:a","pcm_s16le",str(out)]
        sp.run(cmd,check=True); print(f'{c["clip"]}: {have:.2f}s -> {want:.2f}s ({k:.2f}x)')
    (d/"l.txt").write_text("".join(f"file '{n}'\n" for n in names)); L=T[-1]["t1"]
    cmd=["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(d/"l.txt")]
    if a.music: cmd+=["-i",a.music,"-filter_complex",f"[1:a]aresample=48000,atrim=0:{L},afade=t=out:st={L-1.2}:d=1.2[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]","-map","0:v","-map","[a]"]
    sp.run(cmd+["-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",a.o],check=True)
print("Saved",a.o)
