"""Box-modelling helpers built on bmesh: every helper is one of the edit-mode moves from day 2."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from lib import C, D, activate


def new_obj(name, bm, m=None, subsurf=0, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    o = D.objects.new(name, me)
    C.collection.objects.link(o)
    if m:
        me.materials.append(m)
    if subsurf:
        s = o.modifiers.new("Subdivision", "SUBSURF")
        s.levels = s.render_levels = subsurf
    return o


def skin(bm, rings, caps=(True, True)):
    """Bridge consecutive edge loops (Bridge Edge Loops), optionally capping both ends."""
    out = []
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        out += [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
    for do, r in zip(caps, (rings[0], rings[-1])):
        if do:
            f = bm.faces.new(r)
            if len(r) > 4:                      # inset keeps the subdivided cap flat
                bmesh.ops.inset_region(bm, faces=[f], thickness=min(e.calc_length() for e in f.edges) * .35)
    return out


def lathe(name, prof, n=24, m=None, subsurf=1, caps=(True, True)):
    """Circle -> E, S, E, S... : profile is a list of (radius, z)."""
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof]
    skin(bm, rings, caps)
    return new_obj(name, bm, m, subsurf)


def catmull(pts, k=6, closed=False):
    P = [Vector(p) for p in pts]
    n = len(P)
    g = (lambda i: P[i % n]) if closed else (lambda i: P[max(0, min(n - 1, i))])
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(k):
            t = j / k
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(P[-1])
    return out


def sweep(name, path, rad, n=12, m=None, subsurf=1, closed=False, section=None, caps=(True, True), up=(0, 1, 0)):
    """Chain of extrusions along a path (Ctrl+click extrude / Spin). rad: number, list or f(t).
    section: custom 2D outline [(u, v)] scaled by rad, default circle."""
    P = [Vector(p) for p in path]
    N = len(P)
    sec = section or [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    bm = bmesh.new()
    rings, u = [], None
    for i, p in enumerate(P):
        a = P[(i - 1) % N] if closed or i else P[0]
        b = P[(i + 1) % N] if closed or i < N - 1 else P[-1]
        t = (b - a).normalized()
        if u is None:
            u = Vector(up)
            if abs(u.dot(t)) > .95:
                u = Vector((1, 0, 0))
        u = (u - t * u.dot(t)).normalized()       # parallel transport: no twist
        v = t.cross(u)
        k = i / max(1, N - 1)
        r = rad(k) if callable(rad) else rad[i] if isinstance(rad, (list, tuple)) else rad
        rings.append([bm.verts.new(p + (u * x + v * y) * r) for x, y in sec])
    if closed:
        rings.append(rings[0])
    skin(bm, rings, (False, False) if closed else caps)
    return new_obj(name, bm, m, subsurf)


def mirror(o, axis="X"):
    md = o.modifiers.new("Mirror", "MIRROR")
    md.use_axis = [a == axis for a in "XYZ"]
    md.use_clip = True
    C.view_layer.objects.active = o
    while o.modifiers.find("Mirror") > 0:         # mirror before subdivision
        with C.temp_override(object=o):
            bpy.ops.object.modifier_move_up(modifier="Mirror")
    return o


def solidify(o, t, offset=-1):
    md = o.modifiers.new("Solidify", "SOLIDIFY")
    md.thickness, md.offset = t, offset
    return o


def group(objs, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    """Parent parts to one empty so the whole prop moves as a unit."""
    e = D.objects.new(name, None)
    C.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location, e.rotation_euler, e.scale = loc, [math.radians(a) for a in rot], (scale,) * 3
    return e


def faces_by(bm, f):
    return [x for x in bm.faces if f(x.calc_center_median(), x.normal)]


def extrude(bm, faces, dist=0, move=None, scale=1., individual=False):
    """E (+ move along normal, + S). Returns the new end faces."""
    if individual:
        r = []
        for f in faces:
            r += extrude(bm, [f], dist, move, scale)
        return r
    bm.normal_update()
    n = sum((f.normal for f in faces), Vector()).normalized()
    ex = bmesh.ops.extrude_face_region(bm, geom=faces)["geom"]
    bmesh.ops.delete(bm, geom=[f for f in faces if f.is_valid], context="FACES_ONLY")
    vs = [g for g in ex if isinstance(g, bmesh.types.BMVert)]
    fs = [g for g in ex if isinstance(g, bmesh.types.BMFace)]
    c = sum((v.co for v in vs), Vector()) / len(vs)
    for v in vs:
        v.co = c + (v.co - c) * scale + (Vector(move) if move else n * dist)
    bm.normal_update()
    return fs


def inset(bm, faces, t):
    bmesh.ops.inset_region(bm, faces=faces, thickness=t, use_even_offset=True)
    return faces


def cube_bm(size, cuts=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.normal_update()
    return bm
