"""Voice-over for the New Year film (under 30 s; the picture is cut to it later), one take per line, same voice and settings as ad_number.   python vo.py [id ...]"""
import json, os, sys, urllib.error, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); cfg = json.load(open(f"{H}/../../explainers/08-certificate/vo.json")); E = cfg.get("eleven", cfg); os.makedirs(f"{H}/vo", exist_ok=True)
LINES = dict(l1="كل سنة وإنتو طيبين يا مصر…", l2="ويا كل اللي اتعلم معانا من ورا شاشة.", l3="عيلتنا كل سنة بتكبر… والفنانين فيها بيكتروا.",
             l4="وألفين سبعة وعشرين إن شاء الله… سنة قوة متدربين صابر جروب.", l5="لأن الـ AI… مع التأسيس الصح… هو اللي هيصنع الفارق.",
             l6="حضرت معانا كورس؟ احكيلنا ذكرى، إحساس، أو إنجاز معانا.", l7="ونفسك في إيه من صابر جروب السنة دي؟")
for k in sys.argv[1:] or LINES:
    body = {"text": LINES[k], "model_id": E.get("model_id", "eleven_v4"), **{a: E[a] for a in ("voice_settings", "language_code") if E.get(a)}}
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/vWDp3PLsTWjIhBxxUKh9?output_format=mp3_44100_192", json.dumps(body).encode(), {"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy")})
    try: open(f"{H}/vo/{k}.mp3", "wb").write(urllib.request.urlopen(r, timeout=90).read())
    except urllib.error.HTTPError as e: sys.exit(e.read().decode()[:300])
