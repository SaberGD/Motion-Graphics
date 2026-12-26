"""The kid walks around a tiny planet. 240 frames, 24 fps, perfect loop.
Legs: real armature + IK + weights. Upper body: hierarchy of controls with overlapping secondary motion.
--still F | --frames A-B --out DIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day6_aircraft as AC
from character import *
from day7_flight import linear, fcurves

N_FR, CYC = 240, 24
STEP = 1.30                                   # ground covered by one full cycle (two steps)
SECT = 6                                      # scenery repeats six times around the planet
R0 = STEP * (N_FR / CYC) * SECT / (2 * pi)    # radius that makes the feet stick to the ground
TAU = 2 * pi


def key(o, path, f, step=2):
    """f(p) with p = cycle phase; keys on every `step` frames over one cycle, then a Cycles modifier repeats it."""
    for fr in range(0, CYC + 1, step):
        setattr(o, path, f(fr / CYC))
        o.keyframe_insert(path, frame=fr + 1)
    for c in fcurves(o):
        if not c.modifiers:
            c.modifiers.new("CYCLES")


def pivot(name, loc, kids, parent=None):
    e = D.objects.new(name, None); C.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
        e.matrix_parent_inverse = parent["rest"].to_4x4().inverted() if "rest" in parent else parent.matrix_world.inverted()
    C.view_layer.update()
    for k in kids:
        mw = k.matrix_world.copy()
        k.parent = e
        k.matrix_parent_inverse = Matrix.Translation(-V(loc))
        k.matrix_world = mw
    C.view_layer.update()
    return e


def named(objs, *names):
    return [o for o in objs if o.name.split(".")[0] in names]


# ---------------------------------------------------------------- leg rig
def foot(p):
    """Ankle target over one cycle: (y, z, pitch). First half on the ground, second half swinging."""
    p %= 1
    q = STEP / 4
    if p < .5:
        y = lerp(-q, q, p / .5)
        a = lerp(-20, 0, smoothstep(0, .09, p)) + 34 * smoothstep(.30, .5, p)
        z = 0
    else:
        t = (p - .5) / .5
        s = t * t * (3 - 2 * t)
        y = lerp(q, -q, s)
        a = lerp(34, -20, smoothstep(.0, .75, t))
        z = .17 * sin(pi * t) ** 1.2
    z += .42 * sin(rad(max(0, a))) + .26 * sin(rad(max(0, -a)))         # pivot on the toe / on the heel
    return y, z, a


def leg_rig(K, hips):
    arm_ = D.armatures.new("Legs"); rig = D.objects.new("Leg rig", arm_)
    C.collection.objects.link(rig); activate(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    for s, k in ((1, "L"), (-1, "R")):
        x = s * .275
        th = arm_.edit_bones.new("thigh." + k); th.head, th.tail = (x, 0, 1.24), (x, -.05, .76)
        sh = arm_.edit_bones.new("shin." + k); sh.head, sh.tail = (x, -.05, .76), (x, 0, .32)
        sh.parent, sh.use_connect = th, True
    hb = arm_.edit_bones.new("hips"); hb.head, hb.tail = (0, 0, 1.3), (0, 0, 1.6)
    for k in "LR":
        arm_.edit_bones["thigh." + k].parent = hb
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.parent = hips; rig.matrix_parent_inverse = Matrix.Translation(-hips.location)

    def bind(o, w):
        """w(co) -> {bone: weight}; the armature must sit above Subsurf so only the cage is weighted."""
        o.parent = rig; o.matrix_parent_inverse = Matrix()
        gs = {}
        for v in o.data.vertices:
            for b, val in w(v.co).items():
                if val > 0:
                    gs.setdefault(b, o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], val, "REPLACE")
        m = o.modifiers.new("Armature", "ARMATURE"); m.object = rig
        activate(o); bpy.ops.object.modifier_move_to_index(modifier="Armature", index=0)
    side = lambda c: "L" if c.x > 0 else "R"

    def hip_w(c):
        t = 1 - smoothstep(1.10, 1.42, c.z)
        m = smoothstep(-.16, .16, c.x)
        return {"hips": 1 - t, "thigh.L": t * m, "thigh.R": t * (1 - m)}
    for o in named(K["B"], "Shorts hip"):
        bind(o, hip_w)
    for o in named(K["B"], "Shorts leg", "Cuff"):
        bind(o, lambda c: (lambda t: {"thigh." + side(c): 1 - t, "hips": t})(.45 * smoothstep(1.12, 1.36, c.z)))
    for o in named(K["B"], "Leg", "Sock", "Sock band"):
        bind(o, lambda c: (lambda t: {"thigh." + side(c): t, "shin." + side(c): 1 - t})(smoothstep(.68, .84, c.z)))
    shoes = named(K["B"], "Shoe")
    for s, k, ph in ((1, "L", 0), (-1, "R", .5)):
        t = D.objects.new("Foot " + k, None); C.collection.objects.link(t)
        ank = D.objects.new("Ankle " + k, None); C.collection.objects.link(ank)
        ank.parent, ank.location = t, (0, 0, .32)
        e = next(o for o in shoes if o.location.x * s > 0)
        e.parent, e.matrix_parent_inverse, e.location = t, Matrix(), (s * .01, 0, 0)
        key(t, "location", lambda p, s=s, ph=ph: (s * .25, *foot(p + ph)[:2]), 1)
        key(t, "rotation_euler", lambda p, ph=ph: (rad(foot(p + ph)[2]), 0, 0), 1)
        ik = rig.pose.bones["shin." + k].constraints.new("IK")
        ik.target, ik.chain_count = ank, 2
    return rig


def walk():
    K = build("idle")
    B, root, chest, head_ = K["B"], K["root"], K["chest"], K["head"]
    C.view_layer.update()
    hips = pivot("Hips", (0, 0, 1.35), [])
    body_ = [o for o in chest.children]
    scarf_t = named(body_, "Scarf tail", "Fringe")
    bagp = [o for o in body_ if o.name.split(".")[0] in ("Bag body", "Bag base", "Bag lid", "Bag lid lip", "Front pocket", "Pocket lid", "Side pocket", "Side pocket lid", "Lid strap", "Handle", "Rolled mat", "Mat strap", "Tag cord", "Tag") or (o.name.startswith("Buckle") and o.location.y > .5)]
    tagp = named(bagp, "Tag", "Tag cord")
    torso = pivot("Torso", (0, 0, 1.50), [o for o in body_ if o not in scarf_t + bagp + [head_]])
    neck = pivot("Neck ctrl", (0, 0, 2.95), [head_])
    tail = pivot("Scarf ctrl", (.17, -.42, 2.86), scarf_t)
    bagc = pivot("Bag ctrl", (0, .45, 2.6), [o for o in bagp if o not in tagp])
    tagc = pivot("Tag ctrl", (.56, .92, 2.42), tagp)
    for c, p in ((torso, hips), (neck, torso), (tail, torso), (bagc, torso), (tagc, bagc)):
        mw = c.matrix_world.copy()
        c.parent = p; c.matrix_parent_inverse = p.matrix_world.inverted()
        # location is animated below as an offset from rest
        c["rest_loc"] = list(mw.translation)
    leg_rig(K, hips)
    # ---- body mechanics. p=0: left heel strike. two bounces per cycle, one twist per cycle
    b2 = lambda p: cos(2 * TAU * (p - .06))
    rl = lambda o: V(o["rest_loc"])
    key(hips, "location", lambda p: (.045 * sin(TAU * (p + .02)), 0, 1.35 - .075 - .038 * b2(p)))
    key(hips, "rotation_euler", lambda p: (rad(2), rad(3.5 * sin(TAU * (p + .02))), rad(9 * cos(TAU * p))))
    key(torso, "rotation_euler", lambda p: (rad(4 + 1.5 * b2(p - .05)), rad(-4.5 * sin(TAU * p)), rad(-17 * cos(TAU * (p - .03)))))
    key(neck, "rotation_euler", lambda p: (rad(-5 + 2.2 * b2(p - .12)), rad(2.2 * sin(TAU * (p - .05))), rad(8.5 * cos(TAU * (p - .03)))))
    # drag: same beat, a few frames late
    key(tail, "rotation_euler", lambda p: (rad(-7 - 7 * b2(p - .20)), rad(5 * sin(TAU * (p - .15))), 0))
    key(bagc, "location", lambda p: rl(bagc) + V((0, .006, -.030 * b2(p - .16))))
    key(bagc, "rotation_euler", lambda p: (rad(1.5 * b2(p - .2)), rad(2 * sin(TAU * (p - .15))), 0))
    key(tagc, "rotation_euler", lambda p: (rad(16 * b2(p - .28)), rad(12 * sin(TAU * (p - .3))), 0))
    for limb, s in ((K["L"], 1), (K["R"], -1)):
        sh, el, wr = limb[:3]
        w = lambda p, s=s: -s * cos(TAU * (p - .02))                    # opposite to the same-side leg
        key(sh, "rotation_euler", lambda p, s=s, w=w: (rad(-34 * w(p) - 2), rad(-13 * s), 0))
        key(el, "rotation_euler", lambda p, s=s: (rad(-34 - 20 * -s * cos(TAU * (p - .09))), 0, 0))
        key(wr, "rotation_euler", lambda p, s=s: (rad(-10 * -s * cos(TAU * (p - .20))), 0, rad(-70 * s)))
    for fr, z, y in ((1, 0, 0), (62, 0, 0), (76, -36, -5), (138, -34, -4), (154, 6, 2), (190, 6, 1), (N_FR + 1, 0, 0)):   # a glance at the camera
        head_.rotation_euler = (0, rad(y), rad(z)); head_.keyframe_insert("rotation_euler", frame=fr)
    blink(K["H"], (30, 70, 120, 126, 148, 205))
    return K, hips


# ---------------------------------------------------------------- planet
def planet():
    P = {}
    for k, c1, c2 in (("grass", "#5d9a4a", "#86b956"), ("road", "#d9b98a", "#e9cda0"), ("rock", "#8f8d88", "#b0aca2"), ("bark", "#6a4630", "#855a3d"), ("leaf", "#e0742c", "#f0a33c"), ("leaf2", "#2f7d6c", "#46987c"), ("white", "#f3ead9", "#fffaf0"), ("red", "#d1402a", "#e25a3a")):
        P[k] = D.materials.new("p_" + k); n = N(P[k]); v = n.coord()
        n.p(Base_Color=n.ramp(n.noise(v, 1.6, 6, .6), (.35, c1), (.7, c2)), Roughness=.85, Specular_IOR_Level=.2, Normal=n.bump(n.noise(v, 14, 5), .35, .04))
    e = D.objects.new("Planet", None); C.collection.objects.link(e)
    e.location = (0, 0, -R0)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=7, radius=R0)
    path_x = lambda a: .55 * sin(a * SECT) + .18 * sin(2 * a * SECT + 1)     # periodic in one sector
    ang = lambda p: math.atan2(p.y, p.z)
    for v in bm.verts:
        p = v.co; a = ang(p)
        d = abs(p.x - path_x(a) * .35)
        k = smoothstep(1.15, 1.6, d)
        q = V((p.x, R0 * sin((a * SECT)) * .3, R0 * cos((a * SECT)) * .3))
        v.co = p * (1 + (k * (.012 + .022 * noise.noise(q * .55) + .006 * noise.noise(q * 1.7)) if k else 0) + (.0015 * noise.noise(q * 5) if k < 1 else 0))
    g = new_obj("Ground", bm, None)
    tag(g, "road", lambda c: (1 - smoothstep(1.0, 1.6, abs(c.x - path_x(ang(c)) * .35)),) * 3)
    gm = D.materials.new("p_ground"); n = N(gm); v = n.coord()          # road blends into grass through a noisy mask
    grass = n.ramp(n.noise(v, 1.6, 6, .6), (.35, "#4f8a40"), (.7, "#7fb350"))
    road = n.ramp(n.noise(v, 2.2, 8, .7), (.35, "#cda878"), (.7, "#e6cb9e"))
    msk = n.add("Math", dict(operation="ADD"), i0=n.add("SeparateColor", Color=n.add("Attribute", dict(attribute_name="road")).outputs["Color"]).outputs["Red"], i1=n.rng(n.noise(v, 7, 4), .3, .7, -.22, .22))
    n.p(Base_Color=n.add("MixRGB", Fac=n.rng(msk, .42, .56, 0., 1.), Color1=grass, Color2=road), Roughness=.9, Specular_IOR_Level=.15, Normal=n.bump(n.noise(v, 11, 6, .7), .4, .04))
    setmat(g, gm)
    g.parent = e
    R = random.Random(11)

    def plant(src, x, a, s, rz, sink=.03):
        """Stick a linked duplicate on the surface at road angle a (all six sectors)."""
        for k in range(SECT):
            aa = a + k * TAU / SECT
            r = math.sqrt(R0 * R0 - x * x)
            n = V((x, r * sin(aa), r * cos(aa))).normalized()
            hgt = R0 * (1 + (.012 if abs(x) > 1.6 else 0)) - sink
            o = D.objects.new(src.name, src.data); C.collection.objects.link(o)
            o.parent, o.location = e, n * hgt
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = V((0, 0, 1)).rotation_difference(n) @ Matrix.Rotation(rz, 3, "Z").to_quaternion()
            o.scale = (s, s, s)

    def tuft(seed):
        r = random.Random(seed); bm = bmesh.new()
        for i in range(16):
            a, d = r.uniform(0, TAU), r.uniform(0, .13)
            h, w, ln = r.uniform(.12, .30), r.uniform(.010, .018), r.uniform(.03, .13)
            c, s = cos(a), sin(a)
            pr = None
            for j in range(4):
                t = j / 3
                p = V((d * c + ln * t * t * c, d * s + ln * t * t * s, h * t))
                ww = w * (1 - t) + .001
                row = (bm.verts.new(p + V((-s * ww, c * ww, 0))), bm.verts.new(p - V((-s * ww, c * ww, 0))))
                if pr:
                    bm.faces.new((pr[0], pr[1], row[1], row[0]))
                pr = row
        return new_obj("Tuft", bm, P["grass"])
    tufts = [tuft(i) for i in range(6)]
    for i in range(620):
        x = R.choice((-1, 1)) * (1.45 + R.random() ** 1.4 * 5.5)
        plant(R.choice(tufts), x, R.uniform(0, TAU / SECT), R.uniform(.7, 1.35), R.uniform(0, 6))

    def blob(name, m, seed, rad_, sq=(1, 1, 1), amp=.25, sub=4, fr=1.6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        for v in bm.verts:
            v.co = V([a * b * rad_ for a, b in zip(v.co * (1 + amp * noise.noise(v.co * fr + V((seed * 7.1, 0, 0)))), sq)])
        return new_obj(name, bm, m)

    def tree(seed, leaf):
        r = random.Random(seed); H = r.uniform(1.7, 2.3)
        parts = [bake_mod(sweep("Tree", catmull([(0, 0, -.1), (.05, .02, H * .4), (-.04, .05, H * .8), (0, 0, H)], 4), lambda t: .17 * (1 - .55 * t) + .08 * max(0, .15 - t) / .15, 12, P["bark"], 1))]
        for i in range(6):
            a = i * 2.4; d = .55 * (i > 0)
            b = blob("l", leaf, seed * 10 + i, r.uniform(.5, .74) * (1 if i else 1.2), (1, 1, .86), .34, 5, 3.2)
            b.location = (d * cos(a), d * sin(a), H + .35 + (.35 * (i == 0)) - .12 * i * .5)
            parts.append(b)
        return join(parts, "Tree")
    rocks = [blob("Rock", P["rock"], i, 1, (1, .8, .62), .55, 3, 1.3) for i in range(3)]
    trees = [tree(1, P["leaf"]), tree(2, P["leaf2"]), tree(3, P["leaf"])]
    for x, a, i, s in ((3.1, .10, 0, 1.0), (-4.7, .26, 1, 1.1), (4.6, .42, 2, 1.15), (-5.4, .55, 0, 1.25), (3.4, .72, 1, .85), (-4.5, .88, 2, .95), (6.2, .95, 1, 1.4)):
        plant(trees[i], x, a, s, a * 9, .08)
    for i in range(13):
        s = R.uniform(.08, .34)
        plant(R.choice(rocks), R.choice((-1, 1)) * R.uniform(1.45, 4.5), R.uniform(0, TAU / SECT), s, R.uniform(0, 6), .0)
    for i in range(9):                                                  # pebbles on the road
        plant(R.choice(rocks), R.uniform(-1, 1) * 1.1, R.uniform(0, TAU / SECT), R.uniform(.02, .045), R.uniform(0, 6), .0)
    # flowers, mushrooms, fence, signpost
    fl = join([bake_mod(sweep("s", [(0, 0, 0), (.01, 0, .12), (0, 0, .24)], .008, 6, P["leaf2"]))] + [put(lathe("p", [(.045, 0), (.05, .012), (.02, .02)], 10, P["white"], 0), (.055 * cos(a), .055 * sin(a), .24)) for a in [TAU * i / 5 for i in range(5)]] + [put(lathe("c", [(.03, 0), (.03, .02), (.01, .035)], 10, P["leaf"], 0), (0, 0, .24))], "Flower")
    for i in range(46):
        plant(fl, R.choice((-1, 1)) * R.uniform(1.45, 4.2), R.uniform(0, TAU / SECT), R.uniform(.7, 1.3), R.uniform(0, 6), .02)
    mu = join([bake_mod(lathe("st", [(.06, 0), (.045, .08), (.045, .17)], 14, P["white"], 1)), bake_mod(put(lathe("cp", [(.02, .13), (.15, .13), (.17, .17), (.13, .25), (.05, .295), (.01, .30)], 20, P["red"], 1), (0, 0, 0)))], "Mushroom")
    for x, a, s in ((1.75, .20, 1.0), (1.95, .215, .7), (-1.8, .47, 1.1), (2.0, .80, .9), (-2.2, .70, .7)):
        plant(mu, x, a, s, a * 30, .01)
    post = [bake_mod(rbox_("Fence", (.10, .10, .95), .03, P["white"]))]
    post[0].data.transform(Matrix.Translation((0, 0, .40)))
    for z in (.42, .70):
        r = bake_mod(rbox_("rail", (.045, 1.22, .10), .015, P["white"])); r.data.transform(Matrix.Translation((.04, .60, z - .02))); post.append(r)
    fence = join(post, "Fence")
    for i in range(5):
        plant(fence, -1.95, .02 + i * 1.18 / R0, 1, 0, .05)
    for o in tufts + rocks + trees + [fl, mu, fence]:
        o.hide_render = True
    for o in list(D.objects):
        if o.type == "MESH" and not o.parent and o.hide_render:
            D.objects.remove(o)
    linear(e, "rotation_euler", 0, 0, -TAU / SECT, N_FR)                      # top of the planet moves toward +Y
    return e


def slots_(o, ms):
    return AC.slots(o, ms)


def sky_and_light():
    hor = AC.sky("#7fcfd6", "#1f7f9c")
    m = AC.cloud_mat(hor)
    e = D.objects.new("Clouds", None); C.collection.objects.link(e)
    base = [AC.cloud_mesh(s, m) for s in (3, 4)]
    R = random.Random(4)
    for i in range(9):
        o = D.objects.new("Cloud", base[i % 2].data); C.collection.objects.link(o)
        o.location, o.scale = (-22 + 5.6 * i + R.uniform(-1, 1), R.uniform(17, 27), R.uniform(-3, 9)), (R.uniform(.7, 1.5),) * 3
        o.parent = e
    for b in base:
        D.objects.remove(b)
    for fr in range(0, N_FR + 1, 40):                                   # slow drift that returns
        e.location.x = 1.2 * sin(TAU * fr / N_FR); e.keyframe_insert("location", frame=fr + 1)
    light("SUN", (0, 0, 10), (3.6, 4.4, 4.6), 4.6, (1, .87, .70), 2)
    light("AREA", (5, 5, 5), (0, 0, 2.6), 520, (.65, .88, 1), 3)


if __name__ == "__main__":
    reset()
    K, hips = walk()
    planet()
    sky_and_light()
    cam = camera((-5.6, -11.5, 3.0), (0, 0, 2.25), lens=52, dof=(0, -.6, 3.5), fstop=1.6)
    s = C.scene
    s.frame_start, s.frame_end, s.render.fps = 1, N_FR, 24
    cycles(28, (720, 900))
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, .4
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 95
    st = arg("--still", 0)
    f0, f1 = (st, st) if st else map(int, arg("--frames", f"1-{N_FR}").split("-"))
    for f in range(f0, f1 + 1):
        p = os.path.join(arg("--out", RENDERS), f"walk_{f:04d}.jpg")
        if os.path.exists(p) and not st:
            continue
        s.frame_set(f); s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
