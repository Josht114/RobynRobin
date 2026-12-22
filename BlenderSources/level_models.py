"""
Builds the homemade models for the fifteen other levels and the hub: Resources/FreeAssets/Models/Custom/<level>/*.fbx
and dress.txt, which tells CustomDress.cs what goes where. The tables are in level_table.py, the builders in
level_parts.py and level_parts2.py.
Run:  blender -b --factory-startup -P level_models.py -- <Resources/FreeAssets> <pictures_dir> <level> [part of a model's name]
"""
import sys, os, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden_kit; args = sys.argv[sys.argv.index("--") + 1:]; FREE, PICDIR, LEVEL = args[:3]; ONLY = args[3] if len(args) > 3 else None
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); garden_kit.read_materials(FREE)
from level_table import *
FRONT = {"-z": 0, "+z": 180, "-x": 90, "+x": -90}
slug = lambda t: "".join(c.lower() if c.isalnum() else "_" for c in t).strip("_")
out = os.path.join(FREE, "Models", "Custom", LEVEL); os.makedirs(out, exist_ok=True); lines, made, names, total = [], [], set(), 0
COL = {tuple(l.split("|")[:2]): [float(x) for x in l.split("|")[2].split()] for l in open(os.path.join(HERE, "colours.txt")).read().splitlines() if l.count("|") == 2}
def shapecolour(name, sibling=None):
    for lv in (LEVEL, *{k[0] for k in COL}):
        if (lv, sibling or name) in COL: return COL[(lv, sibling or name)]
    return [.62, .60, .56]
def export(o, folder):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(folder, o.name + ".fbx"), use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", object_types={"MESH"}, mesh_smooth_type="OFF", bake_space_transform=True, colors_type="LINEAR", path_mode="STRIP")
bad = 0; VIEW = {"Bouncy Pumpkin": "+z", "Little Pumpkin": "+z", "Toy Car": "+z", "Laptop Screen": "+z", "Gull Body": "+z", "Whale Body": "+x", "Sail": "+x", "Elephant Head": "+x", "Elephant Leg": "+x", "Elephant Ear": "+x", "Horse Body": "+x", "Striker Tower": "+z"}
for spec in LEVELS[LEVEL]:
    if spec["key"] is None: lines += ["hide|" + h for h in spec["hide"]]; continue
    key, s, fr = spec["key"], spec["size"], spec["front"]; name = LEVEL + "_" + slug(key)
    while name in names: name += "_b"
    names.add(name); lines.append("fill|%s|%s|%g|%g|%g" % (key, name, *s)); lines += ["hide|" + h for h in spec["hide"]]
    if ONLY and ONLY not in name: continue
    random.seed(sum(map(ord, name))); m = K(name); w, h, d = s if fr in (None, "-z", "+z") else s[::-1]
    try:
        spec["builder"](m, w, h, d, **spec["kw"])
        if fr and FRONT[fr]: m.move(0, (FRONT[fr], 0, 0))
        o = m.build(ground=False)
    except Exception as e:
        import traceback; bad += 1; print("FAILED", key, repr(e), traceback.format_exc().strip().split("\n")[-3].strip()); continue
    total += m.tris; v = np.array([x.co[:] for x in o.data.vertices]); lo, hi = v.min(0), v.max(0); export(o, out)
    print("MODEL %-34s %6d tris %2d mats  %.2f %.2f %.2f  in %g %g %g" % (name, m.tris, len(o.data.materials), *(hi - lo)[[0, 2, 1]], *s)); made.append((o, key.split("/")[-1], spec["kw"].get("view", fr) if False else VIEW.get(key.split("/")[-1], fr)))
if not ONLY and not bad: open(os.path.join(out, "dress.txt"), "w", newline="\n").write("\n".join(lines) + "\n")
print("LEVEL", LEVEL, len(made), "models", total, "tris", bad, "failed")
exec(open(os.path.join(HERE, "level_pictures.py"), encoding="utf-8").read())
sheet([(o, title, {None: 0, "-z": 0, "+z": 180, "-x": 90, "+x": -90}[fr], shapecolour) for o, title, fr in made], os.path.join(PICDIR, LEVEL + ("_" + ONLY if ONLY else "") + ".png"))
