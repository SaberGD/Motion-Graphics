"""Phone footage from the panorama + CG layer.   python comp.py CG_DIR OUT_DIR [frames...]"""
import sys, os, cv2, numpy as np, shot as S
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); cg, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
pano = cv2.imread(os.path.join(HERE, "../assets/piazza_bologni_8k.jpg")); PH, PW = pano.shape[:2]
px = lambda az, el: (int((az / 360 + .5) * PW), int((.5 - el / 180) * PH))
# Remove the two flagpoles the banner would hit: what is behind them is mostly horizontal (slats, mouldings), so bridge row by row.
x0, y0 = px(-127, 45); m = np.zeros((PH, PW), "u1")
for p in ([(197, 112), (300, 500), (410, 970), (468, 1240)], [(858, 155), (725, 510), (565, 970), (488, 1240)]):
    cv2.polylines(m, [np.round(np.array(p) / 3.5 + (x0, y0)).astype("i4")], False, 255, 11)
for y in range(y0, y0 + 360):
    e = np.flatnonzero(np.diff(m[y, x0:x0 + 300].astype("i2"))) + x0 + 1
    for a, b in zip(e[::2], e[1::2]):
        l, r = pano[y, a - 3:a].mean(0), pano[y, b:b + 3].mean(0); t = np.linspace(0, 1, b - a)[:, None]; t = t * t * (3 - 2 * t)
        pano[y, a:b] = l * (1 - t) + r * t
w, h = S.RES; gx, gy = np.meshgrid(np.arange(w) - w / 2 + .5, h / 2 - np.arange(h) - .5)
vig = (1 - .20 * ((gx / w) ** 2 * 1.2 + (gy / h) ** 2 * 1.6))[..., None]
GAIN = np.array([1.10, 1.21, 1.28], "f4")                       # BGR: white balance of the photo vs its HDR


def plate(f):
    yaw, p, r, vf = S.cam(f); F = h / 2 / np.tan(np.radians(vf / 2)); p, r = np.radians(p), np.radians(r)
    X, Y = gx * np.cos(r) + gy * np.sin(r), -gx * np.sin(r) + gy * np.cos(r)
    U, V = Y * np.cos(p) + F * np.sin(p), F * np.cos(p) - Y * np.sin(p)
    lon, lat = np.arctan2(X, V) + np.radians(S.AZ0 + yaw), np.arctan2(U, np.hypot(X, V))
    return cv2.remap(pano, (((lon / (2 * np.pi) + .5) % 1) * PW - .5).astype("f4"), ((.5 - lat / np.pi) * PH - .5).astype("f4"), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def one(f):
    b = plate(f).astype("f4") / 255
    c = cv2.imread(f"{cg}/cg_{f:04d}.png", cv2.IMREAD_UNCHANGED).astype("f4") / 255
    if c.shape[0] != h: c = cv2.resize(c, (w, h), interpolation=cv2.INTER_LINEAR)     # low-res previews
    c[..., :3] = np.clip(c[..., :3] * GAIN, 0, 1); a = c[..., 3:]; o = c[..., :3] * a + b * (1 - a)
    o = cv2.GaussianBlur(o, (0, 0), .42)                            # one lens for both layers
    g = cv2.GaussianBlur(np.clip(o - .8, 0, 1), (0, 0), 24); o = o + .5 * g
    o = np.clip(o * vig * 1.10, 0, 1); o = o + .10 * (o - .5) * (1 - np.abs(2 * o - 1))
    n = np.random.default_rng(f).normal(0, .008, (h, w, 1)).astype("f4"); o += cv2.GaussianBlur(n, (0, 0), .6)[..., None] * 1.6
    cv2.imwrite(f"{out}/ad_{f:04d}.jpg", (np.clip(o, 0, 1) * 255 + .5).astype("u1"), [1, 96])


fs = [int(v) for v in sys.argv[3:]] or range(1, S.N + 1)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, fs))
