using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// New look: the homemade Blender models from BlenderSources/level_models.py dress each level's own shapes.
/// Resources/FreeAssets/Models/Custom/&lt;level&gt;/dress.txt says which shape ("Group/Name" or "Name") gets which
/// model, and which leftover detail shapes to hide. Each model becomes a child of its shape, stretched to fill
/// it, so it moves, spins and squashes with it; the shape's collider stays exactly as it was. Model parts made with
/// the "Base" material take the shape's own material, so every sofa, foam block or book keeps its colour.
/// If any model of a level is missing the level is left as it is.
/// </summary>
public static class CustomDress
{
    const string Root = "FreeAssets/Models/Custom/";

    struct Fill { public string model; public Vector3 fit; }

    public static void Apply(LevelWorld w)
    {
        string id = w.level.id;
        var text = Resources.Load<TextAsset>(Root + id + "/dress");
        if (text == null) return;

        var fills = new Dictionary<string, Fill>();
        var hides = new HashSet<string>();
        var prefabs = new Dictionary<string, GameObject>();
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        foreach (var raw in text.text.Split('\n'))
        {
            var p = raw.Trim().Split('|');
            if (p.Length == 6 && p[0] == "fill")
            {
                var prefab = Resources.Load<GameObject>(Root + id + "/" + p[2]);
                if (prefab == null)
                {
                    Debug.LogWarning($"Missing homemade model {id}/{p[2]}: leaving {id} as it is");
                    return;
                }
                prefabs[p[2]] = prefab;
                fills[p[1]] = new Fill { model = p[2], fit = new Vector3(float.Parse(p[3], inv), float.Parse(p[4], inv), float.Parse(p[5], inv)) };
            }
            else if (p.Length == 2 && p[0] == "hide") hides.Add(p[1]);
        }

        var all = w.root.GetComponentsInChildren<MeshRenderer>(true);
        var block = new MaterialPropertyBlock();
        foreach (var r in all)
        {
            if (!r.enabled || r.gameObject.name.StartsWith("Model ")) continue;
            var mf = r.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) continue;
            var parent = r.transform.parent;
            string name = r.gameObject.name;
            string full = parent != null ? parent.name + "/" + name : name;
            if (fills.TryGetValue(full, out var f) || fills.TryGetValue(name, out f))
                FillShape(r, mf.sharedMesh.bounds, prefabs[f.model], f.fit, block);
            else if (hides.Contains(full) || hides.Contains(name))
                r.enabled = false;
        }
    }

    // ---------- how Blender models come into Unity ----------

    static bool calibrated;
    static float importYaw = 180f, importScale = 1f;

    /// <summary>
    /// Work out once how the FBX import turned and scaled Blender's models, from the Garden's bird bath, whose
    /// true place (centre 0, 0.65, -4; 1.3 tall) is known.
    /// </summary>
    static void Calibrate()
    {
        if (calibrated) return;
        calibrated = true;
        var bath = Resources.Load<GameObject>(Root + "Garden/garden_bird_bath");
        if (bath == null) return;
        var go = Object.Instantiate(bath);
        var b = Props.Measure(go);
        Object.Destroy(go);
        importScale = b.size.y > 0.01f ? b.size.y / 1.3f : 1f;
        importYaw = b.center.z > 0f ? 180f : 0f;
    }

    static void FillShape(MeshRenderer shape, Bounds target, GameObject prefab, Vector3 fit, MaterialPropertyBlock block)
    {
        Calibrate();
        var go = Object.Instantiate(prefab, shape.transform, false);
        go.name = "Model " + prefab.name;
        foreach (var c in go.GetComponentsInChildren<Collider>()) Object.Destroy(c);

        // Blender built the model centred on the origin at the shape's size (fit). Stretch that onto the shape's
        // mesh (a unit cube, ball, or 1 x 2 x 1 cylinder in its own space).
        var k = new Vector3(target.size.x / fit.x, target.size.y / fit.y, target.size.z / fit.z) / importScale;
        var t = go.transform;
        t.localRotation = Quaternion.Euler(0f, importYaw, 0f);
        t.localScale = k;
        t.localPosition = target.center;

        shape.GetPropertyBlock(block);
        bool hasBlock = !block.isEmpty;
        foreach (var r in go.GetComponentsInChildren<Renderer>())
        {
            r.shadowCastingMode = shape.shadowCastingMode;
            r.receiveShadows = true;
            var ms = r.sharedMaterials;
            bool changed = false;
            for (int i = 0; i < ms.Length; i++)
                if (ms[i] != null && ms[i].name.StartsWith("Base")) { ms[i] = shape.sharedMaterial; changed = true; }
            if (changed)
            {
                r.sharedMaterials = ms;
                if (hasBlock) r.SetPropertyBlock(block);
            }
        }
        shape.enabled = false;
    }
}
