"""Lesson 02 done the teacher's way: cube -> quad sphere -> half + Mirror -> inset eye / mouth loops -> extrude nose, ear, neck.
Four stages left to right, wireframe on clay."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from character import *

EYE_C, ZIPPED = V((.40, 0, .0)), 1e-4


def loops_around(bm, faces):
    es = {e for f in faces for e in f.edges if sum(g in faces for g in e.link_faces) == 1}
    return {v for e in es for v in e.verts}


def circle(verts, c, r, rz=None):
    """Loop Tools > Circle with Flatten off: only x and z change, the surface depth stays."""
    vs = sorted(verts, key=lambda v: math.atan2(v.co.z - c.z, v.co.x - c.x))
    a0 = sum(math.atan2(v.co.z - c.z, v.co.x - c.x) - 2 * pi * i / len(vs) for i, v in enumerate(vs)) / len(vs)
    for i, v in enumerate(vs):
        a = a0 + 2 * pi * i / len(vs)
        v.co.x, v.co.z = c.x + r * cos(a), c.z + (rz or r) * sin(a)


def stage(k):
    bm = cube_bm((2, 2, 2), 7)
    front = {}
    for f in bm.faces:
        c = f.calc_center_median()
        if c.y < -.99:
            front[(int((c.x + 1) * 4) - 4, int((c.z + 1) * 4))] = f            # column from the centre, row from the bottom
    eye = [front[i, j] for i in (1, 2) for j in (3, 4)]
    mouth, nose = [front[0, 1], front[1, 1]], [front[0, 2]]
    for v in bm.verts:                                                          # even quad sphere
        v.co = V([math.tan(a * pi / 4) for a in v.co]).normalized()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0], context="FACES")
    if k >= 1:
        for r in (.33, .285, .245):                                             # eye socket loops
            bmesh.ops.inset_region(bm, faces=eye, thickness=.03, use_boundary=True)
            circle(loops_around(bm, eye), EYE_C, r)
        bmesh.ops.delete(bm, geom=eye, context="FACES")
        for t, w, h in ((.05, .30, .115), (.03, .245, .072), (.02, .215, .012)):       # lips: loops end on the mirror plane
            bmesh.ops.inset_region(bm, faces=mouth, thickness=t, use_boundary=False)
            vs = {v for f in mouth for v in f.verts}
            x1 = max(v.co.x for v in vs); zm = sum(v.co.z for v in vs) / len(vs); hz = max(abs(v.co.z - zm) for v in vs)
            for v in vs:
                q = v.co.x / x1
                v.co.x = q * w
                v.co.z = -.53 + (v.co.z - zm) / hz * h * math.sqrt(max(.10, 1 - q * q * .9)) + .05 * q * q
        g = bmesh.ops.extrude_face_region(bm, geom=mouth)["geom"]
        bmesh.ops.translate(bm, vec=(0, .30, 0), verts=[v for v in g if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.delete(bm, geom=[f for f in mouth if f.is_valid], context="FACES")
        bmesh.ops.inset_region(bm, faces=nose, thickness=.03, use_boundary=False)
        g = bmesh.ops.extrude_face_region(bm, geom=nose)["geom"]
        nv = [v for v in g if isinstance(v, bmesh.types.BMVert)]
        bmesh.ops.delete(bm, geom=[f for f in nose if f.is_valid], context="FACES")
        for v in nv:
            up = v.co.z > -.26
            v.co += V((-.35 * v.co.x, -.05 if up else -.16, .02 if up else .015))
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.x) < ZIPPED for v in f.verts)], context="FACES")
    if k >= 2:                                                                  # ear, neck, then "proportional editing"
        side = [f for f in bm.faces if (lambda c: c.x > .85 and abs(c.y + .02) < .28 and -.30 < c.z < .30)(f.calc_center_median())]
        def ring(faces, r, d, lean):
            """Lay the faces on a disc of radius r standing off the skull, opened toward the front."""
            rim_ = loops_around(bm, faces)
            for v in {v for f in faces for v in f.verts}:
                a, q = math.atan2(v.co.z, v.co.y - ear_y), math.hypot(v.co.z, v.co.y - ear_y)
                q = r if v in rim_ else r * .5 * (q > .02)
                y = q * cos(a)
                v.co = V((.94 + d + lean * (y + r), ear_y + y * .85, -.02 + q * sin(a) * 1.12))
        ear_y = -.02
        for r_, d, lean in ((.15, .02, .15), (.25, .05, .45), (.27, .10, .50)):
            g = bmesh.ops.extrude_face_region(bm, geom=side)["geom"]
            old = side
            side = [f for f in g if isinstance(f, bmesh.types.BMFace)]
            bmesh.ops.delete(bm, geom=[f for f in old if f.is_valid], context="FACES")
            ring(side, r_, d, lean)
        for r_, d in ((.21, .10), (.17, .03)):
            bmesh.ops.inset_region(bm, faces=side, thickness=.02, use_boundary=True)
            ring(side, r_, d, .50)
        bot = [f for f in bm.faces if (lambda c: c.z < -.80 and abs(c.x) < .40 and -.25 < c.y < .55)(f.calc_center_median())]
        rim = loops_around(bm, bot)
        bmesh.ops.delete(bm, geom=bot, context="FACES")
        es = [e for e in bm.edges if e.is_boundary and all(v in rim for v in e.verts) and not all(abs(v.co.x) < ZIPPED for v in e.verts)]
        for z, w in ((-1.0, .33), (-1.13, .29), (-1.28, .31)):
            r = bmesh.ops.extrude_edge_only(bm, edges=es)["geom"]
            es = [e for e in r if isinstance(e, bmesh.types.BMEdge)]
            vs = {v for e in es for v in e.verts}
            for v in vs:
                a = math.atan2(v.co.y - .12, v.co.x)
                v.co = V((w * cos(a) if v.co.x > ZIPPED else 0, .12 + w * sin(a), z))
        for v in bm.verts:
            if v.co.z > -.99:
                q = v.co.copy()
                low = max(0, -q.z)
                if q.x < .93:
                    v.co.x *= 1 - .20 * low ** 1.8
                v.co += q.normalized() * .10 * g3(q, (.58, -.68, -.40), .27)
                v.co.y -= .05 * g3(q, (0, -.85, -.53), (.2, .5, .10)) + .04 * g3(q, (0, -.7, -.74), (.2, .5, .12))
                v.co.y += .05 * g3(q, (.4, -.9, 0), (.3, .5, .3))
    if k >= 3:                                                                  # eyelid loops: extrude the socket rim inward
        es = [e for e in bm.edges if e.is_boundary and all((v.co - V((EYE_C.x, v.co.y, EYE_C.z))).length < .30 and v.co.x > .05 for v in e.verts)]
        for dy, s in ((-.012, .95), (.05, .93)):
            r = bmesh.ops.extrude_edge_only(bm, edges=es)["geom"]
            es = [e for e in r if isinstance(e, bmesh.types.BMEdge)]
            for v in {v for e in es for v in e.verts}:
                v.co.x, v.co.z = EYE_C.x + (v.co.x - EYE_C.x) * s, EYE_C.z + (v.co.z - EYE_C.z) * s * .97
                v.co.y += dy
    for v in bm.verts:                                                          # Mirror clipping
        if abs(v.co.x) < .004:
            v.co.x = 0
    print("stage", k, "faces", len(bm.faces), "non-quads", sum(len(f.verts) != 4 for f in bm.faces))
    return bm


if __name__ == "__main__":
    reset()
    clay, ink, eye_m = mat("Clay", "#c98f6b", rough=.5), mat("Ink", "#26343a", rough=.6), mat("Eye", "#f3efe8", rough=.15)
    for k in range(4):
        x = (k - 1.5) * 2.72
        o = new_obj(f"Head {k}", stage(k), clay)
        for name, kind in (("Mirror", "MIRROR"), ("Subsurf", "SUBSURF")):
            m = o.modifiers.new(name, kind)
            if kind == "MIRROR":
                m.use_clip, m.merge_threshold = True, .002
            else:
                m.levels = m.render_levels = 2
        # cage edges projected on the smooth surface: convert at level 0/1 topology by tagging original edges
        activate(o); bpy.ops.object.modifier_apply(modifier="Mirror")
        w = o.copy(); w.data = o.data.copy(); C.collection.objects.link(w); w.name = "Wire"
        w.modifiers.clear()
        ss = w.modifiers.new("S", "SUBSURF"); ss.levels = ss.render_levels = 2
        bake_mod(w)
        n0 = len(o.data.vertices)
        vmap = [v.co.copy() for v in w.data.vertices]
        me = w.data; adj = {}
        for e in me.edges:
            adj.setdefault(e.vertices[0], []).append(e.vertices[1]); adj.setdefault(e.vertices[1], []).append(e.vertices[0])
        from mathutils.kdtree import KDTree
        bm = bmesh.new()
        segs = []
        for e in o.data.edges:                                                   # level-2 subdivision keeps cage verts first and splits each edge in 4
            a, b = e.vertices
            paths = [[a]]
            for _ in range(4):
                paths = [p + [q] for p in paths for q in adj[p[-1]] if q not in p]
            good = [p for p in paths if p[-1] == b]
            if good:
                tgt = lambda p: sum((vmap[q] - vmap[a].lerp(vmap[b], i / 4)).length for i, q in enumerate(p))
                segs.append(min(good, key=tgt))
        cu = D.curves.new("Lines", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth, cu.bevel_resolution = .0052, 1
        for p in segs:
            sp = cu.splines.new("POLY"); sp.points.add(4)
            for pt, q in zip(sp.points, p):
                pt.co = (*vmap[q], 1)
        lo = D.objects.new("Lines", cu); C.collection.objects.link(lo); cu.materials.append(ink)
        D.objects.remove(w)
        grp = [o, lo]
        if k == 3:
            for s in (1, -1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=.27, location=(s * .285, -.645, 0), rotation=(pi / 2, 0, 0))
                grp.append(setmat(smooth(C.object), eye_m))
        for g in grp:
            r = Matrix.Rotation(rad(24), 4, "Z")
            g.matrix_world = Matrix.Translation((x, 0, 1.35)) @ r @ g.matrix_world
    studio("#7d9aa0")
    camera((0, -17, 1.75), (0, 0, 1.25), lens=52)
    cycles(64, (1920, 560))
    render("head_topology")
