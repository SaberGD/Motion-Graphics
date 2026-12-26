"""Shared helpers for the Blender practice scenes (Blender 5.2 LTS, background mode).

Run:  blender -b --python blender/day1_street.py -- [--samples N] [--scale PCT]
"""
import bpy, os, sys, math, urllib.request
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
RENDERS = os.path.join(HERE, "renders")
C = bpy.context
D = bpy.data


def arg(name, default):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return type(default)(a[a.index(name) + 1]) if name in a else default


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C.scene.unit_settings.system = "METRIC"


def deselect():
    for o in C.selected_objects:
        o.select_set(False)


def activate(o):
    deselect()
    o.select_set(True)
    C.view_layer.objects.active = o
    return o


def srgb(h):
    """'#RRGGBB' -> linear RGBA, which is what material sockets expect."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)


def mat(name, color="#cccccc", rough=.5, metal=0., **sockets):
    m = D.materials.get(name)
    if m:
        return m
    m = D.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in sockets.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


def setmat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def box(name, size, loc, m=None, rot=(0, 0, 0), bevel=0):
    """Cube given by real dimensions (scale applied, like Ctrl+A)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = C.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if m:
        setmat(o, m)
    if bevel:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments = bevel, 2
    return o


def smooth(o, angle=None):
    activate(o)
    if angle is None:
        bpy.ops.object.shade_smooth()
    else:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
    return o


def join(objs, name=None):
    """Ctrl+J."""
    deselect()
    for o in objs:
        o.select_set(True)
    C.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    if name:
        C.object.name = name
    return C.object


def look_at(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=50, dof=None, fstop=2.8):
    cd = D.cameras.new("Camera")
    cam = D.objects.new("Camera", cd)
    C.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    cd.lens = lens
    cd.clip_end = 5000
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(dof) - cam.location).length
        cd.dof.aperture_fstop = fstop
    C.scene.camera = cam
    return cam


def light(kind, loc, target=(0, 0, 0), energy=100, color=(1, 1, 1), size=1, name=None):
    ld = D.lights.new(name or kind.title(), kind)
    ld.energy, ld.color = energy, color
    if kind == "AREA":
        ld.size = size
    elif kind == "SUN":
        ld.angle = math.radians(size)
    else:
        ld.shadow_soft_size = size
    o = D.objects.new(ld.name, ld)
    C.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o


def hdri(slug, strength=1., rot=0., visible=True, backdrop=None):
    """Poly Haven (CC0) environment, downloaded once to blender/assets.
    backdrop: flat colour seen by the camera while the HDRI still lights the scene."""
    p = os.path.join(ASSETS, slug + "_1k.hdr")
    if not os.path.exists(p):
        os.makedirs(ASSETS, exist_ok=True)
        r = urllib.request.Request(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/{slug}_1k.hdr",
                                   headers={"User-Agent": "blender-practice"})
        data = urllib.request.urlopen(r).read()
        with open(p, "wb") as f:
            f.write(data)
    w = D.worlds.new("World")
    C.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    n = t.nodes
    bg = next(x for x in n if x.type == "BACKGROUND")
    out = next(x for x in n if x.type == "OUTPUT_WORLD")
    env, mp, tc = n.new("ShaderNodeTexEnvironment"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord")
    env.image = D.images.load(p)
    mp.inputs["Rotation"].default_value[2] = math.radians(rot)
    bg.inputs["Strength"].default_value = strength
    t.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    t.links.new(mp.outputs[0], env.inputs[0])
    t.links.new(env.outputs[0], bg.inputs[0])
    if backdrop:
        b2, mx, lp = n.new("ShaderNodeBackground"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLightPath")
        b2.inputs[0].default_value = srgb(backdrop)
        t.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        t.links.new(bg.outputs[0], mx.inputs[1])
        t.links.new(b2.outputs[0], mx.inputs[2])
        t.links.new(mx.outputs[0], out.inputs[0])
    return w


def world(color="#000000", strength=1.):
    w = D.worlds.new("World")
    C.scene.world = w
    w.use_nodes = True
    bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = srgb(color), strength


def gpu():
    """--gpu 1: render on the graphics card (Metal, OptiX, CUDA, HIP, oneAPI: first that has a device). Fails loudly instead of silently using the CPU."""
    pr = C.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            pr.compute_device_type = kind
        except TypeError:
            continue
        pr.get_devices()
        ds = [d for d in pr.devices if d.type == kind]
        if ds:
            for d in pr.devices:
                d.use = d.type == kind
            C.scene.cycles.device = "GPU"
            C.scene.cycles.denoising_use_gpu = True
            print("GPU", kind, [d.name for d in ds], flush=True)
            return
    sys.exit("--gpu 1 was asked for but no GPU was found")


def cycles(samples=96, res=(1280, 720), look="AgX - Medium High Contrast", exposure=0.):
    s = C.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = arg("--samples", samples)
    if arg("--gpu", 0):
        gpu()
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = arg("--scale", 100)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = look
    s.view_settings.exposure = exposure


def render(name, save_blend=False):
    s = C.scene
    out = arg("--out", RENDERS)
    s.render.filepath = os.path.join(out, name + ".jpg")
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 92
    bpy.ops.render.render(write_still=True)
    if save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + ".blend"), compress=True)
    print("DONE", name)


def glow(threshold=1.0, strength=.35, size=.55, kind="Bloom"):
    """Compositor glare (Blender 5 compositing node group)."""
    s = C.scene
    g = D.node_groups.new("Glow", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, out = g.nodes.new("CompositorNodeRLayers"), g.nodes.new("CompositorNodeGlare"), g.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = kind
    gl.inputs["Threshold"].default_value = threshold
    gl.inputs["Strength"].default_value = strength
    gl.inputs["Size"].default_value = size
    g.links.new(rl.outputs["Image"], gl.inputs["Image"])
    g.links.new(gl.outputs["Image"], out.inputs[0])
    s.compositing_node_group = g
    s.render.use_compositing = True


def visible(o, camera=True, diffuse=True, glossy=True):
    """Object properties > Visibility > Ray Visibility."""
    o.visible_camera, o.visible_diffuse, o.visible_glossy = camera, diffuse, glossy
    return o


def emit(name, color, strength):
    m = mat(name, "#000000")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = srgb(color)
    b.inputs["Emission Strength"].default_value = strength
    return m


def panel(loc, target, size, m, cam=False):
    """Emitting plane = studio softbox."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = setmat(C.object, m)
    o.scale = (size[0], size[1], 1)
    look_at(o, target)
    o.visible_camera = cam
    return o
