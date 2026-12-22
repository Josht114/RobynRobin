"""
Homemade models for every level of Robyn Robin (the Garden has its own script, garden_level.py).

Each model dresses one of the level's shapes, which the game finds by name ("Group/Name"). A model is built
centred on the origin at exactly that shape's size (the sizes come from the level code), so it lines up with
what you stand on; the game stretches it to fit if the shape is used at other sizes. Parts made with the
"Base" material take the original shape's own colour and texture in the game, so every sofa, foam block or
book keeps its colour; the other parts have fixed colours.

For each level this writes Assets/Resources/FreeAssets/Models/Custom/<level>/:
    <level>_<shape>.fbx   one per model
    dress.txt             what the game swaps: "fill|Group/Name|model|sx|sy|sz" or "hide|Group/Name"
and a contact sheet of the level's models to Comparison/models_<level>.png.

Coordinates are Unity's (x right, y up, z forward); U() converts to Blender's.

Run:  blender -b --factory-startup -P level_models.py -- <Custom folder> <Comparison folder> [level ...]
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT_ROOT, SHEETS = args[0], args[1]
ONLY = set(args[2:])

def U(x, y, z): return (x, z, y)
def US(x, y, z): return (x, z, y)

# ---------------------------------------------------------------- materials
mats = {}
def mat(name, rgb, rough=0.7, metal=0.0):
    if name in mats: return mats[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    mats[name] = m
    return m

def materials():
    global B, DARK, BRASS, WHITE, PAGES, GLASS, SOIL, GROOVE, WOODD, WOOD, LEAF, LEAFD, RED, GOLD, SEEDS, YELLOW
    global CHROME, BRICK, SNOW, BLACK, STONE, RINGS, PINK, DUVET, IRON, BOOKS, FLAME, ROPE, BLUE
    B = mat("Base", (0.78, 0.76, 0.72))          # replaced in the game by the shape's own material
    DARK = mat("Dark", (0.12, 0.12, 0.13))
    BRASS = mat("Brass", (0.85, 0.66, 0.28), 0.3, 0.8)
    WHITE = mat("White", (0.95, 0.95, 0.93))
    PAGES = mat("Pages", (0.95, 0.92, 0.82))
    GLASS = mat("Glass", (0.65, 0.82, 0.95), 0.1)
    SOIL = mat("Soil", (0.28, 0.18, 0.10))
    GROOVE = mat("Groove", (0.22, 0.15, 0.10))
    WOODD = mat("Wood Dark", (0.40, 0.27, 0.16))
    WOOD = mat("Wood", (0.66, 0.48, 0.30))
    LEAF = mat("Leaf", (0.30, 0.60, 0.24))
    LEAFD = mat("Leaf Dark", (0.18, 0.44, 0.18))
    RED = mat("Red", (0.82, 0.12, 0.12), 0.4)
    GOLD = mat("Gold", (0.95, 0.75, 0.2), 0.3, 0.7)
    SEEDS = mat("Seeds", (0.30, 0.18, 0.08))
    YELLOW = mat("Yellow", (1.0, 0.82, 0.15))
    CHROME = mat("Chrome", (0.78, 0.79, 0.82), 0.25, 0.9)
    BRICK = mat("Brick", (0.62, 0.27, 0.19))
    SNOW = mat("Snow", (0.97, 0.98, 1.0))
    BLACK = mat("Black", (0.05, 0.05, 0.05))
    STONE = mat("Stone", (0.55, 0.55, 0.52))
    RINGS = mat("Rings", (0.80, 0.64, 0.42))
    PINK = mat("Pink", (0.95, 0.55, 0.65))
    DUVET = mat("Duvet", (0.62, 0.78, 0.95))
    IRON = mat("Iron", (0.16, 0.15, 0.15), 0.5, 0.6)
    ROPE = mat("Rope", (0.80, 0.68, 0.45))
    BLUE = mat("Blue", (0.16, 0.36, 0.80), 0.5)
    FLAME = mat("Flame", (1.0, 0.78, 0.3))
    BOOKS = [mat("Book " + str(i), c) for i, c in enumerate([(0.75, 0.2, 0.2), (0.2, 0.4, 0.75), (0.25, 0.6, 0.3),
             (0.9, 0.7, 0.2), (0.55, 0.3, 0.65), (0.9, 0.45, 0.2), (0.2, 0.6, 0.65)])]

# ---------------------------------------------------------------- shapes (Unity coordinates)
def done(o, m, smooth=False):
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = smooth
    return o

def apply_scale(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

def bevel(o, width, segs=2, angle=False):
    if width <= 0.001: return
    mod = o.modifiers.new("bevel", "BEVEL")
    mod.width = width
    mod.segments = segs
    mod.limit_method = "ANGLE" if angle else "NONE"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)

def rbox(c, s, m, r=0.0, segs=2, yaw=0.0, tilt=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=U(*c), rotation=(math.radians(tilt), 0, -math.radians(yaw)))
    o = bpy.context.object
    o.scale = US(*s)
    apply_scale(o)
    bevel(o, min(r, min(s) * 0.48), segs)
    return done(o, m)

def cyl(bottom, r1, r2, h, m, verts=16, rr=0.0):
    x, y, z = bottom
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=U(x, y + h / 2, z))
    o = bpy.context.object
    if rr > 0: bevel(o, min(rr, h * 0.45, min(r1, r2 if r2 > 0 else r1) * 0.45), 2, True)
    return done(o, m)

def rod(a, b, r, m, verts=8):
    a, b = Vector(U(*a)), Vector(U(*b))
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return done(o, m)

def ball(c, s, m, sub=2, wobble=0.0, smooth=False):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=0.5, location=U(*c))
    o = bpy.context.object
    for v in o.data.vertices: v.co *= 1.0 + random.uniform(-wobble, wobble)
    o.scale = US(*s)
    apply_scale(o)
    return done(o, m, smooth)

def torus(c, R, r, m, axis="y", seg=24):
    rot = {"x": (0, math.radians(90), 0), "y": (0, 0, 0), "z": (math.radians(90), 0, 0)}[axis]
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=8, location=U(*c), rotation=rot)
    o = bpy.context.object
    apply_scale(o)
    return done(o, m)

# ---------------------------------------------------------------- builders
# Each builder takes the shape's size s = (sx, sy, sz) and returns parts centred on the origin.
# "front" builders are made facing -z with (w, h, d) and turned afterwards (see FRONT).

def soft(s, r=None):
    return [rbox((0, 0, 0), s, B, r if r is not None else min(s) * 0.22, 3)]

def foam(s):
    return [rbox((0, 0, 0), s, B, min(s) * 0.32, 4)]

def padded(s):
    p = [rbox((0, 0, 0), s, B, min(s) * 0.25, 3)]
    p.append(rbox((0, s[1] * 0.18, 0), (s[0] * 1.004, min(0.06, s[1] * 0.1), s[2] * 1.004), WHITE, 0.02))
    return p

def cushion(s):
    p = [rbox((0, 0, 0), s, B, min(s) * 0.45, 4)]
    p.append(ball((0, s[1] / 2 - 0.02, 0), (min(0.18, s[0] * 0.1), 0.06, min(0.18, s[2] * 0.1)), DARK, 1))
    return p

def top(s):
    """A wooden top: bevelled edge and plank lines along its length."""
    p = [rbox((0, 0, 0), s, B, min(s[1] * 0.4, 0.06), 2)]
    along_x = s[0] >= s[2]
    short = s[2] if along_x else s[0]
    n = max(2, int(short / 0.6))
    for i in range(1, n):
        o = -short / 2 + i * short / n
        size = (s[0] * 0.97, 0.01, 0.025) if along_x else (0.025, 0.01, s[2] * 0.97)
        p.append(rbox((0 if along_x else o, s[1] / 2, o if along_x else 0), size, GROOVE))
    return p

def planks(s):
    """Separate boards across the short side over a dark frame (bridges, decks, stands)."""
    p = [rbox((0, -s[1] * 0.05, 0), (s[0] * 0.98, s[1] * 0.9, s[2] * 0.98), WOODD)]
    along_x = s[0] >= s[2]
    long_, short = (s[0], s[2]) if along_x else (s[2], s[0])
    n = max(2, round(long_ / 0.4))
    w = long_ / n
    for i in range(n):
        o = -long_ / 2 + (i + 0.5) * w
        size = (w - 0.04, s[1], short) if along_x else (short, s[1], w - 0.04)
        p.append(rbox((o if along_x else 0, 0, 0 if along_x else o), size, B, 0.02))
    return p

def leg(s):
    w, h = min(s[0], s[2]), s[1]
    b = -h / 2
    return [cyl((0, b, 0), w * 0.42, w * 0.34, h * 0.1, B, 10), cyl((0, b + h * 0.1, 0), w * 0.3, w * 0.38, h * 0.62, B, 10),
            cyl((0, b + h * 0.5, 0), w * 0.5, w * 0.5, h * 0.05, B, 10), rbox((0, h / 2 - h * 0.14, 0), (w, h * 0.28, w), B, w * 0.1)]

def post(s):
    w, h, d = s
    return [rbox((0, -h / 2 + h * 0.06, 0), (w, h * 0.12, d), B, 0.05), rbox((0, 0, 0), (w * 0.8, h * 0.8, d * 0.8), B, 0.04),
            rbox((0, h / 2 - h * 0.05, 0), (w * 1.05, h * 0.1, d * 1.05), B, 0.05)]

def cabinet(w, h, d, kind="doors", n=2, both=False):
    p = [rbox((0, h * 0.03, 0), (w * 0.98, h * 0.94, d * 0.98), B, 0.04),
         rbox((0, -h / 2 + h * 0.03, 0), (w * 0.96, h * 0.06, d * 0.94), WOODD, 0.02),
         rbox((0, h / 2 - 0.04, 0), (w, 0.08, d), B, 0.03)]
    for zs in ([-1, 1] if both else [-1]):
        z = zs * d / 2
        if kind == "drawers":
            rh = h * 0.86 / n
            for i in range(n):
                y = -h / 2 + h * 0.08 + (i + 0.5) * rh
                p.append(rbox((0, y, z), (w * 0.9, rh * 0.86, 0.08), B, 0.03))
                p.append(rbox((0, y + rh * 0.12, z + zs * 0.07), (w * 0.3, 0.07, 0.07), BRASS, 0.02))
        else:
            cw = w * 0.92 / n
            for i in range(n):
                x = -w * 0.46 + (i + 0.5) * cw
                ph = h * (0.9 if kind == "lockers" else 0.82)
                p.append(rbox((x, h * 0.03, z), (cw * 0.92, ph, 0.08), B, 0.03))
                if kind == "lockers":
                    for k in range(3):
                        p.append(rbox((x, h * 0.3 - k * 0.18, z + zs * 0.05), (cw * 0.5, 0.05, 0.03), DARK))
                    p.append(rbox((x + cw * 0.3, 0, z + zs * 0.06), (0.06, h * 0.12, 0.06), CHROME))
                else:
                    p.append(rbox((x, h * 0.03, z + zs * 0.05), (cw * 0.7, ph * 0.8, 0.04), B, 0.03))
                    kx = x + (cw * 0.35 if i % 2 == 0 else -cw * 0.35) if n > 1 else x + cw * 0.35
                    p.append(ball((kx, 0, z + zs * 0.1), (0.14, 0.14, 0.14), BRASS, 1))
    return p

def shelves(w, h, d, rows=4):
    p = [rbox((0, 0, d / 2 - 0.08), (w, h, 0.16), B), rbox((-w / 2 + 0.1, 0, 0), (0.2, h, d), B, 0.03),
         rbox((w / 2 - 0.1, 0, 0), (0.2, h, d), B, 0.03), rbox((0, h / 2 - 0.1, 0), (w, 0.2, d), B, 0.03),
         rbox((0, -h / 2 + 0.15, 0), (w, 0.3, d), B, 0.03)]
    gap = (h - 0.5) / rows
    for r in range(rows):
        y0 = -h / 2 + 0.3 + r * gap
        if r > 0: p.append(rbox((0, y0, 0), (w - 0.4, 0.12, d * 0.96), B, 0.02))
        x = -w / 2 + 0.25
        while x < w / 2 - 0.45:
            bw = random.uniform(0.18, 0.32) * max(1.0, gap / 1.6)
            bh = gap * random.uniform(0.62, 0.8)
            lean = random.random() < 0.08
            p.append(rbox((x + bw / 2, y0 + 0.06 + bh / 2, -d * 0.05), (bw * 0.92, bh, d * 0.7), random.choice(BOOKS), 0.01, tilt=0, yaw=0))
            if lean: p[-1].rotation_euler.y = 0.15
            x += bw
    return p

def pot(s):
    w, h = s[0], s[1]
    b = -h / 2
    return [cyl((0, b, 0), w * 0.4, w * 0.47, h * 0.86, B, 18), cyl((0, b + h * 0.86, 0), w * 0.5, w * 0.5, h * 0.14, B, 18, 0.03),
            cyl((0, h / 2 - 0.04, 0), w * 0.44, w * 0.44, 0.03, SOIL, 18)]

def cylsoft(s, stripes=0):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R, h, B, 24, min(R, h) * 0.25)]
    for i in range(stripes):
        y = -h / 2 + (i + 1) * h / (stripes + 1)
        p.append(cyl((0, y - h * 0.03, 0), R * 1.01, R * 1.01, h * 0.06, WHITE, 24))
    return p

def rock(s, flat=False):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.5)
    o = bpy.context.object
    for v in o.data.vertices:
        v.co *= 1.0 + random.uniform(-0.12, 0.14)
        if flat and v.co.z > 0.28: v.co.z = 0.5
        if v.co.z < -0.4: v.co.z = -0.5
    o.scale = US(*s)
    apply_scale(o)
    return [done(o, B)]

def stump(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 1.05, R * 0.95, h, B, 14)]
    p.append(cyl((0, h / 2 - 0.02, 0), R * 0.9, R * 0.9, 0.03, RINGS, 14))
    for k in (0.3, 0.6):
        p.append(torus((0, h / 2 + 0.01, 0), R * 0.9 * k, 0.015, GROOVE))
    for i in range(5):
        a = i / 5 * math.tau + 0.4
        p.append(ball((math.cos(a) * R, -h / 2 + h * 0.15, math.sin(a) * R), (R * 0.7, h * 0.35, R * 0.7), B, 1, 0.1))
    return p

def bar(axis, a, b, cross, m, verts=12, taper=1.0):
    """A cylinder (or cone with taper < 1) along Unity axis 0/1/2 from a to b, with a cross-section of size cross (two numbers)."""
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=0.5, radius2=0.5 * taper, depth=1)
    o = bpy.context.object
    # Blender's cone runs along its z (= Unity y). Turn it onto the wanted axis, from a towards b.
    if axis == 0: o.rotation_euler = (0, math.radians(90 if b > a else -90), 0)
    elif axis == 2: o.rotation_euler = (math.radians(-90 if b > a else 90), 0, 0)
    elif b < a: o.rotation_euler = (math.radians(180), 0, 0)
    apply_scale(o)
    size = [cross[0], cross[1]]
    L = abs(b - a)
    dims = {0: (L, size[1], size[0]), 1: (size[0], L, size[1]), 2: (size[0], size[1], L)}[axis]  # Unity x, y, z
    o.scale = US(*dims)
    c = [0.0, 0.0, 0.0]; c[axis] = (a + b) / 2
    o.location = U(*c)
    apply_scale(o)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    return done(o, m)

def log(s):
    """A log along the shape's longest axis, round in the other two."""
    i = max(range(3), key=lambda k: s[k])
    L = s[i]
    cross = [s[k] for k in range(3) if k != i]
    if i == 0: cross = [s[2], s[1]]
    o = bar(i, -L / 2, L / 2, cross, B, 12)
    for v in o.data.vertices: v.co *= 1.0 + random.uniform(-0.03, 0.03)
    p = [o]
    for e in (-1, 1):
        c = [0, 0, 0]; c[i] = e * L / 2
        cs = [s[0] * 0.85, s[1] * 0.85, s[2] * 0.85]; cs[i] = 0.04
        p.append(ball(tuple(c), tuple(cs), RINGS, 2))
    return p

def trunk(s):
    R, h = s[0] / 2, s[1]
    t = cyl((0, -h / 2, 0), R * 1.08, R * 0.85, h, B, 14)
    for v in t.data.vertices:
        if math.hypot(v.co.x, v.co.y) > 0.3: v.co.x *= 1 + random.uniform(-0.03, 0.05); v.co.y *= 1 + random.uniform(-0.03, 0.05)
    p = [t]
    for i in range(6):
        a = i / 6 * math.tau + 0.2
        p.append(ball((math.cos(a) * R * 1.1, -h / 2 + 0.3, math.sin(a) * R * 1.1), (R * 0.9, 0.9, R * 0.9), B, 1, 0.1))
    for k in range(4):
        a = random.uniform(0, math.tau)
        p.append(ball((math.cos(a) * R * 0.95, -h / 2 + h * (0.2 + 0.18 * k), math.sin(a) * R * 0.95), (0.5, 0.65, 0.5), GROOVE, 1, 0.1))
        p.append(ball((math.cos(a + 2) * R * 0.95, -h / 2 + h * (0.12 + 0.2 * k), math.sin(a + 2) * R * 0.95), (0.8, 1.0, 0.4), LEAFD, 1, 0.15))
    return p

def branch(s):
    p = [rbox((0, 0, 0), s, B, min(s) * 0.35, 2)]
    p.append(ball((s[0] * 0.3, -s[1] * 0.4, s[2] * 0.2), (0.5, 0.3, 0.5), LEAF, 1, 0.15))
    return p

def leaves(s):
    p = []
    for k in range(7):
        off = (random.uniform(-0.22, 0.22) * s[0], random.uniform(-0.18, 0.2) * s[1], random.uniform(-0.22, 0.22) * s[2])
        f = random.uniform(0.55, 0.72)
        p.append(ball(off, (s[0] * f, s[1] * f * 0.9, s[2] * f), B if k % 3 else LEAFD, 1, 0.12))
    return p

def hedge(s):
    p = [rbox((0, 0, 0), (s[0] * 0.94, s[1] * 0.96, s[2] * 0.9), B, 0.1)]
    area = s[0] * s[1] * 2 + s[0] * s[2]
    for i in range(int(area / 0.35)):
        face = random.random()
        if face < 0.7:
            z = random.choice([-1, 1]) * s[2] * 0.45
            c = (random.uniform(-0.47, 0.47) * s[0], random.uniform(-0.45, 0.48) * s[1], z)
        else:
            c = (random.uniform(-0.47, 0.47) * s[0], s[1] * 0.46, random.uniform(-0.4, 0.4) * s[2])
        p.append(ball(c, (0.55, 0.45, 0.4), B if random.random() < 0.6 else LEAFD, 1, 0.2))
    return p

def roof(s, snow=False):
    p = [rbox((0, 0, 0), s, B, 0.04)]
    rows = max(3, int(s[2] / 0.45))
    for r in range(rows):
        z = -s[2] / 2 + (r + 0.5) * s[2] / rows
        p.append(rbox((0, s[1] / 2 + 0.02, z), (s[0] * 1.01, 0.05, s[2] / rows * 0.9), B, 0.02, tilt=-4))
    if snow:
        p.append(rbox((0, s[1] / 2 + 0.1, 0), (s[0] * 0.96, 0.12, s[2] * 0.85), SNOW, 0.05))
    return p

def cottage(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.03), rbox((0, -h / 2 + 0.2, 0), (w * 1.02, 0.4, d * 1.02), STONE, 0.05)]
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            p.append(rbox((x, 0, z), (0.25, h, 0.25), WOODD))
    for y in (h / 2 - 0.12, -h / 2 + 0.5):
        p.append(rbox((0, y, -d / 2), (w, 0.2, 0.1), WOODD)); p.append(rbox((0, y, d / 2), (w, 0.2, 0.1), WOODD))
        p.append(rbox((-w / 2, y, 0), (0.1, 0.2, d), WOODD)); p.append(rbox((w / 2, y, 0), (0.1, 0.2, d), WOODD))
    for z in (-d / 2, d / 2):
        for x in (-w / 4, w / 4):
            p.append(rbox((x, 0.2, z), (0.16, h * 0.7, 0.09), WOODD, yaw=0, tilt=0))
            p[-1].rotation_euler.y = 0.6 if x < 0 else -0.6
    return p

def tier(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, h / 2 - h * 0.25, 0), R * 0.97, R * 0.97, h * 0.25, B, 32)]
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=R, radius2=R * 0.9, depth=h * 0.8, location=U(0, -h / 2 + h * 0.4, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        if v.co.z < 0:
            k = round(math.atan2(v.co.y, v.co.x) / math.tau * 32)
            if k % 2: v.co.z -= h * 0.12
    p.append(done(o, B))
    for i in range(12):
        a = i / 12 * math.tau
        p.append(ball((math.cos(a) * R * 0.98, -h * 0.25, math.sin(a) * R * 0.98), (0.45, 0.45, 0.45), RED if i % 2 else GOLD, 2, 0, True))
    return p

def rocket(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R, h, B, 32)]
    for i in range(1, 6):
        p.append(cyl((0, -h / 2 + i * h / 6, 0), R * 1.006, R * 1.006, 0.05, DARK, 32))
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        p.append(rbox((math.cos(a) * R, 0, math.sin(a) * R), (0.06, h * 0.96, 0.06), DARK))
    for i in range(16):
        a = i / 16 * math.tau
        p.append(ball((math.cos(a) * R, -h / 2 + 0.3, math.sin(a) * R), (0.08, 0.08, 0.08), CHROME, 1))
    return p

def foil(s):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=4)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in o.data.vertices:
        if abs(v.co.z) < 0.49: v.co += Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.02
    o.scale = US(*s)
    apply_scale(o)
    return [done(o, B)]

def trampoline(s):
    R, h = s[0] / 2, s[1]
    p = [torus((0, h / 2 - h * 0.15, 0), R * 0.9, h * 0.15, B, "y", 32)]
    for i in range(20):
        a = i / 20 * math.tau
        p.append(rod((math.cos(a) * R * 0.72, h / 2 - h * 0.12, math.sin(a) * R * 0.72), (math.cos(a) * R * 0.86, h / 2 - h * 0.12, math.sin(a) * R * 0.86), 0.03, CHROME, 6))
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        p.append(rod((math.cos(a) * R * 0.9, h / 2 - 0.1, math.sin(a) * R * 0.9), (math.cos(a) * R * 0.95, -h / 2, math.sin(a) * R * 0.95), 0.05, DARK, 8))
    return p

def lampshade(s):
    R, h = s[0] / 2, s[1]
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=R, radius2=R * 0.62, depth=h)
    o = bpy.context.object
    for i, v in enumerate(o.data.vertices):
        k = round(math.atan2(v.co.y, v.co.x) / math.tau * 40)
        f = 1.04 if k % 2 else 0.97
        v.co.x *= f; v.co.y *= f
    p = [done(o, B)]
    p.append(torus((0, -h / 2, 0), R, 0.03, WHITE, "y", 32))
    p.append(torus((0, h / 2, 0), R * 0.62, 0.03, WHITE, "y", 32))
    return p

def sunflower(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.55, R * 0.55, h, SEEDS, 24, 0.04)]
    for i in range(18):
        a = i / 18 * math.tau
        pt = ball((math.cos(a) * R * 0.76, h / 2 - h * 0.35, math.sin(a) * R * 0.76), (R * 0.5, h * 0.3, R * 0.2), B, 1)
        pt.rotation_euler.z = -a
        p.append(pt)
    for i in range(30):
        a = i * 2.4; r = R * 0.5 * math.sqrt((i + 0.5) / 30)
        p.append(ball((math.cos(a) * r, h / 2, math.sin(a) * r), (0.12, 0.04, 0.12), GROOVE, 1))
    return p

def bucket(s):
    R, h = s[0] / 2, s[1]
    return [cyl((0, -h / 2, 0), R * 0.82, R, h * 0.96, B, 20), torus((0, h / 2 - 0.04, 0), R, 0.05, B, "y", 24),
            torus((0, h / 2 - 0.05, 0), R * 0.95, 0.025, CHROME, "x", 24)]

def kettle(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.85, R * 0.85, h * 0.1, B, 24), ball((0, -h * 0.05, 0), (R * 2, h * 0.9, R * 2), B, 3, 0, True)]
    p.append(torus((-R * 0.1, h * 0.35, 0), R * 0.45, 0.07, DARK, "z", 20))
    return p

def pan(s):
    R, h = s[0] / 2, s[1]
    return [cyl((0, -h / 2, 0), R * 0.94, R, h, B, 24, 0.04), torus((0, h / 2, 0), R, 0.05, B, "y", 32),
            cyl((0, -h / 2 - 0.02, 0), R * 0.8, R * 0.8, 0.03, CHROME, 24)]

def cake(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R, h * 0.55, B, 32, 0.05), cyl((0, -h / 2 + h * 0.55, 0), R * 0.94, R * 0.94, h * 0.45, B, 32, 0.05)]
    for i in range(16):
        a = i / 16 * math.tau
        p.append(ball((math.cos(a) * R * 0.94, h / 2 - 0.12, math.sin(a) * R * 0.94), (0.22, 0.3, 0.22), WHITE, 1, 0, True))
    for i in range(6):
        a = i / 6 * math.tau
        p.append(ball((math.cos(a) * R * 0.6, h / 2 + 0.08, math.sin(a) * R * 0.6), (0.2, 0.2, 0.2), RED, 2, 0, True))
    return p

def tower(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R, h, B, 20)]
    for i in range(1, int(h / 0.5)):
        p.append(cyl((0, -h / 2 + i * 0.5, 0), R * 1.01, R * 1.01, 0.03, GROOVE, 20))
    for i in range(8):
        a = i / 8 * math.tau
        p.append(rbox((math.cos(a) * R * 0.85, h / 2 + 0.2, math.sin(a) * R * 0.85), (0.4, 0.4, 0.35), B, 0.03, yaw=-math.degrees(a)))
    return p

def castlewall(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.03)]
    for i in range(1, int(h / 0.45)):
        y = -h / 2 + i * 0.45
        for z in (-d / 2, d / 2): p.append(rbox((0, y, z), (w, 0.03, 0.02), GROOVE))
    n = int(w / 0.8)
    for i in range(n):
        if i % 2 == 0: p.append(rbox((-w / 2 + (i + 0.5) * w / n, h / 2 + 0.2, 0), (w / n * 0.95, 0.4, d), B, 0.03))
    return p

def chandelier(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, h / 2 - h * 0.3, 0), R * 0.96, R * 0.96, h * 0.3, B, 32), torus((0, 0, 0), R * 0.92, h * 0.22, B, "y", 32),
         torus((0, -h * 0.2, 0), R * 0.55, h * 0.12, B, "y", 24)]
    for i in range(10):
        a = i / 10 * math.tau
        x, z = math.cos(a) * R * 0.9, math.sin(a) * R * 0.9
        p.append(cyl((x, h / 2 - 0.05, z), 0.12, 0.16, 0.1, BRASS, 10))
        p.append(cyl((x, h / 2 + 0.05, z), 0.07, 0.07, 0.4, WHITE, 8))
        p.append(ball((x, h / 2 + 0.52, z), (0.1, 0.18, 0.1), FLAME, 1))
        p.append(torus((math.cos(a) * R * 0.72, -h * 0.4, math.sin(a) * R * 0.72), 0.25, 0.04, B, "x" if i % 2 else "z", 12))
    return p

def pumpkin(s):
    p = []
    for i in range(8):
        a = i / 8 * math.tau
        o = ball((math.cos(a) * s[0] * 0.2, 0, math.sin(a) * s[2] * 0.2), (s[0] * 0.55, s[1] * 0.95, s[2] * 0.35), B, 2, 0, True)
        o.rotation_euler.z = -a
        p.append(o)
    p.append(cyl((0, s[1] * 0.4, 0), 0.08, 0.05, s[1] * 0.25, mat("Stalk", (0.35, 0.4, 0.15)), 6))
    return p

def clock(w, h, d):
    p = [rbox((0, -h / 2 + h * 0.12, 0), (w, h * 0.24, d), B, 0.04), rbox((0, -h * 0.02, 0), (w * 0.78, h * 0.42, d * 0.85), B, 0.03),
         rbox((0, h / 2 - h * 0.17, 0), (w, h * 0.3, d), B, 0.04)]
    p.append(cyl((0, h / 2 - 0.02, 0), w * 0.5, w * 0.5, 0.01, B, 16))
    hood = h / 2 - h * 0.17
    face = rod((0, hood, -d / 2 - 0.02), (0, hood, -d / 2 - 0.06), w * 0.33, WHITE, 24)
    p.append(face)
    p.append(rbox((0, hood + w * 0.12, -d / 2 - 0.07), (0.05, w * 0.24, 0.02), DARK))
    p.append(rbox((w * 0.08, hood, -d / 2 - 0.08), (w * 0.18, 0.05, 0.02), DARK))
    p.append(rbox((0, -h * 0.02, -d * 0.43), (w * 0.4, h * 0.3, 0.03), GLASS))
    p.append(rod((0, -h * 0.12, -d * 0.44), (0, -h * 0.12, -d * 0.46), w * 0.12, BRASS, 16))
    return p

def cauldron(s):
    R, h = s[0] / 2, s[1]
    p = [ball((0, -h * 0.05, 0), (R * 2, h * 0.95, R * 2), B, 3, 0, True), torus((0, h / 2 - 0.08, 0), R * 0.85, 0.1, B, "y", 32)]
    for i in range(3):
        a = i / 3 * math.tau
        p.append(rod((math.cos(a) * R * 0.6, -h * 0.3, math.sin(a) * R * 0.6), (math.cos(a) * R * 0.75, -h / 2, math.sin(a) * R * 0.75), 0.08, B, 6))
    return p

def frame(s):
    w, h, d = s
    t = min(w, d) * 0.14
    p = [rbox((0, 0, -d / 2 + t / 2), (w, h, t), B, 0.05), rbox((0, 0, d / 2 - t / 2), (w, h, t), B, 0.05),
         rbox((-w / 2 + t / 2, 0, 0), (t, h, d), B, 0.05), rbox((w / 2 - t / 2, 0, 0), (t, h, d), B, 0.05),
         rbox((0, h * 0.3, 0), (w - t * 1.6, h * 0.35, d - t * 1.6), mat("Painting", (0.25, 0.2, 0.3)))]
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2): p.append(ball((x, h * 0.2, z), (t * 1.4, h * 0.9, t * 1.4), GOLD, 1))
    return p

def column(s):
    R, h = s[0] / 2, s[1]
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=R * 0.8, depth=h * 0.8, location=U(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        k = round(math.atan2(v.co.y, v.co.x) / math.tau * 24)
        if k % 2: v.co.x *= 0.9; v.co.y *= 0.9
    p = [done(o, B), rbox((0, -h / 2 + h * 0.05, 0), (R * 2, h * 0.1, R * 2), B, 0.05), rbox((0, h / 2 - h * 0.05, 0), (R * 2, h * 0.1, R * 2), B, 0.05)]
    p.append(cyl((0, h / 2 - h * 0.14, 0), R * 0.8, R, h * 0.05, B, 24))
    return p

def fountain(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.96, R, h * 0.85, B, 32), torus((0, h / 2 - h * 0.15, 0), R * 0.96, h * 0.18, B, "y", 32)]
    for i in range(12):
        a = i / 12 * math.tau
        p.append(rbox((math.cos(a) * R, -h * 0.1, math.sin(a) * R), (0.08, h * 0.5, 0.35), GROOVE, yaw=-math.degrees(a)))
    return p

def bowl(s):
    R, h = s[0] / 2, s[1]
    return [cyl((0, -h / 2, 0), R * 0.5, R, h, B, 24, 0.03), torus((0, h / 2, 0), R, min(0.06, h * 0.2), B, "y", 32)]

def mug(s):
    R, h = s[0] / 2, s[1]
    return [cyl((0, -h / 2, 0), R * 0.92, R, h, B, 24, 0.03), torus((R * 1.05, 0, 0), h * 0.28, h * 0.07, B, "z", 16),
            torus((0, h / 2, 0), R, 0.03, WHITE, "y", 24)]

def lintel(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.05), rbox((0, h / 2 + 0.06, 0), (w * 1.06, 0.12, d * 1.1), B, 0.04),
         rbox((0, 0, 0), (0.5, h * 1.15, d * 1.08), B, 0.04)]
    for i in range(9):
        x = -w / 2 + (i + 0.5) * w / 9
        for z in (-d / 2, d / 2): p.append(rbox((x, -h / 2 + 0.06, z), (0.16, 0.12, 0.06), B))
    return p

def plankdoor(s):
    w, h, d = s
    n = 5
    p = []
    for i in range(n):
        p.append(rbox((-w / 2 + (i + 0.5) * w / n, 0, 0), (w / n - 0.03, h, d), B, 0.02))
    for y in (-h * 0.3, h * 0.3):
        for z in (-d / 2, d / 2): p.append(rbox((0, y, z), (w * 0.9, 0.2, 0.05), WOODD))
    for y in (-h * 0.3, h * 0.3):
        for z in (-d / 2, d / 2): p.append(rbox((-w * 0.35, y, z * 1.2), (0.5, 0.12, 0.04), IRON))
    return p

def seat(s):
    return [rbox((0, 0, 0), s, B, 0.05), rbox((-s[0] / 2 + 0.05, 0.25, 0), (0.08, 0.5, s[2]), B, 0.03, tilt=0)]

def ring(s):
    R, h = s[0] / 2, s[1]
    o = torus((0, 0, 0), R * 0.68, R * 0.32, B, "y", 32)
    o.scale = (1, 1, h / (R * 0.64))
    apply_scale(o)
    p = [o]
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        q = torus((math.cos(a) * R * 0.68, 0, math.sin(a) * R * 0.68), R * 0.33, 0.06, WHITE, "x", 16)
        q.rotation_euler.z = -a
        q.scale = (1, 1, h / (R * 0.66))
        p.append(q)
    return p

def lilo(s):
    w, h, d = s
    n = 5
    p = []
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        p.append(rbox((x, 0, -d * 0.08), (w / n, h, d * 0.82), B, min(w / n, h) * 0.48, 4))
    p.append(rbox((0, h * 0.1, d / 2 - d * 0.08), (w, h * 1.2, d * 0.16), B, h * 0.5, 4))
    return p

def lounger(s):
    w, h, d = s
    p = [rbox((0, h / 2 - 0.05, 0), (w, 0.1, d), B, 0.03)]
    for i in range(int(d / 0.25)):
        p.append(rbox((0, h / 2 + 0.01, -d / 2 + (i + 0.5) * d / int(d / 0.25)), (w * 0.9, 0.04, d / int(d / 0.25) * 0.7), WHITE, 0.01))
    for x in (-w / 2 + 0.08, w / 2 - 0.08):
        for z in (-d / 2 + 0.15, d / 2 - 0.15): p.append(rbox((x, 0, z), (0.08, h, 0.08), CHROME))
    return p

def parasol(s):
    R, h = s[0] / 2, s[1]
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=R, radius2=0.05, depth=h * 2, location=U(0, 0, 0))
    o = bpy.context.object
    o.data.materials.append(B); o.data.materials.append(WHITE)
    for f in o.data.polygons:
        if len(f.vertices) == 4 or len(f.vertices) == 3:
            c = f.center
            f.material_index = int((math.atan2(c.y, c.x) / math.tau * 16) % 2)
    return [o]

def pencil(s):
    """A hexagonal pencil along x: painted body, sharpened tip at +x, metal band and rubber at -x."""
    L, cross = s[0], (s[2], s[1])
    return [bar(0, -L / 2 + 0.45, L * 0.3, cross, B, 6), bar(0, L * 0.3, L / 2, cross, mat("Pencil Wood", (0.9, 0.75, 0.55)), 6, 0.15),
            bar(0, L / 2 - 0.12, L / 2, (cross[0] * 0.16, cross[1] * 0.16), DARK, 6, 0.3),
            bar(0, -L / 2 + 0.2, -L / 2 + 0.45, (cross[0] * 1.04, cross[1] * 1.04), CHROME, 12), bar(0, -L / 2, -L / 2 + 0.2, cross, PINK, 12)]

def ruler(s):
    p = [rbox((0, 0, 0), s, B, 0.02)]
    n = int(s[0] / 0.1)
    for i in range(1, n):
        x = -s[0] / 2 + i * s[0] / n
        ln = s[2] * (0.3 if i % 10 == 0 else 0.18 if i % 5 == 0 else 0.1)
        p.append(rbox((x, s[1] / 2, -s[2] / 2 + ln / 2), (0.015, 0.01, ln), DARK))
    return p

def plane(s):
    w, h, d = s
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.5, radius2=0.5, depth=1)
    o = bpy.context.object
    o.rotation_euler.z = math.radians(90)
    o.scale = US(w, h, d)
    apply_scale(o)
    p = [done(o, B)]
    p.append(rbox((0, -h / 2 - 0.08, 0), (0.08, 0.2, d * 0.7), B))
    p.append(rbox((0, h / 2, 0), (0.02, 0.01, d * 0.9), GROOVE))
    return p

def bookpile(s):
    p = []
    n = 3
    for i in range(n):
        y = -s[1] / 2 + (i + 0.5) * s[1] / n
        b = rbox((random.uniform(-0.05, 0.05), y, 0), (s[0] * random.uniform(0.85, 1), s[1] / n * 0.95, s[2] * random.uniform(0.85, 1)), random.choice(BOOKS), 0.02)
        b.rotation_euler.z = random.uniform(-0.15, 0.15)
        p.append(b)
        p.append(rbox((0.03, y, 0), (s[0] * 0.8, s[1] / n * 0.7, s[2] * 0.9), PAGES))
    return p

def monitor(s):
    w, h, d = s
    return [rbox((0, 0, 0), s, B, 0.05), rbox((0, -h / 2 - 0.25, d * 0.2), (0.25, 0.5, 0.12), B, 0.03),
            rbox((0, -h / 2 - 0.48, d * 0.1), (w * 0.4, 0.05, d * 3), B, 0.02)]

def starbase(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.2, R * 0.2, h, B, 12)]
    for i in range(5):
        a = i / 5 * math.tau
        p.append(rbox((math.cos(a) * R * 0.45, 0, math.sin(a) * R * 0.45), (R * 0.9, h * 0.6, 0.12), B, 0.03, yaw=-math.degrees(a)))
        p.append(ball((math.cos(a) * R * 0.9, -h / 2, math.sin(a) * R * 0.9), (0.18, 0.18, 0.18), BLACK, 1))
    return p

def sack(s):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    bevel(o, 0.3, 4)
    for v in o.data.vertices:
        v.co *= 1 + random.uniform(-0.04, 0.04)
        if v.co.z > 0.3: v.co.x *= 0.85; v.co.y *= 0.85
    o.scale = US(*s)
    apply_scale(o)
    return [done(o, B), cyl((0, s[1] / 2 - 0.1, 0), 0.15, 0.3, 0.4, B, 10), torus((0, s[1] / 2 - 0.05, 0), 0.17, 0.04, mat("String", (0.8, 0.7, 0.5)), "y", 12)]

def legframe(s):
    w, h, d = s
    p = []
    for x in (-w / 2 + 0.12, w / 2 - 0.12):
        for z in (-d / 2 + 0.12, d / 2 - 0.12):
            p += [cyl((x, -h / 2, z), 0.1, 0.13, h, B, 8)]
    for y in (-h * 0.25,):
        p.append(rbox((0, y, -d / 2 + 0.12), (w - 0.24, 0.08, 0.08), B)); p.append(rbox((0, y, d / 2 - 0.12), (w - 0.24, 0.08, 0.08), B))
        p.append(rbox((-w / 2 + 0.12, y, 0), (0.08, 0.08, d - 0.24), B)); p.append(rbox((w / 2 - 0.12, y, 0), (0.08, 0.08, d - 0.24), B))
    return p

def ladderback(s):
    thin = min(range(3), key=lambda k: s[k])
    wide = 0 if thin == 2 else 2
    W, h, t = s[wide], s[1], s[thin]
    def pos(a, y): return (a, y, 0) if wide == 0 else (0, y, a)
    def size(a, y): return (a, y, t) if wide == 0 else (t, y, a)
    p = [rbox(pos(-W / 2 + 0.08, 0), size(0.16, h), B, 0.04), rbox(pos(W / 2 - 0.08, 0), size(0.16, h), B, 0.04)]
    for k in range(3):
        p.append(rbox(pos(0, h / 2 - 0.15 - k * h * 0.22), size(W - 0.2, h * 0.1), B, 0.03))
    return p

def stool(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, h / 2 - h * 0.1, 0), R, R, h * 0.1, B, 24, 0.04)]
    for i in range(4):
        a = i / 4 * math.tau + 0.785
        p.append(rod((math.cos(a) * R * 0.55, h / 2 - h * 0.1, math.sin(a) * R * 0.55), (math.cos(a) * R * 0.85, -h / 2, math.sin(a) * R * 0.85), R * 0.08, B, 8))
    p.append(torus((0, -h * 0.15, 0), R * 0.7, R * 0.04, B, "y", 20))
    return p

def vase(s):
    R, h = s[0] / 2, s[1]
    prof = [(0, 0.55), (0.15, 0.85), (0.35, 1.0), (0.6, 0.7), (0.8, 0.45), (0.92, 0.55), (1.0, 0.7)]
    p = []
    for (a, ra), (b, rb) in zip(prof, prof[1:]):
        p.append(cyl((0, -h / 2 + a * h, 0), R * ra, R * rb, (b - a) * h, B, 20))
    return p

def basket(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.8, R, h, B, 24)]
    for i in range(1, 5):
        p.append(torus((0, -h / 2 + i * h / 5, 0), R * (0.8 + 0.2 * i / 5), 0.03, GROOVE, "y", 24))
    p.append(torus((0, h / 2, 0), R, 0.07, WOODD, "y", 24))
    return p

def crate(s):
    p = [rbox((0, 0, 0), (s[0] * 0.9, s[1] * 0.9, s[2] * 0.9), WOODD)]
    for k in range(3):
        y = -s[1] * 0.33 + k * s[1] * 0.33
        for z in (-1, 1):
            p.append(rbox((0, y, z * s[2] * 0.47), (s[0], s[1] * 0.22, 0.06), B, 0.01))
            p.append(rbox((z * s[0] * 0.47, y, 0), (0.06, s[1] * 0.22, s[2]), B, 0.01))
    p.append(rbox((0, s[1] * 0.47, 0), (s[0] * 0.96, 0.06, s[2] * 0.96), B))
    return p

def bed(s):
    w, h, d = s
    p = [rbox((0, -h / 2 + h * 0.25, 0), (w, h * 0.5, d), B, 0.06)]
    for x in (-w / 2 + 0.2, w / 2 - 0.2):
        for z in (-d / 2 + 0.2, d / 2 - 0.2): p.append(rbox((x, -h / 2 + 0.1, z), (0.4, 0.2, 0.4), WOODD))
    p.append(rbox((0, h * 0.12, 0), (w * 0.96, h * 0.3, d * 0.98), WHITE, 0.15, 3))
    q = rbox((0, h / 2 - h * 0.09, -d * 0.09), (w * 1.0, h * 0.18, d * 0.82), DUVET, 0.12, 3)
    p.append(q)
    for i in range(1, 4):
        p.append(rbox((0, h / 2, -d * 0.09 - d * 0.41 + i * d * 0.82 / 4), (w * 0.98, 0.015, 0.03), mat("Quilt", (0.5, 0.65, 0.85))))
    return p

def headboard(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.1, 3), rbox((0, h / 2, 0), (w * 1.02, 0.3, d * 1.2), B, 0.12, 3)]
    for i in range(5):
        for j in range(3):
            p.append(ball((-w * 0.36 + i * w * 0.18, -h * 0.1 + j * h * 0.22, -d / 2), (0.15, 0.15, 0.1), DARK, 1))
    return p

def bell(s):
    p = [ball((0, 0, 0), s, B, 3, 0, True), torus((0, 0, 0), s[0] * 0.5, 0.04, DARK, "y", 32)]
    p.append(torus((0, s[1] / 2, 0), 0.15, 0.05, B, "z", 12))
    p.append(rbox((0, -s[1] * 0.3, 0), (s[0] * 0.6, 0.05, 0.08), DARK))
    return p

def lamppost(s):
    R, h = s[0] / 2, s[1]
    return [cyl((0, -h / 2, 0), R * 2.2, R * 1.2, h * 0.12, B, 12), cyl((0, -h / 2 + h * 0.12, 0), R, R * 0.8, h * 0.88, B, 12),
            torus((0, -h / 2 + h * 0.2, 0), R * 1.1, R * 0.3, B, "y", 12), torus((0, h * 0.25, 0), R * 0.95, R * 0.25, B, "y", 12)]

def chimney(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.02), rbox((0, h / 2 - 0.1, 0), (w * 1.2, 0.2, d * 1.2), B, 0.03)]
    for i in range(1, int(h / 0.25)):
        y = -h / 2 + i * 0.25
        for z in (-d / 2, d / 2): p.append(rbox((0, y, z), (w, 0.025, 0.02), GROOVE))
        for x in (-w / 2, w / 2): p.append(rbox((x, y, 0), (0.02, 0.025, d), GROOVE))
    return p

def grating(s):
    w, h, d = s
    p = [rbox((0, 0, -d / 2 + 0.08), (w, h, 0.16), B), rbox((0, 0, d / 2 - 0.08), (w, h, 0.16), B),
         rbox((-w / 2 + 0.08, 0, 0), (0.16, h, d), B), rbox((w / 2 - 0.08, 0, 0), (0.16, h, d), B),
         rbox((0, -h * 0.1, 0), (w * 0.95, h * 0.6, d * 0.95), DARK)]
    for i in range(1, int(w / 0.2)):
        p.append(rbox((-w / 2 + i * 0.2, h / 2 - 0.03, 0), (0.04, 0.06, d * 0.95), CHROME))
    return p

def launchpad(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R * 0.97, h, B, 40, 0.05)]
    for i in range(16):
        a = i / 16 * math.tau
        st = rbox((math.cos(a) * R * 0.85, h / 2, math.sin(a) * R * 0.85), (0.6, 0.01, 0.3), YELLOW if i % 2 else BLACK, yaw=-math.degrees(a))
        p.append(st)
    return p

def piano(w, h, d):
    p = [rbox((0, 0, 0), (w, h, d), B, 0.05), rbox((0, h / 2 + 0.6, d * 0.25), (w, 1.2, d * 0.5), B, 0.05)]
    for x in (-w / 2 + 0.2, w / 2 - 0.2):
        p.append(rbox((x, -h / 2 + 0.05, -d / 2 - 0.1), (0.25, 0.1, 0.4), BRASS))
    return p

# ---------- Pirate Cove ----------

def strakes(s, ports=0):
    """A ship's side: long planks stacked up all round, thick wales, and gun ports along both long sides."""
    w, h, d = s
    n = max(4, round(h / 0.48))
    p = [rbox((0, 0, 0), (w * 0.985, h, d * 0.985), B)]
    for i in range(n):
        p.append(rbox((0, -h / 2 + (i + 0.5) * h / n, 0), (w, h / n - 0.05, d), B, 0.03))
    for y in (h * 0.44, h * 0.08):
        p.append(rbox((0, y, 0), (w + 0.08, 0.16, d + 0.08), WOODD, 0.03))
    for i in range(ports):
        x = -w / 2 + (i + 0.5) * w / ports
        for e in (-1, 1):
            p.append(rbox((x, h * 0.26, e * (d / 2 + 0.01)), (0.8, 0.7, 0.06), BLACK))
            p.append(rbox((x, h * 0.26 + 0.5, e * (d / 2 + 0.22)), (0.86, 0.06, 0.5), RED, 0.02))
            p.append(rod((x, h * 0.26 - 0.05, e * (d / 2 - 0.1)), (x, h * 0.26 - 0.05, e * (d / 2 + 0.45)), 0.16, IRON, 10))
    return p

def panelled(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B)]
    for y in (-h / 2 + 0.1, h / 2 - 0.1): p.append(rbox((0, y, 0), (w + 0.08, 0.18, d + 0.08), GOLD if y > 0 else WOODD, 0.02))
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2): p.append(rbox((x, 0, z), (0.2, h, 0.2), WOODD, 0.02))
    return p

def rail(s):
    """A top rail on turned posts, along whichever way the shape is longest."""
    along = 0 if s[0] >= s[2] else 2
    L, h, t = s[along], s[1], min(s[0], s[2])
    def at(a, y): return (a, y, 0) if along == 0 else (0, y, a)
    def size(a, y, k): return (a, y, t * k) if along == 0 else (t * k, y, a)
    p = [rbox(at(0, h / 2 - 0.05), size(L, 0.1, 1.2), B, 0.03), rbox(at(0, -h / 2 + 0.04), size(L, 0.08, 1.0), B, 0.02)]
    n = max(3, round(L / 0.5))
    for i in range(n + 1):
        x, _, z = at(-L / 2 + 0.08 + i * (L - 0.16) / n, 0)
        p += [cyl((x, -h / 2, z), t * 0.22, t * 0.42, h * 0.45, B, 8), cyl((x, -h * 0.05, z), t * 0.42, t * 0.22, h * 0.5, B, 8)]
    return p

def sail(s):
    """Canvas bellied out towards +x by the wind, with seams and two red stripes."""
    t, h, w = s
    rows, cols = 10, 12
    verts, faces = [], []
    for r in range(rows + 1):
        for c in range(cols + 1):
            u, v = c / cols, r / rows
            belly = math.sin(math.pi * u) ** 0.7 * math.sin(math.pi * (0.12 + 0.8 * v)) * h * 0.2
            verts.append(U(belly, -h / 2 + v * h, (-0.5 + u) * w * (1.0 - 0.1 * v)))
    for r in range(rows):
        for c in range(cols):
            i = r * (cols + 1) + c
            faces.append((i, i + 1, i + cols + 2, i + cols + 1))
    me = bpy.data.meshes.new("sail"); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new("sail", me); bpy.context.collection.objects.link(o)
    me.materials.append(B); me.materials.append(RED)
    for f in me.polygons:
        f.material_index = 1 if (f.index % cols) in (2, 3, 8, 9) else 0
        f.use_smooth = True
    mod = o.modifiers.new("thick", "SOLIDIFY"); mod.thickness = 0.05
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return [o]

def mast(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R * 0.8, h, B, 16)]
    for i in range(1, 6): p.append(cyl((0, -h / 2 + i * h / 6, 0), R * 1.04, R * 1.04, 0.14, IRON, 16))
    return p

def wheel(s):
    R, h = s[0] / 2, s[1]
    p = [torus((0, 0, 0), R * 0.9, h * 0.55, B, "y", 28), cyl((0, -h * 0.8, 0), R * 0.2, R * 0.2, h * 1.6, BRASS, 14)]
    for i in range(8):
        a = i / 8 * math.tau
        x, z = math.cos(a), math.sin(a)
        p.append(rod((0, 0, 0), (x * R * 1.18, 0, z * R * 1.18), 0.035, B, 8))
        p.append(rod((x * R * 1.12, 0, z * R * 1.12), (x * R * 1.42, 0, z * R * 1.42), 0.055, B, 8))
    return p

def lift(s):
    p = planks(s)
    for x in (-1, 1):
        for z in (-1, 1):
            p.append(rod((x * s[0] * 0.46, s[1] / 2, z * s[2] * 0.46), (0, 3.4, 0), 0.03, ROPE, 6))
    p.append(rod((0, 3.4, 0), (0, 4.4, 0), 0.04, ROPE, 6))
    return p

def crowsnest(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.92, R, h, B, 24)]
    for y in (-h * 0.3, h * 0.3): p.append(torus((0, y, 0), R, 0.05, IRON, "y", 24))
    return p

def barrel(s):
    R, h = s[0] / 2, s[1]
    prof = [(0, 0.82), (0.25, 0.96), (0.5, 1.0), (0.75, 0.96), (1.0, 0.82)]
    p = [cyl((0, -h / 2 + a * h, 0), R * ra, R * rb, (b - a) * h, B, 16) for (a, ra), (b, rb) in zip(prof, prof[1:])]
    for y, r in ((0.12, 0.92), (0.33, 1.0), (0.67, 1.0), (0.88, 0.92)): p.append(cyl((0, -h / 2 + y * h - 0.04, 0), R * r, R * r, 0.08, IRON, 16))
    return p

def drum(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.95, R * 0.95, h, B, 24)]
    for y in (-h / 2 + 0.07, h / 2 - 0.07): p.append(torus((0, y, 0), R * 0.96, 0.07, GOLD, "y", 28))
    for i in range(12):
        a, b = i / 12 * math.tau, (i + 0.5) / 12 * math.tau
        c = (i + 1) / 12 * math.tau
        lo, hi = -h / 2 + 0.1, h / 2 - 0.1
        p.append(rod((math.cos(a) * R * 0.98, hi, math.sin(a) * R * 0.98), (math.cos(b) * R * 0.98, lo, math.sin(b) * R * 0.98), 0.025, ROPE, 6))
        p.append(rod((math.cos(b) * R * 0.98, lo, math.sin(b) * R * 0.98), (math.cos(c) * R * 0.98, hi, math.sin(c) * R * 0.98), 0.025, ROPE, 6))
    return p

def palmtrunk(s):
    R, h = s[0] / 2, s[1]
    n = 14
    return [cyl((0, -h / 2 + i * h / n, 0), R * (1.05 - 0.3 * i / n), R * (1.25 - 0.3 * i / n), h / n, B, 9) for i in range(n)]

def frond(s):
    """A palm leaf along z: a rib with leaflets, growing from -z."""
    w, h, L = s
    p = [rbox((0, 0, 0), (0.07, 0.07, L), LEAFD)]
    n = 9
    for i in range(n):
        z = -L / 2 + 0.35 + i * (L - 0.45) / n
        ln = w * (0.62 - 0.38 * abs(i / (n - 1) - 0.35))
        for e in (-1, 1): p.append(rbox((e * ln * 0.42, -0.02, z + ln * 0.3), (ln, 0.03, 0.22), B, yaw=-e * 38))
    return p

def rowboat(s):
    w, h, L = s
    o = cyl((0, -h / 2, 0), 0.5 * 0.7, 0.5, h, B, 24)
    o.scale = (w * 1.05, L * 1.15, 1); apply_scale(o)
    p = [o]
    g = torus((0, h / 2 + 0.12, 0), 0.5, 0.06, WOODD, "y", 32)
    g.scale = (w * 1.05, L * 1.15, 1.6); apply_scale(g)
    p.append(g)
    p.append(rbox((0, h / 2 + 0.01, 0), (w * 0.7, 0.03, L * 0.75), WOOD))
    for z in (-L * 0.38, L * 0.38): p.append(rbox((0, h / 2 + 0.1, z), (w * 0.72, 0.08, 0.3), WOOD, 0.02))
    for e in (-1, 1): p.append(rod((e * w * 0.45, h / 2 + 0.2, 0.1), (e * w * 1.1, -h * 0.4, -0.7), 0.04, WOOD, 8))
    return p

def sandblock(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.12, 3), rbox((0, h * 0.12, 0), (w * 1.02, 0.1, d * 1.02), B, 0.04)]
    for i in range(int(w / 0.7)):
        x = -w / 2 + 0.5 + i * 0.7
        for z in (-1, 1):
            p.append(rbox((x, -h * 0.18, z * d / 2), (0.22, 0.34, 0.06), GROOVE, 0.02))
            p.append(rbox((z * d / 2 * w / d, -h * 0.18, x * d / w), (0.06, 0.34, 0.22), GROOVE, 0.02))
    for k in range(6):
        a = k / 6 * math.tau + 0.3
        p.append(ball((math.cos(a) * w * 0.3, -h / 2 + 0.25, d / 2 * (1 if k % 2 else -1)), (0.2, 0.2, 0.1), PINK if k % 2 else WHITE, 1))
    return p

def sandtower(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R * 0.88, h, B, 20, 0.05), cyl((0, h / 2 - h * 0.2, 0), R * 0.96, R * 0.96, h * 0.2, B, 20)]
    for i in range(4):
        a = i / 4 * math.tau
        p.append(rbox((math.cos(a) * R * 0.94, 0, math.sin(a) * R * 0.94), (0.06, h * 0.3, R * 0.3), GROOVE, yaw=-math.degrees(a)))
    return p

def island(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 1.12, R, h * 0.99, B, 40, 0.1)]
    for i in range(16):
        a = i * 2.4; r = R * (0.86 + 0.1 * (i % 3) / 2)
        p.append(ball((math.cos(a) * r, h / 2, math.sin(a) * r), (0.3, 0.14, 0.24), (STONE, WHITE, PINK)[i % 3], 1, 0.1))
    return p

def skull(s):
    """A great stone skull facing -z. Its top stays flat enough to stand on; the game's own eyes and teeth sit on the face."""
    w, h, d = s
    f = -d / 2
    p = [rbox((0, h * 0.1, 0), (w, h * 0.8, d), B, 0.75, 4), rbox((0, -h * 0.34, 0), (w * 0.74, h * 0.32, d * 0.94), B, 0.3, 3)]
    for e in (-1, 1):
        p.append(torus((e * 1.15, h * 0.14, f + 0.02), 0.82, 0.15, B, "z", 20))
        p.append(ball((e * w * 0.36, -h * 0.1, f + 0.25), (1.3, 0.8, 0.9), B, 2, 0.05))
    p.append(rbox((0, h * 0.34, f + 0.05), (w * 0.72, 0.4, 0.4), B, 0.15, 3))
    for a, b in (((0.9, h * 0.47, f), (0.5, h * 0.38, f - 0.18)), ((1.6, h * 0.5 - 0.02, -0.6), (0.9, h * 0.5 - 0.02, f + 0.6))): p.append(rod(a, b, 0.03, GROOVE, 6))
    for i in range(8):
        a = i * 2.1
        p.append(ball((math.cos(a) * w * 0.47, -h * 0.42, math.sin(a) * d * 0.47), (0.8, 0.4, 0.8), LEAFD, 1, 0.2))
    return p

def whale(s):
    """A happy whale facing +x, swimming level: the back is exactly the shape you stand on."""
    w, h, d = s
    p = [ball((0, 0, 0), s, B, 4, 0, True), ball((w * 0.05, -h * 0.1, 0), (w * 0.93, h * 0.86, d * 0.985), WHITE, 4, 0, True)]
    for e in (-1, 1):
        pts = [(w * 0.46 - k * 0.42, -h * 0.02 - 0.12 * math.sin(k / 3 * math.pi * 0.8), 0) for k in range(4)]
        prev = None
        for x, y, _ in pts:
            z = e * d / 2 * math.sqrt(max(0.0, 1 - (2 * x / w) ** 2 - (2 * y / h) ** 2)) * 1.01
            if prev: p.append(rod(prev, (x, y, z), 0.04, DARK, 6))
            prev = (x, y, z)
        fin = ball((-0.1, -h * 0.12, e * d * 0.58), (1.0, 0.18, 1.5), B, 2, 0, True)
        fin.rotation_euler.z = -e * 0.5
        p.append(fin)
    return p

def chestbody(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.03)]
    for x in (-w * 0.42, 0, w * 0.42): p.append(rbox((x, 0, 0), (0.12, h * 1.01, d + 0.06), BRASS, 0.01))
    p.append(rbox((0, -h / 2 + 0.06, 0), (w + 0.05, 0.12, d + 0.05), BRASS, 0.01))
    for e in (-1, 1): p.append(torus((e * (w / 2 + 0.04), 0.1, 0), 0.14, 0.03, IRON, "x", 14))
    return p

def chestlid(s):
    w, h, d = s
    o = bar(0, -w / 2, w / 2, (d, h * 2), B, 20)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:])
    bm.to_mesh(o.data); bm.free()
    o.location.z -= h / 2
    p = [o]
    for x in (-w * 0.42, 0, w * 0.42):
        for k in range(9):
            a = (k + 0.5) / 9 * math.pi
            p.append(rod((x - 0.06, -h / 2 + math.sin(a) * h * 1.0, math.cos(a) * d / 2), (x + 0.06, -h / 2 + math.sin(a) * h * 1.0, math.cos(a) * d / 2), 0.05, BRASS, 6))
    return p

def plankdoor_x(s):
    """A plank door that is thin along x (set into the cabin's front wall)."""
    t, h, w = s
    p = [rbox((0, 0, -w / 2 + (i + 0.5) * w / 4), (t, h, w / 4 - 0.02), B, 0.01) for i in range(4)]
    for y in (-h * 0.3, h * 0.3): p.append(rbox((t / 2, y, 0), (0.04, 0.12, w * 0.95), IRON))
    p.append(ball((t / 2 + 0.04, 0, w * 0.34), (0.1, 0.1, 0.1), BRASS, 2))
    return p

def jettypost(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R * 0.92, h, B, 12, 0.03)]
    for k in range(3): p.append(torus((0, h * 0.28 + k * 0.07, 0), R * 1.02, 0.04, ROPE, "y", 14))
    return p

# ---------- The Circus ----------

def star(c, R, m, axis="z", thick=0.05):
    """A flat five-pointed star facing along an axis."""
    vs = []
    for k in range(10):
        a = math.pi / 2 + k * math.tau / 10
        r = R if k % 2 == 0 else R * 0.45
        vs.append((math.cos(a) * r, math.sin(a) * r))
    def at(u, v, t):
        if axis == "z": return U(c[0] + u, c[1] + v, c[2] + t)
        if axis == "x": return U(c[0] + t, c[1] + v, c[2] + u)
        return U(c[0] + u, c[1] + t, c[2] + v)
    me = bpy.data.meshes.new("star")
    verts = [at(u, v, -thick / 2) for u, v in vs] + [at(u, v, thick / 2) for u, v in vs]
    faces = [tuple(range(10)), tuple(range(19, 9, -1))] + [(i, 10 + i, 10 + (i + 1) % 10, (i + 1) % 10) for i in range(10)]
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new("star", me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    return done(o, m)

def stars_round(R, y, r, n, m, off=0.0):
    """Stars standing round the side of a drum."""
    p = []
    for i in range(n):
        a = (i + off) / n * math.tau
        o = star((0, 0, 0), r, m)
        o.rotation_euler = (0, 0, a + math.pi / 2)
        o.location = U(math.cos(a) * R, y, math.sin(a) * R)
        apply_scale(o)
        p.append(o)
    return p

def tentwall(s):
    """Canvas hanging in soft folds, with a gold-edged scalloped valance at the top and a skirting board."""
    w, h, d = s
    n = 28
    verts, faces = [], []
    for e in (-1, 1):
        base = len(verts)
        for j in range(2):
            for i in range(n + 1):
                x = -w / 2 + i * w / n
                verts.append(U(x, -h / 2 + j * h, e * (d * 0.3 + 0.07 * math.cos(i / n * math.tau * 5))))
        for i in range(n):
            q = (base + i, base + i + 1, base + n + 2 + i, base + n + 1 + i)
            faces.append(q if e < 0 else q[::-1])
    me = bpy.data.meshes.new("canvas"); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new("canvas", me); bpy.context.collection.objects.link(o)
    p = [done(o, B, True)]
    for i in range(6):
        x = -w / 2 + (i + 0.5) * w / 6
        flap = rbox((x, h / 2 - 0.45, 0), (w / 6 - 0.03, 0.9, d * 1.25), BLUE if i % 2 else GOLD, 0.02)
        tip = ball((x, h / 2 - 0.9, 0), (w / 6 - 0.03, 0.9, d * 1.2), BLUE if i % 2 else GOLD, 2)
        p += [flap, tip]
    p.append(rbox((0, -h / 2 + 0.25, 0), (w, 0.5, d * 1.1), WOODD, 0.05))
    return p

def curb(s):
    w, h, d = s
    p = [rbox((0, -0.03, 0), (w, h - 0.06, d * 0.92), B, 0.05), rbox((0, h / 2 - 0.04, 0), (w, 0.08, d), WHITE, 0.03)]
    for e in (-1, 1): p.append(star((0, -0.03, e * d * 0.47), h * 0.36, GOLD, "z", 0.04))
    return p

def tub(s, n=8):
    """A circus tub: slanted staves, gold hoops, a padded top and stars. The top is exactly the shape you stand on."""
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.98, R * 0.94, h * 0.97, B, 28), cyl((0, h / 2 - 0.12, 0), R, R, 0.12, WHITE, 28, 0.04)]
    for y in (-h / 2 + 0.08, h / 2 - 0.18): p.append(torus((0, y, 0), R * 0.97, 0.05, GOLD, "y", 32))
    rows = max(1, int(h / 1.6))
    for k in range(rows):
        y = -h / 2 + (k + 0.5) * h / rows
        p += stars_round(R * 0.965, y, min(0.34, h / rows * 0.3, R * 0.3), n, GOLD, 0.5 * (k % 2))
    return p

def stripedmast(s):
    R, h = s[0] / 2, s[1]
    n = 14
    p = [cyl((0, -h / 2 + i * h / n, 0), R, R, h / n, B if i % 2 else WHITE, 16) for i in range(n)]
    p += [cyl((0, -h / 2, 0), R * 1.8, R * 1.2, 0.35, GOLD, 16), ball((0, h / 2, 0), (R * 2.6, R * 2.6, R * 2.6), GOLD, 2, 0, True)]
    return p

def wireplatform(s):
    w, h, d = s
    p = planks(s)
    for z in (-1, 1): p.append(rbox((0, -h * 0.1, z * d / 2), (w + 0.06, h * 0.7, 0.08), GOLD, 0.02))
    for x in (-1, 1): p.append(rbox((x * w / 2, -h * 0.1, 0), (0.08, h * 0.7, d + 0.06), GOLD, 0.02))
    for x in (-1, 1):
        for z in (-1, 1): p.append(rod((x * w * 0.42, -h / 2, z * d * 0.42), (x * w * 0.1, -h / 2 - 1.3, z * d * 0.1), 0.06, IRON, 8))
    return p

def tightrope(s):
    """Two cables with little slats between, so it reads as a wire but is easy to walk."""
    w, h, d = s
    p = [bar(0, -w / 2, w / 2, (0.13, 0.13), ROPE, 8)]
    for e in (-1, 1):
        c = bar(0, -w / 2, w / 2, (0.1, 0.1), IRON, 8); c.location = U(0, h / 2 - 0.06, e * d * 0.44); p.append(c)
    n = int(w / 0.32)
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        p.append(rbox((x, h / 2 - 0.045, 0), (0.2, 0.08, d), B if i % 2 else RED, 0.02))
    return p

def safetynet(s):
    w, h, d = s
    p = []
    for x in [-w / 2 + i * w / 28 for i in range(29)]: p.append(rbox((x, h * 0.3, 0), (0.045, 0.045, d), B))
    for z in [-d / 2 + i * d / 10 for i in range(11)]: p.append(rbox((0, h * 0.3, z), (w, 0.045, 0.045), B))
    for z in (-1, 1): p.append(rbox((0, 0, z * d / 2), (w + 0.16, h, 0.16), RED, 0.05))
    for x in (-1, 1): p.append(rbox((x * w / 2, 0, 0), (0.16, h, d + 0.16), RED, 0.05))
    return p

def trapeze(s):
    w, h, d = s
    p = planks((w * 0.98, h, d * 0.98))
    for z in (-1, 1): p.append(rbox((0, 0, z * d / 2), (w, h * 0.8, 0.09), GOLD, 0.03))
    for x in (-1, 1): p.append(cyl((x * w * 0.43, -h / 2 - 0.06, 0), 0.12, 0.12, h + 0.12, GOLD, 12))
    return p

def elephantbody(s):
    w, h, d = s
    p = [ball((0, 0, 0), s, B, 4, 0, True)]
    # A fringed blanket over its back, under the saddle.
    n = 14
    for i in range(n):
        a = math.pi * (0.16 + 0.68 * i / (n - 1))
        p.append(rbox((0, math.sin(a) * h * 0.507, math.cos(a) * d * 0.507), (w * 0.44, 0.1, d * 0.17), BLUE, 0.02))
        p[-1].rotation_euler.x = a - math.pi / 2
    for e in (-1, 1):
        y, z = math.sin(math.pi * 0.16) * h * 0.5, e * math.cos(math.pi * 0.16) * d * 0.53
        p.append(rbox((0, y, z), (w * 0.46, 0.12, 0.14), GOLD, 0.03))
        for k in range(7): p.append(ball((-w * 0.2 + k * w * 0.4 / 6, y - 0.16, z), (0.16, 0.24, 0.16), GOLD, 1))
    return p

def elephanthead(s):
    """Faces +x: a domed head with a star headdress, tusks, and a trunk curled up over the top."""
    r = s[0] / 2
    p = [ball((0, 0, 0), s, B, 4, 0, True)]
    path = [(0.95, -0.2), (1.35, -0.28), (1.68, -0.1), (1.86, 0.22), (1.9, 0.58), (1.8, 0.92), (1.58, 1.2), (1.27, 1.35), (0.95, 1.38), (0.66, 1.28)]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        t = i / (len(path) - 2)
        q = 0.37 - 0.17 * t
        p.append(rod((a[0], a[1], 0), (b[0], b[1], 0), q, B, 14))
        p.append(ball((b[0], b[1], 0), (q * 2.04, q * 2.04, q * 2.04), B, 3, 0, True))
    p.append(ball((path[-1][0] - 0.12, path[-1][1] - 0.06, 0), (0.24, 0.24, 0.24), PINK, 2))
    for e in (-1, 1):
        p.append(rod((0.9, -0.55, e * 0.42), (1.35, -0.75, e * 0.5), 0.11, WHITE, 10))
        p.append(rod((1.35, -0.75, e * 0.5), (1.65, -0.6, e * 0.52), 0.08, WHITE, 10))
        p.append(ball((0.86, 0.35, e * 0.6), (0.24, 0.3, 0.24), BLACK, 2, 0, True))
        p.append(ball((0.95, 0.42, e * 0.63), (0.08, 0.1, 0.08), WHITE, 1))
    p.append(star((0.98, 0.72, 0), 0.26, GOLD, "x", 0.12))
    return p

def ear(s):
    """An ear, thin along x."""
    w, h, d = s
    return [ball((0, 0, 0), (w * 0.8, h, d), B, 3, 0, True), ball((w * 0.22, -0.02, 0), (w * 0.6, h * 0.76, d * 0.74), PINK, 3, 0, True)]

def elephantleg(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R, R * 0.92, h, B, 18, 0.06), torus((0, -h / 2 + 0.42, 0), R * 0.98, 0.05, GOLD, "y", 20)]
    for k in range(3):
        a = (k - 1) * 0.6
        p.append(ball((math.cos(a) * R * 0.92, -h / 2 + 0.12, math.sin(a) * R * 0.92), (0.2, 0.24, 0.26), WHITE, 2))
    return p

def carouselbase(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.99, R * 0.99, h * 0.98, B, 48), torus((0, h / 2 - 0.05, 0), R * 0.985, 0.05, GOLD, "y", 48)]
    p.append(cyl((0, h / 2 - 0.03, 0), R * 0.95, R * 0.95, 0.03, WOOD, 48))
    for i in range(24):
        a = i / 24 * math.tau
        p.append(rbox((math.cos(a) * R * 0.6, h / 2 - 0.004, math.sin(a) * R * 0.6), (R * 0.66, 0.012, 0.03), GROOVE, yaw=-math.degrees(a)))
        p.append(ball((math.cos(a) * R * 0.99, -0.02, math.sin(a) * R * 0.99), (0.13, 0.13, 0.13), YELLOW, 1))
    return p

def carouselcolumn(s):
    """Mirrors in gold frames round a painted column."""
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.94, R * 0.94, h, B, 8)]
    for y in (-h / 2 + 0.12, h / 2 - 0.12): p.append(torus((0, y, 0), R * 0.94, 0.09, GOLD, "y", 24))
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        r = R * 0.94 * math.cos(math.pi / 8)
        yaw = -math.degrees(a)
        p.append(rbox((math.cos(a) * r, 0, math.sin(a) * r), (0.06, h * 0.72, R * 0.56), GOLD, 0.02, yaw=yaw))
        p.append(rbox((math.cos(a) * (r + 0.03), 0, math.sin(a) * (r + 0.03)), (0.05, h * 0.64, R * 0.42), GLASS, yaw=yaw))
    return p

def carouselroof(s):
    """A flat stripy top you can stand on, with a scalloped edge hanging down."""
    R, h = s[0] / 2, s[1]
    n = 24
    p = [cyl((0, -h / 2, 0), R * 0.97, R * 0.97, h * 0.9, B, n)]
    for i in range(n):
        a0, a1 = i / n * math.tau, (i + 1) / n * math.tau
        am = (a0 + a1) / 2
        m = RED if i % 2 else WHITE
        me = bpy.data.meshes.new("wedge")
        y = h / 2
        me.from_pydata([U(0, y, 0), U(math.cos(a0) * R, y, math.sin(a0) * R), U(math.cos(a1) * R, y, math.sin(a1) * R),
                        U(math.cos(a0) * R, -h / 2, math.sin(a0) * R), U(math.cos(a1) * R, -h / 2, math.sin(a1) * R)], [], [(0, 1, 2), (1, 3, 4, 2)])
        me.update()
        o = bpy.data.objects.new("wedge", me); bpy.context.collection.objects.link(o)
        bm = bmesh.new(); bm.from_mesh(me)
        for f in bm.faces:
            c = f.calc_center_median()
            out = Vector((0, 0, 1)) if len(f.verts) == 3 else Vector((c.x, c.y, 0))
            f.normal_update()
            if f.normal.dot(out) < 0: f.normal_flip()
        bm.to_mesh(me); bm.free()
        p.append(done(o, m))
        p.append(ball((math.cos(am) * R * 0.985, -h / 2, math.sin(am) * R * 0.985), (0.16, 0.75, R * math.tau / n * 0.96), GOLD if i % 2 else BLUE, 2))
        p[-1].rotation_euler.z = am
    p.append(torus((0, h / 2 - 0.05, 0), R * 0.99, 0.06, GOLD, "y", 48))
    return p

def horse(s):
    """A galloping carousel horse facing +z. Its back is the shape's top."""
    w, h, L = s
    p = [ball((0, 0, 0), (w * 0.86, h * 1.02, L * 1.02), B, 3, 0, True), rbox((0, h / 2 - 0.07, -0.05), (w, 0.14, L * 0.52), RED, 0.05, 3),
         rbox((0, h / 2 - 0.16, -0.05), (w * 1.04, 0.1, L * 0.58), GOLD, 0.03)]
    p.append(rod((0, 0.1, L * 0.36), (0, 0.85, L * 0.58), 0.2, B, 14))
    p.append(ball((0, 0.86, L * 0.6), (0.42, 0.44, 0.46), B, 3, 0, True))
    p.append(rod((0, 0.88, L * 0.6), (0, 0.66, L * 0.86), 0.15, B, 12))
    p.append(ball((0, 0.65, L * 0.87), (0.31, 0.29, 0.28), B, 2, 0, True))
    for k in range(6):
        t = k / 5
        p.append(ball((0, 0.28 + 0.82 * t, L * (0.31 + 0.2 * t) - 0.06), (0.15, 0.3, 0.26), YELLOW, 2, 0.1))
    for k in range(5): p.append(ball((0, 0.12 - k * 0.16, -L * 0.5 - 0.1 - 0.05 * k), (0.17, 0.26, 0.24), YELLOW, 2, 0.1))
    for e in (-1, 1):
        p.append(ball((e * 0.18, 0.92, L * 0.64), (0.09, 0.12, 0.1), BLACK, 2))
        p.append(cyl((e * 0.12, 1.02, L * 0.56), 0.07, 0.01, 0.18, B, 8))
        p.append(rod((e * 0.17, 0.62, L * 0.8), (e * 0.3, 0.32, L * 0.2), 0.025, RED, 6))
        for z, knee, foot in ((L * 0.33, (0.28, -0.5), (0.02, -0.82)), (-L * 0.33, (-0.12, -0.52), (-0.38, -0.8))):
            a, b, c = (e * w * 0.27, -h * 0.2, z), (e * w * 0.28, knee[1], z + knee[0]), (e * w * 0.28, foot[1], z + foot[0])
            p += [rod(a, b, 0.11, B, 10), ball(b, (0.2, 0.2, 0.2), B, 2), rod(b, c, 0.08, B, 10), rod(c, (c[0], c[1] - 0.1, c[2] + 0.02), 0.11, DARK, 10)]
    return p

def cart(s):
    w, h, d = s
    p = [rbox((0, h * 0.12, 0), (w, h * 0.76, d), B, 0.06)]
    n = 8
    for i in range(n):
        if i % 2: p.append(rbox((-w / 2 + (i + 0.5) * w / n, h * 0.12, 0), (w / n, h * 0.7, d + 0.03), WHITE))
    p.append(rbox((0, h / 2 - 0.05, 0), (w + 0.08, 0.1, d + 0.08), GOLD, 0.02))
    for e in (-1, 1):
        for x in (-w * 0.27, w * 0.27):
            c = (x, -h / 2 + 0.42, e * (d / 2 + 0.08))
            p.append(torus(c, 0.38, 0.05, GOLD, "z", 24))
            for k in range(4):
                a = k / 4 * math.pi
                p.append(rod((c[0] - math.cos(a) * 0.36, c[1] - math.sin(a) * 0.36, c[2]), (c[0] + math.cos(a) * 0.36, c[1] + math.sin(a) * 0.36, c[2]), 0.025, RED, 6))
        p.append(rod((-w / 2, h * 0.3, e * d * 0.35), (-w / 2 - 0.4, h * 0.42, e * d * 0.35), 0.035, WOOD, 8))
    return p

def popcorncase(s):
    """Heaps of popcorn between gold posts."""
    w, h, d = s
    p = [rbox((0, -h * 0.18, 0), (w * 0.93, h * 0.64, d * 0.93), B, 0.05)]
    for i in range(70):
        x, z = random.uniform(-0.44, 0.44) * w, random.uniform(-0.44, 0.44) * d
        y = h * (0.12 + 0.12 * (1 - (2 * x / w) ** 2)) + random.uniform(-0.04, 0.06)
        p.append(ball((x, y, z), (0.2, 0.17, 0.2), WHITE if i % 4 else YELLOW, 1, 0.2))
    for x in (-1, 1):
        for z in (-1, 1): p.append(rbox((x * w * 0.48, 0, z * d * 0.48), (0.08, h, 0.08), GOLD, 0.01))
    return p

def awning(s):
    w, h, d = s
    n = 9
    p = []
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        m = RED if i % 2 else B
        p.append(rbox((x, 0, 0), (w / n, h, d), m, 0.0))
        for e in (-1, 1): p.append(ball((x, -h * 0.4, e * d / 2), (w / n, 0.42, 0.08), m, 2))
    return p

def strikertower(s):
    w, h, d = s
    p = [rbox((0, 0, 0), s, B, 0.05)]
    for x in (-1, 1): p.append(rbox((x * w / 2, 0, 0), (0.12, h, d + 0.08), GOLD, 0.03))
    p.append(rbox((0, 0, d / 2 + 0.01), (0.12, h * 0.9, 0.06), DARK))
    p.append(rbox((0, -h / 2 + 0.2, 0), (w * 1.7, 0.4, d * 2.2), RED, 0.06))
    for e in (-1, 1):
        p.append(star((0, h / 2 + 0.02, e * (d / 2 + 0.05)), 0.5, GOLD, "z", 0.08))
        for k in range(8): p.append(ball((e * w * 0.5, -h / 2 + 0.9 + k * 0.92, d / 2 + 0.08), (0.14, 0.14, 0.12), YELLOW, 1))
    return p

def strikerpad(s):
    R, h = s[0] / 2, s[1]
    return [cyl((0, -h / 2, 0), R, R * 0.97, h * 0.96, B, 28, 0.05), torus((0, h / 2 - 0.05, 0), R * 0.92, 0.05, GOLD, "y", 28),
            star((0, h / 2, 0), R * 0.7, YELLOW, "y", 0.02)]

def bench(s):
    """One row of the stands: painted front with a plank seat."""
    w, h, d = s
    p = [rbox((0, -0.05, 0), (w * 0.995, h - 0.1, d * 0.97), B, 0.03), rbox((0, h / 2 - 0.05, 0), (w, 0.1, d), WOOD, 0.03)]
    n = 10
    for i in range(n): p.append(star((-w / 2 + (i + 0.5) * w / n, h / 2 - 0.42, -d * 0.485), 0.2, GOLD, "z", 0.05))
    return p

def curtain(s):
    w, h, d = s
    p = []
    n = 16
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        p.append(cyl((x, -h / 2, 0), w / n * 0.62, w / n * 0.5, h, B, 10))
    for e in (-1, 1):
        t = torus((e * w * 0.25, -h * 0.12, 0), w * 0.24, 0.09, GOLD, "y", 20)
        t.scale = (1, 0.28, 1); apply_scale(t); p.append(t)
    p.append(rbox((0, h / 2 - 0.35, 0), (w * 1.04, 0.7, d * 1.8), RED, 0.1))
    for k in range(12): p.append(ball((-w / 2 + (k + 0.5) * w / 12, h / 2 - 0.75, 0), (0.24, 0.3, d * 1.7), GOLD, 1))
    return p

def bucket(s):
    R, h = s[0] / 2, s[1]
    p = [cyl((0, -h / 2, 0), R * 0.78, R, h, B, 22)]
    for i in range(11): p.append(rod((math.cos(i / 11 * math.tau) * R * 0.8, -h / 2, math.sin(i / 11 * math.tau) * R * 0.8),
                                     (math.cos(i / 11 * math.tau) * R * 1.01, h / 2, math.sin(i / 11 * math.tau) * R * 1.01), 0.05, WHITE, 6))
    p.append(torus((0, h / 2 - 0.02, 0), R, 0.05, GOLD, "y", 24))
    p.append(cyl((0, h / 2 - 0.05, 0), R * 0.95, R * 0.95, 0.03, WOODD, 22))
    return p

FRONT = {"-z": 0.0, "+z": 180.0, "-x": 90.0, "+x": -90.0}   # Unity yaw that turns a -z front to face this way

def faced(builder, s, front, **kw):
    w, h, d = (s[0], s[1], s[2]) if front in ("-z", "+z") else (s[2], s[1], s[0])
    return builder(w, h, d, **kw), FRONT[front]

# ---------------------------------------------------------------- level tables
# (shape, builder, size, options). Options: front=..., kw={...}, hide=[...], model=name.
def F(key, builder, size, front=None, hide=(), **kw):
    return dict(key=key, builder=builder, size=size, front=front, hide=list(hide), kw=kw)

def H(*keys): return dict(hide=list(keys))

LEVELS = {
    "hub": [
        F("Meadow/Hedge", hedge, (4.2, 2.4, 1.6)),
        F("Meadow/Fountain", fountain, (4, 0.6, 4)),
        F("Meadow/Fountain Pillar", column, (0.6, 1.2, 0.6)),
        F("Meadow/Fountain Top", bowl, (1.4, 0.2, 1.4)),
        F("Post", post, (0.5, 4, 0.8)),
        F("Lintel", lintel, (3.6, 0.6, 0.9)),
        F("Step", soft, (3.6, 0.2, 1.6), r=0.06),
        F("Back", plankdoor, (2.6, 4, 0.3)),
        F("Wardrobe Corner/Wardrobe", cabinet, (3, 3.6, 1.2), front="-z", hide=["Wardrobe Corner/Wardrobe Door"], kind="doors", n=2, both=True),
        F("Wardrobe Corner/Plinth", cylsoft, (1.4, 1, 1.4), stripes=1),
    ],
    "softplay": [
        F("Play Frame/Deck", padded, (4, 0.3, 4)),
        F("Play Frame/Post", cylsoft, (0.5, 2.1, 0.5), stripes=2),
        F("Play Frame/Rail", padded, (4, 0.7, 0.2)),
        F("Play Frame/Rope Bridge", planks, (4, 0.2, 1.4)),
        F("Play Frame/Foam Step", foam, (1.6, 1.6, 1.6)),
        F("Play Frame/Pillar", padded, (1.4, 6.2, 1.4)),
        F("Play Frame/Slide", soft, (1.6, 0.2, 9.13), r=0.08),
        F("Foam Shapes/Foam Ramp", foam, (3, 0.6, 4.77)),
        F("Foam Shapes/Foam Block", foam, (3, 2, 3)),
        F("Foam Shapes/Foam Pillar", cylsoft, (1.8, 3.2, 1.8), stripes=2),
        F("Foam Shapes/Soft Drum", cylsoft, (2.4, 1, 2.4), stripes=1),
        F("Trampolines/Trampoline Frame", trampoline, (2.7, 0.45, 2.7)),
        F("Trampolines/Lift", padded, (2, 0.3, 2)),
        F("Trampolines/High Shelf", padded, (3, 0.3, 3)),
        F("Ball Pit/Rim", padded, (8.6, 0.8, 0.6)),
    ],
    "house": [
        F("Living Room/Sofa Seat", soft, (5, 2, 12), r=0.35),
        F("Living Room/Sofa Back", soft, (1, 4, 12), r=0.4),
        F("Living Room/Sofa Arm", soft, (6, 3, 1), r=0.4),
        F("Living Room/Cushion", cushion, (2.6, 0.5, 2.6)),
        F("Living Room/Pouffe", cylsoft, (2.2, 1.2, 2.2), stripes=1),
        F("Living Room/Wall Shelf", top, (1.6, 0.25, 2)),
        F("Living Room/Coffee Table", top, (4, 0.2, 6)),
        F("Living Room/Side Table", top, (2, 0.2, 2)),
        F("Living Room/Table Leg", leg, (0.3, 1.4, 0.3)),
        F("Living Room/Book", bookpile, (2, 0.3, 1.4)),
        F("Living Room/Mug", mug, (1, 0.9, 1)),
        F("Living Room/Lampshade", lampshade, (2.4, 0.7, 2.4)),
        F("Living Room/TV Unit", cabinet, (8, 1.4, 2), front="+z", kind="drawers", n=1),
        F("Living Room/TV", soft, (5, 3.2, 0.4), r=0.08),
        F("Living Room/Plant Pot", pot, (2, 2, 2)),
        F("Bookcase/Bookcase", shelves, (5, 7.9, 3), front="-z", hide=["Bookcase/Shelf Edge", "Bookcase/Book"], rows=4),
        F("Kitchen/Kitchen Table", top, (6, 0.2, 6)),
        F("Kitchen/Table Leg", leg, (0.3, 2.8, 0.3)),
        F("Kitchen/Fruit Bowl", bowl, (1.8, 0.4, 1.8)),
        F("Kitchen/Chair Seat", cushion, (2, 0.2, 2)),
        F("Kitchen/Chair Leg", leg, (0.2, 1.2, 0.2)),
        F("Kitchen/Chair Back", ladderback, (0.2, 2.4, 2)),
        F("Kitchen/Stool", stool, (1.6, 2.4, 1.6)),
        F("Kitchen/Counter", cabinet, (4, 3.6, 20), front="-x", hide=["Kitchen/Cupboard Door Line"], kind="doors", n=8),
        F("Kitchen/Toaster", soft, (1.6, 0.8, 1.2), r=0.2),
        F("Kitchen/Fridge Door", soft, (0.2, 7, 6), r=0.06),
        F("Toy Train/Toy Train", soft, (2.4, 0.9, 1.6), r=0.15),
    ],
    "upstairs": [
        F("Bedroom/Bed", bed, (7, 2.6, 11), hide=["Bedroom/Duvet"]),
        F("Bedroom/Headboard", headboard, (7, 5, 0.5)),
        F("Bedroom/Pillow", cushion, (2.4, 0.6, 1.2)),
        F("Bedroom/Wall Shelf", top, (4, 0.3, 1)),
        F("Bedroom/Wardrobe", cabinet, (5, 9, 3), front="-z", hide=["Bedroom/Wardrobe Door"], kind="doors", n=2),
        F("Bedroom/Toy Box", soft, (1.8, 1.4, 1.8), r=0.12),
        F("Bedroom/Chest of Drawers", cabinet, (4, 4, 4), front="-x", hide=["Bedroom/Drawer"], kind="drawers", n=3),
        F("Bedroom/Lampshade", lampshade, (1.8, 0.6, 1.8)),
        F("Bedroom/Toy Block", soft, (1.2, 1.2, 1.2), r=0.12),
        F("Bedroom/Desk", top, (4, 0.2, 2.5)),
        F("Bedroom/Desk Leg", leg, (0.2, 3, 0.2)),
        F("Bedroom/Chair Seat", cushion, (1.6, 0.2, 1.6)),
        F("Bedroom/Chair Leg", leg, (0.15, 1.4, 0.15)),
        F("Bedroom/Chair Back", ladderback, (0.15, 1.8, 1.6)),
        F("Bedroom/Shelf", top, (1.6, 0.3, 3)),
        F("Bedroom/Toy Car", soft, (1.6, 0.8, 2.4), r=0.18),
    ],
    "haunted": [
        F("Staircase/Step", top, (3, 0.5, 1)),
        F("Balcony/Pillar", column, (0.8, 4.5, 0.8)),
        F("Furniture/Table Top", top, (8, 0.2, 3)),
        F("Furniture/Table Leg", leg, (0.25, 1.2, 0.25)),
        F("Furniture/Piano", piano, (4, 1.6, 2.5), front="-z"),
        F("Furniture/Grandfather Clock", clock, (1.4, 6, 1.2), front="+x", hide=["Furniture/Clock Face"]),
        F("Furniture/Armchair Seat", cushion, (2, 1, 2)),
        F("Furniture/Armchair Back", soft, (2, 2, 0.3), r=0.12),
        F("Furniture/Cauldron", cauldron, (2.2, 1.2, 2.2)),
        F("Floating Things/Floating Frame", frame, (2, 0.3, 1.6)),
        F("Floating Things/Candle Shelf", top, (2, 0.3, 2)),
        F("Floating Things/Chandelier", chandelier, (4.4, 0.6, 4.4)),
        F("Pumpkins/Bouncy Pumpkin", pumpkin, (2.4, 1.3, 2.4)),
        F("Pumpkins/Little Pumpkin", pumpkin, (0.9, 0.7, 0.9)),
    ],
    "christmas": [
        F("Christmas Tree/Tree Tier", tier, (10, 1.5, 10)),
        F("Cottage/Cottage", cottage, (6, 3.5, 5)),
        F("Cottage/Roof", roof, (5.6, 0.3, 4.08), snow=True),
        F("Cottage/Chimney", chimney, (0.8, 2, 0.8)),
        F("Village/Lamp Post", lamppost, (0.24, 3.5, 0.24)),
        F("Village/Flying Sleigh", soft, (2, 0.4, 2.4), r=0.1),
        F("Village/Jingle Bell", bell, (1, 1.1, 1)),
    ],
    "woods": [
        F("Ground/Stepping Stone", rock, (1.6, 1, 1.6), flat=True),
        F("Ground/Log Bridge", log, (1.2, 7, 1.2)),
        F("Ground/Raft", planks, (2, 0.4, 1.6)),
        F("Great Tree/Trunk", trunk, (2.4, 16, 2.4)),
        F("Great Tree/Stump", stump, (1.4, 1.2, 1.4)),
        F("Great Tree/Branch", branch, (2.2, 0.3, 1.2)),
        F("Great Tree/High Branch", branch, (1.4, 0.3, 1.4)),
        F("Great Tree/Treehouse Floor", planks, (4, 0.3, 5)),
        F("Great Tree/Treehouse Roof", roof, (5.6, 0.15, 2.9)),
        F("Great Tree/Leaves", leaves, (9, 9, 9)),
        F("Stumps and Rocks/Tree Stump", stump, (1.8, 0.8, 1.8), hide=["Stumps and Rocks/Stump Top"]),
        F("Stumps and Rocks/Tall Rock", rock, (2.4, 4.5, 2.4), flat=True),
        F("Stumps and Rocks/Fallen Log", log, (1.4, 0.8, 9.03)),
        F("Stumps and Rocks/Mossy Ledge", rock, (4, 3.5, 4), flat=True),
    ],
    "pool": [
        F("Stands and Slide/Seat", seat, (0.6, 0.16, 0.7)),
        F("Stands and Slide/Slide Tower", padded, (4, 7.5, 4)),
        F("Diving/Diving Board", soft, (3.5, 0.15, 0.9), r=0.05),
        F("Diving/Step", top, (2, 3.2, 1)),
        F("Poolside/Swim Ring", ring, (2, 0.3, 2)),
        F("Poolside/Lilo", lilo, (1.4, 0.3, 3)),
        F("Poolside/Sun Lounger", lounger, (1.2, 0.6, 3)),
        F("Poolside/Umbrella", parasol, (2.6, 0.15, 2.6)),
        F("Poolside/Plant Pot", pot, (1.2, 1, 1.2)),
    ],
    "school": [
        F("Classroom/Desk", top, (3, 0.2, 2)),
        F("Classroom/Chair Seat", soft, (1.6, 0.2, 1.6), r=0.06),
        F("Classroom/Chair Back", soft, (1.6, 1.8, 0.15), r=0.06),
        F("Classroom/Pencil Bridge", pencil, (4.2, 0.2, 0.5)),
        F("Classroom/Ruler Bridge", ruler, (4.2, 0.1, 0.8)),
        F("Classroom/Paper Aeroplane", plane, (1.6, 0.1, 2), hide=["Paper Aeroplane/Fold"]),
        F("Classroom/Teacher's Desk", top, (7, 0.2, 3)),
        F("Classroom/Book Pile", bookpile, (1.4, 0.5, 1.4)),
        F("Classroom/Chalk Ledge", top, (16, 0.2, 0.8)),
        F("Classroom/Tall Cupboard", cabinet, (4.2, 8.5, 6), front="+x", hide=["Classroom/Cupboard Door"], kind="doors", n=2),
        F("Classroom/Lockers", cabinet, (2, 7, 16), front="-x", hide=["Classroom/Locker Vent"], kind="lockers", n=8),
    ],
    "office": [
        F("Office/Desk", top, (5, 0.2, 3)),
        F("Office/Desk Side", soft, (0.2, 2.6, 2.8), r=0.05),
        F("Office/Monitor", monitor, (2.2, 1.4, 0.15)),
        F("Swivel Chair/Chair Base", starbase, (1.8, 0.15, 1.8)),
        F("Swivel Chair/Chair Seat", cylsoft, (1.8, 0.2, 1.8)),
        F("Swivel Chair/Chair Back", cushion, (1.6, 1.6, 0.2)),
        F("Office/Printer Cabinet", cabinet, (2.4, 3.2, 2), front="-z", kind="doors", n=2, both=True),
        F("Office/Printer", soft, (2.4, 1, 2), r=0.12),
        F("Office/Ring Binder", soft, (1.6, 0.8, 1.2), r=0.06),
        F("Office/Box File", soft, (1.6, 1.4, 1), r=0.06),
        F("Office/Bookshelf", shelves, (6, 8.5, 3), front="-z", hide=["Office/Book"], rows=4),
        F("Office/Filing Cabinet", cabinet, (2, 3, 2), front="+x", kind="drawers", n=3),
        F("Office/Water Cooler", soft, (1.4, 2.4, 1.4), r=0.15),
        F("Office/Photocopier", soft, (3, 2.5, 2), r=0.12),
        F("Office/Plant Pot", soft, (1.6, 1.6, 1.6), r=0.2),
    ],
    "florist": [
        F("Shop/Giant Pot", pot, (4.4, 2, 4.4), hide=["Shop/Pot Rim"]),
        F("Shop/Crate", crate, (1.4, 1.1, 1.4)),
        F("Shop/Sunflower Head", sunflower, (2.2, 0.3, 2.2)),
        F("Shop/Flower Stand", planks, (0.9, 0.9, 12)),
        F("Hanging Basket/Basket", basket, (1.8, 0.5, 1.8)),
        F("Shop/Counter", cabinet, (12, 3, 2), front="-z", kind="doors", n=6, both=True),
        F("Shop/Stool", stool, (1.4, 1.6, 1.4)),
        F("Shop/Vase", vase, (0.9, 2.5, 0.9)),
        F("Shop/Watering Can", cylsoft, (2.4, 2, 2.4), stripes=1),
        F("Shop/Bucket", bucket, (1.4, 1, 1.4)),
    ],
    "kitchen": [
        F("Kitchen/Cupboards", cabinet, (30, 4, 4), front="-z", hide=["Kitchen/Cupboard Door", "Kitchen/Handle"], kind="doors", n=10),
        F("Kitchen/Wall Cupboards", cabinet, (7, 3, 3), front="-z", kind="doors", n=3),
        F("Kitchen/Biscuit Tin", soft, (2, 1.5, 2), r=0.25),
        F("Kitchen/Flour Bag", sack, (1.6, 3, 1.4)),
        F("Kitchen/Pan", pan, (1.8, 0.7, 1.8)),
        F("Kitchen/Kettle", kettle, (1.8, 1.6, 1.8)),
        F("Kitchen/Mixer Base", soft, (1.4, 1, 1.6), r=0.2),
        F("Kitchen/Mixer Arm", soft, (1, 0.8, 2.2), r=0.3),
        F("Kitchen/Mixer Bowl", bowl, (1.6, 0.9, 1.6)),
        F("Kitchen/Table Top", top, (10, 0.3, 6)),
        F("Kitchen/Chair Seat", cushion, (2.2, 0.25, 2.2)),
        F("Kitchen/Chair Back", ladderback, (2.2, 3.4, 0.2)),
        F("Kitchen/Chair Legs", legframe, (1.8, 2.5, 1.8)),
        F("Kitchen/Cake", cake, (2.2, 1, 2.2), hide=["Kitchen/Icing"]),
        F("Kitchen/Dresser Base", cabinet, (3, 4, 8), front="-x", kind="doors", n=3),
        F("Kitchen/Dresser Top", soft, (1.4, 6, 8), r=0.05),
        F("Kitchen/Shelf", top, (1.2, 0.15, 8)),
        F("Kitchen/Pedal Bin", cylsoft, (2, 2.5, 2), stripes=0),
        F("Kitchen/Kitchen Stool", stool, (1.8, 3.8, 1.8)),
    ],
    "moon": [
        F("Moon/Edge Rock", rock, (6, 2.5, 3)),
        F("Moon/Crater Rim", rock, (1.8, 0.9, 1.2), flat=True),
        F("Moon/Moon Rock", rock, (2.4, 1.5, 2.2), flat=True),
        F("Moon/Rock Lump", rock, (1.2, 0.5, 1)),
        F("Floating Rock/Floating Rock", rock, (2, 0.6, 2), flat=True),
        F("Moon/Lander Base", foil, (3.4, 1.6, 3.4)),
        F("Moon/Lander Cabin", foil, (2.4, 1.8, 2.4)),
        F("Moon/Rocket Body", rocket, (4, 11, 4)),
        F("Moon/Gantry Platform", grating, (3, 0.25, 2.2)),
        F("Moon/Gantry Arm", grating, (2.8, 0.25, 1.4)),
        F("Moon/Launch Pad", launchpad, (10, 0.6, 10)),
        F("Moon/Control Box", soft, (1.6, 1.2, 1.2), r=0.1),
    ],
    "kidsroom": [
        F("Bedroom/Toy Block", soft, (1.4, 1.4, 1.4), r=0.14),
        F("Bedroom/Castle Wall", castlewall, (6, 3, 1.2)),
        F("Bedroom/Castle Tower", tower, (2.8, 4.6, 2.8)),
        F("Bedroom/Bunk Post", post, (0.35, 7.2, 0.35)),
        F("Bedroom/Bottom Bunk", soft, (4, 1.2, 8), r=0.12),
        F("Bedroom/Top Bunk", soft, (4, 0.4, 8), r=0.1),
        F("Bedroom/Bottom Duvet", cushion, (3.8, 0.5, 7.8)),
        F("Bedroom/Top Duvet", cushion, (3.8, 0.5, 7.8)),
        F("Bedroom/Pillow", cushion, (2.4, 0.5, 1.2)),
        F("Bedroom/Ladder Rung", soft, (1.4, 0.2, 0.8), r=0.06),
        F("Bedroom/Shelf", top, (1.6, 0.2, 6)),
        F("Toy Train/Engine", soft, (2, 1.3, 1.6), r=0.15),
        F("Toy Train/Carriage", soft, (2.4, 1, 1.6), r=0.15),
        F("Toy Train/Carriage 2", soft, (2.4, 1, 1.6), r=0.15),
        F("Bedroom/Jack Box", soft, (1.8, 1.6, 1.8), r=0.12),
        F("Bedroom/Toy Box", soft, (4, 2.2, 2.6), r=0.15),
        F("Bedroom/Bedside Table", cabinet, (2, 2.4, 2), front="-x", kind="drawers", n=2),
    ],
    "pirate": [
        F("Ship/Hull", strakes, (24, 3.8, 8), ports=7),
        F("Ship/Bow", strakes, (5.65, 3.76, 5.65)),
        F("Ship/Main Deck", top, (24, 0.2, 8)),
        F("Ship/Bow Deck", top, (5.65, 0.2, 5.65)),
        F("Ship/Quarter Deck", top, (6, 0.2, 8)),
        F("Ship/Fore Deck", top, (5, 0.2, 8)),
        F("Ship/Cabin", panelled, (6, 2, 8)),
        F("Ship/Forecastle", panelled, (5, 1.4, 8)),
        F("Ship/Step", top, (1.2, 1.5, 2)),
        F("Ship/Ship Rail", rail, (6, 0.7, 0.16)),
        F("Ship/Stern Rail", rail, (0.16, 0.7, 7.6)),
        F("Ship/Mast", mast, (0.64, 12.5, 0.64)),
        F("Ship/Sail", sail, (0.15, 4.5, 7.5)),
        F("Ship/Cargo Lift", lift, (1.6, 0.3, 1.6)),
        F("Ship/Cabin Door", plankdoor_x, (0.08, 1.7, 1.2)),
        F("Ship/Ship's Bell", bell, (0.6, 0.7, 0.6)),
        F("Rigging/Main Mast", mast, (0.9, 8.8, 0.9)),
        F("Rigging/Mast Board", planks, (2.2, 0.3, 1.2)),
        F("Rigging/Mast Board Side", planks, (1.2, 0.3, 2.2)),
        F("Rigging/Top Board", planks, (1.6, 0.3, 1.6)),
        F("Rigging/Crow's Nest", crowsnest, (3.4, 0.3, 3.4)),
        F("Ship's Wheel/Wheel Rim", wheel, (1.3, 0.12, 1.3), hide=["Ship's Wheel/Wheel Spoke"]),
        F("Helm/Wheel Stand", post, (0.35, 1, 0.5)),
        F("Whale/Whale Body", whale, (6, 2.4, 3.4), hide=["Whale/Whale Belly"]),
        F("Jetty/Jetty Deck", planks, (2.4, 0.2, 9.6)),
        F("Jetty/Jetty Step", planks, (2.4, 0.28, 1)),
        F("Jetty/Jetty Post", jettypost, (0.32, 2, 0.32)),
        F("Jetty/Gangplank", planks, (1.5, 0.15, 5.21)),
        F("Crate", crate, (1.3, 1.3, 1.3)),
        F("Barrel", barrel, (1.1, 1.3, 1.1)),
        F("Drum", drum, (2, 0.8, 2)),
        F("Rowing Boat", rowboat, (1.6, 0.5, 2.8)),
        F("Palm Trunk", palmtrunk, (0.56, 7, 0.56)),
        F("Palm Frond", frond, (0.8, 0.08, 3)),
        F("Sandcastle Base", sandblock, (5.4, 1.2, 5.4)),
        F("Sandcastle Middle", sandblock, (3.4, 1.2, 3.4)),
        F("Sandcastle Tower", sandtower, (1.8, 1.2, 1.8)),
        F("Sandcastle Turret", sandtower, (0.8, 0.6, 0.8)),
        F("Island", island, (13, 1.1, 13)),
        F("Skull Island/Rock Step", rock, (1.9, 2.4, 1.9), flat=True),
        F("Skull Island/Skull", skull, (5, 5, 4.4)),
        F("Edge/Sea Rock", rock, (4, 2.6, 3)),
        F("Chest Body", chestbody, (1.6, 0.8, 1)),
        F("Chest Lid", chestlid, (1.6, 0.36, 1)),
    ],
    "circus": [
        F("Big Top/Tent Wall", tentwall, (8.12, 12, 0.4)),
        F("Big Top/Curtain", curtain, (5.6, 6, 0.3)),
        F("Circus Ring/Ring Curb", curb, (2.05, 0.45, 0.7)),
        F("Podium Low", tub, (4.8, 1.2, 4.8), n=12),
        F("Podium Middle", tub, (3.2, 1.2, 3.2)),
        F("Podium Top", tub, (1.8, 1.2, 1.8), n=6),
        F("Star Podium", tub, (3.6, 5, 3.6), n=9),
        F("Acrobat Stand", tub, (2.8, 4.8, 2.8)),
        F("Tub", tub, (2.2, 1.4, 2.2)),
        F("Tall Tub", tub, (1.9, 2.8, 1.9), n=7),
        F("High Wire/Wire Mast", stripedmast, (0.8, 14.5, 0.8)),
        F("High Wire/Wire Platform", wireplatform, (3.6, 0.3, 3.6)),
        F("High Wire/Climbing Board", planks, (2.2, 0.3, 1.2)),
        F("High Wire/Climbing Board Side", planks, (1.2, 0.3, 2.2)),
        F("High Wire/Tightrope", tightrope, (14.8, 0.2, 0.7)),
        F("High Wire/Safety Net", safetynet, (14, 0.15, 5)),
        F("High Wire/Net Post", post, (0.24, 1.9, 0.24)),
        F("Trampoline Frame", trampoline, (2.7, 0.45, 2.7)),
        F("Trapeze/Trapeze Bar", trapeze, (2.2, 0.25, 1.4)),
        F("Elephant/Elephant Body", elephantbody, (4.6, 3.2, 3)),
        F("Elephant/Elephant Head", elephanthead, (2.2, 2.2, 2.2), hide=["Elephant/Trunk", "Elephant/Tusk", "Elephant/Elephant Eye"]),
        F("Elephant/Elephant Ear", ear, (0.3, 1.9, 1.6), hide=["Elephant/Ear Inside"]),
        F("Elephant/Elephant Leg", elephantleg, (1, 1.6, 1)),
        F("Elephant/Saddle", padded, (2.2, 0.2, 1.8)),
        F("Elephant/Peanut Bucket", bucket, (1.1, 0.8, 1.1)),
        F("Carousel/Carousel Base", carouselbase, (8.4, 0.4, 8.4)),
        F("Carousel/Carousel Column", carouselcolumn, (1.8, 4.3, 1.8)),
        F("Carousel/Carousel Roof", carouselroof, (8.4, 0.3, 8.4)),
        F("Carousel Horse/Horse Body", horse, (0.9, 0.7, 1.7), hide=["Carousel Horse/Horse Neck", "Carousel Horse/Horse Head", "Carousel Horse/Horse Tail", "Carousel Horse/Horse Leg"]),
        F("Sideshow/Striker Tower", strikertower, (1.3, 8, 0.4)),
        F("Sideshow/Striker Pad", strikerpad, (1.7, 0.25, 1.7)),
        F("Sideshow/Striker Bell", bell, (1.1, 0.9, 1.1)),
        F("Sideshow/Popcorn Cart", cart, (2.4, 1.5, 1.4)),
        F("Sideshow/Popcorn Case", popcorncase, (2.2, 1.2, 1.2)),
        F("Sideshow/Popcorn Roof", awning, (2.6, 0.2, 1.8)),
        F("Sideshow/Crate", crate, (1.4, 1.4, 1.4)),
        F("Audience Stands/Stand Row", bench, (16, 1.6, 1.4)),
    ],
}

# ---------------------------------------------------------------- build, export, contact sheet
def slug(t): return "".join(ch.lower() if ch.isalnum() else "_" for ch in t).strip("_")

def make(level, spec):
    random.seed(sum(map(ord, spec["key"])))
    s = spec["size"]
    if spec["front"]:
        parts, yaw = faced(spec["builder"], s, spec["front"], **spec["kw"])
    else:
        parts, yaw = spec["builder"](s, **spec["kw"]), 0.0
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = level + "_" + slug(spec["key"].split("/")[-1] if "/" not in spec["key"] else spec["key"])
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    if yaw:
        o.rotation_euler.z = -math.radians(yaw)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return o

def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

def sheet(level, objs, path):
    # Lay the models out in rows, biggest first, and photograph them.
    objs = sorted(objs, key=lambda o: -max(o.dimensions))
    x = y = 0.0; row_h = 0.0; width = 0.0
    limit = max(14.0, math.sqrt(sum(max(o.dimensions.x, 1) * max(o.dimensions.y, 1) for o in objs)) * 1.6)
    for o in objs:
        dx, dy = max(o.dimensions.x, 0.5), max(o.dimensions.y, 0.5)
        if x + dx > limit and x > 0: x = 0; y += row_h + 1.0; row_h = 0
        o.location = (x + dx / 2, y + dy / 2, o.dimensions.z / 2)
        x += dx + 1.0; row_h = max(row_h, dy); width = max(width, x)
    depth = y + row_h
    bpy.ops.mesh.primitive_plane_add(size=1, location=(width / 2, depth / 2, 0))
    floor = bpy.context.object; floor.scale = (width + 40, depth + 40, 1)
    done(floor, mat("Floor", (0.9, 0.9, 0.88)))
    target = bpy.data.objects.new("target", None); bpy.context.collection.objects.link(target)
    target.location = (width / 2, depth / 2, 0.5)
    span = max(width, depth)
    bpy.ops.object.camera_add(location=(width / 2, depth / 2 - span * 0.85, span * 1.05))
    cam = bpy.context.object
    tc = cam.constraints.new("TRACK_TO"); tc.target = target; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

for level, specs in LEVELS.items():
    if ONLY and level not in ONLY: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats.clear(); materials()
    out = os.path.join(OUT_ROOT, level)
    os.makedirs(out, exist_ok=True)
    lines, objs = [], []
    for spec in specs:
        o = make(level, spec)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, o.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL",
                                 axis_forward="-Z", axis_up="Y", object_types={"MESH"}, mesh_smooth_type="FACE", bake_space_transform=True)
        s = spec["size"]
        lines.append("fill|%s|%s|%g|%g|%g" % (spec["key"], o.name, s[0], s[1], s[2]))
        lines += ["hide|" + h for h in spec["hide"]]
        objs.append(o)
    with open(os.path.join(out, "dress.txt"), "w") as f: f.write("\n".join(lines) + "\n")
    sheet(level, objs, os.path.join(SHEETS, "models_" + level + ".png"))
    print("LEVEL", level, len(objs))
print("DONE")
