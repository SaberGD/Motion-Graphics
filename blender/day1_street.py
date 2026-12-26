"""Day 1 - only primitives + move/rotate/scale/duplicate/join: low-poly building and street."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

reset()
random.seed(4)
BRICK, YEL, DARK = mat("Wall brown", "#a5532c"), mat("Wall yellow", "#e0a526"), mat("Storefront", "#4c4038")
WHITE, STONE = mat("Trim", "#e8e0cf"), mat("Bricks", "#cdbfa8")
GLASS = mat("Window glass", "#0d1620", rough=.08)
ROAD, WALK, TREE = mat("Road", "#4a4a50"), mat("Pavement", "#8f8a80"), mat("Trees", "#4f9a22")
TRUNK = mat("Trunk", "#5b3a22")


def window(x, y, z, w=4, h=7):
    """Frame + mullions + glass, facing -Y, joined like Ctrl+J in the lesson."""
    p = [box("f", (.5, .7, h), (x + s * w / 2, y, z), WHITE) for s in (-1, 1)]
    p += [box("f", (w + 1, .8, .5), (x, y, z + s * h / 2), WHITE) for s in (-1, 1)]
    p += [box("f", (.18, .4, h), (x, y, z), WHITE)]
    p += [box("f", (w, .4, .18), (x, y, z + k * h / 6), WHITE) for k in (-1, 1)]
    p += [box("g", (w, .1, h), (x, y + .1, z), GLASS)]
    return join(p, "Window")


def tree(x, y, h, w):
    return join([box("t", (.6, .6, 2), (x, y, 1), TRUNK), box("Tree", (w, w, h), (x, y, 2 + h / 2), TREE)], "Tree")


def lamp(x, y):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.18, depth=11, location=(x, y, 5.5))
    a = setmat(C.object, DARK)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1, radius2=.25, depth=2, location=(x, y, 12))
    b = setmat(C.object, WHITE)
    return join([a, b], "Lamp")


def block(wall_front):
    parts = []
    A = parts.append
    A(box("Pavement", (40, 28, 1), (0, 8, -.5), WALK))
    A(box("Road", (40, 22, .8), (0, -17, -.6), ROAD))
    A(box("Body", (20, 20, 30), (0, 9, 25), BRICK))
    A(box("Front", (20.02, .2, 30), (0, -1.05, 25), wall_front))
    A(box("Shop", (20.6, 20.6, 10), (0, 9, 5), DARK))
    for s in (-1, 1):                                       # parapet: one bar duplicated, R Z 90
        A(box("Parapet", (20.6, .8, 1.6), (0, 9 + s * 9.9, 40.6), WHITE))
        A(box("Parapet", (.8, 20.6, 1.6), (s * 9.9, 9, 40.6), WHITE))
        for z in (19, 31):
            A(window(s * 4.7, -1.3, z))
        A(window(s * 6, -1.5, 5.5, 3.4, 5))
        A(box("Kerb", (40, 1, 1), (0, -5.5 if s > 0 else -27.5, .2), WHITE))
    A(box("Door", (3.6, .5, 7), (0, -1.5, 3.5), WHITE))
    A(box("Handle", (.2, .3, 1), (1.2, -1.85, 3.6), DARK))
    A(box("Awning", (19, 3, .5), (0, -2.6, 9.6), wall_front, rot=(.25, 0, 0)))
    for z in (1.2, 2.2):                                    # railing
        A(box("Rail", (30, .2, .25), (0, -4.2, z), WHITE))
    A(join([box("Post", (.4, .4, 2.8), (-14.5 + i * 2.23, -4.2, 1.4), WHITE) for i in range(14)], "Posts"))
    A(join([box("Dash", (5, .7, .1), (x, -17, -.17), WHITE) for x in (-13, 0, 13)], "Road marks"))
    b = []
    for _ in range(16):                                     # bricks break the flat side walls
        s = random.choice((-1, 1))
        y, z = random.uniform(2, 16), random.uniform(12, 37)
        b += [box("b", (.4, 1.8, .7), (s * 10.05, y, z), STONE), box("b", (.4, 1.8, .7), (s * 10.05, y + .95, z + .75), STONE)]
    for _ in range(9):
        x, y = random.uniform(11, 18) * random.choice((-1, 1)), random.uniform(-3, 18)
        b += [box("b", (2, 1.2, .2), (x, y, .05), STONE)]
    A(join(b, "Bricks"))
    A(box("AC", (4, 4, 3), (-4, 13, 41.5), WHITE))
    A(box("AC", (3, 3, 2), (4, 5, 41), STONE))
    for i in range(3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=.5, depth=3, location=(6, 11 + i * 1.6, 41.5))
        A(setmat(C.object, STONE))
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=2, depth=4, location=(3, 14, 43)); A(setmat(C.object, BRICK))
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.4, depth=2, location=(3, 14, 46)); A(setmat(C.object, DARK))
    A(lamp(-16, -3)); A(lamp(16, -3))
    for x in (-17, 17):
        A(tree(x, random.uniform(6, 14), random.uniform(9, 16), 3.4))
    for i in range(6):
        A(tree(-16 + i * 6.4, -26, random.uniform(1.5, 3), 2.4))
    return parts


def move(objs, dx, dy, flip):
    piv = D.objects.new("Block", None)
    C.collection.objects.link(piv)
    for o in objs:
        o.parent = piv
    piv.location = (dx, dy, 0)
    piv.rotation_euler.z = math.pi if flip else 0


for dx, dy, flip, col in ((-46, 0, 0, YEL), (0, 0, 0, YEL), (92, 0, 0, YEL), (-46, -36, 1, BRICK), (46, -36, 1, YEL), (92, -36, 1, BRICK)):
    move(block(col), dx, dy, flip)
for _ in range(34):                                         # park in the gap between buildings
    tree(random.uniform(30, 62), random.uniform(-3, 20), random.uniform(6, 15), random.uniform(2.5, 4))
    tree(random.uniform(-16, 16), random.uniform(-58, -34), random.uniform(6, 15), random.uniform(2.5, 4))

bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -1.02))
setmat(C.object, mat("Ground", "#d8b98c", rough=.9))
hdri("spruit_sunrise", strength=.55, rot=60)
light("SUN", (-100, -60, 60), (20, 0, 0), energy=2.2, color=(1, .84, .66), size=1.2)
camera((-130, -290, 215), (24, -12, 8), lens=62)
cycles(64)
render("day1_street")
