"""Maro, the Saber Group assistant robot, modelled from the 2D mascot. 3 units tall, faces -Y.
blender -b --python blender/maro.py -- --pose wave|idle|point --ang 0"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from meshkit import *
import bmesh, numpy as np
from mathutils import Vector as V, Matrix
from character import loft, rbox_

HEAD, HC = (.69, .62, .655), V((0, 0, 2.33))                       # half sizes and centre of the head
Q = 2.45                                                           # superquadric power: between a ball and a box


def mats():
    red = mat("Maro red", "#d20d12", rough=.26, Coat_Weight=.8, Coat_Roughness=.06)
    return dict(red=red, blk=mat("Maro black", "#0c0c0f", rough=.30, Coat_Weight=.6, Coat_Roughness=.12), jnt=mat("Maro joint", "#17171b", rough=.42, metal=.5),
                scr=mat("Maro screen", "#020203", rough=.05, Coat_Weight=1.), glow=emit("Maro glow", "#ff7a05", 3.0), eye=emit("Maro eye", "#ff9d0a", 4.0))


def on(x, z, off=0.):
    """Point on the front of the head at (x, z) relative to its centre, pushed out by off."""
    k = max(1e-4, 1 - abs(x / HEAD[0]) ** Q - abs(z / HEAD[2]) ** Q)
    p = V((x, -HEAD[1] * k ** (1 / Q), z)); n = V([math.copysign(abs(c / h) ** (Q - 1) / h, c) for c, h in zip(p, HEAD)]).normalized()
    return p + n * off


def ray(d, off=0.):
    d = V(d).normalized(); r = sum(abs(c / h) ** Q for c, h in zip(d, HEAD)) ** (-1 / Q); return d * (r + off)


def surf(name, f, nu, nv, m, thick=0., closed=False, sub=1):
    bm = bmesh.new(); g = [[bm.verts.new(f(i / nu, j / nv)) for i in range(nu if closed else nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            a = (i + 1) % nu if closed else i + 1; bm.faces.new((g[j][i], g[j][a], g[j + 1][a], g[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = new_obj(name, bm, m, sub)
    if thick: solidify(o, thick, 0)
    return o


def ring(M, r, c, ax, t=.014, key="glow"):
    """Glowing circle: centre c, axis ax."""
    q = V((0, 0, 1)).rotation_difference(V(ax).normalized()); return sweep("Ring", [V(c) + q @ V((r * math.cos(a), r * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], t, 8, M[key], 0, closed=True)


def ball(r, c, m, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, radius=r, location=c); o = C.object; o.scale = s; bpy.ops.object.transform_apply(location=False); o.data.shade_smooth(); setmat(o, m); return o


def disc(M, c, ax, r, h, light=True):
    """Joint cap: black puck with a glowing ring on its face."""
    q = V((0, 0, 1)).rotation_difference(V(ax).normalized()); o = lathe("Cap", [(r * .9, -h), (r, -h * .6), (r, h * .5), (r * .88, h), (r * .5, h * .9), (.001, h * .9)], 32, M["jnt"], 1)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = c; out = [o]
    if light: out.append(ring(M, r * .66, V(c) + V(ax).normalized() * (h + .004), ax, r * .10))
    return out


def head(M):
    P = [surf("Skull", lambda u, v: ray((math.cos(2 * math.pi * u) * math.sin(math.pi * (.004 + .992 * v)), math.sin(2 * math.pi * u) * math.sin(math.pi * (.004 + .992 * v)), math.cos(math.pi * (.004 + .992 * v)))), 56, 30, M["red"], closed=True)]
    vx, vz, cz, n = .555, .415, -.05, 2.9                            # visor outline: superellipse
    ol = lambda a, k=1.: (k * vx * math.copysign(abs(math.cos(a)) ** (2 / n), math.cos(a)), cz + k * vz * math.copysign(abs(math.sin(a)) ** (2 / n), math.sin(a)))
    P.append(surf("Screen", lambda u, v: on(*ol(2 * math.pi * u, max(.001, v)), .016 + .022 * (1 - v ** 4)), 64, 12, M["scr"], closed=True))
    P.append(sweep("Screen gap", [on(*ol(a, 1.01), .008) for a in np.linspace(0, 2 * math.pi, 81)[:-1]], .020, 8, M["blk"], 1, closed=True))
    P.append(sweep("Screen rim", [on(*ol(a, 1.085), .010) for a in np.linspace(0, 2 * math.pi, 81)[:-1]], .040, 10, M["red"], 1, closed=True))
    for s in (-1, 1):                                               # happy eyes + corner dashes
        ex, R = s * .285, .118
        P.append(sweep("Eye", [on(ex + R * math.cos(a), -.10 + R * math.sin(a), .042) for a in np.linspace(.0, math.pi, 17)], .029, 10, M["eye"], 1, section=[(math.cos(b) * .45, math.sin(b)) for b in np.linspace(0, 2 * math.pi, 11)[:-1]]))
        for a0, a1 in ((.62, .80), (-.80, -.62)):
            f = lambda a: ol(a if s > 0 else math.pi - a, .90)
            P.append(sweep("Dash", [on(*f(a), .034) for a in np.linspace(a0, a1, 6)], .011, 8, M["glow"], 1))
        P.append(sweep("Cheek light", [ray((s * .60, -.62, z), .012) for z in np.linspace(-.52, -.36, 5)], .020, 8, M["glow"], 1))
    # crest: black band over the crown with a raised red plate
    arc = lambda x, t, off: ray((x, -math.cos(t), math.sin(t)), off)
    band = lambda w, t0, t1, off: (lambda u, v: arc((u - .5) * 2 * w * (1 + .25 * v), t0 + (t1 - t0) * v, off))
    P.append(surf("Crest base", band(.40, .84, 2.6, .008), 12, 18, M["blk"], .03))
    P.append(surf("Crest", band(.27, .90, 2.5, .050), 10, 18, M["red"], .06))
    for s in (-1, 1):                                               # headphones and antennas
        P += [lathe("Ear", [(.30, -.10), (.335, -.05), (.335, .05), (.27, .10), (.20, .11), (.001, .11)], 40, M["blk"], 1)]
        P[-1].rotation_euler, P[-1].location = (0, s * math.pi / 2, 0), (s * .715, .03, -.09)
        for r, k in ((.255, .098), (.165, .118)): P.append(ring(M, r, (s * (.715 + k), .03, -.09), (1, 0, 0), .017))
        P.append(ball(.10, (s * .80, .03, -.09), M["jnt"], (.45, 1, 1)))
        a, b = V((s * .74, .05, .20)), V((s * .86, .07, .60))
        P.append(sweep("Antenna", [a.lerp(b, t) for t in np.linspace(0, 1, 9)], lambda t: .072 * (1 - t) ** .55 + .018 if t < 1 else .004, 16, M["red"], 1))
        P.append(sweep("Antenna light", [a.lerp(b, t) + V((s * .012, -.050 * (1 - t) ** .5 - .014, 0)) for t in np.linspace(.22, .88, 7)], .011, 8, M["glow"], 1))
    return P


def torso(M):
    R = [(0, 0, .86, .10, .12), (0, 0, .92, .19, .18), (0, -.01, 1.10, .30, .235), (0, -.015, 1.32, .385, .265), (0, -.01, 1.48, .405, .265), (0, 0, 1.60, .33, .235), (0, 0, 1.66, .20, .18)]
    core = [(x, y, z, a * 1.0, b * .93) for x, y, z, a, b in R]
    P = [loft("Body core", core, M["blk"], 48, 6, caps=(True, True), power=2.3)]

    def front(x, z, off=0.):                                        # chest surface, same sections
        zs = [r[2] for r in R]; a, b, y = (np.interp(z, zs, [r[i] for r in R]) for i in (3, 4, 1)); k = max(0., 1 - abs(x / a) ** 2.3)
        return V((x, y - b * k ** (1 / 2.3) - off, z))
    half = lambda z: np.interp(z, [.90, 1.0, 1.25, 1.42, 1.50, 1.61], [.10, .155, .275, .335, .315, .20])
    P.append(surf("Chest plate", lambda u, v: front((u - .5) * 2 * half(.90 + .71 * v), .90 + .71 * v, .022), 18, 22, M["red"], .035))
    for s in (-1, 1):
        for z0, z1, k in ((1.40, 1.555, 1.10), (1.03, 1.20, 1.16)):
            P.append(sweep("Side light", [front(s * min(half(z) * k, .385), z, .012) for z in np.linspace(z0, z1, 7)], .019, 8, M["glow"], 1))
        P.append(surf("Flank", lambda u, v: front(s * (half(1.0 + .26 * v) * 1.27 + .035 * u), 1.0 + .26 * v, .012), 3, 8, M["red"], .02))
    P.append(lathe("Neck", [(.17, 0), (.19, .03), (.15, .05), (.15, .10), (.18, .12), (.16, .16)], 32, M["jnt"], 1)); P[-1].location.z = 1.62
    P.append(rbox_("Neck light", (.10, .02, .026), .01, M["glow"])); P[-1].location = (0, -.185, 1.675)
    c = D.curves.new("MARO", "FONT"); c.body, c.size, c.align_x, c.extrude = "MARO", .105, "CENTER", .004
    c.font = D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../explainers/assets/kit/fonts/Cairo-Bold.ttf")); t = D.objects.new("Name", c); C.collection.objects.link(t)
    t.rotation_euler, t.location = (math.radians(88), 0, 0), front(0, 1.33, .045); t.data.materials.append(M["eye"]); P.append(t)
    P.append(rbox_("Name bar", (.10, .012, .02), .008, M["glow"])); P[-1].location = front(0, 1.27, .040)
    return P


def empty(name, loc, parent=None):
    e = D.objects.new(name, None); C.collection.objects.link(e); e.location = loc; e.parent = parent; e.empty_display_size = .1; return e


def hold(e, objs):
    for o in objs:
        if o.parent is None: o.parent = e


def arm(M, s, root, sh, el, wr, curl):
    """Built hanging down -Z. sh/el/wr: euler degrees; curl per finger (index..little), thumb last."""
    A = empty("Shoulder", (s * .50, .01, 1.49), root); E = empty("Elbow", (0, 0, -.36), A); W = empty("Wrist", (0, 0, -.46), E)
    hold(A, [ball(.165, (0, 0, 0), M["blk"]), *disc(M, (s * .115, -.045, 0), (s, -.55, 0), .125, .05), sweep("Upper", [(0, 0, -.10), (0, 0, -.32)], .085, 20, M["jnt"], 1), *[ring(M, .088, (0, 0, z), (0, 0, 1), .016, "blk") for z in (-.18, -.235)]])
    hold(E, [ball(.115, (0, 0, 0), M["blk"]), *disc(M, (s * .07, -.05, 0), (s, -.7, 0), .085, .045),
             lathe("Forearm", [(.09, -.06), (.150, -.08), (.200, -.17), (.215, -.27), (.195, -.38), (.165, -.43), (.12, -.43)], 40, M["red"], 2), rbox_("Port", (.075, .03, .10), .012, M["blk"]),
             sweep("Arm light", [(s * .175, -.105, -.14), (s * .183, -.11, -.19), (s * .185, -.11, -.24)], .016, 8, M["glow"], 1)])
    [setattr(o, "location", (s * -.03, -.205, -.25)) for o in E.children if o.name.startswith("Port")]
    P = [lathe("Wrist cuff", [(.105, .05), (.125, .02), (.11, -.02)], 28, M["jnt"], 1), loft("Palm", [(0, 0, -.20, .118, .055), (0, 0, -.15, .125, .066), (0, 0, -.06, .105, .064), (0, 0, .0, .08, .06)], M["blk"], 28, 4, caps=(True, True), power=2.8)]
    P += disc(M, (0, .062, -.105), (0, 1, 0), .062, .012)              # palm light (+Y)
    for i in range(5):
        th = i == 4; x = (i - 1.5) * .062 if not th else -.105; b = V((x, .0, -.195 if not th else -.07)); L = (.075, .062, .055) if not th else (.07, .06, .0)
        side = math.radians((i - 1.5) * 9) if not th else math.radians(-48); a = 0.
        for k, l in enumerate(L):
            if not l: break
            a += math.radians(curl[i]); d = V((math.sin(side) * math.cos(a), math.sin(a), -math.cos(side) * math.cos(a))); e = b + d * l
            r = .031 - .002 * k + (.004 if th else 0)
            P.append(sweep("Finger", [b.lerp(e, t) for t in (0, .12, .5, .88, 1)], [r * .72, r, r * 1.04, r, r * .62], 14, M["blk"], 1))
            if k < 2: P.append(ring(M, r * .84, e, d, .0075))
            b = e
    hold(W, P); W.scale = (s * 1.12, 1.12, 1.12)
    for e, r in ((A, sh), (E, el), (W, wr)): e.rotation_euler = [math.radians(v) for v in r]
    return A, E, W


def leg(M, s, root):
    H = empty("Hip", (s * .27, .0, .93), root); x = s * .12
    P = [ball(.135, (0, 0, 0), M["blk"]), *disc(M, (s * .06, -.08, 0), (s * .5, -1, 0), .098, .045)]
    P.append(loft("Shin", [(x * .15, 0, -.06, .13, .14), (x * .3, 0, -.09, .165, .175), (x * .65, 0, -.30, .215, .215), (x, .01, -.52, .265, .255), (x * 1.05, .01, -.585, .255, .245), (x * 1.05, .01, -.59, .2, .2)], M["red"], 40, 6, caps=(True, True), power=2.3))
    P += disc(M, (s * .205, -.09, -.19), (s, -.45, 0), .085, .035)
    P.append(sweep("Shin light", [(x + s * .16, -.225, -.53), (x + s * .195, -.18, -.44)], .019, 8, M["glow"], 1))
    P.append(loft("Ankle", [(x, 0, -.76, .20, .20), (x, 0, -.64, .215, .215), (x, 0, -.55, .19, .19)], M["blk"], 32, 4, caps=(True, True)))
    sec = lambda z, a, f, b: (x, (b - f) / 2, z, a, (f + b) / 2)
    P.append(loft("Sole", [sec(-.93, .27, .47, .27), sec(-.915, .295, .50, .29), sec(-.82, .295, .50, .29), sec(-.79, .27, .46, .27)], M["blk"], 44, 4, caps=(True, True), power=2.7))
    P.append(loft("Shoe", [sec(-.83, .285, .475, .27), sec(-.76, .28, .455, .265), sec(-.68, .255, .37, .25), sec(-.62, .225, .25, .23), sec(-.585, .20, .19, .20)], M["red"], 44, 6, caps=(True, True), power=2.5))
    P.append(rbox_("Toe light", (.19, .03, .034), .014, M["glow"])); P[-1].location = (x, -.492, -.865)
    P += disc(M, (x + s * .27, .05, -.74), (s, -.1, .15), .095, .035)
    P.append(sweep("Shoe light", [(x - s * .235, -.235, -.79), (x - s * .225, -.17, -.70)], .019, 8, M["glow"], 1))
    hold(H, P); return H


POSES = {"idle": dict(L=((4, -24, 0), (-30, 14, 0), (0, 0, 75), (18, 20, 24, 28, 16)), R=((4, 24, 0), (-30, -14, 0), (0, 0, -75), (18, 20, 24, 28, 16)), head=(0, 0, 0)),
         "wave": dict(L=((4, -24, 0), (-30, 14, 0), (0, 0, 75), (18, 20, 24, 28, 16)), R=((-18, 62, 0), (-10, 88, 0), (0, 6, 180), (3, 3, 3, 4, 4)), head=(4, 5, 6)),
         "point": dict(L=((4, -24, 0), (-30, 14, 0), (0, 0, 75), (18, 20, 24, 28, 16)), R=((-16, 82, 0), (0, 18, 0), (0, 0, 180), (2, 62, 66, 68, 40)), head=(6, 0, 14))}


def build(pose="idle"):
    M = mats(); root = empty("Maro", (0, 0, 0)); hd = empty("Maro head", HC, root); p = POSES[pose]
    hold(hd, head(M)); hold(root, torso(M)); L, R = arm(M, 1, root, *p["L"]), arm(M, -1, root, *p["R"]); legs = leg(M, 1, root), leg(M, -1, root)
    hd.rotation_euler = [math.radians(v) for v in p["head"]]
    return dict(M=M, root=root, head=hd, L=L, R=R, legs=legs)


if __name__ == "__main__":
    reset(); K = build(arg("--pose", "wave")); K["root"].rotation_euler.z = math.radians(arg("--ang", 0.))
    from character import studio
    studio("#8a8a8c"); camera((0, -12, 2.0), (0, 0, 1.52), lens=100)
    cycles(48, (900, 1080)); glow(1.0, .30, .5); render("maro_" + arg("--pose", "wave"))
