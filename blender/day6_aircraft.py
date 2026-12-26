"""Day 6: hard-surface aircraft (nose = -Y) flown by the kid from character.py.   --view hero|top|front"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character as K
from character import *

# y, half width, bottom z, top z  -- what a side + top blueprint gives you
FUS = [(-1.95, .60, -.58, .58), (-1.5, .665, -.65, .655), (-.8, .69, -.69, .70), (0, .68, -.70, .74), (.8, .60, -.60, .75), (1.6, .45, -.38, .68), (2.4, .28, -.12, .56), (3.05, .13, .08, .46), (3.35, .04, .20, .38)]
POW = 2.3


def fus_at(y):
    rows = interp_rows(FUS, 12)
    for a, b in zip(rows, rows[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a, b)]
    return rows[0] if y < rows[0][0] else rows[-1]


def top(x, y):
    _, w, z0, z1 = fus_at(y)
    return (z0 + z1) / 2 + (z1 - z0) / 2 * max(0, 1 - abs(x / w) ** POW) ** (1 / POW)


def paint_mats():
    P = {}

    def paint(k, c, c2):
        P[k] = D.materials.new(k)
        n = N(P[k])
        v = n.coord()
        dirt = n.ramp(n.noise(v, 1.1, 6, .65), (.35, c), (.75, c2))
        edge = n.rng(n.add("NewGeometry").outputs["Pointiness"], .515, .56, 0., .55)
        col = n.add("MixRGB", Fac=edge, Color1=dirt, Color2="#f3dcc0")
        n.p(Base_Color=col, Roughness=n.rng(n.noise(v, 3, 5), .3, .7, .22, .42), Coat_Weight=.6, Coat_Roughness=.12, Normal=n.bump(n.noise(v, 5, 2), .03, .02))
    paint("orange", "#d9481c", "#e8602a")
    paint("cream", "#f2e6cf", "#fbf3e2")
    paint("teal", "#1b5c66", "#256f7a")
    for k, c, r, m in (("dark", "#1a1c20", .5, 0.), ("steel", "#b9bdc2", .28, 1.), ("brass", "#c8963f", .3, 1.), ("leather", "#5b3018", .55, 0.), ("tyre", "#1b1b1c", .8, 0.), ("blade", "#2a2622", .35, 0.)):
        P[k] = D.materials.new("a_" + k)
        n = N(P[k]); n.p(Base_Color=c, Metallic=m)
        n.smudge(max(.1, r - .1), min(1, r + .15), 3)
    P["glass"] = D.materials.new("a_glass")
    N(P["glass"]).p(Transmission_Weight=1., Roughness=.0, IOR=1.08, Base_Color="#e9fbff")
    return P


def slots(o, ms):
    o.data.materials.clear()
    for m in ms:
        o.data.materials.append(m)
    return o


def foil(t, thick):
    """Closed airfoil outline, t in 0..1 -> (chord 0..1, height). Trailing edge -> top -> nose -> bottom."""
    a = 2 * pi * t
    c = .5 + .5 * cos(a)
    h = 5 * thick * (.2969 * math.sqrt(max(c, 0)) - .126 * c - .3516 * c * c + .2843 * c ** 3 - .1015 * c ** 4)
    return c, (h * 1.15 if sin(a) >= 0 else -h * .75) + .02 * sin(pi * c)


def wing(name, span, m, tip, thick=.14, cut=None, hinge=.74, n=36, tipmat=.86, up=(0, 0, 1)):
    """span(u) -> (origin of leading edge, chord). cut=(u0,u1): opening for a control surface, returned separately."""
    us = sorted(set([i / 22 for i in range(23)] + [.965, .985, .995] + ([cut[0], cut[0] + 1e-3, cut[1], cut[1] + 1e-3] if cut else [])))

    def sec(u, a, b, k=1.):
        o, ch = span(u)
        rnd = math.sqrt(max(.0004, 1 - max(0, (u - .90) / .1) ** 2.2))          # rounded tip
        out = []
        for i in range(n):
            c, h = foil(i / n, thick * k)
            c = a + (min(c, b) - a) if a == 0 else a + (max(c, a) - a)
            out.append(o + V((0, (.5 + (c - .5) * (.35 + .65 * rnd)) * ch, 0)) + V(up) * h * ch * (.25 + .75 * rnd))
        return out
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in sec(u, 0, hinge - .012 if cut and cut[0] < u < cut[1] + 1e-4 else 1)] for u in us]
    skin(bm, rings)
    w = slots(new_obj(name, bm, m, 0), [m, tip])
    for f in w.data.polygons:                                                   # painted tip
        if min(v for v in f.vertices) // n >= sum(u < tipmat for u in us):
            f.material_index = 1
    activate(w); bpy.ops.object.shade_auto_smooth(angle=rad(35))
    if not cut:
        return w, None
    bm = bmesh.new()
    cu = [u for u in us if cut[0] < u < cut[1] + 1e-4]
    cu[0] += .003; cu[-1] -= .003
    skin(bm, [[bm.verts.new(p) for p in sec(u, hinge, 1)] for u in cu])
    a = new_obj(name + " flap", bm, tip, 0)
    o0, c0 = span(cu[0]); o1, c1 = span(cu[-1])
    p0, p1 = o0 + V((0, hinge * c0, 0)), o1 + V((0, hinge * c1, 0))
    h = D.objects.new(name + " hinge", None); C.collection.objects.link(h)
    h.rotation_mode = "QUATERNION"
    x = (p1 - p0).normalized(); y = V((0, 1, 0)); y = (y - x * y.dot(x)).normalized()
    R = Matrix((x, y, x.cross(y))).transposed().to_4x4()
    piv = D.objects.new(name + " pivot", None); C.collection.objects.link(piv)
    piv.matrix_world = Matrix.Translation(p0) @ R
    h.parent = piv; h.rotation_mode = "XYZ"                                       # rotate h.x to deflect
    a.data.transform((Matrix.Translation(p0) @ R).inverted()); a.parent = h
    activate(a); bpy.ops.object.shade_auto_smooth(angle=rad(35))
    return w, (piv, h, a)


def aircraft(M):
    P = paint_mats()
    root = D.objects.new("Aircraft", None); C.collection.objects.link(root)
    parts, ctl = [], dict(root=root)
    A = parts.append
    # ---- fuselage: one shell, cockpit cut out, livery by face material
    n = 64
    rows = interp_rows(FUS, 10)
    bm = bmesh.new()
    g = []
    for y, w, z0, z1 in rows:
        g.append([bm.verts.new((w * math.copysign(abs(cos(a)) ** (2 / POW), cos(a)), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(sin(a)) ** (2 / POW), sin(a)))) for a in [2 * pi * i / n for i in range(n)]])
    skin(bm, g, (False, True))
    CY, CA, CB = .42, .40, .60
    inside = lambda c: (c.x / CA) ** 2 + ((c.y - CY) / CB) ** 2 < 1 and c.z > .3
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if inside(f.calc_center_median())], context="FACES")
    for v in bm.verts:
        if v.is_boundary and v.co.y > -1.5:
            a = math.atan2((v.co.y - CY) / CB, v.co.x / CA)
            v.co.x, v.co.y = CA * cos(a), CY + CB * sin(a)
            v.co.z = top(v.co.x, v.co.y)
    f0 = new_obj("Fuselage", bm, P["orange"], 1)
    slots(f0, [P["orange"], P["cream"], P["teal"]])
    for f in f0.data.polygons:
        c = f.center
        belly = -.12 + .075 * c.y
        f.material_index = 1 if c.z < belly - .10 else 2 if c.z < belly else 0
    solidify(f0, .025, -1)
    A(f0)
    rim = [(CA * cos(a), CY + CB * sin(a), top(CA * cos(a), CY + CB * sin(a)) + .01) for a in [2 * pi * i / 48 for i in range(48)]]
    A(sweep("Coaming", rim, .042, 10, P["leather"], 1, closed=True))
    A(put(loft("Cockpit tub", [(0, CY, -.45, .36, .55), (0, CY, .1, .40, .60), (0, CY, .62, .42, .62)], P["dark"], 32, 3, caps=(True, False)), (0, 0, 0)))
    A(put(rbox_("Dash", (.70, .10, .28), .03, P["leather"]), (0, CY - .53, .55), (-14, 0, 0)))
    for x in (-.2, 0, .2):
        A(put(lathe("Gauge", [(.075, 0), (.08, .02), (.066, .025), (.062, .012), (.01, .012)], 24, P["brass"]), (x, CY - .475, .56), (-104, 0, 0)))
    # panel lines + rivets
    riv = []
    for y in (-1.35, -.55, 1.35, 2.05, 2.7):
        ringf = lambda y: [V((w * math.copysign(abs(cos(a)) ** (2 / POW), cos(a)), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(sin(a)) ** (2 / POW), sin(a)))) for _, w, z0, z1 in [fus_at(y)] for a in [2 * pi * i / 64 for i in range(64)]]
        ring = ringf(y)
        A(sweep("Panel line", [p * 1.0 for p in ring], .006, 6, P["dark"], 0, closed=True))
        for d in (-.045, .045):
            riv += [V((p.x * .996, p.y, p.z * .996)) for p in ringf(y + d)[::2]]
    bm = bmesh.new()
    for p in riv:
        q = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=.010)["verts"]
        bmesh.ops.translate(bm, vec=p, verts=q)
    A(new_obj("Rivets", bm, P["steel"]))
    # ---- cowl, radial engine, propeller
    A(put(lathe("Cowl", [(.60, 0), (.655, .02), (.685, .15), (.69, .35), (.655, .58), (.57, .68), (.50, .70), (.47, .66), (.49, .50), (.50, .1)], 64, P["cream"], 1, caps=(False, False)), (0, -1.90, 0), (90, 0, 0)))
    for z in (-1.98, -2.36):
        A(sweep("Cowl band", [(.694 * cos(2 * pi * i / 64), z, .694 * sin(2 * pi * i / 64)) for i in range(64)], .014, 8, P["brass"], 1, closed=True))
    A(put(lathe("Firewall", [(.5, 0), (.01, .01)], 32, P["dark"]), (0, -2.05, 0), (90, 0, 0)))
    for i in range(9):
        a = 2 * pi * i / 9
        prof = [(.02, .10)]
        for k in range(7):
            z = .14 + k * .042
            prof += [(.062, z), (.092, z + .006), (.092, z + .018), (.062, z + .024)]
        c = lathe("Cylinder", prof + [(.05, .45), (.02, .46)], 20, P["steel"], 0)
        put(c, (0, -2.28, 0), (0, math.degrees(a), 0)); A(c)
    A(put(lathe("Crankcase", [(.20, 0), (.21, .1), (.17, .22), (.09, .28), (.05, .5)], 32, P["steel"], 1), (0, -2.15, 0), (90, 0, 0)))
    for s in (1, -1):
        for k in range(3):
            y = -1.55 + .16 * k
            A(sweep("Exhaust", catmull([(s * .56, y - .16, -.34 - .05 * k), (s * .68, y - .02, -.36 - .05 * k), (s * .73, y + .16, -.38 - .05 * k)], 5), .045, 12, P["steel"], 1, caps=(False, False)))
    prop = D.objects.new("Propeller", None); C.collection.objects.link(prop)
    prop.location = (0, -2.66, 0)
    A(prop)
    sp = put(lathe("Spinner", [(.19, 0), (.20, .03), (.185, .14), (.135, .28), (.06, .38), (.012, .41)], 40, P["orange"], 1), (0, 0, 0), (90, 0, 0)); sp.parent = prop
    for i in range(3):
        bm = bmesh.new()
        rs = []
        for j in range(21):
            t = j / 20
            r = .10 + 1.02 * t
            w = (.055 + .115 * sin(pi * min(1, t * .95 + .05)) ** .7) * math.sqrt(max(.002, 1 - max(0, (t - .82) / .18) ** 2.4))
            tw = rad(62 - 44 * t)
            ring = []
            for q in range(16):
                b = 2 * pi * q / 16
                x, y = w * cos(b), (.030 - .017 * t) * sin(b) * (1 if t > .1 else 1.6)
                ring.append(bm.verts.new((x * cos(tw) - y * sin(tw), x * sin(tw) + y * cos(tw), r)))
            rs.append(ring)
        skin(bm, rs)
        b = slots(new_obj("Blade", bm, P["blade"], 1), [P["blade"], P["scarf_y"] if "scarf_y" in P else P["cream"]])
        for f in b.data.polygons:
            if f.center.z > .95:
                f.material_index = 1
        b.parent, b.location, b.rotation_euler = prop, (0, -.12, 0), (0, rad(120 * i), 0)
        parts.append(b)
    parts.append(sp)
    ctl["prop"] = prop
    # ---- wings + control surfaces
    for s in (1, -1):
        sg = lambda u, s=s: (V((s * (.50 + 3.15 * u), -1.22 + .22 * u, -.40 + .36 * u)), 1.50 - .50 * u)
        w, fl = wing("Wing", sg, P["orange"], P["cream"], .15, (.42, .82))
        A(w); parts.extend(fl); ctl["ail" + "RL"[s > 0]] = fl[1]
        hs = lambda u, s=s: (V((s * (.10 + 1.18 * u), 2.35 + .26 * u, .36 + .03 * u)), .92 - .30 * u)
        w, fl = wing("Tailplane", hs, P["orange"], P["cream"], .10, (.10, .88), .62)
        A(w); parts.extend(fl); ctl["elv" + "RL"[s > 0]] = fl[1]
        # roundel on the wing
        for k, (r, m, z) in enumerate(((.27, "cream", 0), (.20, "teal", .006), (.10, "orange", .012))):
            u = .62; o, ch = sg(u)
            A(put(lathe("Roundel", [(r, 0), (r, .008), (.01, .010)], 40, P[m]), o + V((0, ch * .37, .100 * ch + .004 + z)), (3, -6.5 * s, 0)))
        # landing gear: strut, spat, wheel
        x = s * 1.05
        A(sweep("Strut", [(s * .95, -1.0, -.40), (x, -1.12, -1.02)], .06, 12, P["cream"], 1, section=[(cos(2 * pi * i / 12) * .55, sin(2 * pi * i / 12) * 1.7) for i in range(12)], up=(1, 0, 0)))
        A(put(lathe("Wheel", [(.10, -.07), (.24, -.095), (.285, -.05), (.29, 0), (.285, .05), (.24, .095), (.10, .07)], 40, P["tyre"], 1), (x, -1.18, -1.16), (0, 90, 0)))
        A(put(lathe("Hub", [(.13, -.10), (.13, .10), (.03, .12)], 24, P["steel"], 1), (x, -1.18, -1.16), (0, 90, 0)))
        bm = bmesh.new(); rs = []
        for y, w_, z0, z1 in interp_rows([(-1.62, .02, -1.10, -1.06), (-1.54, .11, -1.22, -.95), (-1.30, .165, -1.24, -.84), (-1.0, .155, -1.22, -.86), (-.72, .08, -1.12, -.94), (-.52, .015, -1.04, -1.0)], 5):
            rs.append([bm.verts.new((x + w_ * cos(2 * pi * i / 20), y, (z0 + z1) / 2 + (z1 - z0) / 2 * sin(2 * pi * i / 20))) for i in range(20)])
        skin(bm, rs); A(new_obj("Spat", bm, P["orange"], 1))
    fin = lambda u: (V((0, 2.25 + .52 * u ** 1.2, .40 + 1.05 * u)), 1.05 - .42 * u)
    w, fl = wing("Fin", fin, P["orange"], P["cream"], .10, (.12, .86), .60, up=(1, 0, 0))
    A(w); parts.extend(fl); ctl["rud"] = fl[1]
    A(sweep("Tail skid", catmull([(0, 2.7, .0), (0, 2.95, -.12), (0, 3.1, -.26)], 4), .03, 8, P["steel"]))
    # ---- windshield
    bm = bmesh.new(); rs = []
    for i in range(7):
        t = i / 6
        rs.append([bm.verts.new(((.40 - .08 * t) * sin(b), CY - .58 + .16 * t - .26 * cos(b), top(.40 * sin(b), CY - .60) - .02 + .27 * t * (1 - .35 * sin(b) ** 2))) for b in [rad(-80 + 160 * j / 24) for j in range(25)]])
    for p, q in zip(rs, rs[1:]):
        for j in range(24):
            bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
    edge = [[v.co.copy() for v in rs[-1]], [v.co.copy() for v in rs[0]], [r[0].co.copy() for r in rs], [r[-1].co.copy() for r in rs], [r[12].co.copy() for r in rs]]
    A(solidify(new_obj("Windshield", bm, P["glass"], 1), .012, 0))
    for e in edge:
        A(sweep("Frame", e, .014, 8, P["brass"], 1))
    # ---- pilot
    pil = D.objects.new("Pilot", None); C.collection.objects.link(pil)
    hd = D.objects.new("Pilot head", None); C.collection.objects.link(hd)
    H = head(M) + [sweep("Mouth line", mouth_line(M), lambda t: .004 + .007 * sin(pi * t), 6, M["mouth"], 1)]
    H += [o for o in helmet(M, P)]
    for o in H:
        if o.parent is None:
            o.parent = hd
    hd.parent, hd.location, hd.rotation_euler = pil, (0, 0, 1.30), (rad(-6), 0, rad(-14))
    T = [loft("Pilot jacket", [(0, 0, -.7, .55, .42), (0, 0, -.2, .60, .45), (0, .02, .1, .52, .38), (0, .03, .28, .30, .27)], P["leather"], 40, 4)]
    folds(T[0], .02, (2, 2, 5), 3)
    sc = []
    for o in scarf(M):                                     # keep the wraps, drop the hanging tail and fringe
        if o.name.split(".")[0] == "Scarf":
            sc.append(o)
        else:
            D.objects.remove(o)
    for o in sc:
        o.location = (0, 0, -2.62)
    for o in T + sc:
        o.parent = pil
    put(pil, (0, CY + .10, .50), (0, 0, 0), .40)
    # scarf tail streaming in the slipstream (shape keys animate it later)
    ft = sweep("Scarf stream", catmull([(-.12, CY + .20, .70), (-.24, CY + .50, .90), (-.30, CY + 1.0, 1.02), (-.30, CY + 1.55, 1.04), (-.36, CY + 2.15, 1.14)], 10), lambda t: .085 + .035 * t, 16, M["scarf"], 1,
               section=[(cos(2 * pi * i / 16) * .18, sin(2 * pi * i / 16)) for i in range(16)], up=(1, 0, .45))
    A(ft); A(pil)
    parts += H + T + sc + [hd]
    ctl.update(pilot=pil, head=hd, scarf=ft, face=H)
    for o in parts:
        if o.parent is None:
            o.parent = root
    ctl["P"] = P
    return ctl


def helmet(M, P):
    """Leather flying helmet: a shell offset from the skull with a face opening, plus goggles on the forehead."""
    bm = cube_bm((1, 1, 1), 46)
    for v in bm.verts:
        d = v.co.normalized()
        v.co = V((d.x * 1.075, d.y * 1.075, d.z * 1.06 + .02))
    kill = [f for f in bm.faces if (lambda c: c.z < -.62 or (c.y < 0 and (c.x / .80) ** 2 + ((c.z + .22) / .72) ** 2 < 1))(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    for _ in range(4):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    h = new_obj("Helmet", bm, P["leather"], 1); solidify(h, .05, 1)
    out = [h]
    for s in (1, -1):
        out.append(put(lathe("Ear pad", [(.30, 0), (.31, .06), (.26, .12), (.16, .13), (.14, .10), (.02, .10)], 32, P["leather"], 1), (s * 1.05, .04, -.10), (0, 90 * s, 0)))
        ring = lathe("Goggle", [(.27, -.05), (.29, .02), (.28, .09), (.24, .11), (.225, .06)], 36, P["brass"], 1, caps=(False, False))
        put(ring, (s * .31, -.93, .68), (52, 0, s * 14)); out.append(ring)
        gl = put(lathe("Goggle glass", [(.235, .07), (.12, .095), (.01, .10)], 36, P["glass"], 1, caps=(False, False)), ring.location, (52, 0, s * 14)); out.append(gl)
    out.append(sweep("Goggle strap", [(1.135 * cos(a), 1.135 * sin(a), .42 - .16 * sin(a)) for a in [2 * pi * i / 48 for i in range(48)]], .06, 8, P["dark"], 1, closed=True, section=[(cos(2 * pi * i / 8), sin(2 * pi * i / 8) * .3) for i in range(8)], up=(0, 0, 1)))
    return out


# ---------------------------------------------------------------- sky set
def cloud_mesh(seed, m):
    R = random.Random(seed)
    bm = bmesh.new()
    for i in range(16):
        a, d = R.uniform(0, 2 * pi), R.uniform(0, 1) ** .7
        r = R.uniform(.55, 1.0) * (1.15 - .6 * d)
        q = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)["verts"]
        bmesh.ops.translate(bm, vec=(2.5 * d * cos(a), 1.5 * d * sin(a), r * .55 + .55 * (1 - d) * R.random()), verts=q)
    o = new_obj("Cloud", bm, m)
    r = o.modifiers.new("R", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", .09, True
    bake_mod(o)
    for v in o.data.vertices:                                                   # billow: big puffs then small ones, flat base
        n = v.normal
        p = v.co
        v.co = p + n * (.20 * (1 - abs(noise.noise(p * 1.5))) - .10 + .07 * (1 - abs(noise.noise(p * 4.5))))
        if v.co.z < .05:
            v.co.z = .05 + (v.co.z - .05) * .25
    sm = o.modifiers.new("S", "SMOOTH"); sm.factor, sm.iterations = .5, 3
    bake_mod(o)
    return o


def sky(hor="#a5d6d8", zen="#176a86"):
    w = D.worlds.new("Sky"); C.scene.world = w; w.use_nodes = True
    t = w.node_tree; nn = t.nodes
    bg = next(x for x in nn if x.type == "BACKGROUND")
    tc, sx, r = nn.new("ShaderNodeTexCoord"), nn.new("ShaderNodeSeparateXYZ"), nn.new("ShaderNodeValToRGB")
    t.links.new(tc.outputs["Generated"], sx.inputs[0]); t.links.new(sx.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, srgb(hor); e[1].position, e[1].color = .38, srgb(zen)
    x = e.new(.10); x.color = srgb("#69b1b6")
    bg.inputs[1].default_value = 1.
    return hor


def cloud_mat(hor):
    m = D.materials.new("Cloud"); n = N(m)
    d = n.add("CameraData").outputs["View Distance"]
    f = n.rng(d, 22., 110., 0., .95)
    n.p(Base_Color="#ffffff", Roughness=1., Specular_IOR_Level=0., Emission_Color="#bfe0e6", Emission_Strength=.10)   # cheap stand-in for light bouncing inside a cloud
    out = next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL")
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    em = n.add("Emission", Color=hor, Strength=1.)
    mx = n.add("MixShader"); L = m.node_tree.links
    L.new(f.outputs["Result"], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m


def clouds(period=60, seed=2):
    """Cloud field that repeats every `period` along Y, on one empty -> sliding it by `period` loops perfectly."""
    hor = sky()
    m = cloud_mat(hor)
    base = [cloud_mesh(s, m) for s in range(5)]
    e = D.objects.new("Cloud field", None); C.collection.objects.link(e)
    R = random.Random(seed)
    spots = []
    for i in range(34):                                                         # sea of clouds below
        spots.append((R.uniform(-45, 45), R.uniform(0, period), R.uniform(-20, -15), R.uniform(3.0, 5.5)))
    for i in range(9):                                                          # towers beside, never in the flight lane
        s = R.choice((-1, 1))
        spots.append((s * R.uniform(13, 40), R.uniform(0, period), R.uniform(-6, 5), R.uniform(1.4, 3.6)))
    for i in range(4):
        spots.append((R.choice((-1, 1)) * R.uniform(6, 9), R.uniform(0, period), R.uniform(-5.5, -3.8), R.uniform(.7, 1.1)))
    for x, y, z, s in spots:
        d = R.choice(base).data; rz = R.uniform(0, 6)
        for k in (-2, -1, 0, 1):
            o = D.objects.new("Cloud", d); C.collection.objects.link(o)
            o.location, o.scale, o.rotation_euler = (x, y + k * period, z), (s, s, s * .85), (0, 0, rz)
            o.parent = e
    for b in base:
        D.objects.remove(b)
    light("SUN", (0, 0, 10), (-3.2, 4.2, 5.2), 5.2, (1, .87, .70), 2)
    return e


if __name__ == "__main__":
    reset()
    a = aircraft(materials())
    clouds()
    a["root"].rotation_euler = (rad(-4), rad(-11), 0)
    v = arg("--view", "hero")
    a["prop"].rotation_euler.y = rad(20)
    if v == "hero":
        camera((-5.9, -8.8, 1.15), (.25, -.05, .22), lens=45)
    elif v == "top":
        camera((-5, 5.5, 6), (0, 0, 0), lens=42)
    elif v == "pilot":
        camera((-2.2, -3.0, 1.9), (0, .45, .95), lens=60)
    cycles(64, (1600, 900))
    render("day6_aircraft" + ("" if v == "hero" else "_" + v))
