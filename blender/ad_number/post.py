"""Shots + banner footage + captions -> 1080x1920 frames.   python post.py FILM_DIR BANNER_DIR OUT_DIR [frames...]   (BANNER_DIR = output of ad_banner/comp.py)"""
import sys, os, cv2, numpy as np, times as T
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); film, ban, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
CAP = [("c1", 1.70, 2.5, 330), ("c2", 2.75, 4.85, 1560), ("c3", 7.75, 9.0, 330), ("c5", 14.85, 16.2, 330), ("c6", T.SHOTS["F"][0] + 1.95, T.END + 1, 1480)]     # file, in, out, centre y
IMG = {c[0]: cv2.imread(f"{H}/tex/{c[0]}.png", cv2.IMREAD_UNCHANGED).astype("f4") / 255 for c in CAP}; W0, H0 = 1080, 1920
gy, gx = np.mgrid[0:H0, 0:W0].astype("f4"); vig = (1 - .16 * ((gx / W0 - .5) ** 2 * 1.2 + (gy / H0 - .5) ** 2 * 1.6) * 2)[..., None]


def one(n):
    t = (n - 1) / T.FPS; s = next(k for k, (a, b) in T.SHOTS.items() if t < b - 1e-6 or k == "F"); f = round((t - T.SHOTS[s][0]) * T.FPS) + 1
    if s == "F": o = cv2.imread(f"{ban}/ad_{round(T.BANNER0 * T.FPS) + f:04d}.jpg").astype("f4") / 255
    else:
        o = cv2.resize(cv2.imread(f"{film}/{s}_{f:04d}.jpg"), (W0, H0), interpolation=cv2.INTER_LANCZOS4).astype("f4") / 255
        o = o + .35 * (o - cv2.GaussianBlur(o, (0, 0), 1.6)); o = o * vig + cv2.GaussianBlur(np.random.default_rng(n).normal(0, .010, (H0, W0)).astype("f4"), (0, 0), .7)[..., None]
    if s == "F": o *= 1 - .30 * T.ease(t, CAP[-1][1] - .2, CAP[-1][1] + .3) * np.clip((gy[..., None] - 1080) / 380, 0, 1)      # quiet bed for the closing line
    for k, a, b, y in CAP:
        if a <= t < b:
            z = .80 + .20 * T.pop(t, a - .02, .34); al = T.out(t, a - .04, a + .14) * (1 - T.ease(t, b - .12, b) * (k == "c2")); im = IMG[k]; h, w = im.shape[:2]
            M = np.array([[z, 0, W0 / 2 - z * w / 2], [0, z, y - z * h / 2 + 26 * (1 - T.out(t, a, a + .3))]], "f4"); p = cv2.warpAffine(np.dstack([im[..., :3] * im[..., 3:], im[..., 3]]), M, (W0, H0), flags=cv2.INTER_LINEAR); o = o * (1 - p[..., 3:] * al) + p[..., :3] * al
    fl = .55 * max(0, 1 - abs(t - T.SHOTS["F"][0]) / .10); o = o + (1 - o) * fl                                          # white flash on the cut to the street
    cv2.imwrite(f"{out}/f_{n:04d}.jpg", (np.clip(o, 0, 1) * 255 + .5).astype("u1"), [1, 96])


if __name__ == "__main__":
    fs = [int(v) for v in sys.argv[4:]] or range(1, round(T.END * T.FPS) + 1)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, fs))
