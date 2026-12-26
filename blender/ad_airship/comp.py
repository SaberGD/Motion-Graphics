"""Real footage + CG airship.   python comp.py FRAMES_DIR cam.npz CG_DIR OUT_DIR [frames...]"""
import sys, os, cv2, numpy as np, shot as S
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); src, cam, cg, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True); Z = np.load(cam); W, H = S.RES
cx, cy, cw, ch = S.CROP; k = cw / W; A = np.array([[k, 0, cx], [0, k, cy], [0, 0, 1.]])       # output pixel -> plate pixel
PAD, JOIN = 420, 26                                                 # sky added above the photographed one, mirrored around row JOIN of the reference frame
hg, wg = 1080, 1920; T = np.array([[1, 0, 0], [0, 1, PAD], [0, 0, 1.]])

# the empty pavement: median of the stabilised clip. Whatever differs from it is a person, and people stand in front of the shadow
warp = lambda f: cv2.warpPerspective(cv2.imread(f"{src}/s_{int(Z['first']) + f - 1:04d}.jpg"), Z["H"][f - 1], (wg, hg), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
with ThreadPoolExecutor(4) as ex: EMPTY = np.median(np.stack(list(ex.map(lambda f: warp(f)[800:], range(1, S.N + 1, 6)))), 0).astype("f4")


def people(f, M):
    d = np.abs(cv2.GaussianBlur(warp(f)[800:].astype("f4") - EMPTY, (0, 0), 1.2)).max(2); m = cv2.morphologyEx((d > 17).astype("u1"), cv2.MORPH_CLOSE, np.ones((7, 7), "u1")); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), "u1"))
    m = cv2.GaussianBlur(np.pad(m.astype("f4"), ((800, 0), (0, 0))), (0, 0), 1.); return cv2.warpPerspective(m, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[..., None]


def frame(f):
    pl = cv2.imread(f"{src}/s_{int(Z['first']) + f - 1:04d}.jpg"); G = Z["H"][f - 1]                 # reference -> this frame
    ref = cv2.warpPerspective(pl, G, (wg, hg), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype("f4") / 255
    ys = np.arange(-PAD, hg); my = np.where(ys < JOIN, 2 * JOIN - ys, ys); ext = ref[my]
    d = np.clip((JOIN - ys) / 330, 0, 1)[:, None, None]             # deeper blue and softer cloud towards the zenith
    soft = cv2.GaussianBlur(ext, (0, 0), 18); ext = ext * (1 - .45 * d) + soft * .45 * d; ext *= 1 - d * np.array([.05, .10, .16])
    M = np.linalg.inv(G) @ A                                        # output -> reference
    sky = cv2.warpPerspective(ext.astype("f4"), T @ M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    low = cv2.warpPerspective(pl, A, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype("f4") / 255
    yp = (np.arange(H) * k + cy)[:, None, None]; m = np.clip((yp - 60) / 60, 0, 1); return low * m + sky * (1 - m), M


def one(f):
    b, M = frame(f); c = cv2.imread(f"{cg}/cg_{f:04d}.png", -1).astype("f4") / 255; c[..., :3] *= c[..., 3:]
    q = c.shape[0] / (S.Y1 - S.Y0); B = np.array([[q, 0, -S.X0 * q], [0, q, -S.Y0 * q], [0, 0, 1.]])
    c = cv2.warpPerspective(c, B @ M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); a, rgb = c[..., 3:], c[..., :3]
    yr = np.arange(H)[:, None, None] * k + cy; fl = np.clip((yr - 815) / 30, 0, 1)                   # below this row the layer is only the shadow
    haze = np.array([.93, .86, .80]); rgb = rgb * .93 + haze * .055 * a                   # 60 m of bright air, the plate's lifted blacks
    a2 = a * (1 - fl) + cv2.GaussianBlur(np.minimum(a, .8), (0, 0), 2.5)[..., None] * .62 * fl * (1 - people(f, M)); o = b * (1 - a2) + rgb * (1 - fl) + b * a2 * fl * np.array([.36, .27, .23])
    s_ = cv2.GaussianBlur(o, (0, 0), 1.15); w = np.clip(cv2.GaussianBlur(a, (0, 0), 1.5)[..., None], 0, 1) * (1 - fl); o = o * (1 - w) + s_ * w     # same softness as the camera
    lum = np.clip(o - .82, 0, 1); o = o + .35 * cv2.GaussianBlur(lum, (0, 0), 22)
    o = np.clip(o, 0, 1); o = o + .16 * (o - .5) * (1 - np.abs(2 * o - 1)); g = o.mean(2, keepdims=True); o = g + (o - g) * 1.10
    n = cv2.GaussianBlur(np.random.default_rng(f).normal(0, 1, (H, W)).astype("f4"), (0, 0), .8)[..., None] * .012; o = o + n
    cv2.imwrite(f"{out}/f_{f:04d}.jpg", (np.clip(o, 0, 1) * 255 + .5).astype("u1"), [1, 96])


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, [int(v) for v in sys.argv[5:]] or range(1, S.N + 1)))
