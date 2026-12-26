"""Day 3 - non-destructive modelling: array, boolean, bevel, mirror, screw, simple deform, wireframe,
vertex groups, displace. The builders are reused by day 4 (shading) and day 5 (lighting)."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from meshkit import *
sin, cos, pi = math.sin, math.cos, math.pi


def mod(o, name, kind, **kw):
    m = o.modifiers.new(name, kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def helper(o):
    """Boolean operand: drawn as bounds, never rendered."""
    o.display_type = "BOUNDS"
    o.hide_render = True
    return o


def cut(o, tool, op="DIFFERENCE"):
    return mod(o, "Boolean", "BOOLEAN", object=helper(tool), operation=op, solver="EXACT")


def bake(o):
    """Apply all modifiers, top to bottom."""
    activate(o)
    bpy.ops.object.convert(target="MESH")
    return o


def rbox(name, size, loc, r, m=None, seg=4, vertical=False):
    """Box with bevelled edges; vertical=True rounds only the edges parallel to Z."""
    bm = cube_bm(size)
    e = [x for x in bm.edges if abs((x.verts[0].co - x.verts[1].co).normalized().z) > .9] if vertical else bm.edges[:]
    bmesh.ops.bevel(bm, geom=e, offset=r, segments=seg, affect="EDGES", profile=.5)
    o = new_obj(name, bm, m, smooth=False)
    o.location = loc
    return o


def join_mesh(objs, name):
    return join(objs, name)


# ---- props --------------------------------------------------------------
def chocolate():
    bm = cube_bm((1, .7, .22))
    top = faces_by(bm, lambda c, n: n.z > .9)
    inset(bm, top, .06)
    top = faces_by(bm, lambda c, n: n.z > .9 and abs(c.x) < .1 and abs(c.y) < .1)
    top = extrude(bm, top, .12, scale=.86)
    inset(bm, top, .06)
    extrude(bm, faces_by(bm, lambda c, n: n.z > .9 and c.z > .2 and abs(c.x) < .1 and abs(c.y) < .1), -.03, scale=.97)
    o = new_obj("Chocolate", bm, smooth=False)
    mod(o, "Array X", "ARRAY", count=3, use_merge_vertices=True)
    b = mod(o, "Array Y", "ARRAY", count=6, use_merge_vertices=True)
    b.relative_offset_displace = (0, 1, 0)
    # a bite: displaced sphere boolean
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=.95, location=(2.3, 3.7, .1))
    s = C.object
    t = D.textures.new("bite", "VORONOI"); t.noise_scale = .45
    mod(s, "Displace", "DISPLACE", texture=t, strength=.35)
    s.parent = o
    mod(o, "Bevel", "BEVEL", width=.018, segments=3, limit_method="ANGLE")
    cut(o, s)
    return [o], (1, 1.75, .1)


def gameboy():
    """Everything is cut out of one box."""
    parts = {}
    body = rbox("GB body", (2.4, 4, .62), (0, 0, 0), .16, seg=5, vertical=True)
    # grip grooves: array + mirror on the cutter
    g = box("GB grooves", (.16, .05, .8), (1.2, -.2, 0))
    a = mod(g, "Array", "ARRAY", count=11); a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = (0, -.14, 0)
    bpy.context.view_layer.update()
    mod(g, "Mirror", "MIRROR", mirror_object=body)
    cut(body, g)
    scr = rbox("GB screen cut", (1.95, 1.65, .16), (0, .95, .31), .12, vertical=True)
    def plus(n, w, l, z, h):
        x = box(n, (l, w, h), (-.62, -.75, z)); y = box(n, (w, l, h), (-.62, -.75, z))
        mod(x, "Boolean", "BOOLEAN", object=y, operation="UNION", solver="EXACT"); bake(x)
        D.objects.remove(y)
        return x
    pc = plus("GB pad cut", .25, .72, .31, .2)
    def btns(n, r, h, z, seg=20):
        out = []
        for x, y in ((.38, -.72), (.68, -.42), (.98, -.72), (.68, -1.02)):
            bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=h, location=(x, y, z)); out.append(C.object)
        return join(out, n)
    bc = btns("GB button cut", .165, .2, .31, 32)
    sp = []
    for x in (-.3, .12):
        b = rbox("GB start", (.34, .11, .2), (x, -1.45, .31), .05, vertical=True); b.rotation_euler.z = .45; sp.append(b)
    sc = join(sp, "GB start cut")
    spk = box("GB speaker", (.045, .5, .2), (.55, -1.62, .31)); spk.rotation_euler.z = -.5
    a = mod(spk, "Array", "ARRAY", count=5); a.relative_offset_displace = (2.6, 0, 0)
    for c in (scr, pc, bc, sc, spk):
        cut(body, c)
    mod(body, "Bevel", "BEVEL", width=.022, segments=3, limit_method="ANGLE")
    bez = rbox("GB bezel", (1.9, 1.6, .06), (0, .95, .262), .1, vertical=True)
    lcd = rbox("GB screen", (1.2, 1.05, .05), (0, .97, .278), .03, vertical=True)
    pad = plus("GB pad", .2, .66, .32, .16)
    bt = btns("GB buttons", .145, .16, .32, 32)
    st = []
    for x in (-.3, .12):
        b = rbox("GB st", (.31, .08, .12), (x, -1.45, .29), .038, vertical=True); b.rotation_euler.z = .45; st.append(b)
    st = join(st, "GB start btn")
    for o in (pad, bt, st, lcd, bez):
        mod(o, "Bevel", "BEVEL", width=.018, segments=3, limit_method="ANGLE")
    return [body, bez, lcd, pad, bt, st, g, scr, pc, bc, sc, spk], (0, 0, 0)


def thread(name, r, depth, pitch, length, inner=False):
    """Screw modifier: a sharp tooth profile spun and lifted."""
    s = 1 if inner else -1
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((r + s * depth, 0, 0), (r, 0, pitch * .42), (r, 0, pitch * .58), (r + s * depth, 0, pitch))]
    for a, b in zip(v, v[1:]):
        bm.edges.new((a, b))
    o = new_obj(name, bm, smooth=False)
    mod(o, "Screw", "SCREW", screw_offset=pitch, iterations=int(length / pitch), steps=48, render_steps=48, use_merge_vertices=True, merge_threshold=.0005, use_smooth_shade=False)
    return o


def hexhead(name, r, h, z):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=h, location=(0, 0, z))
    o = C.object
    o.name = name
    bpy.ops.object.transform_apply()
    # chamfer = intersection with a flattened cone, exactly like a turned bolt
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r * 1.42, radius2=r * .9, depth=h * 1.02, location=(0, 0, z))
    c1 = C.object
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r * .9, radius2=r * 1.42, depth=h * 1.02, location=(0, 0, z))
    c2 = C.object
    cut(o, c1, "INTERSECT"); cut(o, c2, "INTERSECT")
    mod(o, "Bevel", "BEVEL", width=.02, segments=2, limit_method="ANGLE")
    bake(o)
    D.objects.remove(c1); D.objects.remove(c2)
    return o


def bolt():
    t = thread("Bolt thread", .43, .1, .2, 2.7)
    core = lathe("Bolt core", [(.30, -.12), (.34, -.02), (.34, 2.75), (.42, 2.8), (.42, 3.6)], 48, subsurf=0)
    return [t, core, hexhead("Bolt head", .82, .52, 3.8)], (0, 0, 2)


def nut():
    o = hexhead("Nut", .82, .55, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.44, depth=2)
    c = C.object
    cut(o, c); mod(o, "Bevel", "BEVEL", width=.015, segments=2, limit_method="ANGLE"); bake(o)
    D.objects.remove(c)
    t = thread("Nut thread", .37, .09, .137, .55, inner=True)
    t.location.z = -.275
    return [o, t], (0, 0, 0)


def bulb():
    """Lathe = screw modifier at 360 with a subdivided profile."""
    bm = bmesh.new()
    p = [(.42, 0), (.44, .25), (.62, .62), (.93, 1.05), (1.0, 1.55), (.78, 2.12), (.35, 2.42), (0, 2.47)]
    v = [bm.verts.new((x, 0, z)) for x, z in p]
    for a, b in zip(v, v[1:]):
        bm.edges.new((a, b))
    glass = new_obj("Bulb glass", bm)
    mod(glass, "Subdivision", "SUBSURF", levels=3, render_levels=3)
    mod(glass, "Lathe", "SCREW", steps=64, render_steps=64, use_merge_vertices=True, use_normal_calculate=True, use_smooth_shade=True)
    mod(glass, "Solidify", "SOLIDIFY", thickness=.025)
    base = thread("Bulb base", .47, .05, .15, .75)
    base.location.z = -.72
    core = lathe("Bulb core", [(.1, -1.0), (.2, -.98), (.38, -.78), (.425, -.7), (.425, .02), (.3, .06)], 48, subsurf=0)
    stem = lathe("Bulb stem", [(.3, .03), (.2, .12), (.1, .6), (.13, .8), (.05, .85)], 24, subsurf=1)
    fil = sweep("Bulb filament", [(-.38 + .76 * i / 160, .035 * cos(i * .9), 1.45 + .035 * sin(i * .9) + .06 * sin(i / 160 * pi)) for i in range(161)], .011, 6, subsurf=0)
    w = [sweep("Bulb wire", catmull([(s * .06, 0, .75), (s * .18, 0, 1.1), (s * .38, 0, 1.45)], 5), .014, 6, subsurf=0) for s in (-1, 1)]
    return [glass, base, core, stem, fil, join(w, "Bulb wires")], (0, 0, 1)


def cheese():
    bm = bmesh.new()
    pts = [(0, 0), (3, -.95), (3.1, -.3), (3.1, .3), (3, .95)]
    lo = [bm.verts.new((x, y, 0)) for x, y in pts]
    hi = [bm.verts.new((x, y, 1.15)) for x, y in pts]
    skin_f = [bm.faces.new((lo[i], lo[(i + 1) % 5], hi[(i + 1) % 5], hi[i])) for i in range(5)]
    bm.faces.new(lo); bm.faces.new(hi)
    o = new_obj("Cheese", bm, smooth=False)
    rnd = random.Random(11)
    hs = []
    for x, y, z, r in ((2.9, -.6, .35, .34), (1.5, -.5, .9, .3), (2.2, -.72, .3, .2), (2.3, .1, 1.15, .36), (1.2, .1, 1.2, .2), (2.9, .4, 1.1, .24),
                       (3.1, .35, .45, .3), (.9, -.3, .3, .2), (2.0, -.6, .75, .15), (3.12, -.1, .2, .16), (1.7, .5, .5, .3), (2.75, -.35, 1.15, .13)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=(x, y, z)); hs.append(C.object)
    s = join(hs, "Cheese holes")
    cut(o, s)
    mod(o, "Bevel", "BEVEL", width=.03, segments=3, limit_method="ANGLE")
    return [o, s], (1.8, 0, .55)


def twist():
    """Bar -> subdivide -> twist -> bend 360 -> bevel: a rope ring."""
    bm = cube_bm((.42, .42, 6.4))
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1], cuts=160)
    o = new_obj("Twist ring", bm, smooth=False)
    mod(o, "Bevel", "BEVEL", width=.09, segments=3, limit_method="ANGLE", angle_limit=.9)
    mod(o, "Twist", "SIMPLE_DEFORM", deform_method="TWIST", deform_axis="Z", angle=math.radians(360 * 4))
    bpy.ops.object.empty_add(location=(0, 0, 0))
    mod(o, "Bend", "SIMPLE_DEFORM", deform_method="BEND", deform_axis="X", angle=2 * pi)
    return [o], (0, 0, 0)


def wire_tower():
    """Twist + wireframe, thickness driven by a vertex group that fades to the top."""
    bm = cube_bm((1, 1, 3))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > .3], cuts=3)
    o = new_obj("Wire tower", bm, smooth=False)
    vg = o.vertex_groups.new(name="fade")
    for v in o.data.vertices:
        vg.add([v.index], max(0, min(1, .5 - v.co.z / 3)), "REPLACE")
    mod(o, "Twist", "SIMPLE_DEFORM", deform_method="TWIST", deform_axis="Z", angle=math.radians(120))
    mod(o, "Wireframe", "WIREFRAME", thickness=.09, vertex_group="fade", thickness_vertex_group=.25)
    return [o], (0, 0, 0)


BUILD = dict(chocolate=chocolate, gameboy=gameboy, bolt=bolt, nut=nut, bulb=bulb, cheese=cheese, twist=twist, wire=wire_tower)
# floating layout shared by days 3-5
LAYOUT = dict(chocolate=((-1.9, .3, 3.9), (62, 14, 8), .62), gameboy=((3.55, .1, 2.6), (72, 14, -20), .72),
              bolt=((1.45, .4, 4.2), (30, 48, 0), .78), nut=((-.35, .6, 5.4), (55, 28, 0), .72),
              bulb=((-.1, -.9, 1.55), (28, 38, 0), .72), cheese=((-2.9, -.7, 1.15), (12, -14, 28), .66),
              twist=((-4.25, .2, 3.6), (15, 25, 60), .72), wire=((5.6, 1.2, 4.6), (20, -28, 0), .62))


def assemble(only=None):
    out = {}
    for k, f in BUILD.items():
        if only and k not in only:
            continue
        parts, c = f()
        bpy.context.view_layer.update()
        e = D.objects.new(k, None)
        C.collection.objects.link(e)
        e.location = c
        bpy.context.view_layer.update()
        for o in parts:
            if o.parent is None:
                w = o.matrix_world.copy()
                o.parent = e
                o.matrix_world = w
        loc, rot, s = LAYOUT[k]
        e.location, e.rotation_euler, e.scale = loc, [math.radians(a) for a in rot], (s,) * 3
        out[k] = parts
    return out


if __name__ == "__main__":
    reset()
    P = assemble()
    clay = mat("Clay", "#c9c6c2", rough=.45)
    for ps in P.values():
        for o in ps:
            setmat(o, clay)
    bpy.ops.mesh.primitive_plane_add(size=60)
    setmat(C.object, mat("Floor", "#8d93a0", rough=.6))
    world("#aab6cc", .5)
    light("AREA", (-6, -7, 9), (0, 0, 2.5), 1300, (1, .93, .85), 4)
    light("AREA", (8, -2, 5), (0, 0, 3), 350, (.7, .82, 1), 4)
    light("AREA", (0, 8, 7), (0, 0, 3), 500, size=3)
    camera((0, -13.5, 3.6), (.35, 0, 3.0), lens=42)
    cycles(96)
    render("day3_modifiers")
