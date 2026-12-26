"""Day 7: the aircraft flies. 120 frames, 24 fps, perfect loop.
Parent hierarchy: Path > Bank > Aircraft > propeller / control surfaces / pilot / scarf.
The plane stays near the origin and the cloud field slides past it (treadmill trick).
--frames A-B  render that range to --out;  --still F  one frame."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from day6_aircraft import *

N_FR, PERIOD = 120, 60
TAU = 2 * pi


def fcurves(id_):
    """Blender 5 keeps curves in action layers / strips / channelbags."""
    for l in id_.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                yield from cb.fcurves


def key(o, path, f, step=6, idx=-1):
    """Sample f(phase 0..1) on every `step` frames; first and last keys match, Bezier in between."""
    for fr in range(0, N_FR + 1, step):
        v = f(fr / N_FR)
        if idx < 0:
            setattr(o, path, v)
        else:
            getattr(o, path)[idx] = v
        o.keyframe_insert(path, index=idx, frame=fr + 1)


def linear(o, path, idx, a, b, frames=N_FR):
    """Two linear keys: constant speed."""
    for fr, v in ((1, a), (frames + 1, b)):
        getattr(o, path)[idx] = v
        o.keyframe_insert(path, index=idx, frame=fr)
    for c in fcurves(o):
        c.extrapolation = "LINEAR"
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"


def animate(a, field):
    path = D.objects.new("Path", None); bank = D.objects.new("Bank", None)
    for e in (path, bank):
        C.collection.objects.link(e)
    bank.parent, a["root"].parent = path, bank
    roll = lambda t: 13 * sin(TAU * t) + 3 * sin(2 * TAU * t + .8)
    # side slip follows the bank a little later, altitude bobs, nose follows the climb
    key(path, "location", lambda t: (-.75 * sin(TAU * (t - .13)), .25 * sin(TAU * t * 2), .30 * sin(TAU * (t + .1)) + .06 * sin(3 * TAU * t)))
    key(bank, "rotation_euler", lambda t: (rad(-3 - 4 * cos(TAU * (t + .1))), rad(-5 - roll(t)), rad(4 * sin(TAU * (t - .06)))))
    linear(a["prop"], "rotation_euler", 1, 0, rad(120 * 41))                       # 41 thirds of a turn: three blades loop
    droll = lambda t: cos(TAU * t) + .4 * cos(2 * TAU * t + .8)                     # ailerons lead the roll
    key(a["ailL"], "rotation_euler", lambda t: rad(13 * droll(t)), idx=0)
    key(a["ailR"], "rotation_euler", lambda t: rad(13 * droll(t)), idx=0)
    for k in ("elvL", "elvR"):
        key(a[k], "rotation_euler", lambda t: rad(9 * sin(TAU * (t + .1))), idx=0)
    key(a["rud"], "rotation_euler", lambda t: rad(10 * cos(TAU * (t - .02))), idx=0)
    # pilot: leans against the bank, looks at the camera then ahead; springs lag behind the plane
    key(a["pilot"], "rotation_euler", lambda t: (rad(2 * sin(3 * TAU * t)), rad(.45 * roll(t - .04)), 0))
    key(a["head"], "rotation_euler", lambda t: (rad(-6 + 3 * sin(2 * TAU * t)), rad(.35 * roll(t - .08)), rad(-20 - 16 * sin(TAU * (t + .2)))))
    # scarf: travelling wave baked in shape keys, cross-faded in a ring
    o = a["scarf"]; K_ = 8
    o.shape_key_add(name="Basis")
    base = [v.co.copy() for v in o.data.vertices]
    y0, y1 = min(v.y for v in base), max(v.y for v in base)
    for k in range(K_):
        sk = o.shape_key_add(name=f"wave {k}")
        ph = TAU * k / K_
        for i, c in enumerate(base):
            u = (c.y - y0) / (y1 - y0)
            sk.data[i].co = c + V((.16 * u * sin(TAU * 1.3 * u - ph), 0, .15 * u ** 1.2 * sin(TAU * 1.6 * u - ph + 1)))
        for fr in range(0, N_FR + 1, 3):
            pos = (fr / N_FR * 6 * K_) % K_                                       # six waves per loop
            d = abs((pos - k + K_ / 2) % K_ - K_ / 2)
            sk.value = max(0, 1 - d)
            sk.keyframe_insert("value", frame=fr + 1)
    blink(a["face"], (34, 82, 88))
    linear(field, "location", 1, 0, PERIOD)
    return path


def follow_cam():
    cam = camera((-5.9, -8.8, 1.15), (.25, -.05, .22), lens=45)
    aim = D.objects.new("Aim", None); C.collection.objects.link(aim)
    c = cam.constraints.new("TRACK_TO"); c.target, c.track_axis, c.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
    key(aim, "location", lambda t: (.25 - .45 * sin(TAU * (t - .2)), 0, .22 + .16 * sin(TAU * t)))
    key(cam, "location", lambda t: (-5.9 + .9 * sin(TAU * t), -8.8 + .7 * cos(TAU * t) - .7, 1.15 + .55 * sin(TAU * (t + .25))))
    return cam


if __name__ == "__main__":
    reset()
    a = aircraft(materials())
    field = clouds(PERIOD)
    animate(a, field)
    follow_cam()
    s = C.scene
    s.frame_start, s.frame_end, s.render.fps = 1, N_FR, 24
    cycles(24, (960, 540))
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, .5
    s.render.use_persistent_data = True
    for o in a["root"].children_recursive:
        if o.parent == a["prop"]:
            o.cycles.use_motion_blur, o.cycles.motion_steps = True, 3
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 95
    out = arg("--out", RENDERS)
    st = arg("--still", 0)
    f0, f1 = (st, st) if st else map(int, arg("--frames", f"1-{N_FR}").split("-"))
    for f in range(f0, f1 + 1):
        p = os.path.join(out, f"flight_{f:04d}.jpg")
        if os.path.exists(p) and not st:
            continue
        s.frame_set(f)
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
