using UnityEngine;

/// <summary>
/// The Woods: a forest with a river to cross on stepping stones, a log bridge and a raft, tree stumps to hop up,
/// prickly hedgehogs, fireflies, and the nest in a treehouse at the top of the great tree.
/// </summary>
public static class WoodsLevel
{
    static readonly Color Sky = new Color(0.60f, 0.78f, 0.70f);
    static readonly Color Grass = new Color(0.36f, 0.55f, 0.25f);
    static readonly Color Moss = new Color(0.30f, 0.48f, 0.22f);
    static readonly Color Bark = new Color(0.40f, 0.28f, 0.18f);
    static readonly Color BarkDark = new Color(0.30f, 0.20f, 0.13f);
    static readonly Color Leaves = new Color(0.25f, 0.55f, 0.22f);
    static readonly Color LeavesDark = new Color(0.18f, 0.42f, 0.18f);
    static readonly Color Stone = new Color(0.55f, 0.56f, 0.55f);
    static readonly Color River = new Color(0.30f, 0.58f, 0.78f);
    static readonly Color Plank = new Color(0.66f, 0.48f, 0.30f);

    static readonly Vector3 Great = new Vector3(10f, 0f, 16f); // the great tree with the treehouse

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(50f, 20f, 0f), new Color(1f, 0.95f, 0.80f), 1.0f,
            new Color(0.50f, 0.62f, 0.55f), new Color(0.42f, 0.52f, 0.40f), new Color(0.25f, 0.30f, 0.20f), Sky, 30f, 110f);

        BuildGroundAndRiver(root);
        BuildGreatTree(w);
        BuildStumpsAndRocks(root);
        BuildMushroom(root, new Vector3(-8f, 0f, 10f), 16f);
        BuildMushroom(root, new Vector3(6f, 0f, -14f), 15f);
        BuildTrees(root);
        BuildHedgehogs(root);
        BuildFireflies(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(10f, 0.1f, 8f);
    }

    static void BuildGroundAndRiver(Transform root)
    {
        var g = Make.Group("Ground", root);
        Make.Box("Ground", new Vector3(0f, -0.5f, -16f), new Vector3(60f, 1f, 28f), Grass, g);
        Make.Box("Ground", new Vector3(0f, -0.5f, 17f), new Vector3(60f, 1f, 26f), Grass, g);
        Make.Box("River Bed", new Vector3(0f, -1.3f, 1f), new Vector3(60f, 1f, 6f), new Color(0.45f, 0.40f, 0.30f), g);
        var water = Make.Box("River", new Vector3(0f, -0.17f, 1f), new Vector3(60f, 0.04f, 6f), River, g, false);
        water.GetComponent<Renderer>().sharedMaterial = Make.Glow(River, 0.15f, 0.95f);
        Kit.SlowZone(g, new Vector3(0f, -0.5f, 1f), new Vector3(60f, 0.7f, 6f), new Color(0.6f, 0.85f, 1f));
        Kit.Room(root, new Vector2(-30f, -30f), new Vector2(30f, 30f), 6f, 1f, LeavesDark);

        // Ways across: stepping stones, a log bridge and a raft.
        foreach (float z in new[] { -1f, 1f, 3f })
            Make.Cyl("Stepping Stone", new Vector3(0f, -0.8f, z), 0.8f, 1f, Stone, g);
        Make.Prim(PrimitiveType.Cylinder, "Log Bridge", new Vector3(15f, 0.3f, 1f), new Vector3(1.2f, 3.5f, 1.2f), Bark, g, true, new Vector3(90f, 0f, 0f));
        var raft = Make.Box("Raft", Vector3.zero, new Vector3(2f, 0.4f, 1.6f), Plank, g);
        Kit.Mover(raft, new Vector3(-12f, -0.1f, -1f), new Vector3(-12f, -0.1f, 3f), 6f);

        // Ferns and flowers.
        var rng = new System.Random(8);
        Color[] petals = { new Color(1f, 0.85f, 0.3f), Color.white, new Color(0.75f, 0.55f, 1f) };
        for (int i = 0; i < 90; i++)
        {
            var p = new Vector3((float)rng.NextDouble() * 56f - 28f, 0f, (float)rng.NextDouble() * 56f - 28f);
            if (p.z > -2.5f && p.z < 4.5f) continue;
            if (i % 3 == 0) Make.Ball("Flower", p + Vector3.up * 0.25f, Vector3.one * 0.22f, petals[i % petals.Length], g);
            else Make.Ball("Fern", p + Vector3.up * 0.2f, new Vector3(0.9f, 0.4f, 0.9f), i % 2 == 0 ? Moss : Leaves, g);
        }
    }

    static void BuildGreatTree(LevelWorld w)
    {
        var g = Make.Group("Great Tree", w.root);
        Vector3 c = Great;
        Make.Cyl("Trunk", c, 1.2f, 16f, Bark, g);
        Make.Cyl("Stump", c + new Vector3(0f, 0f, -4f), 0.7f, 1.2f, BarkDark, g);

        // Branches spiral up the trunk.
        Make.Box("Branch", c + new Vector3(0f, 2.05f, -1.8f), new Vector3(2.2f, 0.3f, 1.2f), BarkDark, g);
        Make.Box("Branch", c + new Vector3(2f, 3.35f, 0f), new Vector3(1.6f, 0.3f, 2.2f), BarkDark, g);
        Make.Box("Branch", c + new Vector3(0f, 4.65f, 2f), new Vector3(2.2f, 0.3f, 1.6f), BarkDark, g);
        Make.Box("Branch", c + new Vector3(-2f, 5.95f, 0f), new Vector3(1.6f, 0.3f, 2.2f), BarkDark, g);
        Make.Box("Branch", c + new Vector3(0f, 7.25f, -2f), new Vector3(2.2f, 0.3f, 1.6f), BarkDark, g);
        Make.Box("High Branch", c + new Vector3(-3.8f, 8.85f, 0f), new Vector3(1.4f, 0.3f, 1.4f), BarkDark, g);

        // The treehouse on the east side.
        Vector3 floor = c + new Vector3(3.2f, 8.55f, 0f);
        Make.Box("Treehouse Floor", floor, new Vector3(4f, 0.3f, 5f), Plank, g);
        foreach (float dx in new[] { -1.8f, 1.8f })
            foreach (float dz in new[] { -2.3f, 2.3f })
                Make.Cyl("Treehouse Post", floor + new Vector3(dx, 0.15f, dz), 0.1f, 2.8f, Plank, g, false);
        Make.Box("Treehouse Rail", floor + new Vector3(1.95f, 0.6f, 0f), new Vector3(0.1f, 0.1f, 5f), Plank, g, false);
        Make.Box("Treehouse Rail", floor + new Vector3(0f, 0.6f, 2.45f), new Vector3(4f, 0.1f, 0.1f), Plank, g, false);
        Make.Ramp("Treehouse Roof", floor + new Vector3(2.4f, 2.8f, 0f), floor + new Vector3(0f, 3.8f, 0f), 5.6f, 0.15f, new Color(0.75f, 0.3f, 0.25f), g).GetComponent<Collider>().enabled = false;
        Make.Ramp("Treehouse Roof", floor + new Vector3(-2.4f, 2.8f, 0f), floor + new Vector3(0f, 3.8f, 0f), 5.6f, 0.15f, new Color(0.75f, 0.3f, 0.25f), g).GetComponent<Collider>().enabled = false;
        // A wind chime: walk into it to play it.
        var chime = Make.Group("Wind Chime", g);
        chime.position = floor + new Vector3(1.4f, 1.3f, 1.8f);
        Make.Cyl("Chime Top", new Vector3(0f, 1.3f, 0f), 0.3f, 0.06f, Plank, chime, false);
        for (int i = 0; i < 5; i++)
        {
            float a = i / 5f * Mathf.PI * 2f;
            Make.Cyl("Chime Tube", new Vector3(Mathf.Cos(a) * 0.2f, 0.4f + i * 0.08f, Mathf.Sin(a) * 0.2f), 0.035f, 0.9f - i * 0.08f, new Color(0.8f, 0.8f, 0.85f), chime, false, 0.9f);
        }
        TouchSwitch.Create(g, "Chime Switch", chime.position + Vector3.up * 0.6f, new Vector3(0.9f, 1.6f, 0.9f),
            () => Sfx.Play(Sfx.Tune("Wind Chime", 0.09f, 1318.5f, 1568f, 1760f, 2093f, 1760f), 0.35f), chime).cooldown = 1f;

        var lantern = Make.Ball("Lantern", floor + new Vector3(1.6f, 2.2f, -2.1f), Vector3.one * 0.3f, new Color(1f, 0.8f, 0.4f), g);
        lantern.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.8f, 0.4f), 1.5f);
        Kit.PointLight(g, floor + new Vector3(1.6f, 2f, -2.1f), new Color(1f, 0.8f, 0.4f), 6f, 1f, true);
        Kit.Nest(w, c + new Vector3(3.4f, 9.3f, 0f), 220f);

        // Leaves high above.
        Make.Ball("Leaves", c + new Vector3(0f, 16f, 0f), Vector3.one * 9f, Leaves, g);
        Make.Ball("Leaves", c + new Vector3(-4f, 14.5f, 1f), Vector3.one * 6f, LeavesDark, g);
        Make.Ball("Leaves", c + new Vector3(3f, 15f, -3f), Vector3.one * 6f, LeavesDark, g);
        Make.Ball("Leaves", c + new Vector3(1f, 14f, 4f), Vector3.one * 6f, Leaves, g);
    }

    static void BuildStumpsAndRocks(Transform root)
    {
        var g = Make.Group("Stumps and Rocks", root);
        Vector3[] stumps = { new Vector3(-6f, 0f, -10f), new Vector3(-8.5f, 0f, -11.5f), new Vector3(-11f, 0f, -10f), new Vector3(-13.5f, 0f, -11.5f) };
        for (int i = 0; i < stumps.Length; i++)
        {
            Make.Cyl("Tree Stump", stumps[i], 0.9f, 0.8f * (i + 1), BarkDark, g);
            Make.Cyl("Stump Top", stumps[i] + Vector3.up * 0.8f * (i + 1), 0.8f, 0.02f, Plank, g, false);
        }
        Make.Cyl("Tall Rock", new Vector3(-16f, 0f, -14f), 1.2f, 4.5f, Stone, g);

        // A fallen log leaning up onto a mossy ledge.
        Make.Ramp("Fallen Log", new Vector3(-20f, 0f, 8f), new Vector3(-20f, 3.5f, 16f), 1.4f, 0.8f, Bark, g);
        Make.Box("Mossy Ledge", new Vector3(-20f, 1.75f, 18f), new Vector3(4f, 3.5f, 4f), Stone, g);
        Make.Box("Moss", new Vector3(-20f, 3.51f, 18f), new Vector3(3.8f, 0.04f, 3.8f), Moss, g, false);
    }

    static void BuildMushroom(Transform root, Vector3 at, float launch)
    {
        var g = Make.Group("Bouncy Mushroom", root);
        Make.Cyl("Stem", at, 0.35f, 0.8f, new Color(0.96f, 0.92f, 0.84f), g);
        var cap = Make.Ball("Cap", at + Vector3.up * 0.85f, new Vector3(2.4f, 0.7f, 2.4f), new Color(0.85f, 0.35f, 0.75f), g, 0.3f);
        var glow = Make.Ball("Glow Spots", at + Vector3.up * 1.05f, new Vector3(1.6f, 0.4f, 1.6f), new Color(0.6f, 1f, 0.9f), g);
        glow.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.6f, 1f, 0.9f), 0.8f);
        Kit.Bouncer(g, at + Vector3.up * 0.85f, 1.1f, 0.3f, launch, cap.transform);
    }

    static void BuildTrees(Transform root)
    {
        var g = Make.Group("Trees", root);
        Vector3[] spots =
        {
            new Vector3(-24f, 0f, -24f), new Vector3(-18f, 0f, -22f), new Vector3(-24f, 0f, -6f), new Vector3(-25f, 0f, 10f), new Vector3(-14f, 0f, 24f),
            new Vector3(-4f, 0f, 22f), new Vector3(2f, 0f, 26f), new Vector3(22f, 0f, 24f), new Vector3(24f, 0f, 8f), new Vector3(24f, 0f, -10f),
            new Vector3(18f, 0f, -22f), new Vector3(6f, 0f, -24f), new Vector3(-2f, 0f, -20f), new Vector3(16f, 0f, -8f), new Vector3(21f, 0f, 14f),
        };
        var rng = new System.Random(4);
        foreach (var p in spots)
        {
            float s = 0.8f + (float)rng.NextDouble() * 0.6f;
            Make.Cyl("Tree", p, 0.6f * s, 9f * s, Bark, g);
            Make.Ball("Leaves", p + Vector3.up * 9f * s, Vector3.one * 5.5f * s, rng.NextDouble() < 0.5 ? Leaves : LeavesDark, g);
            Make.Ball("Leaves", p + new Vector3(1.2f, 7.8f, 0.8f) * s, Vector3.one * 3.8f * s, LeavesDark, g);
        }
    }

    static void BuildHedgehogs(Transform root)
    {
        var g = Make.Group("Hedgehogs", root);
        Hedgehog(g, new Vector3(-4f, 0f, 9f), new Vector3(4f, 0f, 9f), 7f);
        Hedgehog(g, new Vector3(0f, 0f, -8f), new Vector3(10f, 0f, -8f), 8f);
    }

    static void Hedgehog(Transform g, Vector3 a, Vector3 b, float period)
    {
        var h = Patroller.Create(g, "Prickly Hedgehog", a, b, period, 0.55f, 0.9f);
        h.popColor = new Color(0.55f, 0.4f, 0.25f);
        h.waddle = 3f;
        var art = h.art;
        Color spines = new Color(0.35f, 0.25f, 0.18f);
        Make.Ball("Body", new Vector3(0f, 0.38f, 0f), new Vector3(0.9f, 0.65f, 1.1f), spines, art);
        Make.Ball("Face", new Vector3(0f, 0.3f, 0.48f), new Vector3(0.45f, 0.4f, 0.45f), new Color(0.85f, 0.7f, 0.55f), art);
        Make.Ball("Nose", new Vector3(0f, 0.3f, 0.72f), Vector3.one * 0.1f, Color.black, art);
        Make.Ball("Eye", new Vector3(-0.1f, 0.4f, 0.64f), Vector3.one * 0.06f, Color.black, art);
        Make.Ball("Eye", new Vector3(0.1f, 0.4f, 0.64f), Vector3.one * 0.06f, Color.black, art);
        for (int i = 0; i < 14; i++)
        {
            float a2 = i / 14f * Mathf.PI * 2f;
            var pos = new Vector3(Mathf.Cos(a2) * 0.32f, 0.6f + Mathf.Sin(i * 1.3f) * 0.05f, Mathf.Sin(a2) * 0.4f - 0.05f);
            Make.Box("Spine", pos, new Vector3(0.06f, 0.3f, 0.06f), new Color(0.22f, 0.15f, 0.1f), art, false, new Vector3(Mathf.Sin(a2) * -30f, 0f, Mathf.Cos(a2) * 30f));
        }
    }

    static void BuildFireflies(Transform root)
    {
        var g = Make.Group("Fireflies", root);
        var rng = new System.Random(17);
        Color glow = new Color(0.85f, 1f, 0.45f);
        var mat = Make.Glow(glow, 2.5f);
        for (int i = 0; i < 35; i++)
        {
            var p = new Vector3((float)rng.NextDouble() * 50f - 25f, 1f + (float)rng.NextDouble() * 4f, (float)rng.NextDouble() * 50f - 25f);
            var f = Make.Ball("Firefly", p, Vector3.one * 0.09f, glow, g);
            f.GetComponent<Renderer>().sharedMaterial = mat;
            f.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var hover = f.AddComponent<Hover>();
            hover.radius = 0.8f;
            hover.speed = 0.6f;
        }
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // South bank.
            new Vector3(0f, 0.7f, -6f), new Vector3(-4f, 0.7f, -16f), new Vector3(8f, 0.7f, -18f), new Vector3(16f, 0.7f, -14f),
            // Across the river.
            new Vector3(0f, 0.8f, -1f), new Vector3(0f, 0.8f, 3f), new Vector3(15f, 1.5f, 1f), new Vector3(-12f, 0.8f, 1f),
            // Up the stumps.
            new Vector3(-6f, 1.4f, -10f), new Vector3(-8.5f, 2.2f, -11.5f), new Vector3(-11f, 3f, -10f), new Vector3(-13.5f, 3.8f, -11.5f),
            // Fallen log and ledge.
            new Vector3(-20f, 2.4f, 12f), new Vector3(-20f, 4.1f, 18f),
            // Up the great tree.
            Great + new Vector3(0f, 1.8f, -4f), Great + new Vector3(0f, 2.8f, -1.8f), Great + new Vector3(2f, 4.1f, 0f),
            Great + new Vector3(0f, 5.4f, 2f), Great + new Vector3(-2f, 6.7f, 0f), Great + new Vector3(0f, 8f, -2f),
            // North bank and the second mushroom.
            new Vector3(2f, 0.7f, 20f), new Vector3(-10f, 0.7f, 22f), new Vector3(6f, 4.5f, -14f));
        Kit.Golden(w, new Vector3(-16f, 5.1f, -14f), new Vector3(-8f, 6f, 10f), Great + new Vector3(-3.8f, 9.6f, 0f));
    }
}
