"""Node helpers (day 4). `N(mat)` gives a tiny wrapper to add and wire nodes in one line."""
import bpy, os, urllib.request
import numpy as np
from lib import D, ASSETS, srgb


class N:
    def __init__(s, m):
        m.use_nodes = True
        s.t = m.node_tree
        s.n = s.t.nodes
        s.b = s.n.get("Principled BSDF")
        s.out = next(x for x in s.n if x.type == "OUTPUT_MATERIAL")

    def add(s, kind, props=None, **inputs):
        """kind: 'TexNoise' -> ShaderNodeTexNoise. inputs: value or (node, socket) / node."""
        n = s.n.new("ShaderNode" + kind)
        for k, v in (props or {}).items():
            setattr(n, k, v)
        for k, v in inputs.items():
            s.set(n, k.replace("_", " "), v)
        return n

    def set(s, n, key, v):
        i = n.inputs[int(key[1:])] if key[0] == "i" and key[1:].isdigit() else n.inputs[key]
        if isinstance(v, bpy.types.Node):
            v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, i)
        elif isinstance(v, str):
            i.default_value = srgb(v)
        else:
            i.default_value = v
        return n

    def p(s, **kw):
        for k, v in kw.items():
            s.set(s.b, k.replace("_", " "), v)

    def coord(s, out="Object", scale=1., rot=(0, 0, 0), loc=(0, 0, 0)):
        """Ctrl+T of Node Wrangler: Texture Coordinate + Mapping."""
        c = s.add("TexCoord")
        return s.add("Mapping", Vector=c.outputs[out], Scale=(scale,) * 3 if not isinstance(scale, tuple) else scale, Rotation=rot, Location=loc)

    def ramp(s, fac, *stops, mode="LINEAR"):
        r = s.add("ValToRGB", Fac=fac)
        e = r.color_ramp.elements
        r.color_ramp.interpolation = mode
        while len(e) < len(stops):
            e.new(.5)
        for x, (p, c) in zip(e, stops):
            x.position, x.color = p, srgb(c) if isinstance(c, str) else (c, c, c, 1)
        return r

    def rng(s, v, a, b, c, d):
        return s.add("MapRange", i0=v, i1=a, i2=b, i3=c, i4=d)

    def noise(s, vec, scale=5, detail=4, rough=.5, dist=0):
        n = s.add("TexNoise", Vector=vec, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist)
        return n

    def bump(s, h, strength=.3, dist=.1, normal=None):
        n = s.add("Bump", Height=h, Strength=strength, Distance=dist)
        if normal:
            s.set(n, "Normal", normal)
        return n

    def img(s, image, vec=None, data=False, interp="Linear"):
        n = s.add("TexImage", dict(image=image, interpolation=interp))
        if data:
            image.colorspace_settings.name = "Non-Color"    # roughness / normal are data, not colour
        if vec:
            s.set(n, "Vector", vec)
        return n

    def smudge(s, lo, hi, scale=1.3, out="Object"):
        """Surface imperfection: stretched noise -> contrast -> roughness."""
        v = s.coord(out, (scale, scale * 3, scale * 1.5), (.3, .6, .4))
        n = s.noise(v, 3, 8, .68, .6)
        s.p(Roughness=s.rng(n, .4, .72, lo, hi))


def tex(slug, kind, res="2k"):
    f = f"{slug}_{kind}_{res}.jpg"
    p = os.path.join(ASSETS, f)
    if not os.path.exists(p):
        os.makedirs(ASSETS, exist_ok=True)
        r = urllib.request.Request(f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{res}/{slug}/{f}", headers={"User-Agent": "blender-practice"})
        data = urllib.request.urlopen(r).read()
        with open(p, "wb") as h:
            h.write(data)
    return D.images.load(p, check_existing=True)


def pbr(m, slug, scale=1., out="UV", res="2k", bump=1.):
    """Diffuse + roughness + normal set sharing one mapping node."""
    n = N(m)
    v = n.coord(out, scale)
    n.p(Base_Color=n.img(tex(slug, "diff", res), v), Roughness=n.img(tex(slug, "rough", res), v, True))
    n.p(Normal=n.add("NormalMap", Color=n.img(tex(slug, "nor_gl", res), v, True), Strength=bump))
    return n, v


def pixels(name, arr):
    """numpy (h, w, 3) 0..1 sRGB, row 0 on top -> packed image."""
    h, w = arr.shape[:2]
    im = D.images.new(name, w, h)
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = arr[::-1, :, :3]
    im.pixels.foreach_set(a.ravel())
    im.pack()
    return im
