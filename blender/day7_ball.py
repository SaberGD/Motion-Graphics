"""Day 7 warm-up: the same bounce three times. Left: linear keys. Middle: shaped graph. Right: + squash, stretch, colour."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from character import *
from day7_flight import fcurves

N_FR, H = 30, 2.3


def ball(name, x, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.5)
    o = setmat(smooth(C.object), m); o.name = name
    for v in o.data.vertices:
        v.co.z += .5                                        # origin at the contact point, so squash stays on the floor
    o.location.x = x
    return o


def bounce(o, handles=None):
    for f, z in ((1, 0), (1 + N_FR // 2, H), (1 + N_FR, 0)):
        o.location.z = z; o.keyframe_insert("location", index=2, frame=f)
    c = next(c for c in fcurves(o) if c.data_path == "location")
    for k in c.keyframe_points:
        k.interpolation = "LINEAR" if not handles else "BEZIER"
    if handles:                                             # sharp (vector-like) at the floor, long flat handles at the top
        a, b, d = c.keyframe_points
        for k in (a, b, d):
            k.handle_left_type = k.handle_right_type = "FREE"
        T = N_FR / 2
        a.handle_right, a.handle_left = (1 + T / 3, H * 2 / 3), (1 - T / 3, H * 2 / 3)      # exact gravity parabola
        b.handle_left, b.handle_right = (1 + T * 2 / 3, H), (1 + T * 4 / 3, H)
        d.handle_left, d.handle_right = (1 + N_FR - T / 3, H * 2 / 3), (1 + N_FR + T / 3, H * 2 / 3)


if __name__ == "__main__":
    reset()
    ms = [D.materials.new(f"B{i}") for i in range(3)]
    for m, col in zip(ms, ("#8a96a0", "#2a7f8c", "#e8602a")):
        n = N(m); n.p(Base_Color=col, Roughness=.3, Coat_Weight=.4)
    b = [ball(f"Ball {i}", (i - 1) * 2.3, ms[i]) for i in range(3)]
    bounce(b[0]); bounce(b[1], True); bounce(b[2], True)
    for f, s in ((1, .62), (3, 1.0), (5, 1.22), (12, 1.0), (16, 1.0), (20, 1.0), (27, 1.24), (29, 1.05), (31, .62)):
        w = 1 / math.sqrt(s)                                # constant volume
        b[2].scale = (w, w, s); b[2].keyframe_insert("scale", frame=f)
    bs = next(x for x in ms[2].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    for f, c in ((1, "#e8602a"), (16, "#f2c14a"), (31, "#e8602a")):   # any property takes a key
        for l in list(bs.links):
            ms[2].node_tree.links.remove(l)
        bs.default_value = srgb(c); bs.keyframe_insert("default_value", frame=f)
    studio("#8fb5b0")
    camera((0, -13, 2.2), (0, 0, 1.55), lens=60)
    cycles(16, (960, 540))
    s = C.scene; s.render.use_motion_blur, s.render.use_persistent_data = True, True
    s.render.motion_blur_shutter = .35
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 95
    for f in range(1, N_FR + 1):
        s.frame_set(f); s.render.filepath = os.path.join(arg("--out", RENDERS), f"ball_{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
