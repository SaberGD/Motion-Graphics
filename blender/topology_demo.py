"""Topology lesson: (top) same bend, different edge loops; (bottom) support loops control sharpness,
and a circle that comes from one inset on a quad grid."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from meshkit import *

reset()
SK, WI = mat("Skin", "#e79a6c", rough=.45), mat("Wire", "#1b1f2a", rough=.6)


def wired(o, t=.012):
    """Overlay the control cage's flow: material offset wireframe on the final mesh."""
    o.data.materials.append(WI)
    w = o.modifiers.new("Wire", "WIREFRAME")
    w.thickness, w.use_replace, w.material_offset, w.offset = t, False, 1, .3
    return o


def leg(x, zs, label):
    """Capsule leg + 2-bone armature with automatic-style linear weights."""
    bm = bmesh.new()
    n = 12
    R = lambda z: .34 + .1 * math.exp(-((z - .75) / .5) ** 2) - .06 * math.exp(-(z / .25) ** 2) + .07 * math.exp(-((z + .55) / .4) ** 2) - .08 * max(0, -z - .8)
    rings = [[bm.verts.new((R(z) * math.cos(2 * math.pi * i / n), R(z) * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for z in zs]
    skin(bm, rings)
    o = new_obj("Leg " + label, bm, SK)
    arm = D.armatures.new("Rig")
    a = D.objects.new("Rig", arm)
    C.collection.objects.link(a)
    activate(a)
    bpy.ops.object.mode_set(mode="EDIT")
    up = arm.edit_bones.new("thigh"); up.head, up.tail = (0, 0, 1.4), (0, 0, 0)
    lo = arm.edit_bones.new("shin"); lo.head, lo.tail, lo.parent, lo.use_connect = (0, 0, 0), (0, 0, -1.4), up, True
    bpy.ops.object.mode_set(mode="POSE")
    pb = a.pose.bones["shin"]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (0, 0, 0)
    bpy.ops.object.mode_set(mode="OBJECT")
    vt, vs = o.vertex_groups.new(name="thigh"), o.vertex_groups.new(name="shin")
    for v in o.data.vertices:
        w = max(0, min(1, .5 - v.co.z / .5))
        vs.add([v.index], w, "REPLACE"); vt.add([v.index], 1 - w, "REPLACE")
    md = o.modifiers.new("Armature", "ARMATURE"); md.object = a
    bpy.context.view_layer.update()
    # bend about world Y whatever the bone roll is
    m = pb.matrix.copy()
    pb.matrix = Matrix.Rotation(math.radians(95), 4, "Y") @ m
    s = o.modifiers.new("Sub", "SUBSURF"); s.levels = s.render_levels = 1
    wired(o)
    a.hide_render = True
    a.location = (x, 0, 3.1)
    o.parent = a
    return o


def text(s, loc, size=.24):
    c = D.curves.new("Label", "FONT")
    c.body, c.size, c.align_x = s, size, "CENTER"
    o = D.objects.new("Label", c)
    C.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    setmat(o, mat("Label", "#1b1f2a"))
    return o


ends = [1.4, 1.35]
leg(-3.6, ends + [-1.35, -1.4], "no loops")
leg(0, ends + [.7, 0, -.7] + [-1.35, -1.4], "3 loops")
leg(3.6, ends + [.95, .55, .3, .14, 0, -.14, -.3, -.55, -.95] + [-1.35, -1.4], "dense knee")
for x, t in ((-3.6, "no loops: collapses"), (0, "one knee loop"), (3.6, "dense loops at the joint")):
    text(t, (x - .2, -1, 1.45))


def cube(x, w):
    bm = cube_bm((1.3, 1.3, 1.3))
    if w:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w, segments=2, affect="EDGES", profile=1)
    o = new_obj("Cube", bm, SK, 2)
    wired(o, .008)
    o.location, o.rotation_euler = (x, 0, .1), (0, 0, .6)


for x, w, t in ((-4.6, 0, "no support"), (-2.4, .25, "wide support"), (-.2, .06, "tight = sharp")):
    cube(x, w)
    text(t, (x, -1, -1.05), .2)
bm = bmesh.new()                                 # grid: one inset, scale -> perfect circle
bmesh.ops.create_grid(bm, x_segments=6, y_segments=6, size=1.3)
f = faces_by(bm, lambda c, n: abs(c.x) < .8 and abs(c.y) < .8)
vs = {v for q in f for v in q.verts}
for v in vs:
    if max(abs(v.co.x), abs(v.co.y)) > .8:
        v.co = v.co.normalized() * .87
inset(bm, f, .1)
f = extrude(bm, f, -.35)
o = new_obj("Quad circle", bm, SK, 2)
wired(o, .01)
o.location, o.rotation_euler = (3.6, 0, .1), (math.radians(58), 0, 0)
text("circle from one inset on quads", (3.6, -1, -1.05), .2)

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 4, 0), rotation=(math.pi / 2, 0, 0))
setmat(C.object, mat("BG", "#c9d6df", rough=.9))
world("#dfe8f0", .7)
light("AREA", (-6, -8, 9), (0, 0, 1.5), 1100, size=4)
camera((0, -17, 1.6), (0, 0, 1.55), lens=52)
cycles(64)
render("topology_demo")
