# Run by garden_level.py: a numbered picture of each model that was just made, with the game's own textures.
# title, model, the part to show (x, y, z from and to, in the level's coordinates) or None for all of it, camera height
SHOTS = [
    ("Old Oak", "garden_oak", None, .12), ("Old Oak - climbing branches", "garden_oak", (9.5, 0, 17, 18.5, 11.2, 27), .15),
    ("Shed", "garden_shed", (10.2, -1, 4.8, 18, 4, 11.5), .35), ("Shed - door and window", "garden_shed", (11.4, 0, 4.8, 15.6, 2.7, 5.8), .12), ("Flower pots", "garden_shed", (5, -1, 2, 10.15, 3, 4.75), .45),
    ("Bird bath", "garden_bird_bath", None, .35), ("Pond", "garden_pond", None, .55), ("Pond - lily pads", "garden_pond", (-13.4, 0, -3.2, -8.8, .5, 1.6), .5),
    ("Stepping stones", "garden_beds", (-1.6, -1, -27, 1.6, 1, -5), .6), ("Raised bed", "garden_beds", (-8.4, -1, -17.3, -3.6, 2, -14.7), .5), ("Low hedge", "garden_beds", (15, -1, -17.5, 25, 3, -14.5), .3),
    ("Tall hedge", "garden_hedge_trellis", (-22, -1, 16, -5, 6, 20), .25), ("Rose trellis", "garden_hedge_trellis", (-8, -1, 24.5, 0, 6, 29), .15),
    ("Garden hose and tap", "garden_hose", None, .5), ("Tap handle", "garden_tap_handle", None, .4), ("Wheelbarrow", "garden_wheelbarrow", None, .4), ("Fence", "garden_fence", (26.5, -1, 29.5, 32, 2, 32), .25),
    ("Crate", "garden_crate", None, .45), ("Moving plank", "garden_plank", None, .45), ("Leaf lift", "garden_leaf_lift", None, .6), ("Bouncy mushroom - cap", "garden_mushroom_cap", None, .3), ("Bouncy mushroom - stem", "garden_mushroom_stem", None, .25),
    ("Tree A", "tree_a", None, .12), ("Tree B", "tree_b", None, .12), ("Bush", "bush_a", None, .3), ("Flowering bush", "bush_b", None, .3), ("Grass tuft", "grass_tuft", None, .3),
    ("Daisy", "flower_daisy", None, .5), ("Poppy", "flower_poppy", None, .5), ("Tulip", "flower_tulip", None, .4), ("Red flower clump", "clump_red", None, .35), ("Yellow flower clump", "clump_yellow", None, .4),
    ("Toadstools", "toadstools", None, .25), ("Rocks", "rocks", None, .35), ("Tree stump", "stump", None, .45), ("Fallen log", "log", None, .4), ("Signpost", "signpost", None, .15), ("Planter", "planter", None, .35), ("Bird house", "bird_house", None, .08),
    ("Garden gnome", "garden_gnome", None, .15), ("Bunny", "bunny", None, .2), ("Cat", "cat", None, .2), ("Dog", "dog", None, .25), ("Brick house", "house_a", None, .2), ("Cream house", "house_b", None, .2),
]
dress_materials()
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1600, 1200; sc.view_settings.view_transform = "Standard"
try: sc.eevee.taa_render_samples = 32
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .72, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.2; sun.data.angle = .03; sun.data.color = (1, .95, .86); sun.rotation_euler = (math.radians(48), 0, math.radians(-35)); bpy.context.collection.objects.link(sun)

def flat(name, pts, z, rgb, rough, image=None, tile=4.0):
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x, y in pts], [], [list(range(len(pts)))]); uv = me.uv_layers.new(); uv.data.foreach_set("uv", [c / tile for p in pts for c in p])
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if image and os.path.exists(image): t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(image); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
flat("ground", [(-300, -300), (300, -300), (300, 300), (-300, 300)], 0, (.13, .24, .06), 1, os.path.join(FREE, "Textures", "Grass004_Color.jpg"))
water = flat("water", [(-14 + math.cos(i / 64 * math.tau) * 6.05, math.sin(i / 64 * math.tau) * 6.05) for i in range(64)], .04, (.05, .25, .35), .12)   # stands in for the game's own water
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 55; cam.data.clip_end = 900
os.makedirs(PICS, exist_ok=True)

def part(o, box):
    """A copy of just the faces inside the box (level coordinates)."""
    c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); x0, y0, z0, x1, y1, z1 = box
    def inside(f): p = f.calc_center_median(); return x0 <= p.x <= x1 and y0 <= p.z <= y1 and z0 <= p.y <= z1
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not inside(f)], context="FACES"); bm.to_mesh(c.data); bm.free(); return c

for q in made.values(): q[1].hide_render = True
for number, (title, name, box, up) in enumerate(SHOTS, 1):
    if name not in made: continue
    kind, o, size = made[name]; keep = o if title.startswith(("Old Oak", "Fence")) or "door and window" in title or "lily pads" in title or not box else None; show = keep or part(o, box); show.hide_render = False
    if size: show.scale = (size[0], size[2], size[1]); show.location.z = size[1] / 2
    bpy.context.view_layer.update(); water.hide_render = name != "garden_pond"
    P = [show.matrix_world @ v.co for v in show.data.vertices]
    if box and keep: P = [p for p in P if box[0] <= p.x <= box[3] and box[1] <= p.z <= box[4] and box[2] <= p.y <= box[5]]
    side = -.18 if "door" in title else -.5; cam.rotation_euler = (-Vector((side, -1, up * 1.12))).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
    at, _ = cam.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in P for c in p]); mid = sum(P, Vector()) / len(P); cam.location = mid + (at - mid) * 1.1; cam.location.z = max(cam.location.z, .06)
    sc.render.filepath = os.path.join(PICS, "%02d %s.png" % (number, title)); bpy.ops.render.render(write_still=True)
    show.hide_render = True
