"""Animated-character series: a stylised kid built part by part (head, body, clothes, props), then shaded.
Front is -Y, floor is z=0, about 5 units tall.   --view full|face|clay|turn"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lib import *
from meshkit import *
from shade import *
from mathutils import noise

sin, cos, pi = math.sin, math.cos, math.pi
V = Vector
HC = V((0, 0, 4.0))                      # head centre
rad = math.radians


# ---------------------------------------------------------------- mesh helpers
def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def interp_rows(rows, k):
    """Catmull-Rom interpolation of section parameters: few sections in, dense loops out."""
    n = len(rows)
    out = []
    for i in range(n - 1):
        a, b, c, d = rows[max(0, i - 1)], rows[i], rows[i + 1], rows[min(n - 1, i + 2)]
        for j in range(k):
            t = j / k
            out.append([.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)])
    out.append(list(rows[-1]))
    return out


def loft(name, secs, m, n=40, k=5, caps=(False, False), arc=None, thick=0, power=2., sub=1):
    """Horizontal sections (x, y, z, rx, ry). arc=(f0, f1): open shell, half-opening angle per row (front)."""
    bm = bmesh.new()
    rows = interp_rows(secs, k)
    g = []
    for i, s in enumerate(rows):
        x, y, z, rx, ry = s[:5]
        row = []
        cnt = n if arc is None else n + 1
        op = rad(lerp(arc[0], arc[1], i / (len(rows) - 1))) if arc else 0
        for j in range(cnt):
            a = 2 * pi * j / n if arc is None else -pi / 2 + op + (2 * pi - 2 * op) * j / n
            ca, sa = cos(a), sin(a)
            e = 2 / power
            row.append(bm.verts.new((x + rx * math.copysign(abs(ca) ** e, ca), y + ry * math.copysign(abs(sa) ** e, sa), z)))
        g.append(row)
    for p, q in zip(g, g[1:]):
        for j in range(n):
            bm.faces.new((p[j], p[(j + 1) % len(p)], q[(j + 1) % len(q)], q[j]))
    for do, r in zip(caps, (g[0], g[-1])):
        if do:
            f = bm.faces.new(r)
            bmesh.ops.inset_region(bm, faces=[f], thickness=.03)
    o = new_obj(name, bm, m, sub)
    if thick:
        s = solidify(o, thick, 1)
        activate(o)
        if sub:
            bpy.ops.object.modifier_move_to_index(modifier="Solidify", index=0)
    return o


def folds(o, amp, sc=(1.2, 1.2, 4), seed=0, mask=None):
    """Cloth wrinkles: stretched ridged noise pushed along the normals."""
    me = o.data
    ns = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, ns):
        p = V((v.co.x * sc[0] + seed, v.co.y * sc[1], v.co.z * sc[2]))
        w = 1 - 2 * abs(noise.noise(p)) - .55 + .4 * noise.noise(p * 2.3)
        v.co += n * w * amp * (mask(v.co) if mask else 1)
    return o


def tag(o, name, f):
    """Per-vertex paint (Color Attribute), the scripted version of texture painting."""
    a = o.data.color_attributes.new(name, "FLOAT_COLOR", "POINT")
    for i, v in enumerate(o.data.vertices):
        a.data[i].color = (*f(v.co), 1)
    return o


def put(o, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    o.location, o.rotation_euler = loc, [rad(a) for a in rot]
    o.scale = s if isinstance(s, tuple) else (s,) * 3
    return o


def g3(p, c, s):
    """Anisotropic gaussian."""
    s = s if isinstance(s, tuple) else (s,) * 3
    return math.exp(-sum(((a - b) / q) ** 2 for a, b, q in zip(p, c, s)))


# ---------------------------------------------------------------- materials
def materials():
    M = {}

    def new(k):
        M[k] = D.materials.new(k)
        return N(M[k])

    n = new("skin")
    at = n.add("Attribute", dict(attribute_name="paint"))
    col = n.add("Mix", dict(data_type="RGBA"))
    col.inputs[0].default_value = 1
    base = n.ramp(n.noise(n.coord(scale=1), 2.2, 3), (.3, "#efae88"), (.75, "#fac8a4"))
    m1 = n.add("MixRGB", Fac=n.add("SeparateColor", Color=at.outputs["Color"]).outputs["Red"], Color1=base, Color2="#e2604f")
    m2 = n.add("MixRGB", Fac=n.add("SeparateColor", Color=at.outputs["Color"]).outputs["Green"], Color1=m1, Color2="#b8453f")
    n.t.nodes.remove(col)
    n.p(Base_Color=m2, Subsurface_Weight=.3, Subsurface_Radius=(1, .32, .16), Subsurface_Scale=.13, Roughness=.46, Specular_IOR_Level=.35,
        Normal=n.bump(n.noise(n.coord(), 55, 3), .05, .02))

    def fabric(k, c1, c2, scale=70, bump=.35, sheen=.5, rough=.85, var=1.6):
        n = new(k)
        v = n.coord()
        w = n.add("Math", dict(operation="MULTIPLY"),
                  i0=n.add("TexWave", dict(bands_direction="DIAGONAL"), Vector=v, Scale=scale, Distortion=1.),
                  i1=n.add("TexWave", dict(bands_direction="Z"), Vector=v, Scale=scale, Distortion=1.))
        col = n.ramp(n.noise(v, var, 5, .6), (.3, c1), (.7, c2))
        # Pointiness: worn, lighter edges and darker creases (Cycles only)
        pt = n.rng(n.add("NewGeometry").outputs["Pointiness"], .47, .55, .55, 1.25)
        n.p(Base_Color=n.add("HueSaturation", Color=col, Value=pt), Roughness=rough, Specular_IOR_Level=.2,
            Sheen_Weight=sheen, Sheen_Roughness=.4, Normal=n.bump(w, bump, .015))
        return n
    fabric("cap", "#d8501f", "#ea6a2c", 60, .3)
    fabric("tee", "#ece7da", "#f8f4ea", 85, .22, .25)
    fabric("jacket", "#1c5560", "#27707a", 55, .4)
    fabric("rib", "#123c45", "#184a54", 26, .8)
    fabric("shorts", "#a98a5c", "#bd9d6b", 62, .4)
    fabric("scarf", "#eab23c", "#f4c653", 32, .8, .8)
    fabric("bag", "#7b3b2b", "#94503a", 45, .4)
    fabric("bag2", "#5a2a20", "#6b3427", 45, .4)
    fabric("strap", "#3a2a22", "#4a362b", 90, .5)
    fabric("shoe", "#e8e2d4", "#f5f0e4", 80, .25, .2)
    fabric("shoe2", "#d8501f", "#ea6a2c", 70, .3, .3)
    fabric("lace", "#ffffff", "#fff8ec", 60, .5, .2)
    n = new("rubber"); n.p(Base_Color="#f1ece1"); n.smudge(.4, .65, 2)
    n = new("sole"); n.p(Base_Color="#8a4a2a", Roughness=.75, Normal=n.bump(n.add("TexVoronoi", Vector=n.coord(), Scale=26.), .5, .03))
    n = new("metal"); n.p(Base_Color="#d9c9a5", Metallic=1.); n.smudge(.2, .4, 2)
    n = new("gold"); n.p(Base_Color="#d9a548", Metallic=1., Roughness=.22)
    n = new("stitch"); n.p(Base_Color="#fff3dc", Roughness=.8)
    n = new("lens"); n.p(Transmission_Weight=1., Roughness=0., IOR=1.12, Base_Color="#ffffff")
    n = new("hair")
    v = n.coord(scale=(9, 9, 1.4))
    n.p(Base_Color=n.ramp(n.noise(v, 3, 5), (.3, "#1b0e08"), (.75, "#4a2917")), Roughness=.42, Coat_Weight=.15, Normal=n.bump(n.noise(v, 6, 5), .35, .03))
    n = new("lash"); n.p(Base_Color="#140a07", Roughness=.6)
    n = new("mouth"); n.p(Base_Color="#4a1414", Roughness=.4)
    # eye: everything radial from the local -Y axis
    n = new("eye")
    c = n.add("SeparateXYZ", Vector=n.add("TexCoord").outputs["Object"])
    r = n.add("Math", dict(operation="SQRT"), i0=n.add("Math", dict(operation="ADD"),
              i0=n.add("Math", dict(operation="MULTIPLY"), i0=c.outputs[0], i1=c.outputs[0]),
              i1=n.add("Math", dict(operation="MULTIPLY"), i0=c.outputs[2], i1=c.outputs[2])))
    ang = n.add("Math", dict(operation="ARCTAN2"), i0=c.outputs[0], i1=c.outputs[2])
    fib = n.add("TexNoise", dict(noise_dimensions="2D"), Vector=n.add("CombineXYZ", X=n.add("Math", dict(operation="MULTIPLY"), i0=ang, i1=5.), Y=n.add("Math", dict(operation="MULTIPLY"), i0=r, i1=2.)), Scale=3., Detail=4.)
    ir = n.ramp(r, (.0, "#6b3410"), (.095, "#7a3f14"), (.14, "#c07a2a"), (.165, "#3a1c0a"))
    ir2 = n.add("MixRGB", dict(blend_type="OVERLAY"), Fac=.8, Color1=ir, Color2=fib.outputs[0])
    pup = n.add("MixRGB", Fac=n.rng(r, .066, .074, 0., 1.), Color1="#050302", Color2=ir2)
    wh = n.add("MixRGB", Fac=n.rng(r, .160, .176, 0., 1.), Color1=pup, Color2="#f4efe9")
    n.p(Base_Color=wh, Roughness=.12, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.08, Subsurface_Scale=.05)
    return M


# ---------------------------------------------------------------- head
EYE = [(s * .365, -.735, -.03) for s in (1, -1)]


def face_paint(p):
    q = V((abs(p.x), p.y, p.z))
    r = .62 * g3(q, (.60, -.70, -.40), (.24, .5, .19)) + .55 * g3(q, (0, -1.08, -.25), (.14, .3, .11)) + .25 * g3(q, (.36, -.9, .02), (.3, .3, .24))
    lip = 1.0 * g3(q, (0, -.98, -.585), (.17, .3, .055))
    return (min(1, r), min(1, lip * 1.0), 0)


def head(M):
    bm = cube_bm((1, 1, 1), 46)
    for v in bm.verts:
        d = v.co.normalized()
        x, y, z = d
        ax = abs(x)
        q = V((ax, y, z))
        r = 1.0
        # cranium wide, jaw narrow, cheeks full
        p = V((x * 1.0, y * 1.0, z * .98))
        low = max(0, -z)
        p.x *= 1 - .25 * low ** 1.8
        p.y *= 1 - .16 * low ** 2 if y > 0 else 1 - .05 * low ** 2
        p += d * .10 * g3(q, (.55, -.70, -.42), .26)                       # cheeks
        p += d * .035 * g3(q, (0, -.72, -.72), .2)                         # chin
        p -= V((0, -1, 0)) * .12 * g3(q, (.365, -.93, -.03), (.24, .5, .22))   # eye sockets
        p += d * .035 * g3(q, (.37, -.88, .26), (.24, .4, .07))             # brow ridge
        p += V((0, -1, .10)) * .17 * g3(q, (0, -.97, -.25), (.085, .5, .085))  # nose
        p += V((0, -1, 0)) * .05 * g3(q, (.085, -.96, -.285), (.045, .5, .045))  # nostrils
        p += V((0, -1, 0)) * .02 * g3(q, (0, -1, -.05), (.05, .5, .16))
        p += V((0, -1, 0)) * .085 * g3(q, (0, -.86, -.495), (.14, .5, .042)) # upper lip
        p += V((0, -1, 0)) * .095 * g3(q, (0, -.80, -.61), (.115, .5, .048)) # lower lip
        smile = -.555 + .035 * (ax / .2) ** 2
        p -= V((0, -1, 0)) * .085 * g3(q, (0, -.83, smile), (.20, .5, .024))
        p += d * .035 * g3(q, (.27, -.8, -.49), .055)                       # smile corner
        v.co = p
    o = new_obj("Head", bm, M["skin"], 1)
    tag(o, "paint", face_paint)
    parts = [o]
    for s, c in zip((1, -1), EYE):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.262, location=c, rotation=(pi / 2, 0, 0))
        e = setmat(smooth(C.object), M["eye"])
        e.name = "Eye"
        bpy.ops.object.transform_apply(location=False)
        e.rotation_euler = (rad(3), 0, rad(6 * -s))
        parts.append(e)
        for up, a0, a1, nm in ((1, 40, 100, "Lid upper"), (0, -100, -43, "Lid lower")):
            bm = bmesh.new()                                               # eyelid: a slice of a bigger sphere
            g = []
            for i in range(9):
                row = []
                for j in range(25):
                    b = rad(-88 + 176 * j / 24)
                    k = cos(b) ** .7
                    a = rad(lerp(a0, a1, i / 8)) if up else rad(lerp(a1, a0, i / 8))
                    edge = a0 if up else a1
                    a = rad(lerp(edge * k, a1 if up else a0, i / 8))
                    R = .272 + .016 * (1 - i / 8)
                    row.append(bm.verts.new((R * sin(b), -R * cos(b) * cos(a), R * cos(b) * sin(a) + (.0))))
                g.append(row)
            for p, q in zip(g, g[1:]):
                for j in range(24):
                    bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
            l = new_obj(nm, bm, M["skin"], 1)
            solidify(l, .022, 0)
            tag(l, "paint", lambda p: (.3, 0, 0))
            if up:                                                         # shape key: upper lid slides down over the eye
                l.shape_key_add(name="Basis")
                sk = l.shape_key_add(name="blink"); sk.value = 0             # new keys start at 1
                for i in range(9):
                    for j in range(25):
                        b = rad(-88 + 176 * j / 24)
                        a, R = rad(lerp(-41 * cos(b) ** .7, a1, i / 8)), .284
                        sk.data[i * 25 + j].co = (R * sin(b), -R * cos(b) * cos(a), R * cos(b) * sin(a))
            put(l, c, (0, 6 * -s, 0))
            parts.append(l)
            if up:                                                         # lashes: the lid edge duplicated and extruded
                pts = [V((.29 * sin(b), -.29 * cos(b) * cos(rad(40 * cos(b) ** .7)), .29 * cos(b) * sin(rad(40 * cos(b) ** .7)))) for b in [rad(-76 + 152 * j / 24) for j in range(25)]]
                la = sweep("Lashes", pts, lambda t, s=s: .010 + .020 * sin(pi * t) ** .6 * (.7 + .5 * (t if s > 0 else 1 - t)), 8, M["lash"], 1)
                la.shape_key_add(name="Basis")
                sk = la.shape_key_add(name="blink"); sk.value = 0
                for q, v in zip(sk.data, la.data.vertices):
                    k = math.sqrt(max(0, 1 - min(1, abs(v.co.x) / .29) ** 2)) ** .7
                    q.co = Matrix.Rotation(rad(80 * k), 3, "X") @ v.co
                put(la, c, (0, 6 * -s, 0))
                parts.append(la)
                br = sweep("Eyebrow", catmull([(s * (.13 + .52 * t), -1.02 + .30 * t * t, .36 + .10 * sin(pi * min(1, t * .85 + .1)) - .02 * t) for t in [i / 6 for i in range(7)]], 4),
                           lambda t: .018 + .040 * sin(pi * (t * .8 + .12)), 8, M["hair"], 1, section=[(cos(2 * pi * i / 8) * .55, sin(2 * pi * i / 8) * 1.0) for i in range(8)])
                parts.append(br)
    for s in (1, -1):                                                      # ears
        ear = lathe("Ear", [(.10, -.10), (.20, -.04), (.285, .05), (.30, .115), (.265, .135), (.215, .09), (.16, .045), (.07, .035)], 28, M["skin"], 2)
        ear.scale = (.82, 1.08, 1)
        for v in ear.data.vertices:                                        # tragus side pulled in, lobe narrower
            if v.co.y < 0:
                v.co.x *= 1 + .45 * v.co.y
            v.co.x += .05 * v.co.y * 1.5
        tag(ear, "paint", lambda p: (.55 if p.z > .03 else .3, 0, 0))
        ear.rotation_mode = "QUATERNION"
        z = V((s * .86, -.50, .06)).normalized()
        yv = V((0, .12, 1)); yv = (yv - z * yv.dot(z)).normalized()
        ear.rotation_quaternion = Matrix((yv.cross(z), yv, z)).transposed().to_quaternion()
        ear.location = (s * .985, .06, -.12)
        parts.append(ear)
    return parts


def hair(M):
    """Locks: tapered curves that start under the cap and follow the skull."""
    R = random.Random(5)
    P = []

    def lock(a, z0, L, w, sweep_, out=1.02, curl=.12, front=False):
        pts = []
        for i in range(9):
            t = i / 8
            z = z0 - L * t
            aa = a + sweep_ * t * t
            c = math.sqrt(max(.03, 1 - min(.97, z * z)))
            low = max(0, -z)
            rr = (c * (1 - .16 * low) + (.045 if front else .05)) * out + curl * t ** 3
            pts.append((rr * cos(aa) * 1.0, rr * sin(aa) * .99, z))
        P.append(sweep("Lock", catmull(pts, 2), lambda t: w * (1 - t ** 2.2) ** .8 * (.75 + .5 * sin(pi * min(1, t * 1.3))) + .003, 8, M["hair"], 1,
                       section=[(cos(2 * pi * i / 8) * .42, sin(2 * pi * i / 8)) for i in range(8)], up=(cos(a), sin(a), 0)))
    for i in range(13):                                                    # fringe swept to one side
        t = i / 12
        a = rad(-90 + lerp(-52, 56, t) + R.uniform(-2, 2))
        lock(a, .62, lerp(.24, .40, abs(t - .35) * 1.5) + R.uniform(-.03, .05), R.uniform(.085, .12), rad(R.uniform(10, 20) * (1 if t > .3 else -1)), front=True, curl=.05)
    for s in (1, -1):                                                      # sideburns
        for i in range(4):
            lock(rad(-90 + s * (60 + i * 6)), .45, .72 + R.uniform(-.1, .14), .075, rad(s * R.uniform(-5, 4)), 1.02, .03)
    for r, z0, L in ((0, .3, .95), (1, .15, 1.0)):                          # nape
        for i in range(17):
            a = rad(lerp(16, 164, i / 16) + R.uniform(-3, 3))
            lock(a, z0, L + R.uniform(-.14, .16), R.uniform(.11, .15), rad(R.uniform(-8, 8)), 1.0 + .03 * r, R.uniform(.05, .2))
    return P


def cap(M):
    P = []
    n, seg = 72, 6
    bm = bmesh.new()
    prof = [(1.075, .30), (1.085, .36), (1.09, .50), (1.05, .72), (.93, .93), (.72, 1.09), (.42, 1.19), (.12, 1.225)]
    rows = interp_rows(prof, 4)
    g = []
    for r, z in rows:
        row = []
        for j in range(n):
            a = 2 * pi * j / n
            d = abs(((a / (2 * pi) * seg + .5) % 1) - .5) / seg * 2 * pi * r   # distance to nearest panel seam
            q = r * (1 - .022 * math.exp(-(d / .018) ** 2)) + .012 * math.exp(-((d - .05) / .03) ** 2)
            row.append(bm.verts.new((q * cos(a), q * sin(a), z)))
        g.append(row)
    skin(bm, g, (False, True))
    c = new_obj("Cap", bm, M["cap"], 1)
    solidify(c, .045, -1)
    P.append(c)
    P.append(sweep("Cap band", [(1.08 * cos(2 * pi * i / 72), 1.08 * sin(2 * pi * i / 72), .31) for i in range(72)], .026, 8, M["cap"], 1, closed=True))
    P.append(put(lathe("Button", [(.09, 0), (.095, .03), (.07, .06), (.02, .075)], 24, M["cap"]), (0, 0, 1.22)))
    bm = bmesh.new()                                                       # brim
    g = []
    for i in range(9):
        t = i / 8
        row = []
        for j in range(33):
            b = rad(-78 + 156 * j / 32)
            x0, y0 = 1.06 * sin(b), -1.06 * cos(b)
            ext = .66 * max(0, cos(b * .5 * pi / rad(78.01))) ** .75
            x, y = x0 * (1 + .10 * t), y0 - ext * t
            z = .325 - .10 * t - .20 * (x / 1.06) ** 2 * (.35 + .65 * t) + .03
            row.append(bm.verts.new((x, y, z)))
        g.append(row)
    for p, q in zip(g, g[1:]):
        for j in range(32):
            bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
    b = solidify(new_obj("Brim", bm, M["cap"], 1), .045, 0)
    P.append(b)
    st = []
    for k in (.80, .60, .40):                                              # stitched rows on the brim
        for j in range(44):
            b = rad(-57 + 114 * j / 43)
            ext = .66 * max(0, cos(b * .5 * pi / rad(78))) ** .75
            x, y = 1.06 * sin(b) * (1 + .1 * k), -1.06 * cos(b) - ext * k
            z = .325 - .10 * k - .20 * (x / 1.06) ** 2 * (.35 + .65 * k) + .03 + .027
            st.append((V((x, y, z)), b))
    P.append(stitches(M, st, "brim"))
    seam = []
    for s in range(seg):
        for o in (-.055, .055):
            for r, z in interp_rows(prof[1:-1], 5):
                a = 2 * pi * s / seg + o / r
                seam.append((V((1.012 * r * cos(a), 1.012 * r * sin(a), z)), None))
    P.append(dashes(M, seam))
    logo = pixel_badge(M)
    put(logo, (0, -1.045, .70), (72, 0, 0), .30)
    P.append(logo)
    e = D.objects.new("Cap", None); C.collection.objects.link(e)
    for o in P:
        o.parent = e
    e.rotation_euler = (rad(-9), 0, rad(9))
    return [e] + P


def stitches(M, pts, nm):
    bm = bmesh.new()
    for p, b in pts:
        q = bmesh.ops.create_cube(bm, size=1)["verts"]
        bmesh.ops.scale(bm, vec=(.026, .009, .008), verts=q)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(b * .8, 3, "Z"), verts=q)
        bmesh.ops.translate(bm, vec=p, verts=q)
    return new_obj("Stitches " + nm, bm, M["stitch"])


def dashes(M, pts, r=.006, step=1):
    """Join successive points two by two into little thread segments."""
    bm = bmesh.new()
    for i in range(0, len(pts) - 1, 2):
        a, b = V(pts[i][0]), V(pts[i + 1][0])
        if (a - b).length > .16:
            continue
        c, d = (a + b) / 2, (b - a)
        q = bmesh.ops.create_cube(bm, size=1)["verts"]
        bmesh.ops.scale(bm, vec=(r * 1.5, r * 1.5, d.length * .75), verts=q)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=d.to_track_quat("Z", "Y").to_matrix(), verts=q)
        bmesh.ops.translate(bm, vec=c, verts=q)
    return new_obj("Stitches", bm, M["stitch"])


def pixel_badge(M):
    """Embroidered play-button patch."""
    c = lathe("Badge", [(.5, 0), (.52, .03), (.5, .06), (.44, .065)], 32, M["scarf"])
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, .07)) for x, y in ((-.14, -.24), (.28, 0), (-.14, .24))])
    bmesh.ops.bevel(bm, geom=bm.verts[:], offset=.05, segments=3, affect="VERTICES")
    t = solidify(new_obj("Play", bm, M["jacket"], smooth=False), .05, 1)
    return join([bake_mod(c), bake_mod(t)], "Badge")


def bake_mod(o):
    activate(o)
    bpy.ops.object.convert(target="MESH")
    return o


def glasses(M):
    P = []
    for s in (1, -1):
        ring = [(s * .40 + .335 * cos(2 * pi * i / 40), -1.115 + .05 * abs(cos(2 * pi * i / 40)) * (1 if s * cos(2 * pi * i / 40) > 0 else 0), -.07 + .325 * sin(2 * pi * i / 40)) for i in range(40)]
        P.append(sweep("Rim", ring, .019, 8, M["gold"], 1, closed=True))
        l = put(lathe("Lens", [(.0, .0), (.17, -.006), (.325, -.03)], 40, M["lens"], 1, caps=(False, False)), (s * .40, -1.125, -.07), (90, 0, 0))
        P.append(l)
        P.append(sweep("Temple", catmull([(s * .735, -1.05, -.02), (s * .86, -.96, .0), (s * .985, -.55, .02), (s * 1.0, -.2, .05), (s * .985, .03, .03)], 5), .016, 8, M["gold"]))
    P.append(sweep("Nose bridge", catmull([(-.075, -1.12, -.04), (-.03, -1.165, .03), (.03, -1.165, .03), (.075, -1.12, -.04)], 5), .017, 8, M["gold"]))
    return P


# ---------------------------------------------------------------- body
def mouth_line(M):
    """Smile curve dropped onto the face with a ray from the front, so it never floats in profile."""
    head_ = max((o for o in D.objects if o.name.split(".")[0] == "Head"), key=lambda o: o.name)
    out = []
    for x in np.linspace(-.17, .17, 13):
        z = -.550 + 1.0 * x * x
        hit, loc, *_ = head_.ray_cast((x, -3, z), (0, 1, 0))
        out.append((x, loc.y - .002, z))
    return out


def hand(M, curl=(18, 22, 16), spread=6, thumb=35):
    """Palm + four fingers copied from one, thumb; fused with a voxel remesh. Local: wrist at 0, fingers to -Z, palm faces +Y, thumb on -X (arm() mirrors X for the right).
    At rest the wrist turns +75 deg (left) / -75 (right): palm to the thigh, thumb forward."""
    tip = lambda t: math.sqrt(max(.06, 1 - max(0, (t - .82) / .18) ** 2))   # rounded fingertips
    P = [sweep("h", [(0, 0, .06), (0, 0, -.02), (.004, .0, -.10), (.0, 0, -.20), (0, .0, -.265)], [.078, .085, .118, .125, .10], 14, None, 1,
               section=[(cos(2 * pi * i / 14) * .50, sin(2 * pi * i / 14)) for i in range(14)])]
    for i, L in enumerate((.92, 1.02, .96, .78)):
        x = (i - 1.5) * .061
        a = rad((i - 1.5) * spread)
        p, d, bend = V((x, 0, -.245)), 0, 0
        pts = [p.copy()]
        for k, seg in enumerate((.075, .062, .052)):
            bend += rad(curl[k])
            p = p + V((sin(a), sin(bend), -cos(bend))) * seg * L
            pts.append(p.copy())
        P.append(sweep("f", catmull(pts, 6), lambda t: .0335 * (1 - .15 * t) * tip(t), 12, None, 1))
    t0 = V((-.085, .01, -.075))
    b = rad(thumb)
    pts = [t0, t0 + V((-.06 * sin(b) - .02, .03, -.055)), t0 + V((-.115 * sin(b) - .03, .05, -.115)), t0 + V((-.12 * sin(b) - .03, .065, -.165))]
    P.append(sweep("t", catmull(pts, 6), lambda t: .044 * (1 - .2 * t) * tip(t), 12, None, 1))
    for o in P:
        bake_mod(o)
    h = join(P, "Hand")
    r = h.modifiers.new("Remesh", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", .009, True
    sm = h.modifiers.new("Smooth", "CORRECTIVE_SMOOTH"); sm.factor, sm.iterations, sm.use_only_smooth = .5, 6, True
    bake_mod(h)
    setmat(h, M["skin"])
    return tag(h, "paint", lambda p: (.38 * smoothstep(-.33, -.44, p.z) + .12, 0, 0))


def shoe(M):
    """Lofted along Y; local origin = ankle on the floor, toe to -Y."""
    P = []
    secs = [(.30, .15, .10, .36), (.24, .205, .10, .40), (.10, .215, .10, .42), (-.06, .215, .10, .395), (-.20, .235, .10, .33), (-.36, .262, .10, .30), (-.50, .245, .10, .275), (-.60, .17, .11, .235), (-.645, .06, .13, .19)]

    def shell(name, m, f, sub=2, n=20, ymax=9):
        bm = bmesh.new()
        rings = []
        for y, w, z0, z1 in interp_rows(secs, 4 if ymax < 9 else 2):
            if y > ymax:
                continue
            rings.append([bm.verts.new(f(y, w, z0, z1, 2 * pi * i / n)) for i in range(n)])
        skin(bm, rings)
        return new_obj(name, bm, m, sub)
    up = shell("Shoe upper", M["shoe"], lambda y, w, z0, z1, a: (w * cos(a) * (1 - .22 * max(0, sin(a))), y, z0 + (z1 - z0) * (.5 + .5 * sin(a))))
    P.append(up)
    P.append(shell("Shoe sole", M["rubber"], lambda y, w, z0, z1, a: ((w + .028) * math.copysign(abs(cos(a)) ** .45, cos(a)), y * 1.045, .075 + .062 * math.copysign(abs(sin(a)) ** .45, sin(a)) + (.02 if y < -.5 else 0))))
    P.append(shell("Shoe outsole", M["sole"], lambda y, w, z0, z1, a: ((w + .022) * math.copysign(abs(cos(a)) ** .4, cos(a)), y * 1.035, .018 + .018 * math.copysign(abs(sin(a)) ** .4, sin(a)))))
    toe = shell("Toe cap", M["shoe2"], lambda y, w, z0, z1, a: ((w + .012) * cos(a) * (1 - .22 * max(0, sin(a))), y * 1.012, z0 + (z1 + .012 - z0) * (.5 + .5 * sin(a))), ymax=-.38)
    P.append(toe)
    P.append(put(loft("Collar", [(0, .06, .30, .165, .20), (0, .06, .42, .160, .19), (0, .065, .50, .172, .20), (0, .065, .52, .165, .19)], M["shoe2"], 24, 2, thick=.035)))
    tng = sweep("Tongue", catmull([(0, -.30, .33), (0, -.18, .42), (0, -.10, .50), (0, -.12, .60)], 4), .11, 8, M["shoe2"], 1, section=[(cos(2 * pi * i / 8) * .22, sin(2 * pi * i / 8)) for i in range(8)], up=(0, -.6, .8))
    P.append(tng)
    for i in range(4):                                     # laces
        y, z, w = -.34 + i * .062, .345 + i * .040, .125 - i * .006
        for s in ((1, -1) if i < 3 else (1,)):
            P.append(sweep("Lace", catmull([(-w * s, y, z - .045), (-w * .5 * s, y + .008, z + .012), (w * .5 * s, y + .045 * (i < 3), z + .03), (w * s, y + .06 * (i < 3), z - .01)], 4), .016, 8, M["lace"]))
    for s in (1, -1):                                      # bow
        P.append(sweep("Bow", catmull([(0, -.165, .50), (s * .08, -.20, .555), (s * .165, -.20, .52), (s * .13, -.20, .465), (0, -.17, .495)], 5), .016, 8, M["lace"]))
        P.append(sweep("Bow end", catmull([(0, -.17, .50), (s * .05, -.225, .46), (s * .09, -.25, .39)], 4), .014, 8, M["lace"]))
    P.append(put(lathe("Knot", [(.02, -.03), (.034, 0), (.02, .03)], 12, M["lace"], 2), (0, -.175, .505), (0, 90, 0)))
    for s in (1, -1):                                      # side stripe
        P.append(sweep("Stripe", catmull([(s * .222, .12, .17), (s * .215, .0, .24), (s * .175, -.10, .33)], 4), .03, 8, M["shoe2"], 1, section=[(cos(2 * pi * i / 8) * .35, sin(2 * pi * i / 8)) for i in range(8)], up=(s, 0, 0)))
    return P


def body(M):
    P = []
    A = P.append
    paint = lambda k: (lambda p: (k, 0, 0))
    A(tag(loft("Neck", [(0, .04, 2.55, .30, .24), (0, .03, 2.8, .235, .21), (0, .0, 3.02, .225, .21), (0, -.02, 3.25, .26, .25)], M["skin"], 28, 3), "paint", paint(.12)))
    tee = loft("Tee", [(0, 0, 1.52, .50, .37), (0, -.01, 1.62, .515, .385), (0, -.02, 1.85, .50, .385), (0, -.01, 2.15, .485, .355), (0, .0, 2.42, .47, .325), (0, .01, 2.62, .39, .28), (0, .02, 2.72, .29, .245), (0, .02, 2.76, .262, .235)], M["tee"], 56, 6, thick=.02)
    A(folds(tee, .016, (2.2, 2.2, 5), 3))
    print_ = put(pixel_badge(M), (-.075, -.405, 2.12), (88, 0, 0), .32)
    A(print_)
    # --- jacket: open shell, then folds, hem, collar, pocket, zip
    JR = [(0, .0, 1.50, .565, .445), (0, .0, 1.60, .595, .465), (0, .0, 1.85, .585, .455), (0, .01, 2.15, .555, .42), (0, .015, 2.40, .545, .385), (0, .02, 2.58, .49, .345), (0, .03, 2.70, .37, .295), (0, .03, 2.76, .32, .275)]
    j = loft("Jacket", JR, M["jacket"], 64, 6, arc=(42, 30), thick=.045)
    A(folds(j, .028, (1.7, 1.7, 5), 8, lambda c: smoothstep(1.55, 1.75, c.z)))
    hem = loft("Hem", [(0, 0, 1.42, .575, .452), (0, 0, 1.45, .60, .475), (0, 0, 1.58, .612, .482), (0, 0, 1.61, .585, .458)], M["rib"], 96, 3, arc=(42, 41), thick=.035)
    for v in hem.data.vertices:                            # ribbing
        a = math.atan2(v.co.y, v.co.x)
        v.co.x *= 1 + .010 * math.copysign(1, sin(a * 48)); v.co.y *= 1 + .010 * math.copysign(1, sin(a * 48))
    A(hem)
    A(loft("Jacket collar", [(0, .03, 2.70, .345, .285), (0, .03, 2.80, .345, .295), (0, .03, 2.90, .385, .335), (0, .03, 2.86, .415, .365), (0, .03, 2.74, .425, .36)], M["rib"], 56, 4, arc=(30, 44), thick=.03))
    rows = interp_rows(JR, 6)
    for s in (1, -1):                                      # zip tape + teeth follow the opening edge
        pts = []
        for i, r in enumerate(rows):
            op = rad(lerp(42, 30, i / (len(rows) - 1)))
            a = -pi / 2 + s * op
            pts.append(V((r[0] + (r[3] + .025) * cos(a), r[1] + (r[4] + .035) * sin(a), r[2])))
        A(sweep("Zip tape", pts, .022, 8, M["rib"]))
        bm = bmesh.new()
        dense = catmull(pts, 3)
        for a, b in list(zip(dense, dense[1:])):
            q = bmesh.ops.create_cube(bm, size=1)["verts"]
            bmesh.ops.scale(bm, vec=(.026, .03, .008), verts=q)
            bmesh.ops.translate(bm, vec=(a + b) / 2 + V((-s * .022, -.008, 0)), verts=q)
        A(new_obj("Zip teeth", bm, M["metal"], smooth=False))
        # welt pocket with flap
        pk = rbox_("Pocket", (.27, .05, .27), .05, M["jacket"]); put(pk, (s * .435, -.335, 1.80), (4, 0, s * 42)); A(pk)
        fl = rbox_("Flap", (.29, .055, .10), .035, M["jacket"]); put(fl, (s * .443, -.352, 1.915), (-4, 0, s * 42)); A(fl)
        bt = lathe("Snap", [(.03, 0), (.032, .012), (.02, .018)], 16, M["gold"]); put(bt, (s * .462, -.383, 1.90), (86, 0, s * 42)); A(bt)
        A(dashes(M, [((s * .435 + (x * cos(s * rad(42))) + .034 * s * sin(rad(42)), -.335 + (x * s * sin(rad(42)) * 1) - .034 * cos(rad(42)), 1.70 + (.0 if abs(x) < .1 else .02)), 0) for x in np.linspace(-.105, .105, 14)], .005))
    # --- shorts
    A(folds(loft("Shorts hip", [(0, 0, 1.02, .30, .24), (0, 0, 1.12, .47, .345), (0, 0, 1.30, .515, .375), (0, 0, 1.50, .50, .37), (0, 0, 1.60, .48, .36)], M["shorts"], 48, 4), .012, (2, 2, 4), 5))
    for s in (1, -1):
        A(folds(loft("Shorts leg", [(s * .27, -.02, .74, .245, .255), (s * .268, -.02, .84, .25, .26), (s * .262, -.01, 1.0, .25, .265), (s * .25, 0, 1.18, .245, .275), (s * .22, 0, 1.34, .24, .28)], M["shorts"], 40, 5, thick=.03), .020, (2, 2, 6), 11 + s))
        A(folds(loft("Cuff", [(s * .27, -.02, .72, .262, .272), (s * .27, -.02, .735, .285, .295), (s * .27, -.02, .82, .29, .30), (s * .27, -.02, .855, .27, .28)], M["shorts"], 40, 4, thick=.02), .008, (3, 3, 3), 2))
        A(tag(loft("Leg", [(s * .275, .0, .42, .125, .13), (s * .275, .01, .55, .14, .155), (s * .272, .0, .70, .15, .158), (s * .27, -.03, .82, .165, .17), (s * .265, -.01, 1.0, .18, .185)], M["skin"], 28, 4), "paint", lambda p: (.30 * g3(p, (p.x, -.2, .80), (1, .2, .1)) + .1, 0, 0)))
        so = loft("Sock", [(s * .275, .01, .36, .128, .14), (s * .275, .01, .48, .135, .145), (s * .275, .01, .60, .152, .165), (s * .275, .01, .64, .156, .168)], M["tee"], 32, 5, thick=.02)
        A(so)
        for z in (.565, .605):
            A(sweep("Sock band", [(s * .275 + .168 * cos(2 * pi * i / 32), .01 + .180 * sin(2 * pi * i / 32), z) for i in range(32)], .013, 6, M["cap"], 1, closed=True))
        sh = shoe(M)
        e = D.objects.new("Shoe", None); C.collection.objects.link(e)
        for o in sh:
            o.parent = e
        e.location, e.rotation_euler, e.scale = (s * .285, .0, 0), (0, 0, s * rad(11)), (1.05, 1.05, 1.0)
        P.append(e); P.extend(sh)
    return P


def rbox_(name, size, r, m, seg=3):
    bm = cube_bm(size)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(size) * .45), segments=seg, affect="EDGES", profile=.5)
    return new_obj(name, bm, m, 1)


def arm(M, s, pose):
    """Shoulder -> elbow -> wrist hierarchy of empties, so the arm can be animated without weights."""
    sh = D.objects.new(f"Shoulder {'L' if s > 0 else 'R'}", None)
    el = D.objects.new(f"Elbow {'L' if s > 0 else 'R'}", None)
    wr = D.objects.new(f"Wrist {'L' if s > 0 else 'R'}", None)
    for e in (sh, el, wr):
        C.collection.objects.link(e)
        e.empty_display_size = .15
    el.parent, wr.parent = sh, el
    L1, L2 = .56, .50
    up = loft("Sleeve upper", [(0, 0, -L1 - .06, .10, .10), (0, 0, -L1, .155, .155), (0, 0, -.40, .168, .168), (0, 0, -.20, .178, .180), (0, 0, -.02, .185, .19), (0, 0, .08, .155, .165), (0, 0, .14, .05, .06)], M["jacket"], 32, 5)
    folds(up, .024, (2.4, 2.4, 6), 20 + s)
    lo = loft("Sleeve lower", [(0, 0, -L2 + .03, .125, .125), (0, 0, -L2 + .10, .150, .150), (0, 0, -.22, .150, .150), (0, 0, 0, .160, .160), (0, 0, .07, .13, .13), (0, 0, .11, .05, .05)], M["jacket"], 32, 5)
    folds(lo, .024, (2.4, 2.4, 6), 30 + s)
    cu = loft("Rib cuff", [(0, 0, -L2 - .05, .098, .098), (0, 0, -L2 - .04, .118, .118), (0, 0, -L2 + .06, .128, .128), (0, 0, -L2 + .08, .112, .112)], M["rib"], 60, 3, thick=.02)
    for v in cu.data.vertices:
        a = math.atan2(v.co.y, v.co.x); k = 1 + .025 * math.copysign(1, sin(a * 30)); v.co.x *= k; v.co.y *= k
    h = hand(M, **pose.get("hand", {}))
    h.scale = (1.12 * s, 1.12, 1.12)
    up.parent, lo.parent, cu.parent, h.parent = sh, el, el, wr
    el.location, wr.location = (0, 0, -L1), (0, 0, -L2 - .05)
    sh.location = (s * .515, .01, 2.48)
    for e, k in ((sh, "sh"), (el, "el"), (wr, "wr")):
        e.rotation_euler = [rad(a) for a in pose[k]]
    band = []
    if s > 0:
        for i, m in enumerate(("cap", "scarf")):
            b = sweep("Bracelet", [(.098 * cos(2 * pi * q / 28), .088 * sin(2 * pi * q / 28), -.005 - i * .034) for q in range(28)], .014, 8, M[m], 1, closed=True)
            b.parent, b.rotation_euler = wr, (rad(4), rad(5 - 9 * i), 0)
            band.append(b)
    return [sh, el, wr, up, lo, cu, h] + band


def scarf(M):
    P = []
    for k, (z, r, w, sd) in enumerate(((2.83, .40, .115, 1), (2.96, .355, .11, 7), (2.90, .44, .095, 13))):
        pts = [((r + .02 * sin(3 * a + sd)) * cos(a), .0 + (r * .92 + .02 * sin(2 * a + sd)) * sin(a), z + .035 * sin(2 * a + sd) - .055 * sin(a + pi) * -1 * .9) for a in [2 * pi * i / 48 for i in range(48)]]
        o = sweep("Scarf", pts, w, 20, M["scarf"], 1, closed=True, section=[(cos(2 * pi * i / 20) * .72, sin(2 * pi * i / 20)) for i in range(20)])
        P.append(folds(o, .022, (3, 3, 9), sd))
    tail = sweep("Scarf tail", catmull([(.17, -.40, 2.86), (.20, -.49, 2.70), (.215, -.50, 2.45), (.225, -.505, 2.2), (.24, -.52, 2.02)], 8), lambda t: .115 + .03 * t, 16, M["scarf"], 1,
                 section=[(cos(2 * pi * i / 16) * .24, sin(2 * pi * i / 16)) for i in range(16)], up=(0, -1, 0))
    P.append(folds(tail, .016, (5, 3, 2.5), 4))
    for i in range(9):
        x = .24 - .125 + .25 * i / 8
        P.append(sweep("Fringe", catmull([(x, -.52, 2.03), (x + .008 * sin(i * 2), -.528, 1.97), (x + .014 * sin(i * 3), -.522, 1.91)], 3), .013, 6, M["scarf"]))
    return P


def bag(M):
    P = []
    A = P.append
    y0 = .70
    b = rbox_("Bag body", (.92, .50, 1.12), .17, M["bag"], 5); put(b, (0, y0, 2.08), (-4, 0, 0)); A(b)
    A(put(rbox_("Bag base", (.90, .52, .24), .10, M["bag2"], 4), (0, y0 + .035, 1.60), (-4, 0, 0)))
    A(put(rbox_("Bag lid", (.97, .58, .30), .13, M["bag2"], 5), (0, y0 - .015, 2.60), (-6, 0, 0)))
    A(put(rbox_("Bag lid lip", (.88, .10, .42), .045, M["bag2"], 4), (0, y0 + .285, 2.44), (4, 0, 0)))
    A(put(rbox_("Front pocket", (.62, .20, .44), .09, M["bag"], 5), (0, y0 + .30, 1.86), (-4, 0, 0)))
    A(put(rbox_("Pocket lid", (.65, .22, .15), .06, M["bag2"], 4), (0, y0 + .30, 2.05), (-4, 0, 0)))
    for s in (1, -1):
        A(put(rbox_("Side pocket", (.20, .34, .40), .085, M["bag"], 5), (s * .50, y0 + .02, 1.80), (-4, 0, 0)))
        A(put(rbox_("Side pocket lid", (.215, .36, .12), .05, M["bag2"], 4), (s * .505, y0 + .02, 1.98), (-4, 0, 0)))
        A(put(rbox_("Lid strap", (.085, .03, .62), .013, M["strap"]), (s * .27, y0 + .355, 2.30), (3, 0, 0)))
        A(put(buckle(M), (s * .27, y0 + .385, 2.16), (93, 0, 0), .10))
        # shoulder strap hugs jacket: over the shoulder, down the chest, under the arm
        st = catmull([(s * .30, y0 - .27, 2.55), (s * .33, .26, 2.75), (s * .345, .05, 2.80), (s * .37, -.20, 2.69), (s * .405, -.375, 2.42), (s * .465, -.43, 2.12), (s * .56, -.35, 1.90), (s * .655, -.08, 1.78), (s * .60, .30, 1.72), (s * .42, y0 - .22, 1.70)], 7)
        A(sweep("Shoulder strap", st, .072, 12, M["strap"], 1, section=[(cos(2 * pi * i / 12) * .36, sin(2 * pi * i / 12)) for i in range(12)], up=(0, 0, 1)))
        A(put(buckle(M), (s * .43, -.435, 2.28), (82, 0, s * -10), .095))
    A(sweep("Handle", catmull([(-.13, y0 - .16, 2.72), (-.12, y0 - .17, 2.84), (0, y0 - .17, 2.89), (.12, y0 - .17, 2.84), (.13, y0 - .16, 2.72)], 5), .03, 10, M["strap"]))
    # rolled mat on top-back + badges + tag
    A(put(lathe("Rolled mat", [(.03, -.46), (.10, -.47), (.135, -.45), (.14, -.40), (.14, .40), (.135, .45), (.10, .47), (.03, .46)], 28, M["jacket"], 1), (0, y0 + .05, 1.36), (0, 90, 0)))
    for s in (1, -1):
        A(put(lathe("Mat strap", [(.150, -.035), (.155, -.03), (.155, .03), (.150, .035)], 28, M["strap"], 0, caps=(False, False)), (s * .25, y0 + .05, 1.36), (0, 90, 0)))
    A(put(pixel_badge(M), (-.41, -.425, 2.42), (74, 0, -6), .13))
    A(sweep("Tag cord", [(.56 + .03 * sin(t), y0 + .22, 2.40 - .02 * t + .03 * cos(t)) for t in np.linspace(0, 6, 20)], .007, 6, M["gold"]))
    A(put(rbox_("Tag", (.13, .018, .22), .008, M["scarf"]), (.565, y0 + .235, 2.16), (0, 8, 25)))
    return P


def buckle(M):
    bm = cube_bm((1.7, 1.2, .22))
    f = faces_by(bm, lambda c, n: abs(n.z) > .9)
    for q in f:
        inset(bm, [q], .26)
    bmesh.ops.bridge_loops(bm, edges=[e for q in bm.faces if abs(q.normal.z) > .9 and max(abs(v.co.x) for v in q.verts) < .7 for e in q.edges])
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if abs(q.normal.z) > .9 and max(abs(v.co.x) for v in q.verts) < .7 and len(q.verts) == 4 and q.calc_area() > .5], context="FACES_ONLY")
    o = new_obj("Buckle", bm, M["gold"], smooth=False)
    b = o.modifiers.new("Bevel", "BEVEL"); b.width, b.segments = .05, 2
    return o


POSES = {
    "idle": dict(L=dict(sh=(-6, -11, 0), el=(-24, 0, 0), wr=(0, 0, 75)), R=dict(sh=(-4, 11, 0), el=(-20, 0, 0), wr=(0, 0, -75))),
    # right arm waves, left thumb holds the bag strap
    "wave": dict(L=dict(sh=(-6, -12, 0), el=(-26, 0, 0), wr=(0, 0, 75)),
                 R=dict(sh=(-12, 78, 0), el=(0, 88, 0), wr=(0, 8, 180), hand=dict(curl=(4, 5, 5), spread=10, thumb=60))),
}


def build(pose="wave"):
    """Whole character under one root. Returns dict of controls."""
    M = materials()
    root = D.objects.new("Root", None); C.collection.objects.link(root)
    hd = D.objects.new("Head ctrl", None); C.collection.objects.link(hd)
    chest = D.objects.new("Chest ctrl", None); C.collection.objects.link(chest)
    H = head(M) + hair(M) + cap(M) + glasses(M)
    H.append(sweep("Mouth line", mouth_line(M), lambda t: .004 + .007 * sin(pi * t), 6, M["mouth"], 1))
    for o in H:
        if o.parent is None:
            o.parent = hd
    hd.location, hd.parent = HC, chest
    p = POSES[pose]
    L, R = arm(M, 1, p["L"]), arm(M, -1, p["R"])
    B = body(M) + scarf(M) + bag(M) + L + R
    for o in B:
        if o.parent is None:
            low = o.name.split(".")[0] in ("Shoe", "Sock", "Sock band", "Leg", "Cuff", "Shorts leg", "Shorts hip")
            o.parent = root if low else chest
    chest.parent = root
    return dict(M=M, root=root, head=hd, chest=chest, L=L, R=R, H=H, B=B)


def blink(H, frames):
    """Close in 2 frames, open in 4."""
    for o in H:
        if o.type == "MESH" and o.data.shape_keys and "blink" in o.data.shape_keys.key_blocks:
            k = o.data.shape_keys.key_blocks["blink"]
            for f in frames:
                for d, v in ((-2, 0), (0, 1), (1, 1), (5, 0)):
                    k.value = v
                    k.keyframe_insert("value", frame=f + d)


def studio(bg="#79aaa8"):
    """Seamless cyclorama + three-point light."""
    bm = bmesh.new()
    prof = [(-14, 0), (4, 0)] + [(4 + 3 * sin(t), 3 - 3 * cos(t)) for t in np.linspace(.1, pi / 2, 10)] + [(7, 16)]
    a = [bm.verts.new((-22, y, z)) for y, z in prof]
    b = [bm.verts.new((22, y, z)) for y, z in prof]
    for i in range(len(prof) - 1):
        bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    setmat(new_obj("Cyc", bm), mat("Backdrop", bg, rough=.85))
    world("#cfe0ff", .38)
    light("AREA", (-5, -6.5, 7), (0, 0, 2.8), 900, (1, .91, .80), 2.6, "Key")
    light("AREA", (6, -5, 3.5), (0, 0, 2.5), 230, (.72, .85, 1), 4, "Fill")
    light("AREA", (4, 4.5, 6.5), (0, 0, 3), 900, (1, .78, .55), 1.8, "Rim")
    light("AREA", (-4.5, 4, 5), (0, 0, 3), 420, (.6, .85, 1), 1.8, "Rim 2")


if __name__ == "__main__":
    reset()
    K = build(arg("--pose", "wave"))
    K["root"].rotation_euler.z = rad(arg("--ang", 0.))
    studio()
    if arg("--view", "full") == "turn":                                    # turntable: the root turns, lights and camera stay
        camera((0, -15, 3.1), (0, 0, 2.62), lens=78)
        cycles(20, (720, 900))
        C.scene.render.use_persistent_data = True
        C.scene.render.image_settings.file_format = "JPEG"
        C.scene.render.image_settings.quality = 95
        for f in range(1, 121):
            C.scene.render.filepath = os.path.join(arg("--out", RENDERS), f"turn_{f:04d}.jpg")
            if not os.path.exists(C.scene.render.filepath):
                K["root"].rotation_euler.z = 2 * pi * (f - 1) / 120
                bpy.ops.render.render(write_still=True)
                print("FRAME", f, flush=True)
    elif arg("--view", "full") == "face":
        camera((1.2, -9, 4.3), (0, 0, 3.95), lens=95, dof=(0, -1, 4), fstop=.6)
        cycles(128, (1080, 1080))
        render("character_face")
    else:
        if arg("--view", "full") == "clay":
            c = mat("Clay", "#b9b2a8", rough=.5)
            for o in D.objects:
                if o.type == "MESH" and o.name != "Cyc" and o.data.materials:
                    setmat(o, c)
        camera((0, -15, 3.1), (0, 0, 2.62), lens=78)
        cycles(128, (1080, 1350))
        render("character_" + arg("--view", "full"))
