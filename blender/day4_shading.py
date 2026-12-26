"""Day 4 - materials: Principled BSDF, roughness/metallic, transmission, subsurface, emission,
UV-projected painted texture, PBR floor and a wet-patch Mix Shader."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lib import *
from meshkit import *
from shade import *
from day3_modifiers import assemble


def new(name):
    m = D.materials.new(name)
    return m, N(m)


def lcd_image():
    """Hand painted 32x28 pixel screen."""
    g = [np.array(c) / 255 for c in ((196, 207, 100), (139, 160, 60), (66, 98, 52), (20, 44, 30))]
    a = np.zeros((28, 32, 3)) + g[0]
    a[2:5, 4:9] = a[3:6, 6:12] = g[1]
    a[5:7, 21:28] = g[1]
    for x in range(32):
        h = int(3 + 3 * abs(math.sin(x * .33)))
        a[22 - h:22, x] = g[1]
    a[22:, :] = g[2]; a[22, :] = g[3]; a[24::2, ::3] = g[3]
    a[15:17, 18:25] = g[3]; a[15, 18:25:2] = g[2]
    hero = ["..###..", ".#####.", ".#.#.#.", ".#####.", "..###..", ".#####.", "..#.#.."]
    for j, r in enumerate(hero):
        for i, c in enumerate(r):
            if c == "#":
                a[15 + j, 6 + i] = g[3]
    for x in (19, 21, 23):
        a[12:14, x] = g[3]
    return pixels("lcd", a)


def body_image():
    a = np.zeros((64, 40, 3)) + np.array([38, 168, 196]) / 255
    a[40:, :] = np.array([30, 150, 182]) / 255
    y, r = np.array([250, 205, 70]) / 255, np.array([240, 90, 60]) / 255
    star = [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)]
    for (cx, cy), c in zip(((3, 33), (34, 36), (4, 57), (16, 33), (24, 60)), (y, r, y, r, y)):
        for dy, dx in star:
            a[cy + dy, cx + dx] = c
    return pixels("gb_body", a)


def shade(P):
    # --- chocolate: brown + subsurface so it is not "too solid"
    m, n = new("Chocolate")
    n.p(Base_Color="#3a1c0f", Subsurface_Weight=.12, Subsurface_Radius=(1, .35, .15), Subsurface_Scale=.12)
    n.smudge(.26, .5)
    n.p(Normal=n.bump(n.noise(n.coord(), 14, 5), .06))
    setmat(P["chocolate"][0], m)
    # --- cheese
    m, n = new("Cheese")
    v = n.coord()
    n.p(Base_Color=n.ramp(n.noise(v, 1.6, 3), (.3, "#f2a51f"), (.75, "#fbc64a")), Subsurface_Weight=.5, Subsurface_Radius=(1, .5, .12), Subsurface_Scale=.35, Roughness=.38,
        Normal=n.bump(n.noise(v, 9, 6), .07))
    setmat(P["cheese"][0], m)
    # --- steel with brushed anisotropy
    m, n = new("Steel")
    n.p(Base_Color="#c9ccd1", Metallic=1., Anisotropic=.5)
    n.smudge(.16, .42, 1.2)
    n.p(Normal=n.bump(n.noise(n.coord(scale=(2, 2, 40)), 6, 3), .035))
    for o in P["bolt"] + P["nut"]:
        setmat(o, m)
    # --- bulb
    g, n = new("Bulb glass")
    n.p(Base_Color="#ffffff", Transmission_Weight=1., IOR=1.45)
    n.smudge(.0, .11, .8)
    c, n = new("Copper")
    n.p(Base_Color="#c98a55", Metallic=1.); n.smudge(.18, .4)
    f, n = new("Filament")
    n.p(Emission_Color=n.add("Blackbody", Temperature=2300), Emission_Strength=140., Base_Color="#000000")
    s, n = new("Stem glass")
    n.p(Transmission_Weight=1., Roughness=.05)
    for o, m in zip(P["bulb"], (g, c, c, s, f, c)):
        setmat(o, m)
    # --- game console: texture projected from the top (UV project from view)
    body, n = new("GB body")
    o = P["gameboy"][0]
    gc = n.add("TexCoord").outputs["Object"]
    mp = n.add("Mapping", Vector=gc, Scale=(1 / 2.4, 1 / 4, 1), Location=(.5, .5, 0))
    n.p(Base_Color=n.img(body_image(), mp, interp="Closest"), Coat_Weight=.3, Coat_Roughness=.12)
    n.smudge(.3, .38, .5)
    btn, n = new("GB buttons"); n.p(Base_Color="#f0563a", Coat_Weight=.4); n.smudge(.25, .45)
    bez, n = new("GB bezel"); n.p(Base_Color="#15181d", Coat_Weight=1., Coat_Roughness=.04, Roughness=.3)
    scr, n = new("GB LCD")
    mp = n.add("Mapping", Vector=n.add("TexCoord").outputs["Object"], Scale=(1 / 1.2, 1 / 1.05, 1), Location=(.5, .5, 0))
    im = n.img(lcd_image(), mp, interp="Closest")
    n.p(Base_Color="#000000", Emission_Color=im, Emission_Strength=1.1, Roughness=.15)
    for q, m in zip(P["gameboy"], (body, bez, scr, btn, btn, bez, body, body, body, body, body, body)):
        setmat(q, m)
    # --- procedural wood ring: noise drives the scale of another texture
    m, n = new("Wood")
    v = n.coord(scale=(1, 1, .35))
    a = n.noise(v, 2, 3)
    w = n.add("TexWave", Vector=v, Scale=2.2, Distortion=n.rng(a, 0, 1, 2, 14), Detail=4)
    n.p(Base_Color=n.ramp(w, (.1, "#4a2814"), (.55, "#9b6034"), (.95, "#c98f58")), Roughness=n.rng(w, 0, 1, .55, .3), Normal=n.bump(w, .12))
    for o in P.get("twist", []):
        setmat(o, m)
    m, n = new("Gold wire")
    n.p(Base_Color="#e8b04a", Metallic=1., Roughness=.24)
    for o in P.get("wire", []):
        setmat(o, m)


def floor(size=40, tiles=10):
    bpy.ops.mesh.primitive_plane_add(size=size)
    o = C.object
    o.name = "Ground"
    m = D.materials.new("Wet tiles")
    n, v = pbr(m, "large_grey_tiles", tiles)
    n.set(n.b, "Specular IOR Level", .4)
    dry = n.b
    col = dry.inputs["Base Color"].links[0].from_socket
    dim = lambda k: n.add("HueSaturation", Color=col, Value=k)
    n.set(dry, "Base Color", dim(.5))
    # water: darker base, mirror-like, and only a hint of the tile relief
    wet = n.add("BsdfPrincipled", Base_Color=dim(.16), Roughness=.04, IOR=1.33)
    mask = n.ramp(n.noise(n.coord("Object", .16, loc=(1.3, .4, 0)), 1.6, 6, .55), (.47, 0.), (.53, 1.))
    mix = n.add("MixShader", i0=mask, i1=dry, i2=wet)
    n.set(n.out, "Surface", mix)
    return setmat(o, m)


if __name__ == "__main__":
    reset()
    P = assemble()
    shade(P)
    floor()
    hdri("studio_small_03", .45, rot=70, backdrop="#1d2733")
    light("AREA", (-6, -6, 9), (0, 0, 2.5), 900, (1, .93, .85), 3)
    light("AREA", (7, 5, 6), (0, 0, 3), 700, (.7, .82, 1), 3)
    camera((0, -13.5, 3.6), (.35, 0, 2.75), lens=42)
    cycles(160)
    render("day4_shading")
