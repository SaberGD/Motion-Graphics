"""Ad "you are not a number", shots A-E.   blender -b --python film.py -- --shot C [--frames 1-120] --samples 14 --out DIR
Every control is keyed on every frame of its own shot, so motion blur never smears across a cut. Existing frames are skipped."""
import sys, os, math, time
ADIR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(ADIR), ADIR]
import maro, times as T
from character import *
FONT = os.path.join(ADIR, "../../explainers/assets/kit/fonts/BebasNeue-Regular.ttf"); R = math.radians
BRAND = {"cap": "#a80f15", "jacket": "#1a1a20", "rib": "#0f0f13", "shoe2": "#a80f15", "scarf": "#ff8a12", "bag": "#3a3a42", "bag2": "#26262c", "shorts": "#8a8f9c", "strap": "#17171b"}
flat = lambda k, c, r=.75: mat(k, c, rough=r)
GREY = lambda k: ("#3c3d40", .25) if k == "eye" else ("#4a4b4f", .75) if k in ("hair", "lash", "mouth", "strap", "bag2", "sole", "rib") else ("#a3a5a9", .75) if k in ("skin", "tee", "shoe", "lace", "rubber", "stitch") else ("#707276", .75)
SHOT = arg("--shot", "C"); t0, t1 = T.SHOTS[SHOT]; NF = round((t1 - t0) * T.FPS); COLOUR = SHOT in "CDE"
reset()


def clean(K):
    for o in [o for o in D.objects if o.name.split(".")[0] in ("Badge", "Scarf tail", "Fringe")]: D.objects.remove(o)
    return {m: k for k, m in K["M"].items()}


def null(name, loc=(0, 0, 0), parent=None):
    e = D.objects.new(name, None); C.collection.objects.link(e); e.location = loc; e.parent = parent; return e


def tex_plane(name, png, w, h, parent, loc, glow_=.45, flip=False, dim=1.):
    bpy.ops.mesh.primitive_plane_add(size=1); p = C.object; p.name = name; p.scale = (w, h, 1); p.parent = parent; p.location = loc; p.rotation_euler = (math.pi / 2, 0, math.pi if flip else 0)
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(os.path.join(ADIR, "tex", png)); b = m.node_tree.nodes["Principled BSDF"]
    k = m.node_tree.nodes.new("ShaderNodeVectorMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = (dim,) * 3; m.node_tree.links.new(t.outputs[0], k.inputs[0])   # keeps ink black under strong light
    for s in ("Base Color", "Emission Color"): m.node_tree.links.new(k.outputs[0], b.inputs[s])
    b.inputs["Specular IOR Level"].default_value = .15; b.inputs["Emission Strength"].default_value = glow_; b.inputs["Roughness"].default_value = .6; setmat(p, m); return p


def tag(text, loc):
    """Number card on its own pivot."""
    e = null("Tag", loc); c = rbox_("Card", (.86, .035, .50), .04, flat("Card", "#e9e9e6", .6)); c.parent = e
    k = D.curves.new("No", "FONT"); k.body, k.size, k.align_x, k.align_y, k.extrude, k.font = text, .46, "CENTER", "CENTER", .004, D.fonts.load(FONT, check_existing=True)
    o = D.objects.new("No", k); C.collection.objects.link(o); o.parent = e; o.location, o.rotation_euler = (0, -.024, 0), (math.pi / 2, 0, 0); k.materials.append(flat("Ink", "#17171a", .5)); return e


# ---- the crowd: one grey student, instanced
g = build("idle"); inv = clean(g); crowd = D.collections.new("Grey student")
for o in [g["root"]] + list(g["root"].children_recursive):
    for sl in (o.material_slots if o.type == "MESH" else []):
        k = inv.get(sl.material)
        if k and k != "lens": sl.material = flat("Grey %s %.2f" % GREY(k), *GREY(k))
    for c in list(o.users_collection): c.objects.unlink(o)
    crowd.objects.link(o)
rng = np.random.default_rng(4); TAGS = {}
for r in range(14 if SHOT == "A" else 8):
    for c in range(-6, 7):
        n = int(rng.integers(1, 999)); a, s = rng.normal(0, .035), 1 + rng.normal(0, .012)
        x, y = c * 2.35 + (r % 2) * 1.17, r * 2.5
        if (r, c) != (0, 0) or not COLOUR:
            e = null("Student", (x, y, 0)); e.instance_type, e.instance_collection = "COLLECTION", crowd; e.rotation_euler.z = a if (r or c) else 0; e.scale = [s] * 3
        TAGS[r, c] = tag("047" if (r, c) == (0, 0) else f"{n:03d}", (x, y - .66, 2.02))

# ---- 047: the same student in the academy colours, grey until the wave passes
ctl = []; wave = null("Wave", (0, -.66, 2.02))
if COLOUR:
    H = build("wave" if SHOT == "D" else "idle"); inv = clean(H)
    for m, k in inv.items():
        if k in BRAND: setmat_ = flat("Brand " + k, BRAND[k], .8)
        else: setmat_ = m
        for o in H["root"].children_recursive:
            for sl in (o.material_slots if o.type == "MESH" else []):
                if sl.material == m: sl.material = setmat_
        if k == "lens" or SHOT != "C": continue
        nt = setmat_.node_tree; n, l = nt.nodes, nt.links; out_ = next(x for x in n if x.type == "OUTPUT_MATERIAL"); src = out_.inputs[0].links[0].from_socket
        tc = n.new("ShaderNodeTexCoord"); tc.object = wave; ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(tc.outputs["Object"], ln.inputs[0])
        ramp = n.new("ShaderNodeMapRange"); ramp.interpolation_type = "SMOOTHSTEP"; ramp.inputs[1].default_value, ramp.inputs[2].default_value = .90, 1.; l.new(ln.outputs["Value"], ramp.inputs[0])
        gb = n.new("ShaderNodeBsdfPrincipled"); hx, ro = GREY(k); gb.inputs["Base Color"].default_value = srgb(hx); gb.inputs["Roughness"].default_value = ro
        rim = n.new("ShaderNodeValToRGB"); rim.color_ramp.elements[0].position, rim.color_ramp.elements[1].position = .87, 1.; rim.color_ramp.elements[1].color = (0, 0, 0, 1); rim.color_ramp.elements[0].color = (0, 0, 0, 1); z = rim.color_ramp.elements.new(.94); z.color = (1, 1, 1, 1)
        l.new(ln.outputs["Value"], rim.inputs[0]); gb.inputs["Emission Color"].default_value = (1, .30, .03, 1); mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 5.
        l.new(rim.outputs[0], mul.inputs[0]); mix = n.new("ShaderNodeMixShader"); em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, .30, .03, 1); l.new(mul.outputs[0], em.inputs[1]); add = n.new("ShaderNodeAddShader")
        l.new(ramp.outputs[0], mix.inputs[0]); l.new(src, mix.inputs[1]); l.new(gb.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], add.inputs[0]); l.new(em.outputs[0], add.inputs[1]); l.new(add.outputs[0], out_.inputs[0])
    N047 = TAGS[0, 0]; back = rbox_("Card on", (.86, .036, .50), .04, mat("Card on", "#c3161c", rough=.5)); back.parent = N047; back.location.y = .012; tex_plane("Name", "name.png", .78, .468, N047, (0, .034, 0), .5, flip=True)
    MR = maro.build("point"); GLOW = null("Maro light", (0, -.9, 1.6), MR["root"]); L_ = D.lights.new("Maro light", "POINT"); L_.color, L_.shadow_soft_size = (1, .42, .12), .7; lo = D.objects.new("Maro light", L_); C.collection.objects.link(lo); lo.parent = GLOW; lo.visible_glossy = lo.visible_camera = False
LENS = [o for o in H["root"].children_recursive if o.type == "MESH" and any(sl.material == H["M"]["lens"] for sl in o.material_slots)] if COLOUR else []   # glass would throw a solid shadow on his eyes (caustics are off)
FC = []
if SHOT == "D":
    for i in range(3):
        e = null("Feature", (1.15, -1.2, 7.42 - i * 1.0)); b = rbox_("Feature body", (4.08, .10, .90), .10, flat("White card", "#c8c8c8", .7)); b.parent = e; tex_plane(f"F{i}", f"f{i + 1}.png", 3.92, .833, e, (0, -.056, 0), .30, dim=.58); FC.append(e)
if SHOT == "E":
    CT = null("Certificate"); b = rbox_("Paper", (1.94, .03, 1.40), .012, flat("Paper", "#bab6ac", .7)); b.parent = CT; tex_plane("Cert", "cert.png", 1.90, 1.357, CT, (0, -.018, 0), .10, dim=.48)
    CF = []
    for i in range(110):
        bpy.ops.mesh.primitive_plane_add(size=1); p = C.object; p.scale = (.075, .12, 1); setmat(p, [mat("Conf red", "#d2141b", .5), mat("Conf gold", "#ffb02e", .4), mat("Conf white", "#ffffff", .5)][i % 3])
        CF.append((p, rng.uniform((-2.2, -3, 7.8), (4.2, .8, 13)), rng.uniform(1.8, 2.9), rng.uniform(-6, 6, 3), rng.uniform(0, 6, 3)))

# ---- set, light
bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 40, 0)); setmat(C.object, mat("Floor", "#26272c" if COLOUR else "#4b4d52", rough=.32))
world("#8fa3c4", .2); BG = next(x for x in C.scene.world.node_tree.nodes if x.type == "BACKGROUND")
LT = {}
for n, k in dict(Ceiling=("AREA", (0, 8, 15), (0, 8, 0), 1, (.72, .82, 1), 16), Key=("AREA", (-6, -8, 8), (0, 0, 2.6), 1, (.85, .92, 1), 4), Found=("SPOT", (-1.5, -7, 10), (.4, -.3, 2.2), 1, (1, .80, .60), .6), Rim=("AREA", (5, 3., 5), (.5, 0, 3), 1, (1, .45, .18), 1.6), Fill=("AREA", (3, -9, 5), (1, 0, 2.8), 1, (1, .86, .74), 4)).items():
    light(*k, "LT " + n); LT[n] = D.lights["LT " + n]
LT["Found"].spot_size, LT["Found"].spot_blend = R(40), .6
cam = camera((0, -13.5, 3.5), (0, 0, 2.7), lens=50, dof=(0, -.6, 3.2), fstop=.55); 
S_ = C.scene; S_.render.use_motion_blur = bool(arg("--mb", 1)); S_.render.motion_blur_shutter = .45; cycles(14, (720, 1280)); CY = S_.cycles; CY.denoising_quality = arg("--dn", "FAST"); CY.max_bounces, CY.diffuse_bounces, CY.glossy_bounces, CY.transmission_bounces, CY.transparent_max_bounces = arg("--mbn", 4), arg("--dif", 1), 2, 4, 4
CY.caustics_reflective = CY.caustics_refractive = False; CY.sample_clamp_indirect = 3.; CY.adaptive_threshold = arg("--thr", .05); CY.adaptive_min_samples = 4; S_.render.use_persistent_data = True; glow(1.0, .28, .5)
deg = lambda *a: tuple(R(v) for v in a); lerp3 = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))


def set_(o, f, **kw):
    for p, v in kw.items(): setattr(o, p, v); o.keyframe_insert(p, frame=f)


def aim(f, pos, tgt, lens, sway, t):
    pos = V(pos) + V((.05 * sin(1.3 * t + 1), 0, .035 * sin(1.7 * t))) * sway; q = (V(tgt) - pos).to_track_quat("-Z", "Y").to_euler()
    set_(cam, f, location=pos, rotation_euler=q); set_(cam.data, f, lens=lens)
    set_(cam.data.dof, f, focus_distance=max(.5, -.7 - pos.y))


def kid(t, f):
    """Head, chest and arms of 047."""
    hd, ch, L, Rr = H["head"], H["chest"], H["L"], H["R"]; br = sin(2.1 * t); p = math.pi
    if SHOT == "C":
        up = T.ease(t, 7.65, 8.05); hop = max(0., sin(p * np.clip((t - 7.85) / .42, 0, 1))); look = T.ease(t, 6.5, 6.9) * (1 - T.ease(t, 8.15, 8.5))
        head_ = (R(5 * (1 - up) - 4 * up), R(3 * look), R(24 * look)); aL = (-6 - 26 * hop, -11 - 30 * hop, 0); aR = (-4 - 26 * hop, 11 + 30 * hop, 0); el = (-24 - 40 * hop, 0, 0)
        set_(H["root"], f, location=(0, 0, .30 * hop), scale=(1 + .03 * (1 - hop) * (0 < t - 8.27 < .15), 1, 1 - .05 * (1 - hop) * (0 < t - 8.27 < .15)))
        set_(L[0], f, rotation_euler=deg(*aL)); set_(Rr[0], f, rotation_euler=deg(*aR)); set_(L[1], f, rotation_euler=deg(*el)); set_(Rr[1], f, rotation_euler=deg(*el))
    elif SHOT == "D":
        k = 1 - T.ease(t, 10.5, 11.0); lk = sum(T.ease(t, a - .1, a + .25) * (1 - T.ease(t, a + .7, a + 1.05)) for a in T.CARDS[1:])
        head_ = (R(-9 * lk), R(4 * k * sin(5 * t)), R(5 * sin(1.1 * t) + 9 * lk)); w = 14 * sin(2 * p * 2.1 * t) * k
        set_(Rr[0], f, rotation_euler=deg(-12 + 8 * (1 - k), 78 * k + 11 * (1 - k), 0)); set_(Rr[1], f, rotation_euler=deg(-20 * (1 - k), (88 + w) * k, 0)); set_(Rr[2], f, rotation_euler=deg(0, (8 + w * .5) * k, 180 * k - 75 * (1 - k)))
    else:
        g_ = T.ease(t, 13.95, 14.35); hp = max(0., sin(p * np.clip((t - 14.6) / .4, 0, 1))) + .7 * max(0., sin(p * np.clip((t - 15.1) / .38, 0, 1)))
        head_ = (R(-14 * T.ease(t, 13.5, 13.8) * (1 - g_) + 9 * g_ * (1 - T.ease(t, 14.9, 15.2))), 0, R(7 * sin(3.2 * t) * T.ease(t, 14.9, 15.2)))
        for A, s in ((L, 1), (Rr, -1)): set_(A[0], f, rotation_euler=deg(-6 - 36 * g_, -11 * s * (1 - g_), 30 * s * g_)); set_(A[1], f, rotation_euler=deg(-24 - 34 * g_, 0, 0)); set_(A[2], f, rotation_euler=deg(0, 0, 75 * s))
        set_(H["root"], f, location=(0, 0, .24 * hp)); return head_, .24 * hp
    set_(hd, f, rotation_euler=head_); set_(ch, f, scale=(1 + .006 * br, 1 + .010 * br, 1 + .004 * br)); return head_, 0


def bot(t, f):
    """Maro: waddle in, turn, point; then react."""
    r, hd, L, Rr, (lL, lR) = MR["root"], MR["head"], MR["L"], MR["R"], MR["legs"]; p = math.pi; rest, sw = 2.28, 0.
    if SHOT == "C":
        k = float(np.clip((t - T.WALK) / (T.STOP - T.WALK), 0, 1));
        s = 1 - (1 - k) ** 1.5; x = 8.2 + (rest - 8.2) * s; ph = (8.2 - x) / .86 * p; am = 24 * min(1, (1 - k) * 5) * (k > 0)
        sw = am * sin(ph); turn = T.ease(t, T.STOP - .25, T.STOP + .22); pt = T.pop(t, T.POINT - .15, .4) - .92 * T.ease(t, 8.35, 8.7); bob = .10 * abs(math.cos(ph)) * am / 24
        cheer = max(0., sin(p * np.clip((t - 8.0) / .4, 0, 1)))
        set_(r, f, location=(x, -1.95, 1.12 * bob + .22 * cheer), rotation_euler=(0, R(3.5 * math.cos(ph) * am / 24), R(-90 + 82 * turn)), scale=(1.12,) * 3)
        set_(hd, f, rotation_euler=(R(4 * sin(2 * ph) * am / 24 + 4), R(-6 * turn), R(-26 * turn * (1 - T.ease(t, 8.3, 8.6)))))
        set_(Rr[0], f, rotation_euler=deg(4 - 20 * pt + 1.1 * sw, 24 + 60 * pt, 0)); set_(Rr[1], f, rotation_euler=deg(-30 * (1 - pt), -14 + 32 * pt, 0)); set_(Rr[2], f, rotation_euler=deg(0, 0, -75 + 255 * pt))
        set_(L[0], f, rotation_euler=deg(4 - 1.1 * sw, -24 - 25 * cheer, 0)); set_(L[1], f, rotation_euler=deg(-30 - 30 * cheer, 14, 0))
    elif SHOT == "D":
        b = sum(max(0., sin(p * np.clip((t - a) / .36, 0, 1))) for a in T.CARDS); u = T.pop(t, T.CARDS[0] - .3, .45); w = 5 * sin(2 * p * 1.2 * t)
        set_(r, f, location=(rest, -1.95, .13 * b), rotation_euler=(0, 0, R(-14)), scale=(1.12,) * 3); set_(hd, f, rotation_euler=(R(-7 + 2 * sin(2 * t)), R(5 * sin(1.7 * t)), R(-12 + 8 * sin(.9 * t))))
        set_(L[0], f, rotation_euler=deg(-20, -24 - 128 * u, 0)); set_(L[1], f, rotation_euler=deg(-12 * u, 14 - 10 * u + w, 0)); set_(L[2], f, rotation_euler=deg(0, 0, 75 - 255 * u))
        set_(Rr[0], f, rotation_euler=deg(4, 24 + 3 * sin(2 * t), 0)); set_(Rr[1], f, rotation_euler=deg(-30, -14, 0)); set_(Rr[2], f, rotation_euler=deg(0, 0, -75))
    else:
        g_ = T.ease(t, 14.15, 14.45); c = g_ * sin(2 * p * 4.2 * (t - T.CLAP)); b = abs(sin(2 * p * 1.4 * t)) * g_
        set_(r, f, location=(rest, -1.95, .12 * b), rotation_euler=(0, 0, R(-16)), scale=(1.12,) * 3); set_(hd, f, rotation_euler=(R(3), R(8 * sin(2 * p * .7 * t) * g_), R(-18)))
        for A, s in ((L, 1), (Rr, -1)): set_(A[0], f, rotation_euler=deg(4 - 62 * g_, -24 * s * (1 - g_), s * (-31 + 11 * c) * g_)); set_(A[1], f, rotation_euler=deg(-30 + 10 * g_, 14 * s * (1 - g_), 0)); set_(A[2], f, rotation_euler=deg(0, 0, s * (75 + 15 * g_)))
    set_(lL, f, rotation_euler=deg(sw, 0, 0)); set_(lR, f, rotation_euler=deg(-sw, 0, 0))


def frame(f):
    t = t0 + (f - 1) / T.FPS; e, o_ = T.ease, T.out
    dark = e(t, 3.8, 5.3)
    set_(LT["Ceiling"], f, energy=5200 - 4000 * dark); set_(LT["Key"], f, energy=700 - 560 * dark)
    hit = e(t, 7.3, 7.9) if COLOUR else 0; warm = e(t, 13.6, 14.3)
    set_(LT["Found"], f, energy=5600 * hit * (1 + .25 * warm)); set_(LT["Rim"], f, energy=560 * hit); set_(LT["Fill"], f, energy=260 * hit * (1 + .6 * warm))
    BG.inputs[1].default_value = .22 - .12 * dark; BG.inputs[1].keyframe_insert("default_value", frame=f)
    if SHOT == "A":
        k = o_(t, .30, 2.45, 3.2); aim(f, lerp3((0, -4.0, 3.15), (0, -17.5, 7.4), k), lerp3((0, 0, 2.95), (0, 5, 2.5), k), 46, 1, t)
        for (r, c), g_ in TAGS.items(): v = T.pop(t, T.STAMP(r, c), .22, 1.2); set_(g_, f, scale=(max(.001, v),) * 3, rotation_euler=(R(-50 * (1 - v)), 0, 0))
    elif SHOT == "B": k = e(t, 2.2, 4.85); x = -11.5 + 11.5 * k; aim(f, (x, -4.3 - .5 * k, 2.35), (x + .9 * (1 - k), 0, 2.42), 38, .6, t)
    elif SHOT == "C": k = e(t, 5.0, 8.9); aim(f, lerp3((1.0, -15.4, 3.5), (1.28, -13.8, 3.2), k), (1.28, 0, 2.75), 50, 1, t)
    elif SHOT == "D": k = e(t, 8.6, 13.5); aim(f, lerp3((1.15, -14.6, 3.3), (1.15, -14.0, 3.4), k), (1.15, 0, 3.75), 50, 1, t)
    else: k = e(t, 13.5, 16.0); aim(f, lerp3((1.15, -14.4, 3.4), (1.1, -13.0, 3.1), k), (1.13, 0, 3.05), 50, 1, t)
    if not COLOUR: return
    _, hop = kid(t, f); bot(t, f)
    if SHOT == "E": set_(H["head"], f, rotation_euler=_)
    set_(L_, f, energy=170 * (1 - .5 * hit)); fl = T.pop(t, T.FLIP, .55, 1.3); set_(N047, f, rotation_euler=(0, 0, R(540 * fl)), scale=(1 + .35 * sin(math.pi * np.clip((t - T.FLIP) / .5, 0, 1)),) * 3, location=(0, -.66 - .25 * sin(math.pi * np.clip((t - T.FLIP) / .5, 0, 1)), 2.02 + (.30 * max(0., sin(math.pi * np.clip((t - 7.85) / .42, 0, 1))) if SHOT == "C" else hop)))
    set_(wave, f, scale=(max(.02, 5.2 * e(t, T.WAVE - .1, T.WAVE + .95)),) * 3)
    for o in LENS: o.visible_shadow = SHOT == "C" and wave.scale.x < 1.25; o.keyframe_insert("visible_shadow", frame=f)      # his eyes light up as the wave passes them
    for i, c in enumerate(FC): v = T.pop(t, T.CARDS[i], .5, 1.6); set_(c, f, scale=(max(.001, v),) * 3, rotation_euler=(R(3 * sin(1.3 * t + i)), R((-1) ** i * -1.6 + 14 * (1 - v)), R(5 * sin(.9 * t + 2 * i))))
    if SHOT == "E":
        k = o_(t, 13.55, T.CERT, 2.2); fl = 1 - k; set_(CT, f, location=(.35 * sin(5 * fl) * fl, -.93, 7.6 + (1.93 - 7.6) * k + hop), rotation_euler=(R(-8 * k + 25 * fl * sin(6 * fl)), R(16 * sin(7 * fl) * fl), R(20 * sin(5 * fl) * fl)))
        for p, q, v, w, a in CF: d = max(0., t - T.CERT - .02); set_(p, f, location=(q[0] + .3 * sin(2 * d + a[0]), q[1], q[2] - v * d * 1.7), rotation_euler=[float(u) for u in a + w * d])


if arg("--es", 1):                                                  # small glows are seen, not sampled as lamps
    for m in D.materials: m.cycles.emission_sampling = "NONE"
for f in range(0, NF + 2): frame(f)
if LENS and SHOT == "C": print("T eyes open at frame", next(f for f in range(1, NF) if T.ease(t0 + (f - 1) / T.FPS, T.WAVE - .1, T.WAVE + .95) * 5.2 >= 1.25), len(LENS), "lenses")
if COLOUR: blink([o for o in H["root"].children_recursive], [round((b - t0) * T.FPS) + 1 for b in (5.9, 7.72, 8.8, 10.3, 12.6, 14.0, 15.6) if t0 < b < t1])
a, b = (arg("--frames", f"1-{NF}").split("-") + [None])[:2]; out_d = arg("--out", "."); os.makedirs(out_d, exist_ok=True); step = arg("--step", 1); s = S_
s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 95
for f in range(int(a), int(b or a) + 1, step):
    p = os.path.join(out_d, f"{SHOT}_{f:04d}.jpg")
    if os.path.exists(p): continue
    T0 = time.time(); s.frame_set(f); T1 = time.time(); s.render.filepath = p + ".part.jpg"; bpy.ops.render.render(write_still=True); os.replace(p + ".part.jpg", p); print(f"T {SHOT}{f} eval {T1 - T0:.1f} render {time.time() - T1:.1f}", flush=True)
print("DONE", SHOT)
