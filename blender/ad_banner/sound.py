"""Synthesised sound locked to the shot timing.   python sound.py out.wav"""
import sys, wave, numpy as np, shot as S
SR = 48000; n = int(S.N / S.FPS * SR); t = np.arange(n) / SR; rng = np.random.default_rng(2)
F = np.fft.rfftfreq(n, 1 / SR)


def noise(lo, hi, slope=0.):
    a = np.fft.rfft(rng.normal(size=n)); g = 1 / (1 + (lo / np.maximum(F, 1)) ** 4) / (1 + (F / hi) ** 4) * np.maximum(F, 20) ** slope
    x = np.fft.irfft(a * g, n); return x / np.abs(x).max()


def hit(at, dec, att=.002):
    d = t - at; return np.where(d > 0, (1 - np.exp(-np.maximum(d, 0) / att)) * np.exp(-np.maximum(d, 0) / dec), 0)


def ch(pan):                                                       # slightly different noise per ear
    x = .055 * noise(60, 900, -.6) * (1 + .3 * np.sin(.9 * t + pan)) + .012 * noise(1500, 6000)      # town square air
    for k, (at, f0) in enumerate(((.35, 3900), (.52, 4300), (.66, 4000), (5.6, 3500), (5.78, 4200), (6.9, 3900))):   # sparrows
        d = np.clip((t - at) / .09, 0, 1); x += (.022 + .012 * pan * (-1) ** k) * np.sin(np.pi * d) ** 2 * np.sin(2 * np.pi * (f0 * t + 9 * np.sin(2 * np.pi * 22 * t)))
    x += .30 * hit(S.T0, .03) * noise(1200, 7000) + .22 * hit(S.T0 + .22, .06) * noise(150, 1800)      # latch, then the roll catches
    u = S.opened(t); v = np.gradient(u, t); v = v / v.max(); fall = np.where((t > S.T0) & (t < S.T1 + .02), v, 0); fall = np.convolve(fall, np.ones(600) / 600, "same")
    x += .42 * fall ** 1.3 * noise(180, 2600, -.2) * (1 + .45 * np.sin(2 * np.pi * np.cumsum(6 + 22 * fall) / SR))    # cloth unrolling, faster flutter with speed
    x += .85 * hit(S.T1, .13) * np.sin(2 * np.pi * (52 * t + 30 * .04 * (1 - np.exp(-np.maximum(t - S.T1, 0) / .04)))) + .60 * hit(S.T1, .05) * noise(90, 3500, -.3)   # end stop
    for k in (1, 2, 3):                                            # the bar settling
        x += .20 * .5 ** k * hit(S.T1 + k * np.pi / 5.2, .10) * noise(120, 1500, -.3)
    x += .13 * np.exp(-1.6 * np.maximum(t - S.T1, 0)) * (t > S.T1) * noise(200, 1700, -.3) * (1 + .6 * np.sin(2 * np.pi * 4.6 * t))
    for at, side in ((S.T1 + .02, -1), (S.T1 + .09, 1)):           # two confetti cannons
        g = .75 + .35 * side * pan; x += g * (.42 * hit(at, .035) * noise(300, 5000) + .10 * hit(at + .02, .5, .03) * noise(2500, 9000))
    return x


y = np.stack([ch(-1), ch(1)], 1); e = np.minimum(1, np.minimum(t / .25, (t[-1] - t) / .5 + 1e-3))[:, None]
y = np.tanh(1.5 * y * e); y *= .89 / np.abs(y).max()
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
