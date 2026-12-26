"""Music and effects, synthesised and locked to times.py; voice takes are laid on top if vo/l1..l6.mp3 exist.   python sound.py out.wav"""
import sys, os, wave, subprocess, numpy as np, times as T
SR = 48000; n = int(T.END * SR); t = np.arange(n) / SR; rng = np.random.default_rng(5); F = np.fft.rfftfreq(n, 1 / SR); tau = 2 * np.pi; H = os.path.dirname(os.path.abspath(__file__))
def noise(lo, hi, sl=0.):
    a = np.fft.rfft(rng.normal(size=n)); x = np.fft.irfft(a / (1 + (lo / np.maximum(F, 1)) ** 4) / (1 + (F / hi) ** 4) * np.maximum(F, 20) ** sl, n); return x / np.abs(x).max()
def hit(at, dec, att=.002): d = np.maximum(t - at, 0); return (t > at) * (1 - np.exp(-d / att)) * np.exp(-d / dec)
def win(a, b, fi=.1, fo=.1): return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
def pan(x, p): return np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1)
def pluck(at, f, d=.5, g=1.): return g * hit(at, d, .003) * (np.sin(tau * f * t) + .4 * np.sin(tau * 2 * f * t) * hit(at, d * .5) + .15 * np.sin(tau * 3.01 * f * t))
def whoosh(at, d, lo=300, hi=4000): x = np.clip((t - at) / d, 0, 1); return np.sin(np.pi * x) ** 2 * noise(lo, hi, -.2)
FX, MU = np.zeros((n, 2)), np.zeros((n, 2))
N1, N2, N3 = noise(120, 2400, -.3), noise(1500, 9000), noise(60, 500, -.3)
# numbers landing: rubber stamps, thinning with distance
for c in range(-4, 5):
    for r in range(4):
        at = T.STAMP(r, c); g = 1.0 if (r, c) == (0, 0) else .5 / (1 + .5 * abs(c) + .7 * r); at += .08
        FX += pan(g * (.75 * hit(at, .045) * N1 + .6 * hit(at, .07) * np.sin(tau * 88 * t) + .10 * hit(at, .012) * N2), np.clip(c / 5, -.8, .8))
FX += pan(.30 * whoosh(.35, 1.5, 150, 1500), 0)
# grey world: cold drone, ticking
d = win(0, 7.35, .5, .25); MU += pan(d * (.13 * np.sin(tau * 55 * t) + .08 * np.sin(tau * 82.4 * t + .7 * np.sin(tau * .2 * t)) + .05 * np.sin(tau * 110.4 * t) + .10 * N3 * (1 + .3 * np.sin(tau * .5 * t))), 0)
for k in range(10): at = 2.5 + .5 * k; FX += pan(.09 * hit(at, .02) * N2, (-1) ** k * .3) if at < 6.9 else 0
FX += pan(.30 * whoosh(2.9, 1.8, 120, 900), .2)
# Maro waddles in: soft servo steps
for k in range(8): at = T.WALK + .19 * k; FX += pan((.24 * hit(at, .04) * np.sin(tau * 130 * t) + .10 * hit(at, .03) * N1) * (.4 + .08 * k), .75 - .06 * k)
f0 = 420 + 260 * np.clip((t - T.POINT + .15) / .3, 0, 1); FX += pan(.045 * win(T.POINT - .15, T.POINT + .2, .05, .08) * np.sin(tau * np.cumsum(f0) / SR), .3)
for k, f in enumerate((880, 1174.7)): FX += pan(pluck(T.POINT + .1 + .09 * k, f, .10, .12), .3)
FX += pan(.35 * whoosh(T.FLIP - .02, .5, 500, 5000), 0); r_ = np.clip((t - T.WAVE + .1) / .75, 0, 1)
FX += pan(.20 * win(T.WAVE - .1, T.WAVE + .75, .5, .06) * N2 * r_ + .10 * win(T.WAVE - .1, T.WAVE + .75, .4, .05) * np.sin(tau * np.cumsum(220 * 2 ** (2 * r_)) / SR), 0)
# colour: warm track, 116 bpm, starts when Yousef lights up
B = 60 / 116; S0 = 8.02; ch = [(220, 277.2, 329.6), (146.8, 220, 293.7), (185, 220, 277.2), (164.8, 207.7, 246.9)]; k_ = int((T.END - S0) / B) + 1
for b in range(k_):
    at = S0 + b * B
    if at > T.END - .9: break
    c = ch[(b // 4) % 4]; q = np.maximum(t - at, 0); MU += pan(.42 * hit(at, .13) * np.sin(tau * (48 * t + 3.2 * (1 - np.exp(-q / .03)))), 0)
    if b % 2: MU += pan(.15 * hit(at, .07) * noise(900, 6000), 0)
    MU += pan(.05 * hit(at + B / 2, .025) * N2, .3) + pan(.17 * hit(at, .24, .01) * np.sin(tau * c[0] / 2 * t), 0)
    for i in range(4): MU += pan(pluck(at + i * B / 4, c[(i + b) % 3] * (2 if i % 2 else 1), .16, .055), .5 * (-1) ** i)
    if b % 4 == 0:
        for i, f in enumerate(c): MU += pan(.035 * win(at, at + 4 * B, .12, .25) * (np.sin(tau * f * t) + .5 * np.sin(tau * f * 2.004 * t)), (i - 1) * .5)
FX += pan(.30 * hit(S0, .5) * noise(3000, 12000), 0)
for k, at in enumerate(T.CARDS): FX += pan(.28 * whoosh(at - .08, .3, 600, 6000), -.2) + pan(pluck(at + .12, 659.3 * (1, 1.122, 1.335)[k], .25, .20), 0) + pan(.3 * hit(at + .12, .04) * N1, 0)
FX += pan(.25 * whoosh(13.55, .8, 300, 3000), 0) + pan(.55 * hit(T.CERT, .06) * N1 + .35 * hit(T.CERT, .12) * np.sin(tau * 75 * t), -.15)
for k, f in enumerate((659.3, 880, 1108.7, 1318.5)): FX += pan(pluck(T.CERT + .05 + .085 * k, f, .5, .15), 0)
FX += pan(.28 * hit(T.CERT + .02, .05) * N1 + .08 * hit(T.CERT + .03, .5, .02) * N2, .2)
for k in range(12):                                                 # Maro's claps: hands meet twice per cycle-pair of 4.2 Hz
    at = T.CLAP + (k + .75) / 4.2 - .02
    if at < T.SHOTS["F"][0]: FX += pan(.24 * hit(at, .022) * noise(700, 4500), .4)
# the banner drop: reuse the shot's own sound track
A = os.path.join(H, "../ad_banner"); tmp = sys.argv[1] + ".b.wav"; subprocess.run([sys.executable, "sound.py", os.path.abspath(tmp)], cwd=A, check=True)
b = np.frombuffer(open(tmp, "rb").read()[44:], "<i2").reshape(-1, 2) / 32768; os.remove(tmp); i0, i1 = int(T.SHOTS["F"][0] * SR), int(T.BANNER0 * SR); m = min(n - i0, len(b) - i1); FX[i0:i0 + m] += .85 * b[i1:i1 + m] * np.minimum(1, np.arange(m) / 1500)[:, None]
# voice: one take per line at a fixed start, speeded up only if it would run into the next line
VO = np.zeros(n); AT = dict(l1=.20, l2=2.62, l3=6.75, l4=9.1, l5=13.65, l6=16.75); LIM = dict(l1=2.55, l2=5.0, l3=9.0, l4=13.55, l5=16.6, l6=T.END - .1)
for k in AT:
    p = f"{H}/vo/{k}.mp3"
    if not os.path.exists(p): continue
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", "silenceremove=1:0:-45dB,areverse,silenceremove=1:0:-45dB,areverse", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "f4"); sp = max(1.06, len(x) / SR / (LIM[k] - AT[k]))
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-af", f"atempo={sp:.3f},highpass=f=85,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout, "f4")
    i = int(AT[k] * SR); x = x[:n - i] / np.abs(x).max() * .85; VO[i:i + len(x)] += x; print(k, "speed %.2f" % sp, "%.2f-%.2f" % (AT[k], AT[k] + len(x) / SR))
env = np.convolve(np.abs(VO), np.ones(4800) / 4800, "same"); duck = (1 - .62 * np.clip(env / .06, 0, 1))[:, None]
y = 1.0 * MU * duck + .8 * FX * (1 - .35 * (1 - duck)) + VO[:, None]; y *= np.clip((T.END - t) / .35, 0, 1)[:, None]; y = np.tanh(1.25 * y); y *= .89 / np.abs(y).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
