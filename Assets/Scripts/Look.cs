using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// The game's two looks. "Classic" is everything built from plain coloured shapes, exactly as before.
/// "New" dresses the same levels with free CC0 assets from Resources/FreeAssets: ambientCG textures on floors,
/// lawns and walls, Kenney models for trees and presents plus extra scenery, Kenney sound effects and a music
/// track per level. The solid shapes you jump on never change, only what they look like.
/// </summary>
public static class Look
{
    const string Key = "look_new";
    const string Root = "FreeAssets/";

    public static bool New
    {
        get => PlayerPrefs.GetInt(Key, 1) == 1;
        set
        {
            PlayerPrefs.SetInt(Key, value ? 1 : 0);
            PlayerPrefs.Save();
            Sfx.ApplyLook();
        }
    }

    public static string Label => New ? "Look: New" : "Look: Classic";

    /// <summary>Dress a freshly built level. Runs before the players are added.</summary>
    public static void Apply(LevelWorld w)
    {
        if (!New) return;
        Physics.SyncTransforms();
        SwapTrees(w);
        SwapPresents(w);
        GardenDress.Apply(w);
        CustomDress.Apply(w);
        Texture(w);
        PlainDress.Apply(w);
        Physics.SyncTransforms();
        Scenery.Add(w);
    }

    // ---------- textures ----------

    struct Surface
    {
        public string tex;
        public float tile, tint;
        public Surface(string tex, float tile, float tint) { this.tex = tex; this.tile = tile; this.tint = tint; }
    }

    static readonly HashSet<string> GrassNames = new HashSet<string> { "Lawn", "Ground", "Fields", "Mown Circle" };
    static readonly HashSet<string> WallNames = new HashSet<string> { "Wall N", "Wall S", "Wall E", "Wall W" };
    static readonly HashSet<string> FloorNames = new HashSet<string> { "Floor", "Floorboard", "Drifting Floorboard", "Landing", "Treehouse Floor" };
    static readonly HashSet<string> RugNames = new HashSet<string> { "Rug", "Carpet", "Landing Carpet", "Rug Ring" };
    static readonly HashSet<string> TileNames = new HashSet<string> { "Floor Tile", "Pool Edge", "Poolside", "Tile", "Pool Bottom", "Diving Deck" };
    static readonly HashSet<string> WoodNames = new HashSet<string>
    {
        "Table Top", "Kitchen Table", "Desk", "Teacher's Desk", "Worktop", "Counter Top", "Counter", "Bookcase", "Wardrobe",
        "Crate", "Shelf", "Wall Shelf", "High Shelf", "Dresser Top", "Dresser Base", "Chair Seat", "Chair Back", "Log Bridge",
        "Raft", "Shed", "Bed", "Desk Side", "Desk Front", "Moving Plank", "Step", "Treehouse Rail", "Tall Cupboard",
        "Wall Cupboards", "Cupboards", "Bench", "Picket", "Fence", "Coffee Table", "Side Table", "Stool", "Kitchen Stool",
    };

    static readonly HashSet<string> ShipNames = new HashSet<string>
    {
        "Hull", "Bow", "Main Deck", "Bow Deck", "Quarter Deck", "Fore Deck", "Bowsprit", "Jetty Deck", "Jetty Step", "Gangplank",
        "Mast Board", "Mast Board Side", "Top Board", "Crow's Nest", "Cargo Lift", "Barrel", "Chest Body", "Chest Lid",
    };

    static readonly HashSet<string> CircusWoodNames = new HashSet<string> { "Wire Platform" };

    static Surface? Pick(string level, Renderer r)
    {
        string n = r.gameObject.name;
        if (GrassNames.Contains(n) && level != "christmas" && level != "moon") return new Surface("Grass004", 5f, 0.35f);
        if (n == "Snow" && level == "christmas") return new Surface("Snow014", 6f, 0.15f);
        if (level == "pirate" && ShipNames.Contains(n)) return new Surface("Planks037A", 3f, 0.75f);
        if (level == "circus" && CircusWoodNames.Contains(n)) return new Surface("Planks037A", 3f, 0.75f);
        if (n == "Moon Ground" || n == "Crater Floor" || n == "Crater Rim") return new Surface("Concrete034", 6f, 0.85f);
        if (n.Contains("Rock") || n == "Stepping Stone" || n == "Edge Stone") return new Surface("Concrete034", 3f, 0.85f);
        if (WallNames.Contains(n)) return new Surface("Plaster001", 7f, 0.9f);
        if (RugNames.Contains(n)) return new Surface("Carpet016", 3f, 0.85f);
        if (TileNames.Contains(n)) return new Surface("Tiles141", 2.5f, 0.55f);
        if (WoodNames.Contains(n)) return new Surface("Planks037A", 3f, 0.75f);
        if (FloorNames.Contains(n) || IsBigFloor(r))
        {
            switch (level)
            {
                case "pool": case "kitchen": return new Surface("Tiles141", 3f, 0.6f);
                case "softplay": return new Surface("Fabric026", 3f, 0.85f);
                case "christmas": return new Surface("Snow014", 6f, 0.15f);
                case "moon": return new Surface("Concrete034", 6f, 0.85f);
                case "garden": case "woods": case "hub": case "pirate": case "circus": return null;
                default: return new Surface("WoodFloor064", 5f, 0.55f);
            }
        }
        return null;
    }

    /// <summary>A large flat slab whose top is at ground level: the room's floor, whatever it is called.</summary>
    static bool IsBigFloor(Renderer r)
    {
        var b = r.bounds;
        return b.max.y > -0.08f && b.max.y < 0.15f && b.size.x * b.size.z > 150f && b.size.y < 2.5f;
    }

    static readonly Dictionary<string, Material> textured = new Dictionary<string, Material>();

    static void Texture(LevelWorld w)
    {
        var block = new MaterialPropertyBlock();
        foreach (var r in w.root.GetComponentsInChildren<MeshRenderer>(true))
        {
            var m = r.sharedMaterial;
            if (!r.enabled || PlainDress.Handles(w.level.id, r)) continue;
            if (m == null || m.renderQueue > 2500 || m.IsKeywordEnabled("_EMISSION")) continue;
            var mf = r.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) continue;
            string mesh = mf.sharedMesh.name;
            if (mesh != "Cube" && mesh != "Cylinder") continue;
            var s = Pick(w.level.id, r);
            if (!s.HasValue) continue;

            var mat = Textured(s.Value, m.color);
            if (mat == null) continue;
            r.sharedMaterial = mat;

            // Repeat the texture to suit the object's size, so planks and tiles stay the same size everywhere.
            Vector3 size = r.transform.lossyScale;
            if (mesh == "Cylinder") size = new Vector3(size.x, size.y * 2f, size.z);
            float a = Mathf.Max(size.x, size.z), b = Mathf.Min(size.x, size.z);
            bool flat = size.y < 0.35f * b || mesh == "Cylinder";
            var tiling = new Vector2(Mathf.Max(1f, a / s.Value.tile), Mathf.Max(1f, (flat ? b : size.y) / s.Value.tile));
            r.GetPropertyBlock(block);
            block.SetVector("_MainTex_ST", new Vector4(tiling.x, tiling.y, 0f, 0f));
            r.SetPropertyBlock(block);
        }
    }

    static Material Textured(Surface s, Color original)
    {
        // The texture keeps its own detail; the shape's old colour tints it so each room keeps its colours.
        Color tint = Color.Lerp(Color.white, original * 1.15f, s.tint);
        tint.a = 1f;
        string key = s.tex + ColorUtility.ToHtmlStringRGB(tint);
        if (textured.TryGetValue(key, out var m) && m != null) return m;
        var source = Resources.Load<Material>(Root + "Materials/" + s.tex);
        if (source == null) return null;
        m = new Material(source) { name = key, color = tint, enableInstancing = true };
        textured[key] = m;
        return m;
    }

    // ---------- model swaps ----------

    static readonly string[] WoodsTrees = { "Nature/tree_oak", "Nature/tree_default", "Nature/tree_fat", "Nature/tree_detailed", "Nature/tree_tall" };
    static readonly string[] GardenTrees = { "Custom/Garden/tree_a", "Custom/Garden/tree_b" };
    static readonly string[] SnowTrees = { "Holiday/tree-snow-a", "Holiday/tree-snow-b", "Holiday/tree-snow-c" };
    static readonly HashSet<string> CrownNames = new HashSet<string> { "Leaves", "Pine", "Pine Snow" };

    /// <summary>Round-blob trees become Kenney trees. The trunk stays as the solid part; only its look changes.</summary>
    static void SwapTrees(LevelWorld w)
    {
        string trunkName;
        string[] models;
        switch (w.level.id)
        {
            case "woods": trunkName = "Tree"; models = WoodsTrees; break;
            case "garden": trunkName = "Trunk"; models = GardenTrees; break;
            case "christmas": trunkName = "Pine Trunk"; models = SnowTrees; break;
            default: return;
        }
        var rng = new System.Random(w.level.id.GetHashCode());
        var all = w.root.GetComponentsInChildren<MeshRenderer>(true);
        foreach (var trunk in all)
        {
            if (trunk.gameObject.name != trunkName || !trunk.enabled) continue;
            var parent = trunk.transform.parent;
            // Only the background trees: climbable ones (the Garden's old oak with the nest) keep their shape.
            if (w.level.id != "christmas" && (parent == null || parent.name != "Trees")) continue;
            Vector3 basePos = trunk.bounds.center - Vector3.up * trunk.bounds.extents.y;
            float top = trunk.bounds.max.y;
            var crown = new List<Renderer>();
            foreach (var r in all)
            {
                if (!r.enabled || r.transform.parent != parent || !CrownNames.Contains(r.gameObject.name)) continue;
                Vector3 d = r.bounds.center - basePos;
                if (new Vector2(d.x, d.z).magnitude > 3.5f) continue;
                crown.Add(r);
                top = Mathf.Max(top, r.bounds.max.y);
            }
            if (crown.Count == 0) continue;

            var prop = Props.Spawn(models[rng.Next(models.Length)], parent);
            if (prop == null) return;
            Props.FitStanding(prop, basePos, (float)rng.NextDouble() * 360f, top - basePos.y);
            // The Garden's own trees have their middle at the trunk, so the trunk you bump into is the one you see.
            if (Props.HasMiddleTrunk(prop)) prop.transform.position = basePos;
            trunk.enabled = false;
            foreach (var r in crown) r.enabled = false;
        }
    }

    static readonly string[] Presents = { "Holiday/present-a-cube", "Holiday/present-b-cube", "Holiday/present-a-rectangle", "Holiday/present-b-rectangle" };

    /// <summary>Box presents become wrapped Kenney presents that fill exactly the same box.</summary>
    static void SwapPresents(LevelWorld w)
    {
        if (w.level.id != "christmas") return;
        int i = 0;
        var all = w.root.GetComponentsInChildren<MeshRenderer>(true);
        foreach (var r in all)
        {
            string n = r.gameObject.name;
            if ((n != "Present" && n != "Giant Present") || !r.enabled) continue;
            var box = r.bounds;
            box.Expand(0.25f);
            var b = r.transform.lossyScale;
            string model = Presents[(i++ % 2) + (Mathf.Max(b.x, b.z) > 1.5f * Mathf.Min(b.x, b.z) ? 2 : 0)];
            var prop = Props.Spawn(model, null);
            if (prop == null) return;
            Props.FillBox(prop, r.transform);
            r.enabled = false;
            // Ribbons and bows that sat on the old box would poke through the new one.
            foreach (var other in all)
                if (other != r && other.enabled && other.transform.parent == r.transform.parent && (other.gameObject.name == "Ribbon" || other.gameObject.name == "Bow")
                    && box.Contains(other.bounds.min) && box.Contains(other.bounds.max))
                    other.enabled = false;
        }
    }
}

/// <summary>Loading and fitting the Kenney models.</summary>
public static class Props
{
    static readonly Dictionary<string, GameObject> cache = new Dictionary<string, GameObject>();

    public static GameObject Spawn(string path, Transform parent)
    {
        if (!cache.TryGetValue(path, out var prefab))
        {
            // The homemade, textured replacement if there is one, or else the original free model.
            prefab = path.StartsWith("Custom/") ? null : Resources.Load<GameObject>("FreeAssets/Models/Custom/Props/" + Slug(path));
            if (prefab == null) prefab = Resources.Load<GameObject>("FreeAssets/Models/" + path);
            cache[path] = prefab;
        }
        if (prefab == null)
        {
            Debug.LogWarning("Missing free model: " + path);
            return null;
        }
        var go = Object.Instantiate(prefab, parent);
        go.name = "Model " + path.Substring(path.IndexOf('/') + 1);
        foreach (var c in go.GetComponentsInChildren<Collider>()) Object.Destroy(c);
        foreach (var r in go.GetComponentsInChildren<Renderer>())
        {
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            r.receiveShadows = true;
            UseGardenMaterials(r);
        }
        if (IsTree(path) && (path.StartsWith("Custom/") || prefab.name == Slug(path))) { middleTrunks.RemoveWhere(t => t == null); middleTrunks.Add(go); }
        return go;
    }

    /// <summary>"Nature/tree_oak" is replaced by Custom/Props/nature_tree_oak.</summary>
    static string Slug(string path)
    {
        var s = path.ToLowerInvariant().ToCharArray();
        for (int i = 0; i < s.Length; i++) if (!((s[i] >= 'a' && s[i] <= 'z') || (s[i] >= '0' && s[i] <= '9'))) s[i] = '_';
        return new string(s);
    }

    static readonly HashSet<GameObject> middleTrunks = new HashSet<GameObject>();
    static bool IsTree(string path)
    {
        string name = path.Substring(path.LastIndexOf('/') + 1);
        return name.StartsWith("tree");
    }

    /// <summary>Homemade trees stand with their trunk exactly at their own middle.</summary>
    public static bool HasMiddleTrunk(GameObject go) => middleTrunks.Contains(go);

    static readonly Dictionary<string, Material> garden = new Dictionary<string, Material>();

    /// <summary>One of The Garden's textured materials (their names start with G_), or null.</summary>
    public static Material GardenMaterial(string name)
    {
        if (!garden.TryGetValue(name, out var m) || m == null)
            garden[name] = m = Resources.Load<Material>("FreeAssets/Materials/Garden/" + name);
        return m;
    }

    /// <summary>The Garden's models only name their materials; swap in the real, textured ones.</summary>
    public static void UseGardenMaterials(Renderer r)
    {
        var ms = r.sharedMaterials;
        bool changed = false;
        for (int i = 0; i < ms.Length; i++)
        {
            if (ms[i] == null || !ms[i].name.StartsWith("G_")) continue;
            var m = GardenMaterial(ms[i].name);
            if (m == null) { Debug.LogWarning("Missing garden material: " + ms[i].name); continue; }
            ms[i] = m;
            changed = true;
        }
        if (changed) r.sharedMaterials = ms;
    }

    /// <summary>The model's bounds when it sits at the origin, unrotated and at its own size.</summary>
    public static Bounds Measure(GameObject go)
    {
        var t = go.transform;
        t.position = Vector3.zero;
        t.rotation = Quaternion.identity;
        t.localScale = Vector3.one;
        var rs = go.GetComponentsInChildren<Renderer>();
        if (rs.Length == 0) return new Bounds(Vector3.zero, Vector3.one);
        var b = rs[0].bounds;
        foreach (var r in rs) b.Encapsulate(r.bounds);
        return b;
    }

    /// <summary>Scale evenly to a height and stand it on <paramref name="ground"/>, centred there. Returns its footprint size.</summary>
    public static Vector2 FitStanding(GameObject go, Vector3 ground, float yaw, float height)
    {
        var b = Measure(go);
        float k = height / Mathf.Max(0.01f, b.size.y);
        var rot = Quaternion.Euler(0f, yaw, 0f);
        var t = go.transform;
        t.localScale = Vector3.one * k;
        t.rotation = rot;
        t.position = ground + rot * new Vector3(-b.center.x * k, 0f, -b.center.z * k) - Vector3.up * (b.min.y * k);
        return new Vector2(b.size.x * k, b.size.z * k);
    }

    /// <summary>Stretch the model to fill a box-shaped object exactly (the box is a unit cube scaled to size).</summary>
    public static void FillBox(GameObject go, Transform box)
    {
        var b = Measure(go);
        var t = go.transform;
        t.SetParent(box, false);
        var k = new Vector3(1f / Mathf.Max(0.01f, b.size.x), 1f / Mathf.Max(0.01f, b.size.y), 1f / Mathf.Max(0.01f, b.size.z));
        t.localRotation = Quaternion.identity;
        t.localScale = k;
        t.localPosition = new Vector3(-b.center.x * k.x, -b.center.y * k.y, -b.center.z * k.z);
    }

    /// <summary>Just the trunk is solid, for trees whose middle is at the trunk: you can walk under the leaves.</summary>
    public static void AddTrunk(GameObject go, float radius, float height)
    {
        var c = go.AddComponent<CapsuleCollider>();
        c.radius = radius;
        c.height = height;
        c.center = Vector3.up * (height * 0.5f);
    }

    /// <summary>A box collider round the model, so you can bump into it and stand on it.</summary>
    public static void AddCollider(GameObject go)
    {
        var t = go.transform;
        var rot = t.rotation;
        var pos = t.position;
        t.rotation = Quaternion.identity;
        var rs = go.GetComponentsInChildren<Renderer>();
        var b = rs[0].bounds;
        foreach (var r in rs) b.Encapsulate(r.bounds);
        var box = go.AddComponent<BoxCollider>();
        float s = t.lossyScale.x;
        box.center = (b.center - pos) / s;
        box.size = b.size / s;
        t.rotation = rot;
    }
}

/// <summary>Background music for the New look: one cheerful CC0 loop per kind of place.</summary>
public static class Music
{
    const string MuteKey = "music_muted";
    static AudioSource source;
    static string playing;

    /// <summary>Music switched off by the player. Kept between games; sound effects are not affected.</summary>
    public static bool Muted
    {
        get => PlayerPrefs.GetInt(MuteKey, 0) == 1;
        set
        {
            PlayerPrefs.SetInt(MuteKey, value ? 1 : 0);
            PlayerPrefs.Save();
            if (source != null) source.mute = value;
        }
    }

    public static string Label => Muted ? "Music: Off" : "Music: On";

    static string TrackFor(string level)
    {
        switch (level)
        {
            case "hub": return "Meadow";
            case "garden": case "woods": case "florist": return "Outdoors";
            case "softplay": case "pool": case "kidsroom": case "pirate": case "circus": return "Playful";
            case "christmas": return "Christmas";
            case "haunted": return "Spooky";
            case "moon": return "Space";
            default: return "Indoors";
        }
    }

    public static void Play(GameObject host, string level)
    {
        if (source == null)
        {
            source = host.AddComponent<AudioSource>();
            source.loop = true;
            source.playOnAwake = false;
            source.spatialBlend = 0f;
            source.volume = 0.3f;
        }
        source.mute = Muted;
        string track = Look.New ? TrackFor(level) : null;
        if (track == playing) return;
        playing = track;
        source.Stop();
        if (track == null) return;
        source.clip = Resources.Load<AudioClip>("FreeAssets/Audio/Music/" + track);
        if (source.clip != null) source.Play();
    }
}
