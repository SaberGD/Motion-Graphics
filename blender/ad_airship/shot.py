"""Shared timing/geometry of the airship shot (metres, seconds). Camera at the origin of the square, looking +Y."""
import numpy as np
FPS, N = 24, 240
F, C0, HORIZON, EYE = 2000., (960., 540.), 845., 1.6               # lens in plate pixels (from track.py), optical centre, horizon row
X0, X1, Y0, Y1 = 540, 1460, -330, 1080                             # canvas rendered in Blender, in pixels of the tracked reference frame
CROP = (620, -273, 760, 1351.1)                                      # 9:16 window cut from the plate (x, y, w, h)
RES = (1080, 1920)
L, R, W, H, GAP = 20., 2.75, 12.4, 13.55, 1.35                     # hull length/radius, banner width/height, hull-banner gap
ss = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))


def pose(t):
    """x, y, z, yaw, pitch, roll of the hull centre: slides in from the right, brakes over the square, keeps drifting."""
    v = 24.5 * np.exp(-np.maximum(t, 0) / 1.9)
    x = 1.6 + v - .16 * (t - 4); y = 60 - 9 * np.exp(-t / 2.4)
    z = 32 + .16 * np.sin(.9 * t + .5) + 1.6 * np.exp(-t / 2.)
    yaw = -np.radians(4 + 15 * np.exp(-t / 2.1) + 1.2 * np.sin(.55 * t)); return x, y, z, yaw, np.radians(1.4 * np.sin(.7 * t) - 2.2 * np.exp(-((t - 2.4) / 1.3) ** 2)), np.radians(1.1 * np.sin(1.1 * t + 1))


def banner(t, s, u):
    """Cloth in hull space: s = 0..1 down, u = -.5..0.5 across. It trails the motion, then swings back and ripples."""
    speed = 13 * np.exp(-t / 1.9); swing = .5 * np.exp(-t / 5) * np.sin(1.15 * (t - 1.0))
    wind = .55 + .45 * np.exp(-t / 2.5)
    x = u * W + (.16 * speed + 1.1 * swing) * s ** 1.6
    ph = 2 * np.pi
    y = s ** .8 * wind * (.62 * np.sin(ph * (1.25 * s - .42 * t + .5 * u)) + .50 * np.sin(ph * (2.1 * u + .8 * s - .5 * t) + 1) + .24 * np.sin(ph * (3.7 * u - 1.9 * s + .8 * t)) + .09 * np.sin(ph * (6.3 * u + 4.1 * s - 1.7 * t)))
    y = y + .9 * s ** 2 * np.sin(.8 * t + .6) * .5 + .10 * np.sin(ph * 5 * u) * np.exp(-s * 5)       # slack between the clips
    z = -R - GAP - s * H + .012 * H * s * np.sin(.8 * t) ** 2 + .18 * (2 * u) ** 2 * s
    return x, y, z
