"""CG layer of the banner ad: transparent PNGs with the shadow it casts on the real facade.
blender -b --python blender/ad_banner/scene.py -- --frames 1-240 --samples 24 --out DIR"""
import sys, os, struct, math
ADIR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ADIR, os.path.dirname(ADIR)]
from lib import *
import numpy as np, shot as S
from mathutils import Matrix

out = arg("--out", "/tmp/ad"); os.makedirs(out, exist_ok=True)
SUB = 2                                                            # cache samples per frame, for motion blur


def cached(name, frames, faces, uv=None, m=None):
    """Mesh whose vertices come from an MDD file (deformation blur works, no per-frame Python)."""
    me = D.meshes.new(name); me.from_pydata(frames[0].tolist(), [], faces); o = D.objects.new(name, me); C.collection.objects.link(o)
    if uv is not None:
        l = me.uv_layers.new(name="UVMap"); idx = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", idx); l.data.foreach_set("uv", uv[idx].ravel().astype("f4"))
    p = os.path.join(out, name + ".mdd")
    with open(p, "wb") as f:
        f.write(struct.pack(">2i", len(frames), frames.shape[1])); f.write(np.arange(len(frames)).astype(">f4").tobytes()); f.write(frames.astype(">f4").tobytes())
    c = o.modifiers.new("cache", "MESH_CACHE"); c.cache_format, c.filepath, c.interpolation = "MDD", p, "LINEAR"
    c.frame_start, c.frame_scale = 0, SUB
    me.shade_smooth()
    if m: setmat(o, m)
    return o


def grid(nu, nv):
    return [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]


reset()
T = [(k / SUB - 1) / S.FPS for k in range((S.N + 2) * SUB)]       # cache sample k  <->  frame k/SUB
# ---- cloth
nx, ns = 64, 420
x = np.linspace(-S.W / 2, S.W / 2, nx + 1); s = np.linspace(0, S.L, ns + 1); gs, gx = np.meshgrid(s, x, indexing="ij")
fr = np.array([np.stack(S.banner(t, gs, gx), -1).reshape(-1, 3) for t in T])
uv = np.stack([(gx / S.W + .5).ravel(), 1 - (gs / S.L).ravel()], -1)
cl = mat("Vinyl", "#ffffff", rough=.55)
nt = cl.node_tree; bs = nt.nodes["Principled BSDF"]
im = nt.nodes.new("ShaderNodeTexImage"); im.image = D.images.load(os.path.join(ADIR, "art.png")); im.extension = "EXTEND"
geo = nt.nodes.new("ShaderNodeNewGeometry"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
mx.inputs[7].default_value = (.30, .29, .28, 1)                    # unprinted back
nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(im.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
wv = nt.nodes.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 3; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .05
nt.links.new(wv.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bs.inputs["Normal"])
cached("cloth", fr, grid(nx, ns), uv, cl)
# ---- metal: top bar, arms into the cornice, core of the roll
steel = mat("Steel", "#3b3d40", rough=.38, metal=.9)
sweep_ = lambda n, a, b, r: __import__("meshkit").sweep(n, [a, b], r, 14, steel, 0)
sweep_("Top bar", (-S.W / 2 - .2, S.Y0 + .06, S.TOP + .03), (S.W / 2 + .2, S.Y0 + .06, S.TOP + .03), .07)
for i in range(6):
    X = (i / 5 - .5) * (S.W - .3)
    sweep_("Arm", (X, S.Y0 + .06, S.TOP + .03), (X, S.D + .05, S.TOP + .33), .04)
    box("Clamp", (.16, .2, .2), (X, S.Y0 + .05, S.TOP + .01), steel, bevel=.02)
a = np.linspace(0, 2 * np.pi, 17)[:-1]
co = []
for t in T:
    c = S.core(t); co.append(np.concatenate([p + np.stack([0 * a, S.R0 * .9 * np.cos(a), S.R0 * .9 * np.sin(a)], -1) for p in c]))
F = [(j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i) for j in range(2) for i in range(16)] + [tuple(range(16)), tuple(range(32, 48))]
cached("core", np.array(co), F, None, steel)
# ---- paper confetti fired from both ends of the bar when the banner lands
rng = np.random.default_rng(5); n = 420
side = rng.integers(0, 2, n) * 2 - 1; t0 = S.T1 + rng.uniform(0, .16, n)
p0 = np.stack([side * (S.W / 2 + .1), np.full(n, S.Y0 - .1), np.full(n, S.TOP)], -1)
sp = rng.uniform(4, 13, n); az = rng.normal(0, .55, n); up = rng.uniform(.35, 1.25, n)
v0 = np.stack([-side * sp * np.cos(up) * np.cos(az) * rng.uniform(-.25, 1, n), -sp * np.cos(up) * rng.uniform(.1, .8, n), sp * np.sin(up)], -1)
k, vt = rng.uniform(1.6, 2.6, n), np.stack([np.full(n, .25), np.zeros(n), -rng.uniform(1.5, 2.9, n)], -1)
size, ax, ph, om = rng.uniform(.05, .1, n), rng.normal(size=(n, 3)), rng.uniform(0, 6.3, n), rng.uniform(5, 13, n)
ax /= np.linalg.norm(ax, axis=1)[:, None]; e1 = np.cross(ax, [0, 0, 1.]); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(ax, e1)
pf = []
for t in T:
    d = np.clip(t - t0, 0, None)[:, None]
    p = p0 + vt * d + (v0 - vt) * (1 - np.exp(-k[:, None] * d)) / k[:, None]
    p[:, 0] += .25 * np.sin(ph + 2.2 * d[:, 0]) * np.minimum(d[:, 0], 1); p[:, 1] += .2 * np.cos(ph * 2 + 1.8 * d[:, 0]) * np.minimum(d[:, 0], 1)
    p[:, 1] = np.minimum(p[:, 1], S.D - .1)
    an = (ph + om * d[:, 0])[:, None]; z = (size * (d[:, 0] > 0))[:, None]
    u, v = (e1 * np.cos(an) + e2 * np.sin(an)) * z, ax * z * .6
    pf.append(np.stack([p - u - v, p + u - v, p + u + v, p - u + v], 1).reshape(-1, 3))
pc = cached("paper", np.array(pf), [tuple(range(4 * i, 4 * i + 4)) for i in range(n)])
for c in ("#c3161c", "#ff9500", "#f4efe8", "#7d0a0f"):
    pc.data.materials.append(mat("Paper " + c, c, rough=.6))
pc.data.polygons.foreach_set("material_index", rng.integers(0, 4, n)); pc.data.shade_flat()
# ---- the real wall, as a shadow catcher only
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, S.D, 8.65), rotation=(math.pi / 2, 0, 0)); w = C.object; w.scale = (17, 17.3, 1); w.is_shadow_catcher = True
setmat(w, mat("Wall", "#c79a86", rough=.9))
# ---- light: the same panorama, turned so the facade is +Y
wd = D.worlds.new("Piazza"); C.scene.world = wd; wd.use_nodes = True; nw = wd.node_tree
ev = nw.nodes.new("ShaderNodeTexEnvironment"); ev.image = D.images.load(os.path.join(ADIR, "../assets/piazza_bologni_2k.hdr"))
mp = nw.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = rad(90 - S.AZ0) if "rad" in globals() else math.radians(90 - S.AZ0); tc = nw.nodes.new("ShaderNodeTexCoord")
nw.links.new(tc.outputs["Generated"], mp.inputs[0]); nw.links.new(mp.outputs[0], ev.inputs[0]); nw.links.new(ev.outputs[0], nw.nodes["Background"].inputs[0])
nw.nodes["Background"].inputs[1].default_value = float(arg("--light", 1.))
# ---- camera from shot.cam
cd = D.cameras.new("Phone"); cam = D.objects.new("Phone", cd); C.collection.objects.link(cam); C.scene.camera = cam
cd.sensor_fit, cd.sensor_height, cam.rotation_mode = "VERTICAL", 24, "QUATERNION"; cam.location = (0, 0, S.CH)
for f in range(0, S.N + 2):
    y, p, r, vf = [math.radians(float(v)) for v in S.cam(f)]
    cam.rotation_quaternion = (Matrix.Rotation(-y, 3, "Z") @ Matrix.Rotation(math.pi / 2 + p, 3, "X") @ Matrix.Rotation(-r, 3, "Z")).to_quaternion()
    cam.keyframe_insert("rotation_quaternion", frame=f); cd.lens = 12 / math.tan(vf / 2); cd.keyframe_insert("lens", frame=f)
s = C.scene; cycles(int(arg("--samples", 24)), S.RES, look="None"); s.view_settings.view_transform = "Standard"
s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 2, 2, 2; s.cycles.denoising_quality = "FAST"
s.render.fps, s.frame_start, s.frame_end = S.FPS, 1, S.N
s.render.film_transparent = True; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
s.render.use_motion_blur, s.render.motion_blur_shutter, s.render.use_persistent_data = True, .5, True
for spec in arg("--frames", f"1-{S.N}").split(","):
    a_, b_ = (spec.split("-") + [spec])[:2]
    for f in range(int(a_), int(b_) + 1):
        p = os.path.join(out, f"cg_{f:04d}.png")
        if os.path.exists(p) and "--force" not in sys.argv: continue
        s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
