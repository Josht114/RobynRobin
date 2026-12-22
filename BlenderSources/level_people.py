"""
Builds the characters and shared things in people.py: Resources/FreeAssets/Models/Custom/shared/*.fbx and dress.txt.
Run:  blender -b --factory-startup -P level_people.py -- <Resources/FreeAssets> <pictures_dir> <part>/<parts> | <part of a name>,...
"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden_kit; args = sys.argv[sys.argv.index("--") + 1:]; FREE, PICDIR, WHICH = args[:3]
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); garden_kit.read_materials(FREE)
from people import *
OUT = os.path.join(FREE, "Models", "Custom", "shared"); os.makedirs(OUT, exist_ok=True); names = list(PEOPLE)
if "/" in WHICH: a, b = map(int, WHICH.split("/")); names = names[a::b]
else: names = [n for n in names if any(w in n for w in WHICH.split(","))]
made, bad, total = [], 0, 0
for name in names:
    f, flip = PEOPLE[name]; random.seed(sum(map(ord, name))); m = K(name)
    try:
        f(m)
        if flip: m.move(0, (180, 0, 0))
        o = m.build(ground=False)
    except Exception as e:
        import traceback; bad += 1; print("FAILED", name, repr(e)[:150], " / ".join(x.strip().replace("\n", " ") for x in traceback.format_exc().strip().split("\n")[-7:-1])[-420:]); continue
    v = np.array([x.co[:] for x in o.data.vertices]); s = np.ptp(v, axis=0)[[0, 2, 1]]; total += m.tris; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", object_types={"MESH"}, mesh_smooth_type="OFF", bake_space_transform=True, colors_type="LINEAR", path_mode="STRIP")
    print("MODEL %-24s %6d tris %2d mats  %.2f %.2f %.2f  ground %.2f" % (name, m.tris, len(o.data.materials), *s, v[:, 2].min())); made.append((o, name, 180, lambda t, sib: SHOW[t].get(sib or "Self", (.8, .3, .6))))
if WHICH.startswith("0/"): open(os.path.join(OUT, "dress.txt"), "w", newline="\n").write("\n".join(LINES) + "\n")
print("PEOPLE", WHICH, len(made), "models", total, "tris", bad, "failed")
exec(open(os.path.join(HERE, "level_pictures.py"), encoding="utf-8").read())
sheet(made, os.path.join(PICDIR, "people_" + WHICH.replace("/", "_").replace(",", "_") + ".png"))
