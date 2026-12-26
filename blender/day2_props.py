"""Day 2 - edit mode: extrude, inset, loop cut, bevel, spin, bridge, grid fill, proportional editing, mirror.
Ten props in one red clay material, like the lesson's final render."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from meshkit import *
from mathutils import noise

reset()
random.seed(2)
R = mat("Clay red", "#c8402c", rough=.38)
sin, cos, pi = math.sin, math.cos, math.pi
arc = lambda r, a0, a1, k, f: [f(r * cos(math.radians(a0 + (a1 - a0) * i / k)), r * sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]


def pencil(**k):
    a = lathe("Body", [(.3, 0), (.3, .05), (.3, 3.95), (.3, 4), (.12, 4.75), (.11, 4.8)], 6, R, 0)
    b = lathe("Ferrule", [(.31, -.4), (.34, -.38), (.34, -.3), (.31, -.28), (.31, -.2), (.34, -.18), (.34, -.1), (.31, -.08), (.31, .02)], 24, R)
    c = lathe("Eraser", [(.2, -.85), (.29, -.75), (.29, -.35)], 24, R)
    d = lathe("Lead", [(.1, 4.78), (.02, 5.1)], 12, R)
    for p in b, c, d, a:
        p.data.shade_flat() if p is a else None
    return group([a, b, c, d], "Pencil", **k)


def mug(**k):
    a = lathe("Mug", [(.7, 0), (.82, .02), (.86, .12), (.95, 1), (1.0, 1.9), (1, 1.96), (.93, 1.96), (.92, 1.9), (.86, 1), (.76, .2), (.6, .12)], 24, R, 2)
    h = sweep("Handle", arc(.52, -100, 100, 14, lambda x, y: (.9 + x, 0, 1.02 + y)), .14, 8, R, 1)
    return group([a, h], "Mug", **k)


def headphones(**k):
    rect = [(1, .14), (1, -.14), (.92, -.2), (-.92, -.2), (-1, -.14), (-1, .14), (-.92, .2), (.92, .2)]
    band = sweep("Band", arc(1.5, 0, 180, 24, lambda x, y: (x, 0, y * 1.1)), .3, m=R, section=rect)
    pad = sweep("Pad", arc(1.25, 25, 155, 18, lambda x, y: (x, 0, y * 1.18)), .26, m=R, section=[(x, y * 1.6) for x, y in rect])
    cup = lathe("Cup", [(.36, -.26), (.4, -.34), (.62, -.36), (.72, -.2), (.68, -.02), (.55, .02), (.62, .08), (.62, .26), (.5, .34), (.38, .34), (.36, .28), (.1, .28)], 28, R, 1)
    cup.data.transform(Matrix.Translation((1.42, 0, -.25)) @ Matrix.Rotation(pi / 2, 4, "Y"))
    mirror(cup)
    wire = sweep("Wire", catmull([(-1.5, 0, -.9), (-1.6, .05, -1.5), (-1.1, .3, -2.1), (-.3, .1, -2.0), (.3, -.1, -2.5), (.2, 0, -3.1)], 8), .045, 8, R)
    return group([band, pad, cup, wire], "Headphones", **k)


def apple(**k):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1)
    for v in bm.verts:                          # proportional edit: poles pulled in, base narrower, random
        x, y, z = v.co
        r = math.hypot(x, y)
        v.co.z = z * .95 - math.copysign(max(0, 1 - r / .55) ** 1.5 * (.5 if z > 0 else .3), z)
        q = 1 + .13 * z + .03 * cos(5 * math.atan2(y, x)) * max(0, -z)
        v.co.x, v.co.y = x * q, y * q
        v.co += noise.noise_vector(v.co * .9) * .05
    a = new_obj("Apple", bm, R, 1)
    s = sweep("Stem", catmull([(0, 0, .35), (.02, 0, .7), (.12, 0, 1.0), (.28, .02, 1.25)], 4), lambda t: .05 + .05 * t * t, 8, R)
    bm = bmesh.new()
    rows = [(0, .03), (.2, .16), (.5, .27), (.8, .22), (1.05, .09), (1.2, .015)]
    g = [[bm.verts.new((x, y * w, .25 * sin(x * 2.4) + abs(y) * w * .5)) for y in (-1, -.5, 0, .5, 1)] for x, w in rows]
    for p, q in zip(g, g[1:]):
        for i in range(4):
            bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
    l = solidify(new_obj("Leaf", bm, R, 2), .025)
    l.location, l.rotation_euler = (.1, 0, .95), (0, -.25, -.5)
    return group([a, s, l], "Apple", **k)


def trumpet(**k):
    bell = lathe("Bell", [(.13, 0), (.15, .9), (.22, 1.5), (.42, 1.95), (.8, 2.2), (1.08, 2.28), (1.12, 2.3), (1.06, 2.3), (.78, 2.24), (.38, 1.98), (.16, 1.5)], 32, R, 1)
    bell.rotation_euler.y = pi / 2
    bell.location = (.6, 0, .55)
    loop = [(1.0, 0, .55), (-1.5, 0, .55)] + arc(.55, 90, 270, 12, lambda x, y: (-1.5 + x, 0, y)) + [(-1.5, 0, -.55), (1.2, 0, -.55)] + \
        arc(.38, -90, 90, 10, lambda x, y: (1.2 + x, .3 * (y + .38) / .76, -.17 + y)) + [(1.2, .3, .21), (-2.9, .3, .21)]
    t = sweep("Tube", loop, .13, 14, R, 1)
    mp = lathe("Mouthpiece", [(.14, 0), (.1, .25), (.24, .5), (.26, .55), (.18, .55), (.06, .4)], 20, R)
    mp.rotation_euler.y, mp.location = -pi / 2, (-2.85, .3, .21)
    v = []
    for i in range(3):
        o = lathe("Valve", [(.18, -.75), (.24, -.72), (.24, -.6), (.2, -.58), (.2, .7), (.25, .72), (.25, .84), (.08, .88), (.08, 1.1), (.2, 1.14), (.2, 1.2)], 20, R)
        o.location = (-.55 + i * .52, .12, 0)
        v.append(o)
    return group([bell, t, mp] + v, "Trumpet", **k)


def glasses(**k):
    out = [(.25, 0, .42), (.8, 0, .5), (1.35, 0, .45), (1.45, 0, .1), (1.25, 0, -.4), (.8, 0, -.5), (.4, 0, -.35), (.2, 0, .05)]
    P = catmull(out, 4, closed=True)
    f = mirror(sweep("Frame", P, .075, 8, R, 1, closed=True))
    br = sweep("Bridge", [(-.24, 0, .25), (0, 0, .32), (.24, 0, .25)], .07, 8, R)
    arm = mirror(sweep("Arm", catmull([(1.4, 0, .36), (1.5, .15, .36), (1.5, 1.6, .33), (1.46, 2.2, .1), (1.44, 2.5, -.25)], 5), .06, 8, R))
    bm = bmesh.new()                            # lens: inner loop duplicated and filled
    bm.faces.new([bm.verts.new(p) for p in P])
    l = solidify(mirror(new_obj("Lens", bm, R, smooth=False)), .03, 0)
    return group([f, br, arm, l], "Glasses", **k)


def egg(**k):
    n, parts = 32, []
    jag = [random.uniform(-.13, .13) + (.09 if i % 2 else -.09) for i in range(n)]
    ez = lambda a: 1.25 * sin(a) * (1.12 if a > 0 else 1)
    for top in (0, 1):
        bm = bmesh.new()
        rings = []
        for j in range(11):
            t = j / 10
            ring = []
            for i in range(n):
                e = .25 + jag[i]                # knife cut: the shared broken edge
                a = e + ((pi / 2 - .02) - e) * t if top else e - (e + pi / 2 - .02) * t
                b = 2 * pi * i / n
                ring.append(bm.verts.new((cos(a) * cos(b), cos(a) * sin(b), ez(a))))
            rings.append(ring)
        skin(bm, rings, (False, True))
        o = solidify(new_obj("Egg", bm, R, 0), .06)
        parts.append(o)
    parts[1].location, parts[1].rotation_euler = (.55, 0, .75), (0, .75, 0)
    return group(parts, "Egg", **k)


def piggy(**k):
    bm = cube_bm((2.4, 1.7, 1.6), 3)
    for v in bm.verts:                          # smooth vertices of the block into a barrel
        p = v.co.copy()
        s = Vector((p.x / 1.2, p.y / .85, p.z / .8))
        q = s.normalized() * max(abs(c) for c in s)
        v.co = Vector((q.x * 1.35, q.y * 1.0, q.z * .95)) * .75 + p * .3
    bm.normal_update()
    leg = lambda sx, sy: [min(faces_by(bm, lambda c, n: n.z < -.5), key=lambda f: (f.calc_center_median().xy - Vector((sx * .72, sy * .5))).length)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = extrude(bm, leg(sx, sy), move=(0, 0, -.32), scale=.85)
            f = extrude(bm, f, move=(0, 0, -.3), scale=.95)
            extrude(bm, f, move=(0, 0, -.03), scale=.8)
    fr = [max(bm.faces, key=lambda f: -f.calc_center_median().x - abs(f.calc_center_median().y + .2) - abs(f.calc_center_median().z - .15))]
    c = bm.faces[:]
    sn = lathe("Snout", [(.42, 0), (.4, .3), (.43, .36), (.43, .44), (.38, .47)], 20, R)
    sn.rotation_euler.y, sn.location = -pi / 2, (-1.2, 0, .1)
    nos = []
    for s in (-1, 1):
        h = lathe("Nostril", [(.075, 0), (.075, .03)], 12, mat("Dark red", "#5a150e"))
        h.rotation_euler.y, h.location = -pi / 2, (-1.66, s * .15, .12)
        nos.append(h)
        e = lathe("Ear", [(.3, 0), (.26, .2), (.16, .4), (.03, .55)], 12, R, 2)
        e.scale = (.45, 1, 1)
        e.location, e.rotation_euler = (-.8, s * .55, .72), (s * -.35, -.45, 0)
        nos.append(e)
        y = lathe("Eye", [(.08, 0), (.05, .06)], 12, mat("Dark red"), 2)
        y.rotation_euler.y, y.location = -pi / 2, (-1.2, s * .45, .42)
        nos.append(y)
    slot = box("Slot", (.6, .1, .06), (.1, 0, .98), mat("Dark red"))
    tail = sweep("Tail", [(1.25 + t * .035, .13 * sin(t * .8), .25 + .13 * cos(t * .8)) for t in range(14)], lambda t: .07 - .04 * t, 8, R)
    return group([new_obj("Pig", bm, R, 2), sn, slot, tail] + nos, "Piggy", **k)


def banana(**k):
    pen = [(cos(2 * pi * i / 5) * 1, sin(2 * pi * i / 5) * 1) for i in range(5)]
    path = lambda a0, a1, n=14: arc(1.9, a0, a1, n, lambda x, y: (x, 0, y + 1.6))
    fruit = sweep("Fruit", path(215, 325), lambda t: .3 * (1 - abs(2 * t - 1) ** 5 * .75), 10, R, 1)
    skinr = sweep("Peel", path(208, 268), lambda t: .13 + .24 * min(1, t * 2.2) ** .7, m=R, section=pen, caps=(True, False))
    solidify(skinr, .04)
    st = sweep("Tip", path(200, 211, 4), [.1, .11, .1, .11, .13], m=R, section=pen)
    parts = [fruit, skinr, st]
    for i in range(3):                          # peel strips: ripped (V), then folded out with proportional edit
        a = 2 * pi * i / 3 + .5
        bm = bmesh.new()
        prev = None
        for j in range(9):
            t = j / 8
            out = .36 + .75 * sin(t * pi * .75)
            dn = -.1 + 1.0 * t - 1.3 * t * t
            w = .33 * (1 - t ** 3 * .85)
            row = [bm.verts.new((dn, (out - .08 * s * s) * cos(a) - s * w * sin(a), (out - .08 * s * s) * sin(a) + s * w * cos(a))) for s in (-1, 0, 1)]
            if prev:
                for q in (0, 1):
                    bm.faces.new((prev[q], prev[q + 1], row[q + 1], row[q]))
            prev = row
        o = solidify(new_obj("Strip", bm, R, 2), .05)
        o.location = (1.9 * cos(math.radians(268)), 0, 1.6 + 1.9 * sin(math.radians(268)))
        parts.append(o)
    return group(parts, "Banana", **k)


def sandal(**k):
    foot = catmull([(-1.5, 0, 0), (-1.0, 0, .02), (-.5, 0, .14), (0, 0, .55), (.5, 0, 1.0), (1.0, 0, 1.15)], 4)
    w = lambda t: .16 + .3 * sin(min(1, t * 1.55 + .12) * pi * .62) - .16 * max(0, t - .45)
    sole = sweep("Sole", foot, w, m=R, section=[(1, .1), (1, -.1), (.5, -.14), (-.5, -.14), (-1, -.1), (-1, .1), (-.5, .12), (.5, .12)], subsurf=2)
    heel = sweep("Heel", [(.95, 0, 1.12), (.98, 0, .8), (.98, 0, .4), (.95, 0, -.02)], [.28, .17, .1, .1], 12, R, 2)
    parts = [sole, heel]
    bm = bmesh.new()                            # vamp: arched strip over the toes
    g = []
    for i in range(6):
        t = i / 5
        x = -1.38 + t * .95
        ww = .36 + .1 * sin(t * pi)
        g.append([bm.verts.new((x, ww * cos(b), .02 + t * t * .16 + (.34 + .34 * t) * sin(b))) for b in [pi * q / 8 for q in range(9)]])
    for p, q in zip(g, g[1:]):
        for i in range(8):
            bm.faces.new((p[i], p[i + 1], q[i + 1], q[i]))
    parts.append(solidify(new_obj("Vamp", bm, R, 2), .06))
    parts.append(sweep("Strap", arc(1, -20, 200, 16, lambda x, y: (.72, .34 * x, 1.12 + .6 * y)), .055, 8, R))
    return group(parts, "Sandal", **k)


headphones(loc=(-4.4, 0, 1.7), rot=(8, 18, -25), scale=.95)
mug(loc=(-3.4, .2, -2.6), rot=(18, 24, 15), scale=.95)
trumpet(loc=(-.5, .2, 1.4), rot=(0, -42, -24), scale=.95)
glasses(loc=(3.9, 0, 2.75), rot=(12, 12, 18), scale=.95)
apple(loc=(3.3, 0, .55), rot=(18, 10, 0), scale=1.05)
piggy(loc=(2.6, 0, -2.2), rot=(12, -4, 32), scale=1.05)
banana(loc=(5.9, .2, -.6), rot=(5, -35, 20), scale=.75)
egg(loc=(-6.3, .2, -1.7), rot=(10, -12, 0), scale=.7)
pencil(loc=(-6.6, 0, 1.0), rot=(10, 14, 0), scale=.62)
sandal(loc=(-.5, 0, -2.6), rot=(10, 14, 205), scale=.85)
for x, z, r in ((1.6, -.35, 20), (1.0, .55, -30), (4.6, -2.6, 20), (.9, -3.6, 65)):   # coins
    c = lathe("Coin", [(.32, 0), (.36, .03), (.36, .1), (.32, .13), (.28, .1)], 28, R, 1)
    c.location, c.rotation_euler = (x, -.2, z), (math.radians(r + 40), math.radians(r), 0)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 2.6, 0), rotation=(pi / 2, 0, 0))
setmat(C.object, mat("Background", "#e8b285", rough=.8))
world("#ffd9b8", .55)
light("SUN", (8, -10, 7), energy=3.4, color=(1, .87, .72), size=3)
light("AREA", (-8, -8, 2), energy=350, color=(1, .6, .5), size=6)
camera((0, -17, .3), (-.35, 0, .1), lens=36)
cycles(96)
render("day2_props")
