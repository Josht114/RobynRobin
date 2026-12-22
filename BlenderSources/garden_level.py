"""
Every custom model for The Garden (Robyn Robin), built to the exact sizes and positions in GardenLevel.cs.

World-placed models (oak, shed, pond...) are authored in the game's own coordinates, so in Unity they sit at the
origin and line up with the solid shapes they dress. Unit models (crate, plank, leaf lift, mushroom cap and stem)
are centred on the origin and get stretched to fill the shape they're attached to.

Coordinates below are UNITY coordinates (x right, y up, z forward). U() converts them to Blender's (x, z, y).

Run:  blender -b --factory-startup -P garden_level.py -- <fbx_out_dir> <preview_png>
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PREVIEW = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)

def U(x, y, z):            # Unity position -> Blender position
    return (x, z, y)

def US(sx, sy, sz):        # Unity size -> Blender size
    return (sx, sz, sy)

# ---------- materials ----------
mats = {}
def mat(name, rgb, rough=0.75, metal=0.0):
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

BARK = mat("Bark", (0.36, 0.25, 0.16))
BARK_DARK = mat("Bark Dark", (0.26, 0.17, 0.10))
MOSS = mat("Moss", (0.33, 0.50, 0.20))
LEAF = mat("Leaf", (0.30, 0.62, 0.24))
LEAF_DARK = mat("Leaf Dark", (0.20, 0.47, 0.19))
LEAF_LIGHT = mat("Leaf Light", (0.45, 0.72, 0.28))
SHED = mat("Shed Wall", (0.52, 0.75, 0.70))
SHED_TRIM = mat("Shed Trim", (0.95, 0.94, 0.88))
FELT = mat("Roof Felt", (0.62, 0.27, 0.22))
DOOR = mat("Door", (0.42, 0.28, 0.17))
GLASS = mat("Glass", (0.70, 0.88, 1.0), 0.1)
POT = mat("Terracotta", (0.80, 0.42, 0.25))
POT_DARK = mat("Terracotta Dark", (0.62, 0.30, 0.18))
SOIL = mat("Soil", (0.30, 0.19, 0.11))
STONE = mat("Stone", (0.52, 0.52, 0.49))
STONE_DARK = mat("Stone Dark", (0.40, 0.40, 0.38))
WATER = mat("Water", (0.30, 0.60, 0.88), 0.05)
LILY = mat("Lily Pad", (0.26, 0.60, 0.28))
PINK = mat("Pink", (1.0, 0.62, 0.80))
YELLOW = mat("Yellow", (1.0, 0.85, 0.22))
WOOD = mat("Wood", (0.66, 0.48, 0.30))
WOOD_DARK = mat("Wood Dark", (0.46, 0.32, 0.20))
HEDGE = mat("Hedge", (0.18, 0.44, 0.19))
HEDGE_LIGHT = mat("Hedge Light", (0.26, 0.54, 0.24))
ROSE = mat("Rose", (0.88, 0.16, 0.26))
METAL = mat("Metal", (0.58, 0.60, 0.63), 0.35, 0.6)
BRASS = mat("Brass", (0.85, 0.65, 0.25), 0.3, 0.8)
HOSE = mat("Hose", (0.22, 0.62, 0.24), 0.45)
REEL = mat("Reel", (0.20, 0.30, 0.65), 0.5)
BARROW = mat("Barrow Red", (0.85, 0.24, 0.20), 0.45)
TYRE = mat("Tyre", (0.08, 0.08, 0.08))
WHITE = mat("Fence White", (0.96, 0.94, 0.89))
MUSH = mat("Mushroom Red", (0.90, 0.20, 0.16), 0.35)
CREAM = mat("Cream", (0.96, 0.92, 0.82))
GILLS = mat("Gills", (0.85, 0.78, 0.66))
FLOWER = [mat("Flower Pink", (1.0, 0.35, 0.45)), mat("Flower Yellow", (1.0, 0.85, 0.25)), mat("Flower Lilac", (0.75, 0.50, 1.0)),
          mat("Flower White", (1.0, 1.0, 1.0)), mat("Flower Orange", (1.0, 0.55, 0.20)), mat("Flower Blue", (0.45, 0.65, 1.0))]

# ---------- building blocks (all in Unity coordinates) ----------
def done(o, m, smooth=False):
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = smooth
    return o

def box(c, s, m, yaw=0.0, tilt=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=U(*c), rotation=(math.radians(tilt), 0, -math.radians(yaw)))
    o = bpy.context.object
    o.scale = US(*s)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return done(o, m)

def cyl(bottom, r1, r2, h, m, verts=12):
    """Upright cylinder or cone standing on `bottom`."""
    x, y, z = bottom
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=U(x, y + h / 2, z))
    return done(bpy.context.object, m)

def cyl_along(a, b, r, m, verts=8):
    """A rod from point a to point b."""
    a, b = Vector(U(*a)), Vector(U(*b))
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return done(o, m)

def blob(c, size, m, sub=1, wobble=0.12):
    """A lumpy low-poly ball (leaves, stones, rocks)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=0.5, location=U(*c))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co *= 1.0 + random.uniform(-wobble, wobble)
    o.scale = US(*size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return done(o, m)

def torus(c, R, r, m, axis="x"):
    rot = {"x": (0, math.radians(90), 0), "y": (0, 0, 0), "z": (math.radians(90), 0, 0)}[axis]
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=18, minor_segments=6, location=U(*c), rotation=rot)
    return done(bpy.context.object, m)

def tube(points, r, m):
    """A bendy tube through Unity points (hoses)."""
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = U(*p)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("tube", cu)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    return done(bpy.context.object, m)

def flower(at, height, petal):
    x, y, z = at
    parts = [cyl((x, y, z), 0.025, 0.02, height, LEAF, 5)]
    parts.append(blob((x, y + height, z), (0.30, 0.10, 0.30), petal, 1, 0.05))
    parts.append(blob((x, y + height + 0.05, z), (0.10, 0.08, 0.10), YELLOW, 1, 0.0))
    parts.append(blob((x + 0.06, y + height * 0.45, z), (0.16, 0.04, 0.08), LEAF, 1, 0.0))
    return parts

def model(name, parts, origin=(0, 0, 0)):
    """Join parts into one object, origin at the given Unity point (world models: the origin)."""
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    bpy.context.scene.cursor.location = U(*origin)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    MODELS.append(o)
    return o

MODELS = []

# =====================================================================
# The Old Oak: trunk at (14, 0, 22), radius 1.2, 12 tall; five branch platforms; the canopy balls.
# =====================================================================
def old_oak():
    p = []
    c = (14.0, 0.0, 22.0)
    trunk = cyl(c, 1.32, 1.02, 12.0, BARK, 14)
    # Gnarl the trunk a little, but never inside the solid radius by much.
    for v in trunk.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > 0.5:
            k = 1.0 + random.uniform(-0.03, 0.07)
            v.co.x *= k; v.co.y *= k
    p.append(trunk)
    for i in range(6):                                         # root flares
        a = i / 6 * math.tau + 0.3
        p.append(blob((14 + math.cos(a) * 1.35, 0.25, 22 + math.sin(a) * 1.35), (1.1, 0.7, 1.1), BARK, 1, 0.1))
    for y in (2.2, 5.6, 8.4, 10.6):                            # knots and moss patches
        a = random.uniform(0, math.tau)
        p.append(blob((14 + math.cos(a) * 1.15, y, 22 + math.sin(a) * 1.15), (0.5, 0.6, 0.5), BARK_DARK, 1, 0.1))
        a += 2.1
        p.append(blob((14 + math.cos(a) * 1.12, y - 1.0, 22 + math.sin(a) * 1.12), (0.7, 0.9, 0.35), MOSS, 1, 0.15))

    # Branches: the top surface is exactly where you land; a thicker limb joins each to the trunk.
    branches = [((14.0, 3.6, 20.2), (2.2, 0.3, 1.2)), ((16.0, 4.95, 22.0), (1.6, 0.3, 2.2)), ((14.0, 6.3, 24.0), (2.2, 0.3, 1.6)),
                ((12.0, 7.65, 22.0), (1.6, 0.3, 2.2)), ((14.0, 9.0, 20.0), (2.2, 0.3, 1.6))]
    for (bc, bs) in branches:
        x, y, z = bc
        p.append(box(bc, bs, BARK_DARK))
        out = Vector((x - 14.0, 0, z - 22.0)).normalized()
        tip = (x + out.x * (max(bs[0], bs[2]) * 0.45), y - 0.1, z + out.z * (max(bs[0], bs[2]) * 0.45))
        p.append(cyl_along((14.0, y - 1.0, 22.0), (x, y - 0.12, z), 0.28, BARK, 8))
        p.append(blob(tip, (0.9, 0.45, 0.9), LEAF_LIGHT, 1, 0.15))  # a little leafy tuft at the end, below the walking surface
        p[-1].location.z -= 0.25

    # Canopy: clusters of lumpy leaf balls filling the same space as the old balls.
    canopy = [((14.0, 15.5, 22.0), 7.0), ((10.8, 14.5, 22.0), 5.0), ((17.6, 14.8, 22.5), 5.0), ((14.0, 14.2, 25.2), 5.0), ((14.0, 14.4, 18.6), 5.0)]
    for (cc, d) in canopy:
        for k in range(4):
            off = (random.uniform(-0.2, 0.2) * d, random.uniform(-0.12, 0.15) * d, random.uniform(-0.2, 0.2) * d)
            s = d * random.uniform(0.62, 0.78)
            p.append(blob((cc[0] + off[0], cc[1] + off[1], cc[2] + off[2]), (s, s * 0.85, s), random.choice([LEAF, LEAF_DARK, LEAF_LIGHT]), 1, 0.12))
    # The trunk carries on up into the canopy (no long limbs: they crowd the camera at the nest).
    p.append(cyl((14.0, 11.9, 22.0), 1.02, 0.7, 2.2, BARK, 14))
    return model("garden_oak", p)

# =====================================================================
# The shed (box 11..17 x 0..3 x 5.5..10.5, flat roof top at 3.3) and the three flower pots.
# =====================================================================
def shed():
    p = []
    p.append(box((14.0, 1.5, 8.0), (6.0, 3.0, 5.0), SHED))
    for i in range(10):                                        # weatherboard lines on the front and back
        y = 0.25 + i * 0.29
        for z in (5.485, 10.515):
            p.append(box((14.0, y, z), (6.02, 0.05, 0.03), SHED_TRIM if i % 3 == 0 else mat("Shed Line", (0.44, 0.65, 0.60))))
    for x in (11.0, 17.0):                                     # corner posts
        for z in (5.5, 10.5):
            p.append(box((x, 1.5, z), (0.22, 3.0, 0.22), SHED_TRIM))
    # Roof: flat felt top at exactly 3.3 with overhang and a trim edge.
    p.append(box((14.0, 3.15, 8.0), (7.0, 0.3, 6.0), FELT))
    p.append(box((14.0, 3.0, 5.0), (7.1, 0.12, 0.1), SHED_TRIM))
    p.append(box((14.0, 3.0, 11.0), (7.1, 0.12, 0.1), SHED_TRIM))
    for k in range(6):                                         # felt strips (flush with the top)
        p.append(box((11.0 + 0.6 + k * 1.15, 3.295, 8.0), (0.05, 0.012, 6.0), mat("Felt Line", (0.50, 0.21, 0.17))))
    # Door with planks, cross brace and a handle (front, facing -z).
    p.append(box((14.6, 1.1, 5.47), (1.2, 2.2, 0.06), DOOR))
    for k in range(4):
        p.append(box((14.15 + k * 0.3, 1.1, 5.44), (0.02, 2.2, 0.02), WOOD_DARK))
    p.append(box((14.6, 1.1, 5.43), (1.1, 0.1, 0.03), WOOD_DARK, 0, 0))
    p.append(blob((14.05, 1.1, 5.40), (0.09, 0.09, 0.09), BRASS, 1, 0))
    # Window with frame, cross bars and a flower box.
    p.append(box((12.4, 1.8, 5.47), (1.3, 1.0, 0.05), SHED_TRIM))
    p.append(box((12.4, 1.8, 5.44), (1.1, 0.8, 0.04), GLASS))
    p.append(box((12.4, 1.8, 5.42), (0.06, 0.8, 0.03), SHED_TRIM))
    p.append(box((12.4, 1.8, 5.42), (1.1, 0.06, 0.03), SHED_TRIM))
    p.append(box((12.4, 1.2, 5.3), (1.3, 0.25, 0.3), WOOD))
    for k in range(5):
        p += flower((11.9 + k * 0.25, 1.3, 5.3), 0.18, FLOWER[k % 6])
    # Flower pots: tapered terracotta with a rim and soil (tops stay where you land).
    for (bx, bz, h) in ((6.0, 4.0, 0.8), (7.6, 3.0, 1.6), (9.3, 3.6, 2.5)):
        p.append(cyl((bx, 0, bz), 0.5, 0.6, h - 0.15, POT, 14))
        p.append(cyl((bx, h - 0.17, bz), 0.68, 0.68, 0.17, POT_DARK, 14))
        p.append(cyl((bx, h - 0.02, bz), 0.56, 0.56, 0.03, SOIL, 14))
        p.append(blob((bx + 0.35, h + 0.05, bz + 0.3), (0.25, 0.18, 0.2), LEAF, 1, 0.1))  # a sprout at the edge
    return model("garden_shed", p)

# =====================================================================
# Bird bath at (0, 0, -4).
# =====================================================================
def bird_bath():
    p = []
    c = (0.0, 0.0, -4.0)
    p.append(cyl(c, 0.55, 0.45, 0.15, STONE_DARK, 10))
    p.append(cyl((0, 0.15, -4), 0.3, 0.2, 0.25, STONE, 10))
    p.append(cyl((0, 0.40, -4), 0.2, 0.2, 0.45, STONE, 10))
    p.append(cyl((0, 0.85, -4), 0.2, 0.4, 0.15, STONE, 10))
    p.append(cyl((0, 1.0, -4), 0.45, 0.95, 0.22, STONE, 16))     # bowl underside
    p.append(cyl((0, 1.22, -4), 0.95, 0.95, 0.08, STONE_DARK, 16))  # lip
    p.append(cyl((0, 1.28, -4), 0.8, 0.8, 0.02, WATER, 16))
    return model("garden_bird_bath", p)

# =====================================================================
# Pond at (-14, 0, 0): stones round the edge, lily pads (tops at 0.25), a water lily and the big rock.
# The water surface stays the game's own.
# =====================================================================
def pond():
    p = []
    for i in range(30):
        a = i / 30 * math.tau
        s = 0.55 + random.random() * 0.4
        p.append(blob((-14 + math.cos(a) * 6.15, 0.08, math.sin(a) * 6.15), (s * 1.3, s * 0.55, s), random.choice([STONE, STONE_DARK]), 1, 0.2))
    pads = [(-10, 0, -2), (-12.5, 0, 0.5), (-15, 0, -1.5), (-17, 0, 1.5), (-11.5, 0, 3.5)]
    for (x, y, z) in pads:
        pad = cyl((x, 0.05, z), 0.9, 0.9, 0.2, LILY, 16)
        # Cut a notch out of each pad so it reads as a lily pad.
        bm = bmesh.new(); bm.from_mesh(pad.data)
        for v in bm.verts:
            ang = math.atan2(v.co.y, v.co.x)
            if abs(ang) < 0.35 and math.hypot(v.co.x, v.co.y) > 0.1:
                v.co.x *= 0.25; v.co.y *= 0.25
        bm.to_mesh(pad.data); bm.free()
        pad.rotation_euler.z = random.uniform(0, math.tau)
        p.append(pad)
        p.append(cyl((x, 0.0, z), 0.08, 0.08, 0.06, LEAF_DARK, 6))  # stalk into the water
    # The water lily on the first pad.
    for k in range(6):
        a = k / 6 * math.tau
        petal = blob((-10.4 + math.cos(a) * 0.14, 0.33, -1.6 + math.sin(a) * 0.14), (0.22, 0.1, 0.12), PINK, 1, 0)
        petal.rotation_euler.z = -a
        p.append(petal)
    p.append(blob((-10.4, 0.37, -1.6), (0.12, 0.1, 0.12), YELLOW, 1, 0))
    # The big rock (a sphere of radius 1 at y -0.2), mossy on top.
    p.append(blob((-14, -0.2, 3), (2.05, 2.0, 2.05), STONE, 2, 0.06))
    p.append(blob((-14, 0.65, 3.1), (1.3, 0.3, 1.1), MOSS, 1, 0.15))
    # Reeds on the far bank.
    for k in range(9):
        a = math.radians(200 + k * 8)
        x, z = -14 + math.cos(a) * 6.6, math.sin(a) * 6.6
        p.append(cyl((x, 0, z), 0.04, 0.02, 1.2 + random.random() * 0.6, LEAF_DARK, 5))
        p.append(cyl((x, 1.1, z), 0.07, 0.07, 0.35, DOOR, 6))
    return model("garden_pond", p)

# =====================================================================
# Path, raised beds and the low hedge.
# =====================================================================
def beds():
    p = []
    z = -26.0
    while z <= -6.0 + 0.01:
        x = math.sin(z) * 0.3
        st = cyl((x, -0.02, z), 0.62, 0.58, 0.07, random.choice([STONE, STONE_DARK]), 9)
        st.rotation_euler.z = random.uniform(0, math.tau)
        p.append(st)
        z += 2.0
    for x in (-6.0, 6.0):
        # Plank sides around the soil (the bed's box is 4 x 0.5 x 2).
        for (cx, cz, sx, sz) in ((x, -17.0, 4.0, 0.15), (x, -15.0, 4.0, 0.15), (x - 2.0, -16.0, 0.15, 2.0), (x + 2.0, -16.0, 0.15, 2.0)):
            for k in range(2):
                p.append(box((cx, 0.125 + k * 0.25, cz + (0.075 if cz < -16 else -0.075 if cz > -16 else 0)), (sx, 0.23, sz), WOOD if k == 0 else WOOD_DARK))
        p.append(box((x, 0.25, -16.0), (3.7, 0.5, 1.7), SOIL))
        for i in range(6):
            fx = x - 1.5 + i * 0.6
            fz = -16.0 + (-0.5 if i % 2 == 0 else 0.5)
            p += flower((fx, 0.5, fz), 0.45, FLOWER[(i + (2 if x > 0 else 0)) % 6])
        for i in range(5):                                     # rows of lettuces between the flowers
            p.append(blob((x - 1.2 + i * 0.6, 0.6, -16.0), (0.35, 0.25, 0.35), LEAF_LIGHT, 1, 0.2))
    # Low hedge (8 x 1.2 x 1.2 at (20, 0.6, -16)): a clipped block with leafy lumps.
    p.append(box((20.0, 0.58, -16.0), (7.9, 1.16, 1.1), HEDGE))
    for i in range(60):
        side = random.choice([-1, 1])
        p.append(blob((16.3 + random.random() * 7.4, 0.25 + random.random() * 0.75, -16.0 + side * 0.53), (0.7, 0.6, 0.3), random.choice([HEDGE, HEDGE, HEDGE_LIGHT]), 1, 0.2))
    return model("garden_beds", p)

# =====================================================================
# Tall hedge and the rose trellis.
# =====================================================================
def hedge_trellis():
    p = []
    # Tall hedge: 14 x 4 x 2 at (-13, 2, 18); top at 4 stays flat for walking.
    p.append(box((-13.0, 1.98, 18.0), (13.9, 3.96, 1.9), HEDGE))
    for i in range(190):
        side = random.choice([-1, 1])
        p.append(blob((-19.7 + random.random() * 13.4, 0.35 + random.random() * 3.3, 18.0 + side * 0.93), (1.1, 0.95, 0.4), random.choice([HEDGE, HEDGE, HEDGE_LIGHT]), 1, 0.2))
    for i in range(14):
        p.append(blob((-19.6 + i * 1.0, 3.98, 18.0), (0.9, 0.06, 1.7), HEDGE_LIGHT, 1, 0.1))
    # Trellis: four posts, a slatted top (top surface 5.225), diagonal lattice on the back.
    for x in (-6.3, -1.7):
        for z in (25.7, 27.3):
            p.append(box((x, 2.5, z), (0.18, 5.0, 0.18), WOOD))
    p.append(box((-4.0, 5.1, 26.5), (5.0, 0.25, 2.0), WOOD))
    for k in range(9):
        p.append(box((-6.2 + k * 0.55, 5.235, 26.5), (0.12, 0.02, 2.05), WOOD_DARK))
    for k in range(8):                                         # lattice slats
        x0 = -6.3 + k * 0.66
        p.append(cyl_along((x0, 0.3, 27.35), (x0 + 1.6, 4.9, 27.35), 0.035, WOOD_DARK, 4))
        p.append(cyl_along((x0 + 1.6, 0.3, 27.35), (x0, 4.9, 27.35), 0.035, WOOD_DARK, 4))
    for i in range(14):                                        # climbing roses where the old ones were
        x = -6.3 + (i % 7) * 0.77
        y = 1.2 + (i // 7) * 2.0 + math.sin(i) * 0.4
        for k in range(3):
            p.append(blob((x + random.uniform(-0.1, 0.1), y + random.uniform(-0.08, 0.08), 27.45), (0.2, 0.2, 0.2), ROSE, 1, 0.1))
        p.append(blob((x + 0.3, y - 0.4, 27.45), (0.6, 0.4, 0.3), LEAF_DARK, 1, 0.2))
        p.append(cyl_along((x, y, 27.42), (x + 0.4, y - 1.6, 27.42), 0.03, LEAF_DARK, 4))
    return model("garden_hedge_trellis", p)

# =====================================================================
# Garden hose: tap post, reel, hose along the old path, nozzle. (The tap's red handle stays the game's own, it turns.)
# =====================================================================
def hose():
    p = []
    p.append(box((18.4, 0.6, 6.2), (0.4, 1.2, 0.4), METAL))
    p.append(box((18.4, 1.22, 6.2), (0.48, 0.05, 0.48), METAL))
    p.append(cyl_along((18.6, 0.9, 6.2), (18.85, 0.9, 6.2), 0.07, BRASS, 8))
    p.append(cyl_along((18.85, 0.92, 6.2), (18.85, 0.75, 6.2), 0.06, BRASS, 8))
    # Reel: two side wheels, a drum wound with hose, a stand.
    for zz in (4.78, 5.02):
        p.append(torus((18.4, 0.5, zz), 0.4, 0.04, REEL, "z"))
    for k in range(4):
        p.append(torus((18.4, 0.5, 4.84 + k * 0.045), 0.22, 0.06, HOSE, "z"))
    p.append(cyl_along((18.4, 0.0, 4.75), (18.4, 0.5, 4.75), 0.04, REEL, 6))
    p.append(cyl_along((18.4, 0.0, 5.05), (18.4, 0.5, 5.05), 0.04, REEL, 6))
    p.append(tube([(18.4, 0.3, 5.05), (18.6, 0.1, 5.8), (18.7, 0.08, 6.4), (19.6, 0.08, 6.6), (20.2, 0.08, 7.3), (21.0, 0.08, 7.6), (21.0, 0.1, 7.95)], 0.07, HOSE))
    p.append(cyl((21.0, 0.0, 8.0), 0.17, 0.13, 0.2, BRASS, 10))
    p.append(cyl((21.0, 0.2, 8.0), 0.11, 0.09, 0.15, BRASS, 10))
    return model("garden_hose", p)

# =====================================================================
# The level's own wheelbarrow: tray (9, 0.75, -3) 1.2 x 0.45 x 1.6, wheel at z -1.9, handles toward -z.
# =====================================================================
def wheelbarrow():
    p = []
    bpy.ops.mesh.primitive_cube_add(size=1, location=U(9.0, 0.75, -3.0))
    tray = bpy.context.object
    tray.scale = US(1.0, 0.45, 1.35)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new(); bm.from_mesh(tray.data)
    for v in bm.verts:
        if v.co.z > 0: v.co.x *= 1.2; v.co.y *= 1.18          # wider at the top
    bm.to_mesh(tray.data); bm.free()
    p.append(done(tray, BARROW))
    p.append(box((9.0, 0.95, -3.0), (1.1, 0.04, 1.45), SOIL))
    p.append(torus((9.0, 0.3, -1.9), 0.25, 0.07, TYRE, "x"))
    p.append(cyl_along((8.88, 0.3, -1.9), (9.12, 0.3, -1.9), 0.08, METAL, 8))
    for x in (8.55, 9.45):
        p.append(cyl_along((x, 0.3, -1.9), (x, 0.8, -4.95), 0.04, METAL, 6))     # frame and handles
        p.append(cyl_along((x, 0.75, -4.65), (x, 0.82, -5.05), 0.055, TYRE, 6))  # grips
        p.append(cyl_along((x, 0.55, -3.6), (x, 0.0, -3.7), 0.035, METAL, 6))    # legs
    p.append(cyl_along((8.88, 0.3, -1.9), (8.55, 0.3, -1.9), 0.03, METAL, 6))
    p.append(cyl_along((9.12, 0.3, -1.9), (9.45, 0.3, -1.9), 0.03, METAL, 6))
    for k in range(3):                                         # a few pots of seedlings in the tray
        p.append(cyl((8.75 + k * 0.25, 0.95, -3.2 + k * 0.2), 0.1, 0.13, 0.18, POT, 8))
        p.append(blob((8.75 + k * 0.25, 1.18, -3.2 + k * 0.2), (0.2, 0.14, 0.2), LEAF_LIGHT, 1, 0.2))
    return model("garden_wheelbarrow", p)

# =====================================================================
# Picket fence round the garden (edge 30.8), pointed pickets and two rails.
# =====================================================================
def fence():
    p = []
    edge = 30.8
    for side in range(4):
        along_x = side < 2
        sign = 1 if side % 2 == 0 else -1
        a = -edge
        while a <= edge + 0.001:
            pos = (a, 0.55, sign * edge) if along_x else (sign * edge, 0.55, a)
            size = (0.26, 1.1, 0.06) if along_x else (0.06, 1.1, 0.26)
            p.append(box(pos, size, WHITE))
            tip = cyl((pos[0], 1.1, pos[2]), 0.15, 0.0, 0.22, WHITE, 4)
            tip.rotation_euler.z = math.radians(45)
            if along_x: tip.scale = (1.0, 0.3, 1.0)
            else: tip.scale = (0.3, 1.0, 1.0)
            p.append(tip)
            a += 1.0
        for r in range(2):
            y = 0.35 + r * 0.55
            pos = (0, y, sign * (edge + 0.06)) if along_x else (sign * (edge + 0.06), y, 0)
            size = (edge * 2, 0.12, 0.05) if along_x else (0.05, 0.12, edge * 2)
            p.append(box(pos, size, WHITE))
    return model("garden_fence", p)

# =====================================================================
# Unit models, stretched in the game to fill a shape (they move or squash with it).
# Each is centred on the origin.
# =====================================================================
def crate():
    p = [box((0, 0, 0), (0.9, 0.9, 0.9), WOOD_DARK)]
    for k in range(3):                                         # slats on each side
        y = -0.33 + k * 0.33
        p.append(box((0, y, -0.47), (1.0, 0.22, 0.06), WOOD))
        p.append(box((0, y, 0.47), (1.0, 0.22, 0.06), WOOD))
        p.append(box((-0.47, y, 0), (0.06, 0.22, 1.0), WOOD))
        p.append(box((0.47, y, 0), (0.06, 0.22, 1.0), WOOD))
    for x in (-0.47, 0.47):
        for z in (-0.47, 0.47):
            p.append(box((x, 0, z), (0.08, 1.0, 0.08), WOOD_DARK))
    p.append(box((0, 0.47, 0), (0.96, 0.06, 0.96), WOOD))
    for k in range(4):
        p.append(box((-0.36 + k * 0.24, 0.495, 0), (0.02, 0.01, 0.96), WOOD_DARK))
    return model("garden_crate", p)

def plank():
    p = [box((0, 0, 0), (1.0, 1.0, 1.0), WOOD)]
    for k in range(4):
        p.append(box((-0.375 + k * 0.25, 0.5, 0), (0.015, 0.02, 1.0), WOOD_DARK))
    for z in (-0.4, 0.4):
        p.append(box((0, -0.55, z), (1.0, 0.1, 0.08), WOOD_DARK))
    return model("garden_plank", p)

def leaf_lift():
    """A big flat leaf, pointed at one end, with a midrib and veins."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=1.0, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:                                   # pinch into a leaf shape (point toward +z in Unity)
        t = v.co.y / 0.5
        v.co.x *= 0.95 - 0.35 * max(0.0, t) ** 2
        if t > 0.6: v.co.y += 0.12 * (t - 0.6)
    p = [done(o, LEAF_LIGHT)]
    p.append(box((0, 0.5, 0), (0.06, 0.06, 1.0), LEAF_DARK))
    for k in range(4):
        zz = -0.3 + k * 0.2
        p.append(box((0.18, 0.5, zz + 0.05), (0.35, 0.04, 0.03), LEAF_DARK, -30))
        p.append(box((-0.18, 0.5, zz + 0.05), (0.35, 0.04, 0.03), LEAF_DARK, 30))
    return model("garden_leaf_lift", p)

def mushroom_cap():
    """Dome cap with white spots and gills underneath, filling a ball's bounds."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=9, radius=0.5, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        if v.co.z < 0: v.co.z *= 0.35                           # flatten the underside
    p = [done(o, MUSH, True)]
    p.append(cyl((0, -0.2, 0), 0.45, 0.2, 0.08, GILLS, 18))
    for k in range(7):
        a = k / 7 * math.tau
        r = 0.32
        spot = blob((math.cos(a) * r, 0.36, math.sin(a) * r), (0.13, 0.05, 0.13), CREAM, 1, 0)
        p.append(spot)
    p.append(blob((0, 0.5, 0), (0.15, 0.04, 0.15), CREAM, 1, 0))
    return model("garden_mushroom_cap", p)

def mushroom_stem():
    p = [cyl((0, -0.5, 0), 0.5, 0.42, 1.0, CREAM, 12)]
    p.append(cyl((0, 0.15, 0), 0.5, 0.5, 0.08, mat("Ring", (0.92, 0.86, 0.74)), 12))
    return model("garden_mushroom_stem", p)

old_oak(); shed(); bird_bath(); pond(); beds(); hedge_trellis(); hose(); wheelbarrow(); fence()
world_models = list(MODELS)
crate(); plank(); leaf_lift(); mushroom_cap(); mushroom_stem()
unit_models = MODELS[len(world_models):]

# ---------- bounds sidecar: where each model should sit, in Unity coordinates ----------
# The game measures the imported model and turns/scales it until it matches, so FBX axis and unit settings can't
# put anything out of line with the solid shapes.
with open(os.path.join(OUT, "bounds.txt"), "w") as f:
    for o in MODELS:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c, sz = (lo + hi) / 2, hi - lo
        f.write("%s %.4f %.4f %.4f %.4f %.4f %.4f\n" % (o.name, c.x, c.z, c.y, sz.x, sz.z, sz.y))

# ---------- export ----------
for o in MODELS:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             object_types={"MESH"}, mesh_smooth_type="FACE", bake_space_transform=True)

# ---------- preview: the whole garden laid out, plus the unit models in a row ----------
for o in unit_models: o.hide_render = True
def placed_unit(name, c, s):
    src = bpy.data.objects[name]
    o = src.copy(); o.data = src.data
    bpy.context.collection.objects.link(o)
    o.hide_render = False
    o.location = U(*c); o.scale = US(*s)
for i, c in enumerate([(-22, 0.6, -18), (-20.6, 0.6, -17.4), (-23.3, 0.6, -19.4), (-22, 1.8, -18)]):
    placed_unit("garden_crate", c, (1.2, 1.2, 1.2))
placed_unit("garden_plank", (14, 3.2, 14.5), (2.2, 0.3, 2.0))
placed_unit("garden_leaf_lift", (-4, 0.05, 24), (2.2, 0.25, 2.2))
for at in ((-13, 0, 15), (6, 0, -10)):
    placed_unit("garden_mushroom_stem", (at[0], 0.4, at[2]), (0.7, 0.8, 0.7))
    placed_unit("garden_mushroom_cap", (at[0], 0.85, at[2]), (2.4, 0.7, 2.4))

bpy.ops.mesh.primitive_plane_add(size=64, location=(0, 0, 0))
done(bpy.context.object, mat("Lawn", (0.42, 0.66, 0.30)))
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=6, depth=0.04, location=U(-14, 0.02, 0))
done(bpy.context.object, WATER)
bpy.ops.mesh.primitive_uv_sphere_add(radius=400, location=(0, 0, 0))
done(bpy.context.object, mat("Sky", (0.58, 0.80, 0.96)))

scene = bpy.context.scene
target = bpy.data.objects.new("target", None)
bpy.context.collection.objects.link(target)
target.location = U(2, 2, 8)
bpy.ops.object.camera_add(location=U(-8, 26, -30))
cam = bpy.context.object
cam.data.lens = 26
tc = cam.constraints.new("TRACK_TO"); tc.target = target; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.filepath = PREVIEW
bpy.ops.render.render(write_still=True)

# A close-up of the oak and shed.
target.location = U(13, 5, 14)
cam.location = U(2, 8, -2)
scene.render.filepath = PREVIEW.replace(".png", "_closeup.png")
bpy.ops.render.render(write_still=True)
print("DONE", [o.name for o in MODELS])
