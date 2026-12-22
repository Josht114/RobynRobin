# One labelled picture of many models, in the game's own textures and colours. Used by level_models.py and level_props.py.
def sheet(items, path, cols=None, cell=300):
    n = len(items)
    if not n: return
    cols = cols or min(n, max(2, math.ceil(math.sqrt(n * 1.35)))); rows = math.ceil(n / cols); sc = bpy.context.scene
    for i, (o, title, yaw, colour) in enumerate(items):
        for k, mt in enumerate(o.data.materials):
            if mt and mt.name.startswith("B_"): c = mt.copy(); c["rgb"] = colour(title, mt.name.split(".")[0].split("__")[1] if "__" in mt.name else None); o.data.materials[k] = c
        V = np.array([v.co[:] for v in o.data.vertices]); mid = (V.min(0) + V.max(0)) / 2; view = Matrix.Rotation(math.radians(24), 4, "X") @ Matrix.Rotation(math.radians(-28), 4, "Z") @ Matrix.Rotation(math.radians(yaw), 4, "Z")
        Q = (V - mid) @ np.array(view.to_3x3()).T; ext = np.ptp(Q, axis=0); k = .86 / max(ext[0], ext[2] * 1.12, 1e-3); c2 = (Q.min(0) + Q.max(0)) / 2; x, z = i % cols, rows - 1 - i // cols
        o.matrix_world = Matrix.Translation((x - c2[0] * k, 0, z + .04 - c2[2] * k)) @ Matrix.Scale(k, 4) @ view @ Matrix.Translation(tuple(-mid))
        t = bpy.data.curves.new("t", "FONT"); t.body = title; t.size = .075; t.align_x = "CENTER"; q = bpy.data.objects.new("t", t); q.location = (x, -2, z - .485); q.rotation_euler.x = math.pi / 2; bpy.context.collection.objects.link(q); mm = bpy.data.materials.get("ink") or bpy.data.materials.new("ink"); mm.use_nodes = True; mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1); t.materials.append(mm)
    dress_materials(lambda m: m.get("rgb", (.6, .6, .6)))
    sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = cols * cell, rows * cell
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.80, .86, .95, 1); b.inputs[1].default_value = .85
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 2.8; sun.data.angle = .1; sun.data.color = (1, .95, .87); sun.rotation_euler = (math.radians(42), 0, math.radians(-38)); bpy.context.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(cols, rows); cam.location = ((cols - 1) / 2, -40, (rows - 1) / 2); cam.rotation_euler.x = math.pi / 2; cam.data.clip_end = 200
    os.makedirs(os.path.dirname(path), exist_ok=True); sc.render.filepath = path; bpy.ops.render.render(write_still=True); print("PICTURE", path)
