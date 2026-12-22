using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// New look: the homemade Blender models dress each level's own shapes. The solid shapes you jump on never change.
/// Resources/FreeAssets/Models/Custom/&lt;level&gt;/dress.txt (and shared/dress.txt, used in every level) has one rule per line,
/// where a key is "Parent/Name" or just "Name":
///   fill|key|model|x|y|z   the model becomes a child of the shape, stretched to fill it, and the shape is hidden
///   hide|key               a leftover detail shape is hidden
///   group|key|model        the model joins a group (an enemy's body, say), hiding the shapes directly in the group
///   whole|key|a,b,c        the same, but everything inside the group is hidden; several models take turns
/// Models name their materials: G_... are finished materials, and B_... are textures that take the colour of the shape they
/// cover, or with B_..__Other the colour of the shape called Other beside it. If any model of a level is missing the
/// level is left as it is.
/// </summary>
public static class CustomDress
{
    const string Root = "FreeAssets/Models/Custom/", SharedFolder = "shared";

    struct Fill { public GameObject prefab; public Vector3 fit; }
    struct Joint { public GameObject[] prefabs; public bool whole; }

    class Rules
    {
        public readonly Dictionary<string, List<Fill>> fills = new Dictionary<string, List<Fill>>();
        public readonly Dictionary<string, Joint> groups = new Dictionary<string, Joint>();
        public readonly HashSet<string> hides = new HashSet<string>();
    }

    static readonly Dictionary<string, Rules> loaded = new Dictionary<string, Rules>();

    static Rules Load(string id)
    {
        if (loaded.TryGetValue(id, out var rules)) return rules;
        loaded[id] = null;
        var text = Resources.Load<TextAsset>(Root + id + "/dress");
        if (text == null) return null;
        rules = new Rules();
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        foreach (var raw in text.text.Split('\n'))
        {
            var p = raw.Trim().Split('|');
            if (p.Length == 2 && p[0] == "hide") { rules.hides.Add(p[1]); continue; }
            if (p.Length < 3) continue;
            var names = p[2].Split(',');
            var prefabs = new GameObject[names.Length];
            for (int i = 0; i < names.Length; i++)
            {
                prefabs[i] = Resources.Load<GameObject>(Root + id + "/" + names[i]);
                if (prefabs[i] != null) continue;
                Debug.LogWarning($"Missing homemade model {id}/{names[i]}: leaving {id} as it is");
                return null;
            }
            if (p.Length == 6 && p[0] == "fill")
            {
                if (!rules.fills.TryGetValue(p[1], out var list)) rules.fills[p[1]] = list = new List<Fill>();
                list.Add(new Fill { prefab = prefabs[0], fit = new Vector3(float.Parse(p[3], inv), float.Parse(p[4], inv), float.Parse(p[5], inv)) });
            }
            else if (p[0] == "group" || p[0] == "whole") rules.groups[p[1]] = new Joint { prefabs = prefabs, whole = p[0] == "whole" };
        }
        return loaded[id] = rules;
    }

    public static void Apply(LevelWorld w)
    {
        Dress(w.root, Load(w.level.id));
        Shared(w.root);
    }

    /// <summary>Sweets, enemies, the nest and other things that turn up in every level.</summary>
    public static void Shared(Transform root) => Dress(root, Load(SharedFolder));

    static void Dress(Transform root, Rules rules)
    {
        if (rules == null) return;
        int turn = 0;
        if (rules.groups.Count > 0)
            foreach (var t in root.GetComponentsInChildren<Transform>(true))
                if (t.GetComponent<Renderer>() == null && Find(rules.groups, t, out var joint))
                    Join(t, joint.prefabs[turn++ % joint.prefabs.Length], joint.whole);

        foreach (var r in root.GetComponentsInChildren<MeshRenderer>(true))
        {
            if (!r.enabled || IsModel(r.transform)) continue;
            var mf = r.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) continue;
            if (Find(rules.fills, r.transform, out var list)) FillShape(r, mf.sharedMesh.bounds, list);
            else if (rules.hides.Contains(FullName(r.transform)) || rules.hides.Contains(r.gameObject.name)) r.enabled = false;
        }
    }

    static string FullName(Transform t) => t.parent != null ? t.parent.name + "/" + t.name : t.name;
    static bool Find<T>(Dictionary<string, T> rules, Transform t, out T found)
        => rules.TryGetValue(FullName(t), out found) || rules.TryGetValue(t.name, out found);

    /// <summary>Part of a loaded model, rather than one of the level's own shapes.</summary>
    public static bool IsModel(Transform t)
    {
        for (; t != null; t = t.parent) if (t.name.StartsWith("Model ")) return true;
        return false;
    }

    // ---------- the players ----------

    public static void Robin(Transform body, Transform head, Transform tail, Transform leftWing, Transform rightWing)
        => Together((body, "robin_body"), (head, "robin_head"), (tail, "robin_tail"), (leftWing, "robin_wing_l"), (rightWing, "robin_wing_r"));

    public static void Bear(Transform body, Transform head, Transform[] legs)
    {
        bool scarf = body.Find("Scarf") != null;
        if (!Together((body, "bear_body"), (head, "bear_head"), (legs[0], "bear_leg"), (legs[1], "bear_leg"), (legs[2], "bear_leg"), (legs[3], "bear_leg"))) return;
        var prefab = Resources.Load<GameObject>(Root + SharedFolder + "/bear_scarf");
        if (scarf && prefab != null) Join(body, prefab, false);
    }

    public static void Hat(Transform hat, int number) => Together((hat, "hat_" + number));

    /// <summary>All of these parts, or none if any model is missing.</summary>
    static bool Together(params (Transform group, string model)[] parts)
    {
        var prefabs = new GameObject[parts.Length];
        for (int i = 0; i < parts.Length; i++)
            if ((prefabs[i] = Resources.Load<GameObject>(Root + SharedFolder + "/" + parts[i].model)) == null) return false;
        for (int i = 0; i < parts.Length; i++) Join(parts[i].group, prefabs[i], false);
        return true;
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

    static Transform Spawn(GameObject prefab, Transform parent)
    {
        Calibrate();
        var go = Object.Instantiate(prefab, parent, false);
        go.name = "Model " + prefab.name;
        foreach (var c in go.GetComponentsInChildren<Collider>()) Object.Destroy(c);
        var t = go.transform;
        t.localPosition = Vector3.zero;
        t.localRotation = Quaternion.Euler(0f, importYaw, 0f);
        t.localScale = Vector3.one / importScale;
        return t;
    }

    /// <summary>Add a model built in a group's own space, and hide the plain shapes it replaces.</summary>
    static void Join(Transform group, GameObject prefab, bool whole)
    {
        var shadows = UnityEngine.Rendering.ShadowCastingMode.On;
        var old = new List<MeshRenderer>();
        if (whole) group.GetComponentsInChildren(true, old);
        else foreach (Transform c in group) if (c.TryGetComponent<MeshRenderer>(out var r) && !IsModel(c)) old.Add(r);
        if (old.Count > 0) shadows = old[0].shadowCastingMode;
        Paint(Spawn(prefab, group), group, null, shadows);
        foreach (var r in old) r.enabled = false;
    }

    /// <summary>Stretch a model onto a shape's mesh (a unit cube, ball, or 1 x 2 x 1 cylinder in its own space).</summary>
    static void FillShape(MeshRenderer shape, Bounds target, List<Fill> choices)
    {
        // Where one name covers shapes of different sizes, take the model whose proportions suit this one best.
        var s = shape.transform.lossyScale;
        var size = new Vector3(Mathf.Abs(s.x * target.size.x), Mathf.Abs(s.y * target.size.y), Mathf.Abs(s.z * target.size.z));
        var f = choices[0];
        float best = float.MaxValue;
        foreach (var c in choices)
        {
            float d = 0f;
            for (int i = 0; i < 3; i++) d += Mathf.Abs(Mathf.Log(Mathf.Max(0.001f, size[i]) / Mathf.Max(0.001f, c.fit[i])));
            if (d < best) { best = d; f = c; }
        }
        var t = Spawn(f.prefab, shape.transform);
        t.localScale = new Vector3(target.size.x / f.fit.x, target.size.y / f.fit.y, target.size.z / f.fit.z) / importScale;
        t.localPosition = target.center;
        Paint(t, shape.transform.parent, shape, shape.shadowCastingMode);
        shape.enabled = false;
    }

    // ---------- materials ----------

    static void Paint(Transform model, Transform group, MeshRenderer shape, UnityEngine.Rendering.ShadowCastingMode shadows)
    {
        foreach (var r in model.GetComponentsInChildren<Renderer>())
        {
            r.shadowCastingMode = shadows;
            r.receiveShadows = true;
            Props.UseGardenMaterials(r);
            var ms = r.sharedMaterials;
            for (int i = 0; i < ms.Length; i++)
            {
                if (ms[i] == null || !ms[i].name.StartsWith("B_")) continue;
                string name = ms[i].name, other = null;
                int cut = name.IndexOf("__");
                if (cut > 0) { other = name.Substring(cut + 2); name = name.Substring(0, cut); }
                var source = other == null ? shape : Beside(group, other) ?? shape;
                var m = Tinted(name, source != null ? source.sharedMaterial : null);
                if (m != null) ms[i] = m;
            }
            r.sharedMaterials = ms;
        }
    }

    /// <summary>The plain shape with this name in the group, or failing that anywhere inside it.</summary>
    static MeshRenderer Beside(Transform group, string name)
    {
        if (group == null) return null;
        foreach (Transform c in group) if (c.name == name && c.TryGetComponent<MeshRenderer>(out var r)) return r;
        foreach (var r in group.GetComponentsInChildren<MeshRenderer>(true)) if (r.gameObject.name == name) return r;
        return null;
    }

    static readonly Dictionary<(string, Color, float), Material> tinted = new Dictionary<(string, Color, float), Material>();

    /// <summary>One of the B_ textures in a plain material's colour, glowing as much as it did.</summary>
    public static Material Tinted(string texture, Material like)
    {
        Color c = like != null ? like.color : Color.white;
        float glow = 0f;
        if (like != null && like.IsKeywordEnabled("_EMISSION"))
        {
            Color e = like.GetColor("_EmissionColor");
            glow = e.maxColorComponent / Mathf.Max(0.05f, c.maxColorComponent);
        }
        var key = (texture, c, glow);
        if (tinted.TryGetValue(key, out var m) && m != null) return m;
        var source = Props.GardenMaterial(texture);
        if (source == null) { Debug.LogWarning("Missing garden material: " + texture); return null; }
        Color k = source.color * c;
        k.a = 1f;
        m = new Material(source) { name = texture + " " + ColorUtility.ToHtmlStringRGB(c), color = k, enableInstancing = true };
        if (glow > 0f) m.SetFloat("_Glow", glow);
        tinted[key] = m;
        return m;
    }
}
