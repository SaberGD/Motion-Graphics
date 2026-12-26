"""Solve the real camera of a hand-held clip that only rotates: lens (pixels) + one rotation per frame.
python track.py FRAMES_DIR FIRST LAST Y_TOP Y_BOTTOM out.npz     (Y band = static scenery used for tracking)"""
import sys, cv2, numpy as np
from scipy.optimize import least_squares
d, a, b, y0, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
rd = lambda i: cv2.imread(f"{d}/s_{i:04d}.jpg", 0)
ref = rd(a); h, w = ref.shape; m = np.zeros_like(ref); m[y0:y1] = 255
p0 = cv2.goodFeaturesToTrack(ref, 700, .01, 16, mask=m)[:, 0]
LK = dict(winSize=(25, 25), maxLevel=3, criteria=(3, 40, .003))
H, obs = np.eye(3), []
for i in range(a, b + 1):                                           # always matched against the first frame, so nothing drifts
    g = rd(i); guess = cv2.perspectiveTransform(p0[None], H)[0].astype("f4")
    wr = cv2.warpPerspective(g, H, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    q, st, _ = cv2.calcOpticalFlowPyrLK(ref, wr, p0, None, **LK); bk, s2, _ = cv2.calcOpticalFlowPyrLK(wr, ref, q, None, **LK)
    ok = (st[:, 0] == 1) & (s2[:, 0] == 1) & (np.abs(bk - p0).max(1) < .3)
    q = cv2.perspectiveTransform(q[None], H)[0]
    H, inl = cv2.findHomography(p0[ok], q[ok], cv2.RANSAC, 1.); k = np.flatnonzero(ok)[inl[:, 0] == 1]; obs.append((k, q[k]))
c = np.array([w, h]) / 2


def proj(rv, F, k):
    r = np.c_[p0[k] - c, np.full(len(k), F)] @ cv2.Rodrigues(np.asarray(rv, "f8"))[0].T
    return r[:, :2] / r[:, 2:] * F + c


def solve(F, step=1):
    R, e, x = [], [], np.zeros(3)
    for k, q in obs[::step]:
        s = least_squares(lambda v: (proj(v, F, k) - q).ravel(), x, loss="soft_l1", f_scale=.5); x = s.x; R.append(x); e.append(np.median(np.linalg.norm(proj(x, F, k) - q, axis=1)))
    return np.array(R), np.array(e)


cand = [1000, 1200, 1400, 1600, 1800, 2100, 2500, 3000, 4000]; sc = [solve(F, 12)[1].mean() for F in cand]
print("lens -> error px:", *(f"{F}:{v:.3f}" for F, v in zip(cand, sc))); F = float(sys.argv[7]) if len(sys.argv) > 7 else cand[int(np.argmin(sc))]
R, e = solve(F); print("F", F, "median error px %.3f, worst frame %.3f" % (np.median(e), e.max()), "points", min(len(k) for k, _ in obs))
j = np.abs(R[2:] - 2 * R[1:-1] + R[:-2]).max(1) * F; print("jerk px median %.2f max %.2f at %d" % (np.median(j), j.max(), a + 1 + j.argmax()))
Hs = np.array([np.array([[F, 0, c[0]], [0, F, c[1]], [0, 0, 1]]) @ cv2.Rodrigues(r)[0] @ np.linalg.inv([[F, 0, c[0]], [0, F, c[1]], [0, 0, 1]]) for r in R])
np.savez(out, H=Hs, F=F, first=a, rot=R)
