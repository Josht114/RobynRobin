using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// New look: whatever is still a plain block, cylinder or ball after the homemade models are in gets softly rounded edges
/// and a real texture (wood, plaster, tiles, cloth...) in its own colour, at true size. Colliders are untouched.
/// </summary>
public static class PlainDress
{
    // ---------- which material ----------

    static readonly HashSet<string> Grass = new HashSet<string> { "Lawn", "Fields", "Mown Circle" };
    static readonly HashSet<string> FloorNames = new HashSet<string> { "Floor", "Floorboard", "Floor Tile", "Carpet Tile", "Tile", "Poolside", "Pool Edge", "Pool Bottom", "Diving Deck" };

    /// <summary>Words in a shape's name and the material they suggest; the first that fits wins.</summary>
    static readonly (string word, string material)[] Words =
    {
        ("Moon", "B_Moon"), ("Ground", "G_Mossy"), ("Water Lily", "B_Petal"), ("Lily Pad", "B_Leaf"),
        ("Rug", "B_Weave"), ("Carpet", "B_Weave"), ("Towel", "B_Weave"), ("Curtain Rail", "B_Metal"), ("Curtain", "B_Cloth"), ("Cloth", "B_Linen"), ("cloth", "B_Linen"),
        ("Ribbon", "B_Cloth"), ("Scarf", "B_Knit"), ("Sail", "B_Linen"), ("Flag", "B_Cloth"), ("Rope", "B_Weave"), ("String", "B_Linen"), ("Bookcase", "B_Wood"), ("Book", "B_Cloth"),
        ("Edge Stone", "B_Stone"), ("Rock", "B_Stone"), ("Stone", "B_Stone"), ("Battlement", "B_Block"), ("Far Island", "G_Mossy"), ("Island", "B_Sand"), ("Beach", "G_Beach"),
        ("Dune", "B_Sand"), ("Shore", "G_BeachWet"), ("Sea Bed", "B_Sand"), ("River Bed", "B_Sand"), ("Sawdust", "B_Sand"), ("Ring Floor", "B_Sand"),
        ("Crater", "B_Moon"), ("Snow", "B_Snow"), ("Soil", "G_Soil"),
        ("Blackboard", "B_Paint"), ("Letter", "B_Paint"), ("Card", "B_Card"), ("Chalk", "B_Paper"), ("Paper", "B_Paper"),
        ("Pole", "B_Metal"), ("Chain", "B_Metal"), ("Antenna", "B_Metal"), ("Aerial", "B_Metal"), ("Ladder", "B_Metal"), ("Handle", "B_Metal"), ("Knob", "B_Metal"),
        ("Hub", "B_Metal"), ("Spoke", "B_Metal"), ("Deck Leg", "B_Metal"), ("Fridge", "B_Enamel"), ("Tyre", "B_Rubber"), ("Windscreen", "B_Glaze"),
        ("Tree", "B_Bark"), ("Trunk", "B_Bark"), ("Branch", "B_Bark"), ("Log", "B_Bark"), ("Leaves", "B_Leaf"), ("Hedge", "B_Leaf"), ("Pine", "B_Leaf"),
        ("Fur", "B_Fur"), ("Mane", "B_Fur"), ("Worktop", "B_Terrazzo"),
        ("Ceiling", "B_Plaster"), ("Skirting", "B_Paint"), ("Lining", "B_Paint"), ("Frame", "B_Paint"), ("Sill", "B_Paint"), ("Door", "B_Paint"),
        ("Panelling", "B_Wood"), ("Handrail", "B_Wood"), ("Rail", "B_Wood"), ("Shelf", "B_Wood"), ("Table", "B_Wood"), ("Desk", "B_Wood"), ("Chair", "B_Wood"),
        ("Stair", "B_Wood"), ("Step", "B_Wood"), ("Sleeper", "B_Wood"), ("Landing", "B_Wood"), ("Balcony", "B_Boards"), ("Broken Edge", "B_Boards"), ("Plank", "B_Wood"),
        ("Board", "B_Wood"), ("Deck", "B_Boards"), ("Post", "B_Wood"), ("Crate", "B_Wood"), ("Stand", "B_Wood"), ("Picket", "B_Paint"), ("Fence", "B_Paint"),
    };

    static string FloorFor(string level, string name)
    {
        switch (level)
        {
            case "house": return name == "Tile" ? "B_Marble" : "G_FloorOak";
            case "upstairs": case "kidsroom": return "G_FloorPine";
            case "haunted": return name == "Tile" ? "B_Marble" : "G_FloorOld";
            case "kitchen": return "B_Marble";
            case "school": return "B_Terrazzo";
            case "florist": return "B_Terrazzo";
            case "office": return "B_CarpetTile";
            case "pool": return name == "Diving Deck" ? "B_Concrete" : "B_TileSmall";
            case "softplay": return "B_Quilted";
            case "christmas": return "B_Snow";
            case "moon": return "B_Moon";
            case "circus": case "pirate": return "B_Sand";
            default: return null;
        }
    }

    static string WallFor(string level)
    {
        switch (level)
        {
            case "house": case "haunted": return "B_Damask";
            case "upstairs": case "florist": return "B_Stripe";
            case "kidsroom": return "B_Stars";
            case "softplay": return "B_Spots";
            case "pool": return "B_Tile";
            case "woods": return "G_HedgeLeaves";
            default: return "B_Plaster";
        }
    }

    static bool IsPlain(MeshRenderer r, out string mesh)
    {
        mesh = null;
        var mf = r.GetComponent<MeshFilter>();
        var m = r.sharedMaterial;
        if (!r.enabled || m == null || mf == null || mf.sharedMesh == null) return false;
        if (m.renderQueue > 2500 || m.IsKeywordEnabled("_EMISSION")) return false; // glass, water, lamps and screens stay as they are
        mesh = mf.sharedMesh.name;
        if (mesh != "Cube" && mesh != "Cylinder" && mesh != "Sphere" && mesh != "Capsule" && mesh != "Tent Roof") return false;
        return !CustomDress.IsModel(r.transform);
    }

    static string Pick(string level, MeshRenderer r, string mesh)
    {
        string n = r.gameObject.name;
        if (mesh == "Tent Roof") return "B_Cloth";
        if (Grass.Contains(n) || (level == "hub" && n == "Ground")) return null; // the lawn's own grass, laid by Look
        if (n.Length == 6 && n.StartsWith("Wall ")) return WallFor(level);
        var b = r.bounds;
        bool bigFloor = b.max.y > -0.08f && b.max.y < 0.15f && b.size.x * b.size.z > 150f && b.size.y < 2.5f;
        if (FloorNames.Contains(n)) return FloorFor(level, n) ?? "B_Paint";
        foreach (var (word, material) in Words)
            if (n.Contains(word)) return material;
        if (bigFloor) return FloorFor(level, n);
        return mesh == "Cube" ? "B_Paint" : "B_Plastic";
    }

    /// <summary>Whether this shape is dressed here, rather than by the simpler textures in Look.</summary>
    public static bool Handles(string level, MeshRenderer r) => IsPlain(r, out var mesh) && Pick(level, r, mesh) != null;

    static readonly HashSet<string> WaterNames = new HashSet<string> { "Water", "River", "Sea", "Bath Water", "Fountain Water", "Sink Water" };
    static readonly Dictionary<Color, Material> waters = new Dictionary<Color, Material>();

    static Material RipplingWater(Color c)
    {
        if (waters.TryGetValue(c, out var m) && m != null) return m;
        var shader = Shader.Find("Robin/Water");
        if (shader == null || !shader.isSupported) return null;
        return waters[c] = new Material(shader) { name = "Water " + ColorUtility.ToHtmlStringRGB(c), color = c, enableInstancing = true };
    }

    public static void Apply(LevelWorld w)
    {
        if (Tiles.Count == 0) ReadTiles();
        foreach (var r in w.root.GetComponentsInChildren<MeshRenderer>(true))
        {
            if (!r.enabled || r.sharedMaterial == null || !WaterNames.Contains(r.gameObject.name) || CustomDress.IsModel(r.transform)) continue;
            var ripples = RipplingWater(r.sharedMaterial.color);
            if (ripples != null) r.sharedMaterial = ripples;
        }
        foreach (var r in w.root.GetComponentsInChildren<MeshRenderer>(true))
        {
            if (WaterNames.Contains(r.gameObject.name) || !IsPlain(r, out string mesh)) continue;
            string name = Pick(w.level.id, r, mesh);
            if (name == null || !Tiles.TryGetValue(name, out float tile)) continue;
            var material = name.StartsWith("G_") ? Props.GardenMaterial(name) : CustomDress.Tinted(name, r.sharedMaterial);
            if (material == null) continue;

            var mf = r.GetComponent<MeshFilter>();
            Vector3 size = r.transform.lossyScale;
            if (mesh == "Tent Roof") mf.sharedMesh = Canvas(mf.sharedMesh, tile);
            else if (mesh != "Capsule")
            {
                if (size.x < 0.001f || size.y < 0.001f || size.z < 0.001f) continue;
                mf.sharedMesh = Shape(mesh, size, name, tile);
            }
            r.sharedMaterial = material;
        }
    }

    static readonly Dictionary<string, float> Tiles = new Dictionary<string, float>();

    /// <summary>How many metres each texture covers, from the last column of materials.txt.</summary>
    static void ReadTiles()
    {
        Tiles["G_Soil"] = 1.3f;
        Tiles["G_HedgeLeaves"] = 2.2f;
        var text = Resources.Load<TextAsset>("FreeAssets/Materials/Garden/materials");
        if (text == null) return;
        foreach (var line in text.text.Split('\n'))
        {
            var p = line.Trim().Split('|');
            if (p.Length == 10) Tiles[p[0]] = float.Parse(p[9], System.Globalization.CultureInfo.InvariantCulture);
        }
    }

    // ---------- rounded shapes, with textures at true size ----------

    static readonly Dictionary<(string, Vector3Int, string), Mesh> meshes = new Dictionary<(string, Vector3Int, string), Mesh>();

    static bool AlongTheGrain(string m) => m == "B_Wood" || m == "B_Boards" || m == "B_Paint" || m.StartsWith("G_Floor");
    static float Stretch(string m) => m == "B_Wood" || m == "B_Brick" ? 2f : 1f; // these pictures are twice as wide as they are tall

    static Mesh Shape(string kind, Vector3 size, string material, float tile)
    {
        var key = (kind, Vector3Int.RoundToInt(size * 200f), material);
        if (meshes.TryGetValue(key, out var mesh) && mesh != null) return mesh;
        var v = new List<Vector3>();
        var n = new List<Vector3>();
        var uv = new List<Vector2>();
        var f = new List<int>();
        if (kind == "Cylinder") Cylinder(size, material, tile, v, n, uv, f);
        else Block(size, kind == "Sphere", material, tile, v, n, uv, f);

        // Built at true size; put it back into the shape's own stretched space.
        for (int i = 0; i < v.Count; i++)
        {
            v[i] = new Vector3(v[i].x / size.x, v[i].y / size.y, v[i].z / size.z);
            n[i] = Vector3.Scale(n[i], size).normalized;
        }
        mesh = new Mesh { name = "Rounded " + kind };
        mesh.SetVertices(v);
        mesh.SetNormals(n);
        mesh.SetUVs(0, uv);
        mesh.SetTriangles(f, 0);
        mesh.RecalculateTangents();
        mesh.RecalculateBounds();
        return meshes[key] = mesh;
    }

    /// <summary>Six gridded faces pushed out from a smaller box: a block with rounded edges, or with full rounding a ball.</summary>
    static void Block(Vector3 size, bool ball, string material, float tile, List<Vector3> v, List<Vector3> n, List<Vector2> uv, List<int> f)
    {
        Vector3 half = size * 0.5f;
        float round = Mathf.Min(0.05f, 0.18f * Mathf.Min(size.x, Mathf.Min(size.y, size.z)));
        bool grain = AlongTheGrain(material);
        float stretch = Stretch(material);
        int longest = size.x >= size.y && size.x >= size.z ? 0 : size.y >= size.z ? 1 : 2;
        int steps = ball ? 8 : 3;
        for (int axis = 0; axis < 3; axis++)
            for (int side = -1; side <= 1; side += 2)
            {
                int a = (axis + 1) % 3, b = (axis + 2) % 3, start = v.Count;
                // u runs along the grain, or else sideways with v upright.
                int ua = grain ? (longest != axis ? longest : size[a] >= size[b] ? a : b) : axis == 0 ? 2 : 0;
                int va = 3 - axis - ua;
                for (int i = 0; i <= steps; i++)
                    for (int j = 0; j <= steps; j++)
                    {
                        Vector3 p = Vector3.zero, normal;
                        if (ball)
                        {
                            p[axis] = side;
                            p[a] = Mathf.Tan((i / (float)steps - 0.5f) * Mathf.PI * 0.5f);
                            p[b] = Mathf.Tan((j / (float)steps - 0.5f) * Mathf.PI * 0.5f);
                            p = Vector3.Scale(p.normalized, half);
                            normal = new Vector3(p.x / (half.x * half.x), p.y / (half.y * half.y), p.z / (half.z * half.z)).normalized;
                        }
                        else
                        {
                            p[axis] = side * half[axis];
                            p[a] = At(i, half[a], round);
                            p[b] = At(j, half[b], round);
                            var inner = new Vector3(Inside(p.x, half.x - round), Inside(p.y, half.y - round), Inside(p.z, half.z - round));
                            normal = (p - inner).normalized;
                            p = inner + normal * round;
                        }
                        v.Add(p);
                        n.Add(normal);
                        uv.Add(new Vector2((p[ua] + half[ua]) / tile, (p[va] + half[va]) / tile * stretch));
                    }
                for (int i = 0; i < steps; i++)
                    for (int j = 0; j < steps; j++)
                    {
                        int q = start + i * (steps + 1) + j, r = q + steps + 1;
                        if (side > 0) f.AddRange(new[] { q, r, r + 1, q, r + 1, q + 1 });
                        else f.AddRange(new[] { q, r + 1, r, q, q + 1, r + 1 });
                    }
            }
    }

    static float At(int i, float half, float round) => i == 0 ? -half : i == 1 ? round - half : i == 2 ? half - round : half;
    static float Inside(float x, float limit) => Mathf.Clamp(x, -limit, limit);

    /// <summary>An upright cylinder with softened rims. Unity's own is 1 across and 2 tall, so its height is twice its scale.</summary>
    static void Cylinder(Vector3 scale, string material, float tile, List<Vector3> v, List<Vector3> n, List<Vector2> uv, List<int> f)
    {
        float rx = scale.x * 0.5f, rz = scale.z * 0.5f, top = scale.y, small = Mathf.Min(rx, rz);
        float round = Mathf.Min(0.05f, Mathf.Min(0.25f * small, 0.36f * top));
        int seg = small > 2f ? 64 : small > 0.3f ? 36 : 18;
        float around = Mathf.Max(1f, Mathf.Round(Mathf.PI * (rx + rz) / tile));
        bool grain = AlongTheGrain(material);
        float stretch = Stretch(material);

        // (distance in from the side, height, how far the surface faces up) up one side of the cylinder
        var rows = new[] { (round, -top, -1f), (0.3f * round, -top + 0.3f * round, -0.7071f), (0f, round - top, 0f), (0f, top - round, 0f), (0.3f * round, top - 0.3f * round, 0.7071f), (round, top, 1f) };
        int start = v.Count;
        foreach (var (inset, y, up) in rows)
            for (int i = 0; i <= seg; i++)
            {
                float ang = i / (float)seg * Mathf.PI * 2f, c = Mathf.Cos(ang), s = Mathf.Sin(ang), flat = Mathf.Sqrt(1f - up * up);
                var outwards = new Vector3(c / rx, 0f, s / rz).normalized;
                v.Add(new Vector3(c * (rx - inset), y, s * (rz - inset)));
                n.Add(outwards * flat + Vector3.up * up);
                uv.Add(grain ? new Vector2(y / tile, i / (float)seg * around) : new Vector2(i / (float)seg * around, y / tile * stretch));
            }
        for (int j = 0; j < rows.Length - 1; j++)
            for (int i = 0; i < seg; i++)
            {
                int q = start + j * (seg + 1) + i, r = q + seg + 1;
                f.AddRange(new[] { q, r, r + 1, q, r + 1, q + 1 });
            }
        for (int side = -1; side <= 1; side += 2)
        {
            int mid = v.Count;
            v.Add(new Vector3(0f, side * top, 0f));
            n.Add(Vector3.up * side);
            uv.Add(Vector2.zero);
            for (int i = 0; i <= seg; i++)
            {
                float ang = i / (float)seg * Mathf.PI * 2f, x = Mathf.Cos(ang) * (rx - round), z = Mathf.Sin(ang) * (rz - round);
                v.Add(new Vector3(x, side * top, z));
                n.Add(Vector3.up * side);
                uv.Add(new Vector2(x / tile, z / tile * stretch));
                if (i == seg) break;
                if (side > 0) f.AddRange(new[] { mid, mid + i + 2, mid + i + 1 });
                else f.AddRange(new[] { mid, mid + i + 1, mid + i + 2 });
            }
        }
    }

    /// <summary>The big top's roof panels: the same triangle, with cloth laid along its lower edge.</summary>
    static Mesh Canvas(Mesh panel, float tile)
    {
        var mesh = Object.Instantiate(panel);
        mesh.name = "Rounded Tent Roof";
        var p = mesh.vertices;
        if (p.Length != 3) return panel;
        float width = (p[1] - p[0]).magnitude, height = (p[2] - (p[0] + p[1]) * 0.5f).magnitude;
        mesh.uv = new[] { Vector2.zero, new Vector2(width / tile, 0f), new Vector2(width * 0.5f / tile, height / tile) };
        mesh.RecalculateTangents();
        return mesh;
    }
}
