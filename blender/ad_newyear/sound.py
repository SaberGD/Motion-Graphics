"""Mix of the promo: festive music, crowd, fireworks, places and the airship's engine.   python sound.py AUDIO_DIR out.wav   (stems are written next to it)"""
import sys, subprocess, wave, numpy as np, shot as S
SR = 48000; D, OUT = sys.argv[1:3]; ns = [S.S_[k]["n"] / S.FPS for k in S.ORDER]; T0 = dict(zip(S.ORDER, np.cumsum([0] + ns[:-1]))); TOT = sum(ns); n = int(TOT * SR); t = np.arange(n) / SR; rng = np.random.default_rng(2)


def load(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/{f}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout; a = np.frombuffer(r, "f4").reshape(-1, 2).astype(float); return a / np.sqrt((a ** 2).mean() + 1e-12) * .1


def put(bus, a, at, g=1., fi=.15, fo=.4, dur=None, src=0.):
    a = a[int(src * SR):]; a = a[:int(dur * SR)] if dur else a; m = len(a); e = np.minimum(1, np.minimum(np.arange(m) / (fi * SR), (m - np.arange(m)) / (fo * SR))); i = int(at * SR); a = a * e[:, None] * g
    if i < 0: a, i = a[-i:], 0
    k = min(len(a), n - i); bus[i:i + k] += a[:k]


mus = np.zeros((n, 2)); fx = np.zeros((n, 2)); vox = np.zeros((n, 2)); fin = T0["finale"]
D0 = 11.64; X = .02                                               # the music's drop; its bar is 3 s, so three bars are repeated once to reach midnight
m_ = load("music"); put(mus, m_, 0, 1., .3, X, D0 + 9 - (D0 - T0["giza"]) , D0 - T0["giza"]); put(mus, m_, T0["giza"] + 9 - X, 1., X, .3, None, D0 + 3 - X)
put(fx, load("wind"), 0, .8, .3, .8); put(fx, load("bells"), .1, .55, .1, 1.2)
put(fx, load("city"), T0["cairo"] - .1, .5, .15, .3, 2.8); put(fx, load("water"), T0["aswan"] - .1, .5, .15, .3, 2.4)
# the crowd counts: five voices, each many times over with other pitch, delay and place, in an open square
SEG = dict(asmaa=((.10, .78), (1.05, 1.75), (2.03, 2.8), (3.04, 4.1)), ehab=((.10, .88), (1.10, 1.82), (2.08, 2.85), (3.15, 4.3)), anas=((.08, .7), (1.02, 1.65), (2.06, 2.7), (3.02, 4.0)), abdol=((.08, .7), (.98, 1.66), (1.97, 2.64), (2.98, 4.0)), jess=((.10, .85), (1.10, 1.85), (2.15, 2.85), (3.2, 4.3)))
for name, seg in SEG.items():
    v = load("cd_" + name)
    for c in range(7):
        rate = 1 if c == 0 else rng.uniform(.93, 1.08); pan = rng.uniform(.12, .88); g = .62 if c == 0 else .30
        for (a, b), at in zip(seg, (fin - 3, fin - 2, fin - 1, fin)):
            w = v[int(a * SR):int(b * SR)].mean(1); w = np.interp(np.arange(0, len(w) - 1, rate), np.arange(len(w)), w); put(vox, np.stack([w * np.sqrt(1 - pan), w * np.sqrt(pan)], 1), at - .02 + (0 if c == 0 else rng.uniform(0, .09)), g, .01, .03)
ir = rng.normal(size=(int(1.1 * SR), 2)) * np.exp(-np.arange(int(1.1 * SR)) / SR / .22)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); L_ = n + len(ir); vox += .32 * np.fft.irfft(np.fft.rfft(vox, L_, axis=0) * np.fft.rfft(ir, L_, axis=0), L_, axis=0)[:n]
put(fx, load("crowd"), fin - 3.2, .22, .6, .3, 3.3, 3.); put(fx, load("crowd"), fin + .15, .75, .12, 1.4, 5.6)
import importlib, os
os.environ["SHOT"] = "finale"; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "comp.py")).read(); BUR = eval(src[src.index("[(-.7, 230"):src.index("]\n", src.index("[(-.7, 230")) + 1])
fr = load("fire")                                                  # one recorded shell per burst that is seen, a little later than its light
for i, (t0, x, y, sc, _) in enumerate(BUR):
    q = np.array([1 - .5 * x / 1080, .5 + .5 * x / 1080]); put(fx, fr * q, fin + t0 + .12, .8 * sc, .004, .5, .7, (.0, .73, 1.47)[i % 3])
# whoosh into every cut: air moved by the airship
for k in S.ORDER[1:]:
    m = int(.9 * SR); x = np.fft.irfft(np.fft.rfft(rng.normal(size=m)) * np.exp(-np.fft.rfftfreq(m, 1 / SR) / 900), m); x /= x.std(); u = np.arange(m) / m; e = np.where(u < .62, (u / .62) ** 3, ((1 - u) / .38) ** 2); p = np.linspace(.85, .2, m); put(fx, np.stack([x * np.sqrt(1 - p), x * np.sqrt(p)], 1) * e[:, None] * .10, T0[k] - .56, .6, .001, .01)
ph = 2 * np.pi * np.cumsum(1 + .02 * np.sin(2 * np.pi * .17 * t)) / SR; eng = sum(a * np.sin(ph * f + a * 5) for f, a in ((46, .7), (92, 1), (93.2, .6), (138, .5), (184, .4), (276, .2))) * (1 + .25 * np.sin(ph * 15.3)); fx += (eng * .012)[:, None]
lo = np.fft.irfft(np.fft.rfft(mus, axis=0) / (1 + (np.fft.rfftfreq(n, 1 / SR)[:, None] / 380) ** 4), n, axis=0); k = np.interp(t, [fin - 3.1, fin - 2.8, fin - .05, fin], [0, 1, 1, 0])[:, None]; mus = mus * (1 - k) + lo * .75 * k * (.55 + .45 * np.clip((t[:, None] - fin + 3) / 3, 0, 1))      # the band holds its breath for the countdown
mus *= np.interp(t, [0, fin, fin + .01], [.92, .92, 1.12])[:, None]
def save(p, a):
    with wave.open(p, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
raw = mus * 1.25 + fx * .9 + vox * 1.15; mix = np.tanh(raw * 1.5); mix *= np.minimum(1, (t[-1] - t) / .5)[:, None]; g = .86 / np.abs(mix).max(); save(OUT, mix * g); save(OUT[:-4] + "_music.wav", np.tanh(mus * 1.9) * g); save(OUT[:-4] + "_fx.wav", np.tanh((fx * .9 + vox * 1.15) * 1.5) * g)
print("cuts", {k: round(float(v), 3) for k, v in T0.items()}, "total", TOT); print(*(f"{20 * np.log10(mix[i:i + SR // 2].std() + 1e-6):.0f}" for i in range(0, n, SR // 2)))
