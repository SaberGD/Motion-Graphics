"""Ad "you are not a number": style frames.   blender -b --python blender/ad_number/scene.py -- --shot number|name"""
import sys, os, math
ADIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ADIR))
import maro
from character import *

FONT = os.path.join(ADIR, "../../explainers/assets/kit/fonts/BebasNeue-Regular.ttf")
BRAND = {"cap": "#a80f15", "jacket": "#1a1a20", "rib": "#0f0f13", "shoe2": "#a80f15", "scarf": "#ff8a12", "bag": "#3a3a42", "bag2": "#26262c", "shorts": "#8a8f9c", "strap": "#17171b"}
flat = lambda k, c, r=.75: mat(k, c, rough=r)


def student(pose, grey):
    """The kid without the practice badges, either all grey or in the academy colours."""
    K = build(pose)
    for o in K["B"] + K["H"]:
        n = o.name.split(".")[0]
        if n in ("Badge", "Scarf tail", "Fringe"): o.hide_render = True
    for o in [o for o in D.objects if o.type == "MESH" and o.name.split(".")[0] == "Badge"]: o.hide_render = True
    inv = {m: k for k, m in K["M"].items()}
    for o in [K["root"]] + list(K["root"].children_recursive):
        for sl in (o.material_slots if o.type == "MESH" else []):
            k = inv.get(sl.material)
            if grey: sl.material = K["M"]["lens"] if k == "lens" else flat("Grey eye", "#3c3d40", .25) if k == "eye" else flat("Grey dark", "#4a4b4f") if k in ("hair", "lash", "mouth", "strap", "bag2", "sole", "rib") else flat("Grey light", "#a3a5a9") if k in ("skin", "tee", "shoe", "lace", "rubber", "stitch") else flat("Grey mid", "#707276")
            elif k in BRAND: sl.material = flat("Brand " + k, BRAND[k], .8)
    return K


def tag(text, loc, on=False):
    """Card on the chest: a number for the crowd, a name for the one Maro finds."""
    c = rbox_("Card", (.86, .035, .50), .04, mat("Card on", "#c3161c", rough=.5) if on else flat("Card", "#e9e9e6", .6)); c.location = loc
    if on:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0], loc[1] - .025, loc[2]), rotation=(math.pi / 2, 0, 0)); p = C.object; p.scale = (.76, .44, 1)
        m = D.materials.new("Name"); m.use_nodes = True; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = D.images.load(os.path.join(ADIR, "tex/name.png")); b = m.node_tree.nodes["Principled BSDF"]
        for s in ("Base Color", "Emission Color"): m.node_tree.links.new(t.outputs[0], b.inputs[s])
        b.inputs["Emission Strength"].default_value = .5; setmat(p, m); return
    k = D.curves.new("No", "FONT"); k.body, k.size, k.align_x, k.align_y, k.extrude, k.font = text, .46, "CENTER", "CENTER", .004, D.fonts.load(FONT, check_existing=True)
    o = D.objects.new("No", k); C.collection.objects.link(o); o.location, o.rotation_euler = (loc[0], loc[1] - .024, loc[2]), (math.pi / 2, 0, 0); k.materials.append(flat("Ink", "#17171a", .5))


reset(); shot = arg("--shot", "number"); found = shot == "name"
g = student("idle", True); crowd = D.collections.new("Grey student")
for o in [g["root"]] + list(g["root"].children_recursive):
    for c in list(o.users_collection): c.objects.unlink(o)
    crowd.objects.link(o)
rng = np.random.default_rng(4)
for r in range(9):
    for c in range(-6, 7):
        if (r, c) == (0, 0): continue
        x, y = c * 2.35 + (r % 2) * 1.17, r * 2.5
        if found and r == 0 and c == 1: continue
        e = D.objects.new("Student", None); e.instance_type, e.instance_collection = "COLLECTION", crowd; C.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler.z = rng.normal(0, .035); e.scale = [1 + rng.normal(0, .012)] * 3
        tag(f"{rng.integers(1, 999):03d}", (x, y - .66, 2.02))
if found:
    student("wave", False); tag("", (0, -.66, 2.02), True)
    R = maro.build("idle"); R["root"].location, R["root"].rotation_euler.z, R["root"].scale = (2.15, -1.0, 0), math.radians(-24), [1.12] * 3
else:
    e = D.objects.new("Student", None); e.instance_type, e.instance_collection = "COLLECTION", crowd; C.collection.objects.link(e); tag("047", (0, -.66, 2.02))
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 20, 0)); setmat(C.object, mat("Floor", "#1b1c20" if found else "#4b4d52", rough=.32))
world("#8fa3c4", .09 if found else .22)
light("AREA", (0, 8, 15), (0, 8, 0), 1900 if found else 5200, (.72, .82, 1), 16, "Ceiling")
light("AREA", (-6, -8, 8), (0, 0, 2.6), 120 if found else 700, (.85, .92, 1), 4, "Key")
if found:
    light("SPOT", (-1.5, -7, 10), (.6, -.3, 2), 5200, (1, .78, .55), .6, "Found"); s = D.objects["Found"].data; s.spot_size, s.spot_blend = math.radians(38), .55
    light("AREA", (5, 3.0, 5), (.5, 0, 3), 520, (1, .45, .18), 1.6, "Rim")
cam = camera((1.0 if found else 0, -13.5, 3.5), (1.05 if found else 0, 0, 2.45 if found else 2.7), lens=52 if found else 50, dof=(0, -.6, 3.2), fstop=.55)
C.scene.render.resolution_x = 720; cycles(32, (720, 1280)); C.scene.cycles.denoising_quality = "FAST"; glow(1.0, .28, .5); render("style_" + shot)
