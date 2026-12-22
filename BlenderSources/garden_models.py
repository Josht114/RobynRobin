"""Builds three low-poly garden models for Robyn Robin and exports each as FBX, plus a preview render.
Run: blender -b -P garden_models.py -- <fbx_out_dir> <preview_png>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT, PREVIEW = args[0], args[1]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {}

def mat(name, rgb, rough=0.7):
    if name in mats: return mats[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    mats[name] = m
    return m

def finish(o, material, smooth=False):
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = smooth
    return o

def cyl(r1, r2, h, at, mat_, verts=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=at, rotation=rot)
    return finish(bpy.context.object, mat_)

def box(size, at, mat_, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, mat_)

def ball(r, at, mat_, scale=(1, 1, 1), sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=at)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, mat_)

def torus(R, r, at, mat_, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=16, minor_segments=6, location=at, rotation=rot)
    return finish(bpy.context.object, mat_)

def join(parts, name, x_offset):
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    # Origin at the bottom centre, so it stands on the ground.
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    o.location.x = x_offset
    return o

# ---------- colours ----------
red = mat("Hat Red", (0.80, 0.08, 0.06))
blue = mat("Coat Blue", (0.12, 0.30, 0.75))
skin = mat("Skin", (0.95, 0.70, 0.55))
white = mat("Beard White", (0.95, 0.95, 0.92))
black = mat("Belt Black", (0.06, 0.05, 0.05))
gold = mat("Buckle Gold", (1.0, 0.78, 0.15), 0.3)
brown = mat("Boot Brown", (0.35, 0.20, 0.10))
wood = mat("Wood", (0.62, 0.42, 0.24))
woodDark = mat("Wood Dark", (0.38, 0.24, 0.13))
roof = mat("Roof Red", (0.70, 0.18, 0.12))
hole = mat("Hole", (0.05, 0.04, 0.03))
green = mat("Barrow Green", (0.20, 0.55, 0.28), 0.4)
metal = mat("Metal", (0.55, 0.57, 0.60), 0.35)
tyre = mat("Tyre", (0.08, 0.08, 0.08))
soil = mat("Soil", (0.30, 0.19, 0.11))
leaf = mat("Leaf", (0.25, 0.60, 0.20))
pink = mat("Flower Pink", (1.0, 0.45, 0.70))
yellow = mat("Flower Yellow", (1.0, 0.85, 0.20))

# ---------- garden gnome (about 1 m tall) ----------
g = []
g.append(cyl(0.09, 0.09, 0.08, (-0.09, 0.02, 0.04), brown))           # boots
g.append(cyl(0.09, 0.09, 0.08, (0.09, 0.02, 0.04), brown))
g.append(cyl(0.24, 0.17, 0.40, (0, 0, 0.28), blue, 12))                # coat
g.append(cyl(0.215, 0.215, 0.06, (0, 0, 0.30), black, 12))             # belt
g.append(box((0.08, 0.03, 0.06), (0, -0.21, 0.30), gold))              # buckle
g.append(ball(0.15, (0, 0, 0.58), skin))                               # head
g.append(cyl(0.03, 0.17, 0.34, (0, -0.12, 0.40), white, 10, (math.radians(12), 0, 0)))  # beard: wide at the chin, pointed at the bottom
g.append(ball(0.045, (0, -0.15, 0.58), skin))                          # nose
g.append(ball(0.022, (-0.06, -0.13, 0.63), black, sub=1))              # eyes
g.append(ball(0.022, (0.06, -0.13, 0.63), black, sub=1))
g.append(cyl(0.17, 0.17, 0.05, (0, 0, 0.68), red, 12))                 # hat brim
g.append(cyl(0.165, 0.0, 0.42, (0, 0.04, 0.90), red, 12, (math.radians(10), 0, 0)))  # pointy hat
g.append(cyl(0.05, 0.045, 0.24, (-0.22, -0.02, 0.36), blue, 8, (0, math.radians(-25), 0)))  # arms
g.append(cyl(0.05, 0.045, 0.24, (0.22, -0.02, 0.36), blue, 8, (0, math.radians(25), 0)))
g.append(ball(0.045, (-0.27, -0.04, 0.25), skin, sub=1))               # hands
g.append(ball(0.045, (0.27, -0.04, 0.25), skin, sub=1))
g.append(cyl(0.014, 0.014, 0.55, (0.29, -0.05, 0.28), woodDark, 6))     # spade handle
g.append(box((0.10, 0.015, 0.13), (0.29, -0.05, 0.02), metal))         # spade blade
gnome = join(g, "garden_gnome", -1.6)

# ---------- bird house on a post (about 2 m tall) ----------
b = []
b.append(box((0.09, 0.09, 1.4), (0, 0, 0.70), woodDark))               # post
b.append(box((0.42, 0.38, 0.40), (0, 0, 1.60), wood))                  # house body
# Pitched roof: two slanted planks meeting at the ridge.
b.append(box((0.52, 0.03, 0.34), (0, -0.12, 1.90), roof, (math.radians(-50), 0, 0)))
b.append(box((0.52, 0.03, 0.34), (0, 0.12, 1.90), roof, (math.radians(50), 0, 0)))
b.append(cyl(0.065, 0.065, 0.02, (0, -0.19, 1.66), hole, 12, (math.radians(90), 0, 0)))  # door hole
b.append(cyl(0.012, 0.012, 0.10, (0, -0.24, 1.55), woodDark, 6, (math.radians(90), 0, 0)))  # perch
b.append(box((0.48, 0.44, 0.03), (0, 0, 1.39), woodDark))              # floor ledge
b.append(box((0.26, 0.04, 0.04), (0, 0, 1.30), woodDark, (0, 0, 0)))   # brace
birdhouse = join(b, "bird_house", 0.0)

# ---------- wheelbarrow full of flowers (about 0.7 m tall) ----------
w = []
# Tray: a box whose top is wider than its bottom.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.05, 0.45))
tray = bpy.context.object
tray.scale = (0.55, 0.75, 0.28)
bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(tray.data)
for v in bm.verts:
    if v.co.z > 0: v.co.x *= 1.35; v.co.y *= 1.25
bm.to_mesh(tray.data); bm.free()
w.append(finish(tray, green))
w.append(box((0.62, 0.80, 0.08), (0, 0.06, 0.57), soil))               # soil heaped in the tray
w.append(torus(0.17, 0.05, (0, -0.55, 0.22), tyre, (0, math.radians(90), 0)))  # wheel
w.append(cyl(0.06, 0.06, 0.12, (0, -0.55, 0.22), metal, 8, (0, math.radians(90), 0)))  # hub
for x in (-0.22, 0.22):
    w.append(cyl(0.025, 0.025, 1.25, (x, 0.10, 0.36), metal, 8, (math.radians(-80), 0, 0)))  # frame/handles
    w.append(cyl(0.035, 0.035, 0.14, (x, 0.72, 0.47), black, 8, (math.radians(-80), 0, 0)))  # grips
    w.append(cyl(0.022, 0.022, 0.34, (x, 0.42, 0.17), metal, 6))       # legs
w.append(cyl(0.02, 0.02, 0.48, (0, -0.48, 0.25), metal, 6, (0, math.radians(90), 0)))  # axle
for i, (x, y, c) in enumerate([(-0.18, -0.15, pink), (0.15, -0.05, yellow), (-0.05, 0.20, pink), (0.20, 0.30, yellow), (-0.22, 0.32, yellow)]):
    w.append(cyl(0.012, 0.012, 0.20, (x, y, 0.70), leaf, 5))          # stems
    w.append(ball(0.07, (x, y, 0.82), c, (1, 1, 0.6), 1))             # blooms
    w.append(ball(0.06, (x + 0.05, y, 0.66), leaf, (1.4, 0.8, 0.4), 1))  # leaves
barrow = join(w, "wheelbarrow", 1.7)

# ---------- export each on its own ----------
for o in (gnome, birdhouse, barrow):
    x = o.location.x
    o.location.x = 0
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, o.name + ".fbx"), use_selection=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             object_types={"MESH"}, mesh_smooth_type="FACE", bake_space_transform=True)
    o.location.x = x

# ---------- preview render ----------
scene = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
finish(bpy.context.object, mat("Grass", (0.35, 0.62, 0.28)))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 6, 5), rotation=(math.radians(90), 0, 0))
finish(bpy.context.object, mat("Sky", (0.55, 0.75, 0.95)))
bpy.ops.object.camera_add(location=(0.0, -7.6, 2.0), rotation=(math.radians(82), 0, 0))
scene.camera = bpy.context.object
bpy.ops.object.light_add(type="SUN", location=(2, -3, 5), rotation=(math.radians(45), math.radians(15), math.radians(30)))
bpy.context.object.data.energy = 4
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = False
scene.display.shading.background_type = "VIEWPORT" if hasattr(scene.display.shading, "background_type") else None
scene.world = bpy.data.worlds.new("Sky")
scene.world.color = (0.55, 0.75, 0.95)
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.film_transparent = False
scene.render.filepath = PREVIEW
bpy.ops.render.render(write_still=True)
print("DONE", [o.name for o in (gnome, birdhouse, barrow)])
