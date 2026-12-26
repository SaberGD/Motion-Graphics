"""Synthesised sound locked to the airship's real path (distance, pan, Doppler).   python sound.py out.wav"""
import sys, wave, numpy as np, shot as S
SR = 48000; n = int(S.N / S.FPS * SR); t = np.arange(n) / SR; rng = np.random.default_rng(4); Fq = np.fft.rfftfreq(n, 1 / SR); tau = 2 * np.pi


def noise(lo, hi, slope=0.):
    g = 1 / (1 + (lo / np.maximum(Fq, 1)) ** 4) / (1 + (Fq / hi) ** 4) * np.maximum(Fq, 20) ** slope; x = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * g, n); return x / x.std()


def slow(rate):                                                    # smooth random envelope 0..1
    k = int(n / SR * rate) + 4; return np.interp(t * rate, np.arange(k), rng.uniform(0, 1, k) ** 2)


p = np.array([S.pose(v)[:3] for v in t[::480]]); x, y, z = (np.interp(t, t[::480], p[:, i]) for i in range(3))
d = np.sqrt(x ** 2 + y ** 2 + z ** 2); near = (66 / d) ** 2; pan = np.clip(x / 26, -1, 1); ph = tau * np.cumsum(1 / (1 + np.gradient(d, t) / 343)) / SR
eng = sum(a * np.sin(ph * f + 2 * a) for f, a in ((46, .8), (92, 1.), (138, .55), (184, .45), (276, .25), (368, .16))) * (1 + .25 * np.sin(ph * 15.3)) + sum(a * np.sin(ph * f * 1.013) for f, a in ((92, .6), (184, .4), (276, .2)))
eng = .07 * eng * near + .012 * noise(120, 1400, -.4) * near * (1 + .5 * np.sin(ph * 15.3))
speed = np.exp(-t / 1.9); cloth = noise(160, 1800, -.3) * (.018 + .05 * speed) * (.35 + .65 * np.abs(np.sin(tau * np.cumsum(2.2 + 3 * speed) / SR)) ** 2) * near
def side(s):
    talk = sum(noise(f * .75, f * 1.35) * slow(r) for f, r in ((260, 5), (420, 6), (650, 5.5), (1100, 6.5), (1900, 7)) for _ in (0, 1)) * .010       # voices of a full square, no words
    o = talk + .010 * noise(60, 700, -.5) + .0035 * noise(2500, 8000)
    for at, f0 in ((1.1, 3800), (1.28, 4300), (4.9, 3600), (5.05, 4100), (8.2, 3900)):
        k = np.clip((t - at) / .09, 0, 1); o += .010 * np.sin(np.pi * k) ** 2 * np.sin(tau * f0 * t + 9 * np.sin(tau * 21 * t))
    return o + (eng + cloth) * np.sqrt(.5 + .42 * s * pan)
q = np.stack([side(-1), side(1)], 1) * np.minimum(1, np.minimum(t / .2, (t[-1] - t) / .4 + 1e-3))[:, None]; q = np.tanh(q * 2.2); q *= .85 / np.abs(q).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((q * 32767).astype("<i2").tobytes())
print("rms per second L/R:", *(f"{20*np.log10(q[i*SR:(i+1)*SR,0].std()):.0f}/{20*np.log10(q[i*SR:(i+1)*SR,1].std()):.0f}" for i in range(10)))
