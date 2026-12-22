"""
Textured models that replace the borrowed Kenney scenery: Resources/FreeAssets/Models/Custom/Props/<name>.fbx.
Scenery.cs looks here first (Nature/rock_largeA -> Custom/Props/nature_rock_largea) and falls back to the original.
Run:  blender -b --factory-startup -P level_props.py -- <Resources/FreeAssets> <pictures_dir> <part>/<parts> | <part of a name>
"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden_kit; args = sys.argv[sys.argv.index("--") + 1:]; FREE, PICDIR, WHICH = args[:3]
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); garden_kit.read_materials(FREE)
from props_things import *
import props_things
slug = lambda t: "".join(c.lower() if c.isalnum() else "_" for c in t).strip("_")
OUT = os.path.join(FREE, "Models", "Custom", "Props"); os.makedirs(OUT, exist_ok=True); names = sorted(ITEMS, key=lambda p: list(ITEMS).index(p))
if "/" in WHICH and WHICH[0].isdigit(): a, b = map(int, WHICH.split("/")); names = names[len(names) * a // b:len(names) * (a + 1) // b]
else: names = [n for n in names if any(w in slug(n) for w in WHICH.split(","))]
made, bad, total = [], 0, 0
for path in names:
    name = slug(path); random.seed(sum(map(ord, name))); m = K(name)
    try: ITEMS[path](m); n = [p["m"] for p in m.pieces if p["m"].startswith("B_")]; assert not n, "left over " + str(set(n)); o = m.build(ground=True)
    except Exception as e:
        import traceback; bad += 1; print("FAILED", path, repr(e)[:150], " / ".join(x.strip().replace("\n", " ") for x in traceback.format_exc().strip().split("\n")[-7:-1])[-420:]); continue
    v = np.array([x.co[:] for x in o.data.vertices]); s = np.ptp(v, axis=0)[[0, 2, 1]]; total += m.tris
    if v[:, 2].min() > .05 or v[:, 2].min() < -.35: print("GROUND", name, v[:, 2].min())
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", object_types={"MESH"}, mesh_smooth_type="OFF", bake_space_transform=True, colors_type="LINEAR", path_mode="STRIP")
    print("MODEL %-36s %6d tris %2d mats  %.2f %.2f %.2f" % (name, m.tris, len(o.data.materials), *s)); made.append((o, path.split("/")[1], 0, lambda *a: (.6, .6, .6)))
print("PROPS", WHICH, len(made), "models", total, "tris", bad, "failed")
exec(open(os.path.join(HERE, "level_pictures.py"), encoding="utf-8").read())
sheet(made, os.path.join(PICDIR, "props_" + slug(WHICH) + ".png"))
