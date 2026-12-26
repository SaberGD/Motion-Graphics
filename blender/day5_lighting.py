"""Day 5 - one scene, four light rigs: hdri | lamps | emission (neon) | studio panels.   --rig NAME"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from meshkit import *
from day3_modifiers import assemble, mod
from day4_shading import shade, floor

rig = arg("--rig", "emission")
reset()
P = assemble()
shade(P)
floor()
fil = D.materials["Filament"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]

if rig == "hdri":                       # sun low behind: the image alone lights everything
    hdri("spruit_sunrise", .9, rot=150)
    ex = -.4
elif rig == "lamps":                    # weak HDRI fill + key + cool rim + small accent with no reflection
    hdri("studio_small_03", .1, rot=70, backdrop="#0a0d14")
    light("AREA", (-5, -6, 8), (-1, 0, 3), 900, (1, .8, .6), 2.2)
    light("AREA", (7, 6, 5), (1, 0, 3), 1100, (.45, .65, 1), 2)
    visible(light("AREA", (-3, -5, .8), (-2.9, -.7, 1.2), 90, (1, .7, .45), 1.5), glossy=False)
    light("SPOT", (3, -5, 9), (3.4, 0, 2.6), 900, size=.5)
    ex = 0
elif rig == "emission":                 # objects ARE the lights
    hdri("studio_small_03", .05, rot=70, backdrop="#05060b")
    for i, (c, loc, rot, s) in enumerate((("#ff3b6b", (-3.6, 4.5, 3.4), (.3, .4, .5), 3.6), ("#27c7ff", (3.8, 5, 3.8), (.5, .2, -.4), 3.9))):
        bpy.ops.mesh.primitive_cube_add(size=s, location=loc, rotation=rot)   # neon = cube + wireframe
        setmat(C.object, emit(f"Neon {i}", c, 22))
        mod(C.object, "Wireframe", "WIREFRAME", thickness=.09)
    fil.default_value = 420
    visible(light("AREA", (0, -8, 8), (-1, 0, 3), 700, (.85, .85, 1), 5), glossy=False)
    ex = .1
else:                                   # studio: big emitting panels, hidden from camera
    world("#20242b", .25)
    w = emit("Panel", "#ffffff", 7)
    panel((-7, -3, 5), (0, 0, 3), (3, 7), w)
    panel((7.5, -2, 5), (0, 0, 3), (1.5, 7), w)
    panel((0, 0, 9.5), (0, 0, 0), (9, 2.5), w)
    panel((0, 9, 6), (0, 0, 2.5), (14, 1.2), emit("Panel warm", "#ffb070", 9))
    ex = -.2
camera((0, -13.5, 3.6), (.35, 0, 2.75), lens=42, dof=(.5, 0, 3) if rig == "emission" else None, fstop=.12)
cycles(128, exposure=ex)
glow(1.2, .35)
render("day5_" + rig)
