"""Voice-over, one take per line with word times.   python blender/ad_number/vo.py [id ...]"""
import base64, json, os, sys, urllib.error, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); cfg = json.load(open(f"{H}/../../explainers/08-certificate/vo.json"))
E = cfg.get("eleven", cfg)
os.makedirs(f"{H}/vo", exist_ok=True)
LINES = dict(l1="في أي كورس… إنتَ رقم.", l2="رقم في كشف… ورقم في جروب.", l3="بس هنا… إنتَ ليك اسم.",
             l4="توبيك باسمك، مدرب بيتابعك، ومارو بيرد عليك من بياناتك إنتَ.", l5="والشهادة؟ التزامك هو اللي بيجيبها.", l6="صابر جروب. إنتَ مش رقم.")
mf = f"{H}/vo/marks.json"; M = json.load(open(mf)) if os.path.exists(mf) else {}
for k in sys.argv[1:] or LINES:
    body = {"text": LINES[k], "model_id": E.get("model_id", "eleven_v4"), **{a: E[a] for a in ("voice_settings", "language_code") if E.get(a)}}
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/vWDp3PLsTWjIhBxxUKh9/with-timestamps?output_format=mp3_44100_192", json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy")})
    try: d = json.load(urllib.request.urlopen(r, timeout=90))
    except urllib.error.HTTPError as e: sys.exit(e.read().decode()[:300])
    open(f"{H}/vo/{k}.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
    a = d["alignment"]; w, out = "", []
    for c, s, e in zip(a["characters"] + [" "], a["character_start_times_seconds"] + [0], a["character_end_times_seconds"] + [0]):
        if c.isspace():
            if w: out.append([w, round(t0, 3), round(t1, 3)])
            w = ""
        else:
            if not w: t0 = s
            w += c; t1 = e
    M[k] = out; print(k, out)
json.dump(M, open(mf, "w"), ensure_ascii=False, indent=0)
