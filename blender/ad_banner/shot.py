"""One source of truth for the shot: numbers measured from the panorama, camera move, banner motion. numpy only."""
import numpy as np
FPS, N, RES = 30, 240, (1080, 1920)
AZ0, D, CH = -121.6, 13.4, 1.6             # pano azimuth square-on to the facade, wall distance, lens height (m)
W, L, TOP, Y0 = 8.25, 9.0, 15.6, D - 1.0  # banner size, top bar height, hanging plane
R0, TH = .13, .011                         # core radius, cloth thickness on the roll
T0 = 1.3                                   # release (s)
ACC = 7.5
T1 = T0 + .35 + np.sqrt(2 * (L - .45) / ACC)   # fully open


def ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1); return x * x * x * (x * (6 * x - 15) + 10)


def cam(f):
    """yaw, pitch, roll, vertical fov in degrees. Pure rotation + zoom: exact on a panorama. Handheld sway + a jolt."""
    t = (f - 1) / FPS
    sway = lambda s, a: a * (np.sin(1.7 * t + s) + .6 * np.sin(2.9 * t + 2.1 * s) + .28 * np.sin(6.3 * t + 3.3 * s)) / 1.9
    j = np.where(t > T1, np.exp(-5 * np.clip(t - T1, 0, 9)) * np.sin(38 * (t - T1)), 0)
    k = ease(t, .5, 4.4)
    return (sway(1.3, .55) + .12 * j, 21.0 + 6.2 * k + sway(4.2, .5) + .35 * j, sway(7.7, .45), 84 - 14 * k - 2.0 * ease(t, 4.4, 8))


def opened(t):
    """Unrolled length: slips a bit, catches, then falls."""
    slip = .45 * ease(t, T0, T0 + .22)
    return np.minimum(L, slip + .5 * ACC * np.clip(t - T0 - .35, 0, None) ** 2)


def banner(t, s, x):
    """Point on the cloth for arc length s (0 = top) and x. Returns X, Y, Z arrays."""
    tilt = .035 * np.sin(np.pi * x / W + .6) * ease(t, T0, T0 + .3) * (t < T1 + .0)
    u = np.clip(opened(t) + tilt * 3, 0, L)
    dt = max(0., t - T1)
    hit = np.exp(-2.4 * dt) if t > T1 else 0.
    slack = .34 * hit * abs(np.sin(5.2 * dt))                      # bar bounces up, cloth buckles
    q = np.clip(s / L, 0, 1)
    flat = np.minimum(s, u)
    # --- cloth waves: strong while falling, decaying to a light breeze
    fall = ease(t, T0 + .3, T0 + 1.0) * (1 - ease(t, T1, T1 + .3))
    free = np.sin(np.pi * np.clip(flat / np.maximum(u, .3), 0, 1)) ** .7
    a = .05 * fall + .17 * hit + .028 * ease(t, T0, T1)
    y = -a * free * (np.sin(2.6 * flat - 11 * t + .35 * x) + .5 * np.sin(4.7 * flat - 15 * t - .8 * x + 1))
    y += -.10 * ease(t, T1, T1 + 1.5) * free * (np.sin(1.1 * t + .55 * x + .4 * flat) + .5 * np.sin(1.9 * t - .9 * x + .8 * flat))
    y += -.45 * hit * q ** 1.6 * np.sin(3.1 * dt)                  # the whole sheet swings out once
    y += .02 * np.cos(x * 2 * np.pi / (W / 9)) * np.exp(-flat * .7) + .012 * np.sin(5.3 * x + .4 * flat)   # gathers between the clamps, soft folds
    X = x * (1 - .012 * np.sin(np.pi * q) * ease(t, T1, T1 + .5))
    Y, Z = Y0 + y, TOP - flat * (1 - slack / L)
    # --- the part still on the roll
    rem = np.maximum(L - s, 0)
    r = np.sqrt(R0 ** 2 + rem * TH / np.pi)
    ru = np.sqrt(R0 ** 2 + (L - u) * TH / np.pi)
    phi = 2 * np.pi / TH * (ru - r)
    on = s > u
    yr, zr = Y0 + y + ru - r * np.cos(phi), TOP - u * (1 - slack / L) - r * np.sin(phi)
    return X, np.where(on, yr, Y), np.where(on, zr, Z)


def core(t):
    """Centre line of the roll / bottom bar: three points left, middle, right."""
    x = np.array([-W / 2 - .12, 0, W / 2 + .12]); u = np.clip(opened(t), 0, L)
    X, Y, Z = banner(t, np.full(3, u - 1e-4), x)
    ru = np.sqrt(R0 ** 2 + (L - u) * TH / np.pi)
    return np.stack([x, Y + ru, Z], -1)
