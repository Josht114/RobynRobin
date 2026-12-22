using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// New look for The Garden: the custom Blender models from BlenderSources/garden_level.py dress the level's own
/// shapes. Every solid shape, moving platform and bouncer stays exactly as it is; only its renderer is hidden.
/// Fixed pieces (oak, shed, pond...) are modelled in the level's coordinates and lined up using bounds.txt, which
/// Blender writes next to the models. Pieces that move or squash (crates, plank, leaf lift, mushroom caps)
/// are stretched to fill their shape and ride along with it.
/// </summary>
public static class GardenDress
{
    const string Dir = "Custom/Garden/";
    static Dictionary<string, Bounds> expected;

    public static void Apply(LevelWorld w)
    {
        if (w.level.id != "garden" || !LoadBounds()) return;

        var groups = new List<Transform>();
        foreach (Transform g in w.root) groups.Add(g);
        foreach (var g in groups)
        {
            switch (g.name)
            {
                case "Old Oak":
                    if (Place("garden_oak", g)) Hide(g, "Trunk", "Branch 1", "Branch 2", "Branch 3", "Branch 4", "Branch 5", "Leaves");
                    break;
                case "Shed":
                    if (Place("garden_shed", g)) Hide(g, "Shed", "Roof", "Door", "Window", "Window Frame", "Flower Pot", "Pot Rim", "Pot Soil");
                    Fill(g, "Moving Plank", "garden_plank");
                    break;
                case "Bird Bath":
                    if (Place("garden_bird_bath", g)) Hide(g, "Base", "Pedestal", "Bowl", "Bath Water");
                    break;
                case "Pond":
                    // The water and its trigger stay the game's own.
                    if (Place("garden_pond", g)) Hide(g, "Edge Stone", "Lily Pad", "Water Lily", "Big Rock");
                    break;
                case "Path and Beds":
                    if (Place("garden_beds", g)) Hide(g, "Stepping Stone", "Raised Bed", "Bed Soil", "Stem", "Bloom", "Middle", "Low Hedge");
                    break;
                case "Hedge and Trellis":
                    if (Place("garden_hedge_trellis", g)) Hide(g, "Tall Hedge", "Trellis Top", "Trellis Post", "Rose", "Rose Leaves");
                    if (Fill(g, "Leaf Lift", "garden_leaf_lift")) Hide(g, "Leaf Vein");
                    break;
                case "Garden Hose":
                    if (Place("garden_hose", g)) Hide(g, "Tap Post", "Tap Spout", "Hose Reel", "Hose", "Nozzle");
                    Fill(g, "Tap Handle", "garden_tap_handle");   // still turns when you switch the water on
                    break;
                case "Wheelbarrow":
                    if (Place("garden_wheelbarrow", g)) Hide(g, "Tray", "Wheel", "Handle");
                    break;
                case "Fence":
                    if (Place("garden_fence", g)) Hide(g, "Picket", "Rail");
                    break;
                case "Flowers":
                    PlantFlowers(g);
                    break;
                case "Crates":
                    foreach (Transform c in Children(g)) Fill(c, "garden_crate");
                    break;
                case "Bouncy Mushroom":
                    foreach (Transform c in Children(g))
                    {
                        if (c.name == "Cap" && Fill(c, "garden_mushroom_cap")) Hide(c, "Spot");
                        if (c.name == "Stem") FillBounds(c, "garden_mushroom_stem");
                    }
                    break;
            }
        }
    }

    // The level's six flower colours, and the petals that go with them.
    static readonly (Color color, string petals)[] Petals =
    {
        (new Color(1f, 0.35f, 0.45f), "G_Pink"), (new Color(1f, 0.85f, 0.25f), "G_Yellow"), (new Color(0.75f, 0.50f, 1f), "G_Lilac"),
        (new Color(1f, 1f, 1f), "G_PetalWhite"), (new Color(1f, 0.55f, 0.20f), "G_Orange"), (new Color(0.45f, 0.65f, 1f), "G_Blue"),
    };
    static readonly string[] Kinds = { "flower_daisy", "flower_poppy", "flower_tulip" };

    /// <summary>Every simple flower on the lawn becomes a daisy, poppy or tulip of the same height and colour.</summary>
    static void PlantFlowers(Transform g)
    {
        int n = 0;
        Renderer stem = null;
        foreach (Transform c in Children(g))
        {
            var r = c.GetComponent<Renderer>();
            if (r == null) continue;
            if (c.name == "Stem") { stem = r; continue; }
            if (c.name != "Bloom") { if (stem == null) r.enabled = false; continue; }
            if (stem == null) continue;

            var foot = new Vector3(stem.bounds.center.x, stem.bounds.min.y, stem.bounds.center.z);
            var flower = Props.Spawn(Dir + Kinds[n % Kinds.Length], g);
            if (flower == null) return;
            Props.FitStanding(flower, foot, n * 137.5f, c.position.y - foot.y + 0.08f);

            Color want = r.sharedMaterial.color;
            string petals = Petals[0].petals;
            float best = float.MaxValue;
            foreach (var p in Petals)
            {
                Vector4 d = p.color - want;
                if (d.sqrMagnitude < best) { best = d.sqrMagnitude; petals = p.petals; }
            }
            var m = Props.GardenMaterial(petals);
            foreach (var fr in flower.GetComponentsInChildren<Renderer>())
            {
                var ms = fr.sharedMaterials;
                for (int i = 0; i < ms.Length; i++) if (m != null && ms[i] != null && ms[i].name == "G_Pink") ms[i] = m;
                fr.sharedMaterials = ms;
            }
            stem.enabled = r.enabled = false;
            stem = null;
            n++;
        }
    }

    static bool LoadBounds()
    {
        if (expected != null) return expected.Count > 0;
        expected = new Dictionary<string, Bounds>();
        var text = Resources.Load<TextAsset>("FreeAssets/Models/" + Dir + "bounds");
        if (text == null) return false;
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        foreach (var line in text.text.Split('\n'))
        {
            var p = line.Trim().Split(' ');
            if (p.Length != 7) continue;
            float F(int i) => float.Parse(p[i], inv);
            expected[p[0]] = new Bounds(new Vector3(F(1), F(2), F(3)), new Vector3(F(4), F(5), F(6)));
        }
        return expected.Count > 0;
    }

    static List<Transform> Children(Transform t)
    {
        var list = new List<Transform>();
        foreach (Transform c in t) list.Add(c);
        return list;
    }

    /// <summary>
    /// Put a level-space model where Blender meant it to be: whatever scale or quarter-turn the FBX import added,
    /// pick the one that brings its bounds back onto the ones recorded in bounds.txt.
    /// </summary>
    static bool Place(string name, Transform parent)
    {
        if (!expected.TryGetValue(name, out var want)) return false;
        var go = Props.Spawn(Dir + name, parent);
        if (go == null) return false;
        var b = Props.Measure(go);
        float k = want.size.y / Mathf.Max(0.0001f, b.size.y);
        Quaternion best = Quaternion.identity;
        float bestErr = float.MaxValue;
        for (int i = 0; i < 4; i++)
        {
            var q = Quaternion.Euler(0f, i * 90f, 0f);
            Vector3 size = q * (b.size * k);
            size = new Vector3(Mathf.Abs(size.x), Mathf.Abs(size.y), Mathf.Abs(size.z));
            float err = (q * (b.center * k) - want.center).sqrMagnitude + (size - want.size).sqrMagnitude;
            if (err < bestErr) { bestErr = err; best = q; }
        }
        var t = go.transform;
        t.localScale = Vector3.one * k;
        t.rotation = best;
        t.position = want.center - best * (b.center * k);
        return true;
    }

    /// <summary>Stretch a unit model to fill a box or ball shape, as its child, and hide the shape.</summary>
    static bool Fill(Transform group, string child, string model)
    {
        var c = group.Find(child);
        return c != null && Fill(c, model);
    }

    static bool Fill(Transform shape, string model)
    {
        var r = shape.GetComponent<Renderer>();
        if (r == null) return false;
        var go = Props.Spawn(Dir + model, null);
        if (go == null) return false;
        Props.FillBox(go, shape);
        r.enabled = false;
        return true;
    }

    /// <summary>Fill a fixed shape's world box (for shapes like cylinders whose mesh isn't a unit cube).</summary>
    static void FillBounds(Transform shape, string model)
    {
        var r = shape.GetComponent<Renderer>();
        if (r == null) return;
        var go = Props.Spawn(Dir + model, shape.parent);
        if (go == null) return;
        var target = r.bounds;
        var b = Props.Measure(go);
        var k = new Vector3(target.size.x / Mathf.Max(0.01f, b.size.x), target.size.y / Mathf.Max(0.01f, b.size.y), target.size.z / Mathf.Max(0.01f, b.size.z));
        go.transform.localScale = k;
        go.transform.position = target.center - Vector3.Scale(b.center, k);
        r.enabled = false;
    }

    /// <summary>Hide the named shapes in a group (and inside them). Their colliders stay.</summary>
    static void Hide(Transform group, params string[] names)
    {
        var set = new HashSet<string>(names);
        foreach (var r in group.GetComponentsInChildren<MeshRenderer>(true))
            if (set.Contains(r.gameObject.name) && !r.gameObject.name.StartsWith("Model ")) r.enabled = false;
    }
}
