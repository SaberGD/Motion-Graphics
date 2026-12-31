"""Real photo + CG airship + air, snow, fireworks, hand-held camera.   SHOT=giza python comp.py CG_DIR OUT_DIR [frames...]"""
import sys, os, cv2, numpy as np, shot as S
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); HERE = os.path.dirname(os.path.abspath(__file__)); Q, NAME = S.Q, S.NAME; W, H = S.RES; M = 90; cw, ch = W + 2 * M, H + 2 * M
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
YS = (np.arange(ch) - M)[:, None].astype("f4"); XS = (np.arange(cw) - M)[None].astype("f4"); NIGHT = NAME in ("arctic", "hurghada", "finale")


def sky_mask(im):
    """1 where the photo shows sky: smooth, bluer/brighter than stone, connected to the top edge."""
    b, g, r = [im[..., i] for i in range(3)]; tex = G(np.abs(im.mean(2) - G(im.mean(2), 2)), 1.5)
    ok = {"karnak": (b - r > .02), "cairo": ((b > r - .015) & (b > .62)), "finale": ((b - r > -.03)), "giza": (b - r > .02), "sphinx": (b - r > .0), "hurghada": (im.mean(2) > .17), "aswan": (im.mean(2) > .70), "arctic": np.ones_like(b, bool)}[NAME].astype("u1")
    ok = cv2.morphologyEx(ok, cv2.MORPH_OPEN, np.ones((3, 3), "u1")); n, lab, st, _ = cv2.connectedComponentsWithStats(ok); keep = np.isin(lab, [i for i in np.unique(lab[:3]) if i > 0 and st[i, 4] > 2000]) & (ok > 0)
    keep = 1 - cv2.morphologyEx(1 - keep.astype("u1"), cv2.MORPH_OPEN, np.ones((11, 11) if NAME == "finale" else (3, 3), "u1")); return G(keep.astype("f4"), .8)


def base():
    im = cv2.imread(f"{HERE}/plates/{Q['img']}.jpg").astype("f4") / 255; s = Q["s"]; m = sky_mask(im); h, w = im.shape[:2]
    up = lambda a, i=cv2.INTER_LANCZOS4, b=cv2.BORDER_REPLICATE: cv2.warpAffine(a, np.float32([[s, 0, Q["ox"] + M], [0, s, Q["oy"] + M]]), (cw, ch), flags=i, borderMode=b)
    p = up(im); p = np.clip(p + .55 * (p - G(p, 1.6)), 0, 1); m = np.clip(up(m, cv2.INTER_CUBIC), 0, 1)
    j = Q["oy"] + M + 12                                          # sky above the photo: mirrored clouds that melt into a smooth, slightly deeper zenith
    if j > 12:
        r = np.arange(ch); my = np.where(r < j, np.minimum(2 * j - r, j + int(.32 * h * s)), r); ext = p[my]; mm = m[my][..., None]
        row = G(np.repeat(p[j:j + 30].mean(0)[None], 64, 0), 40)[32][None]; far = np.clip((j - r) / {"giza": 170, "finale": 300}.get(NAME, 370), 0, 1)[:, None, None]; near = np.clip((j - r) / 30, 0, 1)[:, None, None]
        soft = G(ext, 9 if NAME != "arctic" else 5); clean = np.repeat(row, ch, 0); keep = {"giza": .75, "finale": .8, "arctic": 1.}.get(NAME, 0.) * mm * (1 - far) ** 1.3
        sky = clean * (1 - keep) + soft * keep; k = np.clip((j - r) / 1000, 0, 1)[:, None, None]; dz = np.array({"arctic": (.35, .45, .55), "hurghada": (.30, .38, .45)}.get(NAME, (.10, .18, .28)))
        p = np.where(r[:, None, None] < j, p * (1 - near) + sky * near, p) * (1 - k * dz); m = np.where(r[:, None] < j, 1, m)
    return p.astype("f4"), m.astype("f4")


def night(p, m):
    """Day for night: dark blue sky with city glow, floodlit stone as in the evening show."""
    g = p.mean(2, keepdims=True); hz = np.clip((YS - 300) / 1150, 0, 1)[..., None]; cl = np.clip(g - .55, 0, .4)
    sky = np.array([.115, .055, .028]) * (1 - hz ** 2) + np.array([.17, .125, .125]) * hz ** 2 + cl * np.array([.13, .09, .075]) * (.4 + hz)
    rng = np.random.default_rng(5); st = np.zeros((ch, cw), "f4"); st[rng.integers(0, ch * 6 // 10, 170), rng.integers(0, cw, 170)] = rng.uniform(.3, 1, 170) ** 2.5 * 2.2; sky = sky + G(st, .8)[..., None] * (1 - hz)
    pyr = 1 - m; lit = ss(1050, 1440, YS)[..., None] * .75 + .25; stone = (p ** 1.5) * np.array([.36, .58, .82]) * lit * 1.0                                   # warm lamps at the foot, light falls off upwards
    grd = ss(1500, 1545, YS)[..., None]; pool = np.exp(-((YS - 1500) / 120) ** 2)[..., None]; ground = (p ** 1.4) * (np.array([.30, .27, .26]) + pool * np.array([.25, .42, .62])); land = stone * (1 - grd) + ground * grd
    return (sky * m[..., None] + land * (1 - m[..., None])).astype("f4")


P, SKY = base()
if NAME == "finale": P = night(P, SKY)
if NAME == "arctic": P = np.clip(P * 1.0, 0, 1)
if NAME == "hurghada": P = np.clip(P * np.array([1.0, .97, .97]), 0, 1).astype("f4")
OCC = NAME == "karnak"                                   # stone that stands in front of the airship


def shake(f):
    """Hand-held camera: small smooth rotation and a slow push in; frame -> steady canvas."""
    t = f / S.FPS + 7.3 * S.ORDER.index(NAME); w = lambda a, *q: sum(k * np.sin(2 * np.pi * fr * t + ph + a) for k, fr, ph in q)
    dx = w(0, (9, .31, 0), (4.5, .83, 1), (1.6, 2.1, 2), (.6, 5.3, 4)); dy = w(2, (8, .27, 1), (4.5, .71, 3), (1.8, 1.9, 0), (.7, 4.7, 1)); a = np.radians(w(1, (.28, .23, 0), (.12, .9, 2)))
    z = 1 / (1.012 + .035 * f / S.N); c, s = np.cos(a) * z, np.sin(a) * z; return np.array([[c, -s, W / 2 - c * W / 2 + s * H / 2 + dx], [s, c, H / 2 - s * W / 2 - c * H / 2 + dy], [0, 0, 1.]])


def shadow(t):
    """The airship's soft shadow on the ground, cast along the photo's sun direction."""
    m = np.zeros((ch, cw), "f4")
    if NAME != "giza": return m
    sun = np.array(Q["sun"], float); a = np.linspace(0, 2 * np.pi, 60); hull = np.stack([np.cos(a) * S.L / 2, np.sin(a) * S.R, 0 * a], -1); u = np.linspace(-.5, .5, 12); cl = np.concatenate([np.stack([u * S.W, 0 * u, 0 * u - S.R - S.GAP], -1), np.stack([u[::-1] * S.W + .8, 0 * u, 0 * u - S.R - S.GAP - S.H], -1)])
    for poly in (hull, cl):
        p = S.world(t, poly); g = p - sun * (p[:, 2:] / sun[2]); g[:, 2] = 0
        if (g[:, 1] < 4).any(): continue
        cv2.fillPoly(m, [((S.project(g) + M) * 8).round().astype("i4")], 1, cv2.LINE_AA, 3)
    return G(m, 5)


BUR = [] if NAME != "finale" else [(-.7, 230, 560, 1.0, (.35, .75, 1.)), (.15, 890, 420, 1.15, (.3, .35, 1.)), (.75, 420, 250, 1.0, (1., .75, .5)), (1.25, 150, 880, .75, (.45, .85, 1.)), (1.6, 940, 830, .85, (.55, 1., .5)), (2.1, 640, 190, 1.3, (.3, .7, 1.)), (2.55, 180, 430, 1.1, (.9, .45, .95)), (2.95, 960, 520, 1.1, (.35, .75, 1.)), (3.3, 330, 820, .8, (.35, .4, 1.)), (3.6, 760, 300, 1.35, (.4, .8, 1.)), (3.95, 120, 600, 1.05, (1., .8, .55)), (4.2, 900, 760, .95, (.35, .5, 1.)), (4.5, 420, 330, 1.3, (.35, .75, 1.)), (4.85, 800, 480, 1.1, (.6, .6, 1.))]
if NAME == "hurghada": BUR = [(.5, 210, 930, .42, (.35, .7, 1.)), (1.1, 860, 1010, .40, (.4, .45, 1.)), (1.6, 330, 820, .5, (.45, .85, 1.)), (2.0, 130, 1010, .4, (.9, .6, .7))]


def fire(t):
    """Fireworks as real shells: star velocities on a sphere, drag, gravity, burning trails, smoke. Returns light layer and flash colour."""
    lay = np.zeros((ch, cw, 3), "f4"); smoke = np.zeros((ch // 8, cw // 8), "f4"); flash = np.zeros(3)
    for i, (t0, x, y, sc, col) in enumerate(BUR):
        a = t - t0; rng = np.random.default_rng(50 + i); col = np.array(col)
        if -.7 < a < 0:                                            # rising shell
            for k in range(7): b = max(0, -a + k * .012); cv2.circle(lay, (int((x + M + 14 * np.sin(9 * b) + 60 * b) * 8), int((y + M + 900 * sc * b + 500 * b * b) * 8)), 12, (.5 * (1 - k / 7), .75 * (1 - k / 7), 1 - k / 7), -1, cv2.LINE_AA, 3)
        if not 0 <= a < 2.6: continue
        n = int(150 * min(1, sc + .25)); d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); v = d * 760 * sc * rng.uniform(.86, 1.06, (n, 1)); life = rng.uniform(1.25, 2.1, n) * (1 if i % 3 else 1.2)
        pos = lambda q: np.stack([x + M + v[:, 0] * (1 - np.exp(-2.6 * q)) / 2.6 + 12 * q, y + M + v[:, 1] * (1 - np.exp(-2.6 * q)) / 2.6 + 62 * sc * q * q], -1)
        seg = [pos(max(0, a - .045 * k)) for k in range(8)]; tw = rng.uniform(.55, 1, n) if a < .9 else rng.uniform(0, 1.1, n) ** 1.5; one = np.zeros_like(lay)
        for k in range(6, -1, -1):
            e = np.clip(1 - a / life, 0, 1) ** .8 * tw * (.35 + .65 * min(1, a / .3)) * (1 - k / 7) ** 1.4; c = col * (1 - .3 * np.exp(-6 * a)) + np.array([.6, .8, 1.]) * np.exp(-5 * a)
            for p0, p1, q in zip(seg[k], seg[k + 1], e):
                if q > .02: cv2.line(one, tuple((p0 * 8).astype(int)), tuple((p1 * 8).astype(int)), tuple((c * q * 1.25).tolist()), 2 if sc > .6 and k < 2 else 1, cv2.LINE_AA, 3)
        lay += one; g = np.exp(-3.2 * a) * sc; flash += col * g
        yy, xx = np.mgrid[:ch // 8, :cw // 8] * 8.; smoke += .5 * sc * np.exp(-((xx - x - M - 20 * a) ** 2 + (yy - y - M - 20 * a) ** 2) / (2 * (150 * sc * (.6 + a * .5)) ** 2)) * np.clip(a * 3, 0, 1) * np.exp(-a * .7) * (.25 + g)
    if not BUR: return lay, flash
    small = cv2.resize(lay, (cw // 4, ch // 4), interpolation=cv2.INTER_AREA); glow = cv2.resize(G(small, 4) * 1.1 + G(small, 16) * 1.5, (cw, ch)); sm = cv2.resize(G(smoke.astype("f4"), 4), (cw, ch))[..., None]
    lay = np.minimum(lay, 1.3); return lay + glow * .8 + sm * (np.array([.10, .10, .12]) + .22 * flash), flash


rng0 = np.random.default_rng(3); NS = 900; SN = dict(x=rng0.uniform(-30, 30, NS), y=rng0.uniform(1.2, 30, NS) ** 1.0, z=rng0.uniform(-4, 26, NS), p=rng0.uniform(0, 6.3, NS), v=rng0.uniform(1.0, 1.7, NS))
def snow(t):
    """Snow flakes in real space, streaked by the shutter, big soft ones close to the lens."""
    lay = np.zeros((ch, cw), "f4"); near = np.zeros((ch, cw), "f4")
    def at(q): d = SN["y"]; h = d * 1.35; z = (SN["z"] - SN["v"] * q * 1.3) % h - h * .32; w = d * .85; x = (SN["x"] + 2.6 * q + .25 * np.sin(1.7 * q + SN["p"])) % w - w / 2; return np.stack([540 + M + 1500 * x / d, 1100 + M - 1500 * z / d], -1), d
    (a, d), (b, _) = at(t), at(t + .009)
    for p, q, e in zip(a, b, d):
        if np.abs(p - q).max() > 200: continue
        r = 1500 * .0036 / e; cv2.line(near if e < 4 else lay, tuple((p * 8).astype(int)), tuple((q * 8).astype(int)), float(min(.75, .16 + 1.3 / e)), max(1, int(r * 2)), cv2.LINE_AA, 3)
    return (G(lay, .8) + G(near, 4.5) * .8)[..., None]


def birds(t):
    lay = np.zeros((ch, cw), "f4")
    if NAME not in ("cairo", "karnak", "aswan"): return lay[..., None]
    r = np.random.default_rng(11)
    for i in range(9):
        x = 200 + 95 * i + r.uniform(-50, 50) - 120 * t + M; y = {"cairo": 1130, "karnak": 1000, "aswan": 1130}[NAME] + r.uniform(-85, 60) + 12 * np.sin(t * 2 + i) + M; s = r.uniform(7, 11); fl = np.sin(2 * np.pi * 3.4 * t + r.uniform(0, 6)); e = s * .55 * fl
        pts = np.array([(x - s, y - e), (x - s * .45, y - e * .8 - 1.5), (x, y), (x + s * .45, y - e * .8 - 1.5), (x + s, y - e)]); cv2.polylines(lay, [(pts * 8).astype("i4")], False, .75, 2, cv2.LINE_AA, 3)
    return G(lay, .7)[..., None]


def water(im, t):
    """Moving ripples on the photographed Nile below the bank."""
    d = np.clip((YS - 1392) / 420, 0, 1); a = 5.5 * d + .8 * (d > 0); y = YS + 40 * d; dep = 1 / (d + .10)
    dy = a * (np.sin(.9 * y * dep * .32 + 3.1 * t + .012 * XS) + .6 * np.sin(1.7 * y * dep * .3 - 2.3 * t + .021 * XS)) * .6; dx = a * .8 * np.sin(.05 * y * dep + 2. * t + .008 * XS)
    return cv2.remap(im, (XS + M + dx).astype("f4"), (YS + M + dy).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def one(f):
    t = (f - 1) / S.FPS; b = P; c = cv2.imread(f"{sys.argv[1]}/cg_{f:04d}.png", -1).astype("f4") / 255; q = c.shape[1] / (S.X1 - S.X0); al, rgb = c[..., 3:], c[..., :3] * c[..., 3:]
    c = cv2.warpAffine(np.dstack([rgb, al]), np.float32([[1 / q, 0, S.X0 + M], [0, 1 / q, S.Y0 + M]]), (cw, ch), flags=cv2.INTER_LINEAR); rgb, al = c[..., :3], c[..., 3:]
    if NAME == "aswan": b = water(b, t)
    sh = shadow(t); fw, flash = fire(t) if BUR else (0, np.zeros(3))
    if sh.any(): b = b * (1 - (sh * ss(S.HORIZON + 12, S.HORIZON + 50, YS) * (1 - SKY))[..., None] * np.array([.42, .50, .56]))
    if BUR: b = b + fw * SKY[..., None] + P * (1 - SKY[..., None]) * flash * (.9 if NAME == "finale" else .1)
    b = b * (1 - birds(t) * SKY[..., None] * .8)
    hz = np.array(Q["haze"][:3]); hk = Q["haze"][3]; rgb = rgb * (1 - hk) + hz * hk * al + (rgb * flash * .35 + al * flash * .015 if NAME == "finale" else 0)
    if OCC: k = SKY[..., None]; rgb, al = rgb * k, al * k
    if os.environ.get("LAYER"):                                    # the airship alone, transparent, with the same hand shake (for motion graphics)
        l = cv2.warpPerspective(np.dstack([rgb, al]).astype("f4"), np.array([[1, 0, M], [0, 1, M], [0, 0, 1.]]) @ shake(f), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); l[..., :3] /= np.maximum(l[..., 3:], 1e-3)
        os.makedirs(sys.argv[2] + "_layer", exist_ok=True); cv2.imwrite(f"{sys.argv[2]}_layer/l_{f:04d}.png", (np.clip(l, 0, 1) * 255 + .5).astype("u1"))
    o = b * (1 - al) + rgb; w = np.clip(G(al, 1.2), 0, 1)[..., None]; o = o * (1 - w) + G(o.astype("f4"), .85) * w
    if NAME == "arctic": s = snow(t); o = o * (1 - s * .5) + s * np.array([.62, .56, .50])
    o = cv2.warpPerspective(o.astype("f4"), np.array([[1, 0, M], [0, 1, M], [0, 0, 1.]]) @ shake(f), (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    hi = cv2.resize(np.clip(o - (.55 if NIGHT else .86), 0, 1.5), (W // 4, H // 4), interpolation=cv2.INTER_AREA); o = o + cv2.resize(G(hi, 2.2) * .35 + G(hi, 9) * .35, (W, H)) * (1 if NIGHT else .6)
    o = np.clip(o, 0, 1); o = o + .14 * (o - .5) * (1 - np.abs(2 * o - 1)); g = o.mean(2, keepdims=True); o = g + (o - g) * 1.06; yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; o = o * (1 - .13 * (xx ** 2 * .6 + yy ** 2 * .7) ** 1.4)[..., None]
    n = G(np.random.default_rng(f).normal(0, 1, (H, W)).astype("f4"), .8)[..., None] * (.022 if NIGHT else .014); o = o + n
    cv2.imwrite(f"{sys.argv[2]}/f_{f:04d}.jpg", (np.clip(o, 0, 1) * 255 + .5).astype("u1"), [1, 96])


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    with ThreadPoolExecutor(int(os.environ.get("J", 4))) as ex: list(ex.map(one, [int(v) for v in sys.argv[3:]] or range(1, S.N + 1)))
