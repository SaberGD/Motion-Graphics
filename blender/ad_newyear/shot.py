"""The eight shots of the New Year promo (env SHOT picks one). Metres/seconds; camera at the origin looking +Y; pixels of a 1080x1920 frame."""
import os, numpy as np
FPS = 24; EYE = 1.6; C0 = (540., 960.); X0, X1, Y0, Y1 = -45, 1125, -45, 1965; RES = (1080, 1920)
FAR = os.environ.get("VER") == "far"                               # two cuts: "near" (big readable banner) and "far" (more of the place)
L, R = 20., 2.75; W, H, GAP = (10.84, 13.55, 1.35) if FAR else (13., 16.25, 1.2)
# plate: file, scale, x/y of the photo's top-left corner in the frame, horizon row, focal length | ship: path = (column, row, distance) of the hull at the start and the end, yaw(deg)
# light: sun vector, sun energy, sun colour, sky strength, (zenith, horizon, ground) colours, glow of the banner, bulbs | haze colour+amount (BGR)
S_ = dict(
 arctic=dict(n=84, img="1050356", s=1.50, ox=-430, oy=720, hor=1530, F=1500, path=((770, 330, 34), (450, 290, 27.5)), yaw=16, sun=(.35, -.6, 1), e=.75, sc=(.80, .92, 1), sky=.42, amb=((.05, .38, .36), (.06, .30, .34), (.16, .18, .34)), glow=.55, bulbs=9, haze=(.30, .22, .06, .06)),
 giza=dict(n=72, img="821492", s=1.42, ox=-420, oy=790, hor=1585, F=1500, path=((800, 300, 30), (430, 300, 28)), yaw=4, sun=(-.8, -.45, .8), e=3.9, sc=(1, .93, .82), sky=.75, amb=((.16, .33, .62), (.55, .68, .82), (.62, .46, .28)), glow=.0, bulbs=2.5, haze=(.72, .58, .46, .08)),
 sphinx=dict(n=54, img="1254226", s=1.55, ox=-480, oy=680, hor=1400, F=1700, path=((790, 270, 38), (430, 230, 33.5)), yaw=14, sun=(.75, -.35, .8), e=3.6, sc=(1, .94, .84), sky=.85, amb=((.35, .5, .75), (.72, .8, .88), (.62, .52, .40)), glow=.0, bulbs=2.5, haze=(.86, .80, .72, .11)),
 cairo=dict(n=63, img="1281962", s=1.52, ox=-190, oy=800, hor=1235, F=1700, path=((800, 250, 36), (420, 250, 34.5)), yaw=4, sun=(-.7, -.6, .9), e=3.5, sc=(1, .95, .86), sky=.85, amb=((.42, .62, .85), (.78, .85, .90), (.50, .42, .32)), glow=.0, bulbs=2.5, haze=(.90, .86, .80, .13)),
 karnak=dict(n=63, img="1160768", s=1.30, ox=-470, oy=-75, hor=1800, F=1500, path=((880, 330, 28), (640, 320, 26)), yaw=6, sun=(-.7, -.6, .9), e=3.7, sc=(1, .94, .84), sky=.8, amb=((.20, .38, .66), (.55, .68, .82), (.62, .50, .36)), glow=.0, bulbs=2.5, haze=(.78, .66, .52, .09)),
 aswan=dict(n=54, img="1098401", s=1.90, ox=-860, oy=845, hor=1285, F=1700, path=((770, 260, 37), (430, 220, 33)), yaw=12, sun=(-.6, -.4, .9), e=3.2, sc=(1, .95, .88), sky=.95, amb=((.62, .74, .86), (.86, .90, .92), (.30, .38, .40)), glow=.0, bulbs=2.5, haze=(.95, .93, .90, .11)),
 hurghada=dict(n=54, img="595538", s=1.40, ox=-330, oy=740, hor=1335, F=1600, path=((760, 270, 36), (440, 240, 32.5)), yaw=9, sun=(-1, .5, .18), e=1.0, sc=(1, .55, .30), sky=.36, amb=((.22, .21, .34), (.95, .62, .42), (.16, .11, .10)), glow=.42, bulbs=8, haze=(.36, .40, .52, .05)),
 finale=dict(n=132, img="1347050", s=1.55, ox=-420, oy=760, hor=1450, F=1600, path=((690, 330, 41), (500, 195, 29.5)), yaw=10, sun=(-.3, -.5, 1), e=.55, sc=(.9, .85, 1), sky=.26, amb=((.10, .14, .34), (.42, .30, .26), (.40, .24, .12)), glow=.62, bulbs=10, haze=(.24, .15, .12, .04)))
ORDER = list(S_); NAME = os.environ.get("SHOT", "giza"); Q = S_[NAME]; N, F, HORIZON = Q["n"], Q["F"], Q["hor"]


def place(c, r, d):
    """World point d metres ahead that is seen at column c, row r."""
    a = np.arctan((HORIZON - C0[1]) / F); u = (C0[1] - r) / F; y, z = np.cos(a) - u * np.sin(a), np.sin(a) + u * np.cos(a); return np.array([(c - C0[0]) / F * d / y, d, EYE + z / y * d])


P0, P1 = [place(*k) for k in Q["path"]]; Q["p"], Q["v"] = P0, (P1 - P0) / (N / FPS)
if FAR: Q["p"], Q["v"], Q["yaw"] = dict(arctic=((9, 47, 27), (-3, -2.2, .25), 20), giza=((8.5, 42, 29), (-4.6, .9, 0), -11), sphinx=((9, 50, 29), (-4.8, -3, -.2), 30), cairo=((10, 52, 21.5), (-4.8, .4, .1), -5), karnak=((15, 45, 48), (-4.2, -.5, 0), 8),
    aswan=((7, 47, 23.5), (-4, -2, .1), 22), hurghada=((8, 46, 25), (-3.8, -1, .15), 13), finale=((6.5, 47, 27.5), (-1.15, -2.9, -.42), 16))[NAME]


def pose(t):
    p, v = np.array(Q["p"], float), Q["v"]; k = ORDER.index(NAME) * 1.7
    x, y, z = p[0] + v[0] * t, p[1] + v[1] * t, p[2] + v[2] * t + .14 * np.sin(.9 * t + k)
    return x, y, z, np.radians(Q["yaw"] + 1.0 * np.sin(.6 * t + k)), np.radians(1.2 * np.sin(.7 * t + k)), np.radians(1.1 * np.sin(1.1 * t + 1 + k))


def banner(t, s, u):
    """Cloth in hull space: s = 0..1 down, u = -.5...5 across; trails the motion and ripples."""
    t = t + 3 * ORDER.index(NAME); sp = np.hypot(*Q["v"][:2]); x = u * W + (.17 * sp + .28 * np.sin(1.05 * t)) * s ** 1.6; ph = 2 * np.pi; wind = .42 + .07 * sp
    y = s ** .8 * wind * (.62 * np.sin(ph * (1.25 * s - .42 * t + .5 * u)) + .50 * np.sin(ph * (2.1 * u + .8 * s - .5 * t) + 1) + .24 * np.sin(ph * (3.7 * u - 1.9 * s + .8 * t)) + .09 * np.sin(ph * (6.3 * u + 4.1 * s - 1.7 * t)))
    y = y + .4 * s ** 2 * np.sin(.8 * t + .6) + .10 * np.sin(ph * 5 * u) * np.exp(-s * 5)
    return x, y, -R - GAP - s * H + .012 * H * s * np.sin(.8 * t) ** 2 + .18 * (2 * u) ** 2 * s


def project(P):
    """World points -> frame pixels of the steady camera."""
    a = np.arctan((HORIZON - C0[1]) / F); P = np.asarray(P, float) - [0, 0, EYE]; y = P[..., 1] * np.cos(a) + P[..., 2] * np.sin(a); z = -P[..., 1] * np.sin(a) + P[..., 2] * np.cos(a)
    return np.stack([C0[0] + F * P[..., 0] / y, C0[1] - F * z / y], -1)


def world(t, P):
    """Hull space -> world (yaw, pitch, roll as Blender's ZYX parent)."""
    x, y, z, a, b, c = pose(t); ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
    M = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, cc, -sc], [0, sc, cc]])
    return np.asarray(P) @ M.T + [x, y, z]


def bounds(t):
    q = np.array([(i * L / 2, j * R * 1.1, k * R * 1.1) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)] + [(i * W / 2 + d, j, -R - GAP - H - .3) for i in (-1, 1) for j in (-1, 1) for d in (-.6, 1.8)]); p = project(world(t, q)); return p[:, 0].min() - 25, p[:, 0].max() + 25, p[:, 1].min() - 25, p[:, 1].max() + 25
