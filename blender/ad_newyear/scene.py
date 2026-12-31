"""CG layer of one New Year shot: transparent PNGs of the steady camera (the hand shake is added in comp.py).
SHOT=giza blender -b --python blender/ad_newyear/scene.py -- --samples 16 --scale 100 --out DIR"""
import sys, os, struct, math
ADIR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ADIR, os.path.dirname(ADIR)]
from lib import *
import numpy as np, shot as S
from meshkit import sweep
out = arg("--out", "/tmp/air"); os.makedirs(out, exist_ok=True); SUB = 2
reset(); T = [(k / SUB - 1) / S.FPS for k in range((S.N + 2) * SUB)]
ship = D.objects.new("Ship", None); C.collection.objects.link(ship); ship.rotation_mode = "ZYX"
quads = lambda nu, nv, wrap=False: [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv - 1) for i in range(nu if wrap else nu - 1)]


def mesh(name, v, faces, m, uv=None, smooth=True):
    me = D.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], faces); o = D.objects.new(name, me); C.collection.objects.link(o)
    if uv is not None:
        l = me.uv_layers.new(name="UVMap"); idx = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", idx); l.data.foreach_set("uv", np.asarray(uv)[idx].ravel().astype("f4"))
    if smooth: me.shade_smooth()
    setmat(o, m); o.parent = ship; return o


def printed(m, img, base):
    """Print an RGBA image (UV map, clipped) over a base colour."""
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = D.images.load(os.path.join(ADIR, img)); im.extension = "CLIP"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*[srgb(base)[i] for i in range(3)], 1); mx.inputs[7].default_value = (.86, .85, .83, 1)
    nt.links.new(im.outputs[1], mx.inputs[0]); nt.links.new(mx.outputs[2], bs.inputs["Base Color"]); return nt, bs


# ---- hull: body of revolution along X (nose at -X), lightly quilted by its gores
nu, nv = 96, 120; a = np.linspace(0, 2 * np.pi, nu + 1); q = .5 - .5 * np.cos(np.linspace(0, np.pi, nv))
rad_ = lambda q: S.R * (1 - np.abs((q - .42) / np.where(q < .42, .42, .58)) ** np.where(q < .42, 2.25, 2.0)) ** np.where(q < .42, .52, .74)
Q, A = np.meshgrid(q, a, indexing="ij"); r = rad_(Q) * (1 + .006 * np.abs(np.sin(8 * A)))
v = np.stack([(Q - .5) * S.L, -r * np.cos(A), r * np.sin(A)], -1).reshape(-1, 3)                      # A = 0 faces the camera
lw, lh = 11.6, 11.6 * 400 / 2048; X = v[:, 0]; arc = (np.where(A > np.pi, A - 2 * np.pi, A) * S.R).ravel(); side = np.abs(arc) < S.R * np.pi / 2
arc = np.where(side, arc, np.sign(arc) * np.pi * S.R - arc); uv = np.stack([np.where(side, 1, -1) * (X + .9) / lw + .5, (arc + 1.15) / lh + .5], -1)
hull = mat("Hull", "#22252b", rough=.36); nt, bs = printed(hull, "hull_logo.png", "#22252b")
mesh("Hull", v, quads(nu + 1, nv), hull, uv)
bs.inputs["Coat Weight"].default_value = .25; bs.inputs["Coat Roughness"].default_value = .2
band = mat("Red", "#c3161c", rough=.38); orange = mat("Orange", "#ff9500", rough=.4); steel = mat("Steel", "#5a5d61", rough=.35, metal=.9); dark = mat("Glass", "#0b0d10", rough=.08); white = mat("White", "#e9e6e0", rough=.4)
def ring(n, q0, q1, m):
    qq = np.linspace(q0, q1, 8); QQ, AA = np.meshgrid(qq, a, indexing="ij"); rr = rad_(QQ) * (1 + .006 * np.abs(np.sin(8 * AA))) + .012
    mesh(n, np.stack([(QQ - .5) * S.L, -rr * np.cos(AA), rr * np.sin(AA)], -1).reshape(-1, 3), quads(nu + 1, 8), m)
ring("Nose", .0005, .055, band); ring("Belt", .775, .80, orange); ring("Tail", .80, .9995, band)
# ---- four tail fins in an X, with a rudder edge
for k in range(4):
    an = math.pi / 4 + k * math.pi / 2; d = np.array([0, math.cos(an), math.sin(an)]); n = np.array([0, -math.sin(an), math.cos(an)])
    pf = [(.785, .72), (.865, 1.22), (.955, 1.26), (.975, 1.2), (.985, .12)]
    pts = [np.array([(x - .5) * S.L, 0, 0]) + d * S.R * h for x, h in pf]; th = .09
    vv = [p + n * th for p in pts] + [p - n * th for p in pts]; N_ = len(pts)
    fin = mesh("Fin", vv, [tuple(range(N_)), tuple(range(2 * N_ - 1, N_ - 1, -1))] + [(i, i + N_, (i + 1) % N_ + N_, (i + 1) % N_) for i in range(N_)], band, smooth=False)
    b = fin.modifiers.new("b", "BEVEL"); b.width, b.segments = .07, 2
    e = [np.array([(x - .5) * S.L, 0, 0]) + d * S.R * h for x, h in [(.93, 1.262), (.958, 1.275), (.98, 1.2), (.99, .3), (.965, .3)]]
    vv = [p + n * .1 for p in e] + [p - n * .1 for p in e]; N_ = 5
    mesh("Rudder", vv, [tuple(range(5)), tuple(range(9, 4, -1))] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], orange, smooth=False)
# ---- gondola and two engines
def blob(n, loc, size, m, pw=3.2):
    th, ph = np.meshgrid(np.linspace(1e-3, np.pi - 1e-3, 24), np.linspace(0, 2 * np.pi, 41), indexing="ij"); f = lambda c: np.sign(c) * np.abs(c) ** (2 / pw)
    return mesh(n, np.stack([f(np.cos(th)) * size[0] / 2, f(np.sin(th)) * f(np.cos(ph)) * size[1] / 2, f(np.sin(th)) * f(np.sin(ph)) * size[2] / 2], -1).reshape(-1, 3) + loc, quads(41, 24), m)
gz = -S.R - .32; blob("Gondola", (-2.4, 0, gz), (4.4, 1.5, 1.25), white); blob("Windows", (-2.55, 0, gz + .1), (4.25, 1.54, .5), dark, 5)
props = []
for sy in (-1, 1):
    p = np.array([.6, sy * 1.75, gz + .15]); blob("Pod", p, (1.5, .55, .55), steel, 2.4)
    o = sweep("Strut", [(-.4, sy * .6, gz + .1), tuple(p)], .07, 8, steel, 0); o.parent = ship
    e = D.objects.new("Prop", None); C.collection.objects.link(e); e.parent = ship; e.location = p + (.82, 0, 0); props.append(e)
    for k in range(3):
        an = k * 2 * math.pi / 3; b = box("Blade", (.05, .13, .95), (0, -math.sin(an) * .5, math.cos(an) * .5), dark, rot=(an, 0, 0)); b.parent = e
# ---- banner: cloth cache, bars and straps
ns, nx = 90, 70; s, u = np.meshgrid(np.linspace(0, 1, ns), np.linspace(-.5, .5, nx), indexing="ij")
fr = np.array([np.stack(S.banner(t, s, u), -1).reshape(-1, 3) for t in T])
vin = mat("Vinyl", "#ffffff", rough=.6); nt = vin.node_tree; bs = nt.nodes["Principled BSDF"]; im = nt.nodes.new("ShaderNodeTexImage"); im.image = D.images.load(os.path.join(ADIR, "banner.jpg")); im.extension = "EXTEND"
nt.links.new(im.outputs[0], bs.inputs["Base Color"]); tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(im.outputs[0], tr.inputs[0]); ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = .4
nt.links.new(bs.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(im.outputs[0], em.inputs[0]); em.inputs[1].default_value = S.Q["glow"]; ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(ms.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])   # lamps on the cloth at night
nt.links.new(ad.outputs[0], nt.nodes["Material Output"].inputs[0])
def cached(o, frames):
    p = os.path.join(out, o.name + ".mdd")
    with open(p, "wb") as f: f.write(struct.pack(">2i", len(frames), frames.shape[1])); f.write(np.arange(len(frames)).astype(">f4").tobytes()); f.write(frames.astype(">f4").tobytes())
    c = o.modifiers.new("cache", "MESH_CACHE"); c.cache_format, c.filepath, c.interpolation, c.frame_start, c.frame_scale = "MDD", p, "LINEAR", 0, SUB
cached(mesh("Cloth", fr[0], quads(nx, ns), vin, np.stack([(u + .5).ravel(), 1 - s.ravel()], -1)), fr)
def tube(name, paths, rr, m):                                     # paths: (time, points, 3)
    k = np.linspace(0, 2 * np.pi, 9)[:-1]; d = np.gradient(paths, axis=1); d /= np.linalg.norm(d, axis=2, keepdims=True); up = np.where(np.abs(d[..., 2:]) > .8, [1., 0, 0], [0, 0, 1.])
    e1 = np.cross(d, up); e1 /= np.linalg.norm(e1, axis=2, keepdims=True); e2 = np.cross(d, e1)
    vv = paths[:, :, None] + rr * (e1[:, :, None] * np.cos(k)[:, None] + e2[:, :, None] * np.sin(k)[:, None]); cached(mesh(name, vv[0].reshape(-1, 3), quads(8, paths.shape[1], True), m), vv.reshape(len(paths), -1, 3))
g = fr.reshape(len(T), ns, nx, 3); tube("Top bar", g[:, 0], .09, steel); tube("Low bar", g[:, -1], .13, steel)
for i in np.linspace(0, nx - 1, 5).astype(int):
    x0 = (u[0, i]) * S.W; top = np.array([x0 * .93, 0, -rad_(np.array(x0 * .93 / S.L + .5)) + .05]); tube(f"Strap{i}", np.stack([np.broadcast_to(top, (len(T), 3)), g[:, 0, i]], 1), .035, steel)
# ---- fairy lights: round the cloth and in garlands on the hull
bulb = D.materials.new("Bulb"); bulb.use_nodes = True; nb = bulb.node_tree; eb = nb.nodes.new("ShaderNodeEmission"); eb.inputs[0].default_value = (1, .60, .22, 1); eb.inputs[1].default_value = S.Q["bulbs"]; nb.links.new(eb.outputs[0], nb.nodes["Material Output"].inputs[0])
OCT = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
def bulbs(name, c, r_):                                           # c: (frames, points, 3)
    vv = (c[:, :, None] + OCT * r_).reshape(len(c), -1, 3); o = mesh(name, vv[0], [tuple(6 * k + i for i in f_) for k in range(c.shape[1]) for f_ in OF], bulb); o.visible_diffuse = False
    if len(c) > 1: cached(o, vv)
rim = np.concatenate([g[:, ::3, 0], g[:, -1, ::3], g[:, ::-3, -1]], 1); bulbs("Rim lights", rim + np.array([0, -.10, 0]), .075)
tt = np.linspace(0, 1, 40); pts = []
for q0 in np.arange(.14, .74, .10):                               # swags hanging from the ridge down each side
    for sd in (-1, 1):
        A_ = np.pi / 2 + sd * (tt * 2.2); qx = q0 + .05 * np.sin(np.pi * tt); rr = rad_(qx) + .06; pts.append(np.stack([(qx - .5) * S.L, -rr * np.cos(A_), rr * np.sin(A_)], -1)[::2])
bulbs("Hull lights", np.concatenate(pts)[None], .06)
# ---- motion
for f in range(0, S.N + 2):
    x, y, z, yaw, pit, rol = S.pose((f - 1) / S.FPS); ship.location = (x, y, z); ship.rotation_euler = (rol, pit, yaw)
    ship.keyframe_insert("location", frame=f); ship.keyframe_insert("rotation_euler", frame=f)
    for e in props: e.rotation_euler[0] = f * 1.9; e.keyframe_insert("rotation_euler", frame=f)
# ---- light measured from the plate: bright hazy sky, warm bounce, high sun behind the square
wd = D.worlds.new("Sky"); C.scene.world = wd; wd.use_nodes = True; nw = wd.node_tree; tc = nw.nodes.new("ShaderNodeTexCoord"); sp = nw.nodes.new("ShaderNodeSeparateXYZ"); rp = nw.nodes.new("ShaderNodeValToRGB"); mp = nw.nodes.new("ShaderNodeMapRange")
mp.inputs[1].default_value, mp.inputs[2].default_value = -1, 1; el = rp.color_ramp.elements
for p, c in ((.0, S.Q["amb"][2]), (.46, S.Q["amb"][2]), (.52, S.Q["amb"][1]), (.75, S.Q["amb"][0])): e = el[0] if p == 0 else el[1] if p == .46 else el.new(p); e.position = p; e.color = (*c, 1)
nw.links.new(tc.outputs["Generated"], sp.inputs[0]); nw.links.new(sp.outputs[2], mp.inputs[0]); nw.links.new(mp.outputs[0], rp.inputs[0]); nw.links.new(rp.outputs[0], nw.nodes["Background"].inputs[0]); nw.nodes["Background"].inputs[1].default_value = S.Q["sky"]
ld = D.lights.new("Sun", "SUN"); ld.energy, ld.angle, ld.color = S.Q["e"], .02, S.Q["sc"]; lo = D.objects.new("Sun", ld); C.collection.objects.link(lo)
SUN = np.array(S.Q["sun"], float); lo.rotation_euler = Vector(SUN).to_track_quat("Z", "Y").to_euler()
# ---- the solved camera (reference frame); the hand shake is added back in comp.py
cd = D.cameras.new("Cam"); cam = D.objects.new("Cam", cd); C.collection.objects.link(cam); C.scene.camera = cam; h_, w_ = S.Y1 - S.Y0, S.X1 - S.X0
cd.sensor_fit, cd.sensor_height, cd.sensor_width = "VERTICAL", 24, 24; cd.lens = S.F / h_ * 24; cd.shift_x = ((S.X0 + S.X1) / 2 - S.C0[0]) / h_; cd.shift_y = (S.C0[1] - (S.Y0 + S.Y1) / 2) / h_
cam.location = (0, 0, S.EYE); cam.rotation_euler = (math.pi / 2 + math.atan((S.HORIZON - S.C0[1]) / S.F), 0, 0); cd.clip_end = 500
s = C.scene; cycles(int(arg("--samples", 16)), (w_, h_), look="None"); s.render.resolution_percentage = int(arg("--scale", 100)); s.view_settings.view_transform = "Standard"
s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces = 2, 1, 1, 1; s.cycles.denoising_quality = "FAST"
if "--gpu" in sys.argv: gpu()
s.render.fps, s.frame_start, s.frame_end = S.FPS, 1, S.N; s.render.film_transparent = True; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
s.render.use_motion_blur, s.render.motion_blur_shutter, s.render.use_persistent_data = True, .5, True
for spec in arg("--frames", f"1-{S.N}").split(","):
    a_, b_ = (spec.split("-") + [spec])[:2]
    for f in range(int(a_), int(b_) + 1):
        p = os.path.join(out, f"cg_{f:04d}.png")
        if os.path.exists(p) and "--force" not in sys.argv: continue
        bx = S.bounds((f - 1) / S.FPS); s.render.use_border = True; s.render.use_crop_to_border = False; s.render.border_min_x, s.render.border_max_x = [float(np.clip((v - S.X0) / w_, 0, 1)) for v in bx[:2]]; s.render.border_max_y, s.render.border_min_y = [float(np.clip(1 - (v - S.Y0) / h_, 0, 1)) for v in bx[2:]]
        s.frame_set(f); s.render.filepath = p[:-4] + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + ".part.png", p); print("FRAME", f, flush=True)
