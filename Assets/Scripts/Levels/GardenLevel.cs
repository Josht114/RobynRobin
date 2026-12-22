using UnityEngine;

/// <summary>The garden level: flower pots, a pond, a shed, bouncy mushrooms and the old oak with the nest.</summary>
public static class GardenLevel
{
    public static readonly Vector3 NestTop = new Vector3(16.4f, 10.5f, 21f);
    public static readonly Vector3 BearStartPosition = new Vector3(13.2f, 0.1f, 16.8f);
    public static readonly Color Sky = new Color(0.58f, 0.80f, 0.96f);

    static readonly Color Grass = new Color(0.45f, 0.70f, 0.32f);
    static readonly Color FarGrass = new Color(0.38f, 0.60f, 0.28f);
    static readonly Color Soil = new Color(0.38f, 0.26f, 0.18f);
    static readonly Color Wood = new Color(0.66f, 0.48f, 0.30f);
    static readonly Color DarkWood = new Color(0.46f, 0.32f, 0.20f);
    static readonly Color Bark = new Color(0.40f, 0.29f, 0.20f);
    static readonly Color Pot = new Color(0.82f, 0.44f, 0.27f);
    static readonly Color Stone = new Color(0.68f, 0.68f, 0.64f);
    static readonly Color WaterBlue = new Color(0.30f, 0.62f, 0.88f);
    static readonly Color Lily = new Color(0.27f, 0.64f, 0.30f);
    static readonly Color Leaf = new Color(0.30f, 0.62f, 0.26f);
    static readonly Color LeafDark = new Color(0.22f, 0.50f, 0.22f);
    static readonly Color Hedge = new Color(0.20f, 0.46f, 0.21f);
    static readonly Color ShedWall = new Color(0.56f, 0.77f, 0.72f);
    static readonly Color Roof = new Color(0.68f, 0.31f, 0.25f);
    static readonly Color Fence = new Color(0.96f, 0.94f, 0.89f);
    static readonly Color MushroomRed = new Color(0.90f, 0.20f, 0.16f);
    static readonly Color Cream = new Color(0.96f, 0.92f, 0.82f);
    
    static readonly Color[] FlowerColors =
    {
        new Color(1f, 0.35f, 0.45f), new Color(1f, 0.85f, 0.25f), new Color(0.75f, 0.50f, 1f),
        new Color(1f, 1f, 1f), new Color(1f, 0.55f, 0.20f), new Color(0.45f, 0.65f, 1f),
    };



    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(48f, -35f, 0f), new Color(1f, 0.96f, 0.88f), 1.15f,
            new Color(0.62f, 0.74f, 0.88f), new Color(0.58f, 0.66f, 0.56f), new Color(0.34f, 0.36f, 0.26f), Sky, 55f, 160f);
        BuildGround(root);
        BuildFence(root);
        BuildPathAndBeds(root);
        BuildBirdBath(root);
        BuildPond(root);
        BuildShed(root);
        BuildOak(root);
        BuildHedgeAndLift(root);
        BuildCratesAndBits(root);
        BuildMushroom(root, new Vector3(-13f, 0f, 15f), 15f);
        BuildMushroom(root, new Vector3(6f, 0f, -10f), 17.3f);
        BuildTrees(root);
        BuildFlowers(root);
        BuildClouds(root);
        PlaceCandy(w);
        BuildHose(w);
        Kit.Nest(w, NestTop, 200f); // the robin starts here, looking out over the garden
        w.bearStart = BearStartPosition;
    }

    /// <summary>
    /// A garden tap by the shed. Walk into it to turn the hose on: the water shoots up out of the nozzle
    /// for a while, and you can ride the spray up to the sweets above it (and onto the shed roof).
    /// </summary>
    static void BuildHose(LevelWorld w)
    {
        var g = Make.Group("Garden Hose", w.root);
        Color hose = new Color(0.25f, 0.65f, 0.25f);
        Color brass = new Color(0.85f, 0.65f, 0.25f);

        // The tap on its post, with a hose reel.
        Make.Box("Tap Post", new Vector3(18.4f, 0.6f, 6.2f), new Vector3(0.4f, 1.2f, 0.4f), new Color(0.55f, 0.55f, 0.58f), g);
        Make.Cyl("Tap Spout", new Vector3(18.7f, 0.9f, 6.2f), 0.08f, 0.15f, brass, g, false);
        var handle = Make.Box("Tap Handle", new Vector3(18.4f, 1.3f, 6.2f), new Vector3(0.5f, 0.1f, 0.12f), new Color(0.85f, 0.15f, 0.15f), g, false);
        Make.Prim(PrimitiveType.Cylinder, "Hose Reel", new Vector3(18.4f, 0.5f, 4.9f), new Vector3(0.9f, 0.15f, 0.9f), hose, g, false, new Vector3(90f, 0f, 0f));

        // The hose snakes across the grass to an upward-pointing nozzle.
        Vector3[] path = { new Vector3(18.7f, 0.08f, 6.4f), new Vector3(19.6f, 0.08f, 6.6f), new Vector3(20.2f, 0.08f, 7.3f), new Vector3(21f, 0.08f, 7.6f) };
        for (int i = 0; i < path.Length - 1; i++)
        {
            Vector3 a = path[i], b = path[i + 1];
            var seg = Make.Box("Hose", (a + b) * 0.5f, new Vector3(0.14f, 0.14f, Vector3.Distance(a, b) + 0.1f), hose, g, false);
            seg.transform.rotation = Quaternion.LookRotation(b - a);
        }
        Make.Cyl("Nozzle", new Vector3(21f, 0f, 8f), 0.15f, 0.35f, brass, g, false);

        var jet = WaterJet.Create(g, new Vector3(21f, 0.35f, 8f), 7f, 8f, new Color(0.55f, 0.85f, 1f));
        TouchSwitch.Create(g, "Tap Switch", new Vector3(18.4f, 0.8f, 6.2f), new Vector3(1.2f, 1.6f, 1.2f), () =>
        {
            jet.TurnOn(10f);
            handle.transform.localRotation = Quaternion.Euler(0f, jet.On ? 90f : 0f, 0f);
        }, handle.transform);

        // Sweets you can only reach by riding the spray.
        Kit.Sweets(w, new Vector3(21f, 4.5f, 8f), new Vector3(21f, 7.8f, 8f));
    }

    static void BuildGround(Transform root)
    {
        var g = Make.Group("Ground", root);
        Make.Box("Lawn", new Vector3(0f, -0.5f, 0f), new Vector3(64f, 1f, 64f), Grass, g);
        Make.Box("Fields", new Vector3(0f, -0.53f, 0f), new Vector3(400f, 1f, 400f), FarGrass, g, false);
    }

    static void BuildFence(Transform root)
    {
        var g = Make.Group("Fence", root);
        const float edge = 30.8f;
        for (int side = 0; side < 4; side++)
        {
            bool alongX = side < 2;
            float sign = side % 2 == 0 ? 1f : -1f;
            for (float a = -edge; a <= edge; a += 1f)
            {
                Vector3 p = alongX ? new Vector3(a, 0.6f, sign * edge) : new Vector3(sign * edge, 0.6f, a);
                Vector3 s = alongX ? new Vector3(0.28f, 1.2f, 0.06f) : new Vector3(0.06f, 1.2f, 0.28f);
                Make.Box("Picket", p, s, Fence, g, false);
            }
            for (int r = 0; r < 2; r++)
            {
                float y = 0.35f + r * 0.55f;
                Vector3 p = alongX ? new Vector3(0f, y, sign * (edge + 0.06f)) : new Vector3(sign * (edge + 0.06f), y, 0f);
                Vector3 s = alongX ? new Vector3(edge * 2f, 0.12f, 0.05f) : new Vector3(0.05f, 0.12f, edge * 2f);
                Make.Box("Rail", p, s, Fence, g, false);
            }
            Vector3 wallPos = alongX ? new Vector3(0f, 20f, sign * 30.5f) : new Vector3(sign * 30.5f, 20f, 0f);
            Vector3 wallSize = alongX ? new Vector3(64f, 40f, 1f) : new Vector3(1f, 40f, 64f);
            Make.Wall("Invisible Wall", wallPos, wallSize, g);
        }
    }

    static void BuildPathAndBeds(Transform root)
    {
        var g = Make.Group("Path and Beds", root);
        for (float z = -26f; z <= -6f; z += 2f)
            Make.Cyl("Stepping Stone", new Vector3(Mathf.Sin(z) * 0.3f, 0f, z), 0.6f, 0.04f, Stone, g, false);

        foreach (float x in new[] { -6f, 6f })
        {
            Make.Box("Raised Bed", new Vector3(x, 0.25f, -16f), new Vector3(4f, 0.5f, 2f), Wood, g);
            Make.Box("Bed Soil", new Vector3(x, 0.505f, -16f), new Vector3(3.7f, 0.02f, 1.7f), Soil, g, false);
            for (int i = 0; i < 6; i++)
            {
                float fx = x - 1.5f + i * 0.6f;
                float fz = -16f + (i % 2 == 0 ? -0.5f : 0.5f);
                Flower(g, new Vector3(fx, 0.5f, fz), FlowerColors[(i + (x > 0 ? 2 : 0)) % FlowerColors.Length], 0.45f);
            }
        }

        // A low hedge on the east side to hop onto.
        Make.Box("Low Hedge", new Vector3(20f, 0.6f, -16f), new Vector3(8f, 1.2f, 1.2f), Hedge, g);
    }

    static void BuildBirdBath(Transform root)
    {
        var g = Make.Group("Bird Bath", root);
        var c = new Vector3(0f, 0f, -4f);
        Make.Cyl("Base", c, 0.5f, 0.15f, Stone, g);
        Make.Cyl("Pedestal", c, 0.22f, 1.0f, Stone, g);
        Make.Cyl("Bowl", c + Vector3.up * 1.0f, 0.95f, 0.3f, Stone, g);
        Make.Cyl("Bath Water", c + Vector3.up * 1.3f, 0.78f, 0.015f, WaterBlue, g, false, 0.9f);
    }

    static void BuildPond(Transform root)
    {
        var g = Make.Group("Pond", root);
        var c = new Vector3(-14f, 0f, 0f);
        Make.Cyl("Water", c + Vector3.up * 0.01f, 6f, 0.04f, WaterBlue, g, false, 0.92f);

        var trigger = Make.Prim(PrimitiveType.Cylinder, "Water Trigger", c + Vector3.up * -0.05f, new Vector3(11.6f, 0.25f, 11.6f), WaterBlue, g);
        trigger.GetComponent<Renderer>().enabled = false;
        trigger.GetComponent<MeshCollider>().isTrigger = true;
        trigger.AddComponent<Rigidbody>().isKinematic = true;
        trigger.AddComponent<Water>();

        for (int i = 0; i < 22; i++)
        {
            float a = i / 22f * Mathf.PI * 2f;
            float s = 0.5f + Mathf.PerlinNoise(i * 0.7f, 0.3f) * 0.5f;
            Make.Ball("Edge Stone", c + new Vector3(Mathf.Cos(a) * 6.1f, 0.05f, Mathf.Sin(a) * 6.1f), new Vector3(s * 1.3f, s * 0.6f, s), Stone, g);
        }

        Vector3[] pads = { new Vector3(-10f, 0f, -2f), new Vector3(-12.5f, 0f, 0.5f), new Vector3(-15f, 0f, -1.5f), new Vector3(-17f, 0f, 1.5f), new Vector3(-11.5f, 0f, 3.5f) };
        foreach (var p in pads) Make.Cyl("Lily Pad", p, 0.9f, 0.25f, Lily, g);
        Make.Ball("Water Lily", new Vector3(-10.4f, 0.32f, -1.6f), new Vector3(0.3f, 0.18f, 0.3f), new Color(1f, 0.7f, 0.85f), g);
        Make.Prim(PrimitiveType.Sphere, "Big Rock", new Vector3(-14f, -0.2f, 3f), Vector3.one * 2f, Stone, g);
    }

    static void BuildShed(Transform root)
    {
        var g = Make.Group("Shed", root);
        Make.Box("Shed", new Vector3(14f, 1.5f, 8f), new Vector3(6f, 3f, 5f), ShedWall, g);
        Make.Box("Roof", new Vector3(14f, 3.15f, 8f), new Vector3(7f, 0.3f, 6f), Roof, g);
        Make.Box("Door", new Vector3(14.6f, 1.1f, 5.48f), new Vector3(1.2f, 2.2f, 0.05f), DarkWood, g, false);
        Make.Box("Window", new Vector3(12.4f, 1.8f, 5.48f), new Vector3(1.1f, 0.8f, 0.05f), new Color(0.75f, 0.9f, 1f), g, false);
        Make.Box("Window Frame", new Vector3(12.4f, 1.8f, 5.47f), new Vector3(1.3f, 1.0f, 0.04f), Fence, g, false);

        // Flower pots climbing up to the roof.
        PlantPot(g, new Vector3(6f, 0f, 4f), 0.8f);
        PlantPot(g, new Vector3(7.6f, 0f, 3f), 1.6f);
        PlantPot(g, new Vector3(9.3f, 0f, 3.6f), 2.5f);

        // A floating plank carries you from the roof to the old oak.
        var plank = Make.Box("Moving Plank", new Vector3(14f, 3.2f, 12.6f), new Vector3(2.2f, 0.3f, 2f), Wood, g);
        var mp = plank.AddComponent<MovingPlatform>();
        mp.pointA = new Vector3(14f, 3.2f, 12.6f);
        mp.pointB = new Vector3(14f, 3.2f, 18.4f);
        mp.period = 6f;
    }

    static void PlantPot(Transform g, Vector3 bottom, float height)
    {
        Make.Cyl("Flower Pot", bottom, 0.6f, height, Pot, g);
        Make.Cyl("Pot Rim", bottom + Vector3.up * (height - 0.15f), 0.68f, 0.15f, Pot, g);
        Make.Cyl("Pot Soil", bottom + Vector3.up * height, 0.55f, 0.01f, Soil, g, false);
    }

    static void BuildOak(Transform root)
    {
        var g = Make.Group("Old Oak", root);
        var c = new Vector3(14f, 0f, 22f);
        Make.Cyl("Trunk", c, 1.2f, 12f, Bark, g);

        // Branches spiral up the trunk.
        Make.Box("Branch 1", new Vector3(14f, 3.6f, 20.2f), new Vector3(2.2f, 0.3f, 1.2f), DarkWood, g);
        Make.Box("Branch 2", new Vector3(16f, 4.95f, 22f), new Vector3(1.6f, 0.3f, 2.2f), DarkWood, g);
        Make.Box("Branch 3", new Vector3(14f, 6.3f, 24f), new Vector3(2.2f, 0.3f, 1.6f), DarkWood, g);
        Make.Box("Branch 4", new Vector3(12f, 7.65f, 22f), new Vector3(1.6f, 0.3f, 2.2f), DarkWood, g);
        Make.Box("Branch 5", new Vector3(14f, 9.0f, 20f), new Vector3(2.2f, 0.3f, 1.6f), DarkWood, g);

        Make.Ball("Leaves", new Vector3(14f, 15.5f, 22f), Vector3.one * 7f, Leaf, g);
        Make.Ball("Leaves", new Vector3(10.8f, 14.5f, 22f), Vector3.one * 5f, LeafDark, g);
        Make.Ball("Leaves", new Vector3(17.6f, 14.8f, 22.5f), Vector3.one * 5f, LeafDark, g);
        Make.Ball("Leaves", new Vector3(14f, 14.2f, 25.2f), Vector3.one * 5f, Leaf, g);
        Make.Ball("Leaves", new Vector3(14f, 14.4f, 18.6f), Vector3.one * 5f, LeafDark, g);
    }

    static void BuildHedgeAndLift(Transform root)
    {
        var g = Make.Group("Hedge and Trellis", root);
        Make.Box("Tall Hedge", new Vector3(-13f, 2f, 18f), new Vector3(14f, 4f, 2f), Hedge, g);

        // Trellis with climbing roses, reached by riding a leaf lift.
        Make.Box("Trellis Top", new Vector3(-4f, 5.1f, 26.5f), new Vector3(5f, 0.25f, 2f), Wood, g);
        foreach (float x in new[] { -6.3f, -1.7f })
            foreach (float z in new[] { 25.7f, 27.3f })
                Make.Cyl("Trellis Post", new Vector3(x, 0f, z), 0.1f, 5f, Wood, g);
        for (int i = 0; i < 14; i++)
        {
            float x = -6.3f + (i % 7) * 0.77f;
            float y = 1.2f + (i / 7) * 2f + Mathf.Sin(i) * 0.4f;
            Make.Ball("Rose", new Vector3(x, y, 27.4f), Vector3.one * 0.35f, new Color(0.9f, 0.2f, 0.3f), g);
            Make.Ball("Rose Leaves", new Vector3(x + 0.3f, y - 0.4f, 27.4f), new Vector3(0.6f, 0.4f, 0.3f), LeafDark, g);
        }

        var lift = Make.Box("Leaf Lift", new Vector3(-4f, 0.05f, 24f), new Vector3(2.2f, 0.25f, 2.2f), Leaf, g);
        Make.Box("Leaf Vein", new Vector3(0f, 0.55f, 0f), new Vector3(0.06f, 0.1f, 0.9f), LeafDark, lift.transform, false);
        var mp = lift.AddComponent<MovingPlatform>();
        mp.pointA = new Vector3(-4f, 0.05f, 24f);
        mp.pointB = new Vector3(-4f, 5.1f, 24f);
        mp.period = 7f;
    }

    static void BuildCratesAndBits(Transform root)
    {
        var g = Make.Group("Crates", root);
        Make.Box("Crate", new Vector3(-22f, 0.6f, -18f), Vector3.one * 1.2f, Wood, g);
        Make.Box("Crate", new Vector3(-22f, 1.8f, -18f), Vector3.one * 1.2f, DarkWood, g, true, new Vector3(0f, 12f, 0f));
        Make.Box("Crate", new Vector3(-20.6f, 0.6f, -17.4f), Vector3.one * 1.2f, DarkWood, g);
        Make.Box("Crate", new Vector3(-23.3f, 0.6f, -19.4f), Vector3.one * 1.2f, Wood, g, true, new Vector3(0f, -20f, 0f));

        // A wheelbarrow.
        var w = Make.Group("Wheelbarrow", root);
        Make.Box("Tray", new Vector3(9f, 0.75f, -3f), new Vector3(1.2f, 0.45f, 1.6f), new Color(0.85f, 0.25f, 0.2f), w);
        Make.Prim(PrimitiveType.Cylinder, "Wheel", new Vector3(9f, 0.3f, -1.9f), new Vector3(0.6f, 0.06f, 0.6f), new Color(0.15f, 0.15f, 0.15f), w, false, new Vector3(0f, 0f, 90f));
        foreach (float x in new[] { 8.5f, 9.5f })
            Make.Box("Handle", new Vector3(x, 0.6f, -4.3f), new Vector3(0.08f, 0.08f, 1.4f), DarkWood, w, false, new Vector3(-15f, 0f, 0f));
    }

    static void BuildMushroom(Transform root, Vector3 at, float launchSpeed)
    {
        var g = Make.Group("Bouncy Mushroom", root);
        Make.Cyl("Stem", at, 0.35f, 0.8f, Cream, g);
        var cap = Make.Ball("Cap", at + Vector3.up * 0.85f, new Vector3(2.4f, 0.7f, 2.4f), MushroomRed, g, 0.3f);
        for (int i = 0; i < 6; i++)
        {
            float a = i / 6f * Mathf.PI * 2f;
            Vector3 local = new Vector3(Mathf.Cos(a) * 0.28f, 0.38f, Mathf.Sin(a) * 0.28f);
            var dot = Make.Ball("Spot", Vector3.zero, Vector3.one, Color.white, cap.transform);
            dot.transform.localPosition = local;
            dot.transform.localScale = new Vector3(0.12f, 0.2f, 0.12f);
        }
        Make.Ball("Spot", Vector3.zero, Vector3.one, Color.white, cap.transform).transform.localPosition = new Vector3(0f, 0.48f, 0f);
        cap.transform.GetChild(cap.transform.childCount - 1).localScale = new Vector3(0.14f, 0.2f, 0.14f);

        Kit.Bouncer(g, at + Vector3.up * 0.85f, 1.1f, 0.3f, launchSpeed, cap.transform);
    }

    static void BuildTrees(Transform root)
    {
        var g = Make.Group("Trees", root);
        Vector3[] spots = { new Vector3(-24f, 0f, 24f), new Vector3(24f, 0f, -23f), new Vector3(-25f, 0f, -6f), new Vector3(25f, 0f, 26f), new Vector3(10f, 0f, -25f), new Vector3(-25f, 0f, 9f) };
        for (int i = 0; i < spots.Length; i++)
        {
            Vector3 p = spots[i];
            float s = 0.9f + (i % 3) * 0.15f;
            Make.Cyl("Trunk", p, 0.45f * s, 4.5f * s, Bark, g);
            Make.Ball("Leaves", p + Vector3.up * 5.8f * s, Vector3.one * 4.5f * s, i % 2 == 0 ? Leaf : LeafDark, g);
            Make.Ball("Leaves", p + new Vector3(1.2f, 4.9f, 0.6f) * s, Vector3.one * 3f * s, LeafDark, g);
            Make.Ball("Leaves", p + new Vector3(-1.1f, 5.1f, -0.7f) * s, Vector3.one * 3.2f * s, Leaf, g);
        }
    }

    static void BuildFlowers(Transform root)
    {
        var g = Make.Group("Flowers", root);
        var rng = new System.Random(42);
        int placed = 0;
        while (placed < 140)
        {
            float x = (float)rng.NextDouble() * 58f - 29f;
            float z = (float)rng.NextDouble() * 58f - 29f;
            if (new Vector2(x + 14f, z).magnitude < 7f) continue;            // pond
            if (x > 10f && x < 18f && z > 4.5f && z < 11.5f) continue;     // shed
            if (Mathf.Abs(x) < 1.6f && z < -2f) continue;                   // path
            if (new Vector2(x, z + 22f).magnitude < 3f) continue;           // start
            Flower(g, new Vector3(x, 0f, z), FlowerColors[rng.Next(FlowerColors.Length)], 0.3f + (float)rng.NextDouble() * 0.3f);
            placed++;
        }
    }

    static void Flower(Transform g, Vector3 at, Color color, float height)
    {
        Make.Cyl("Stem", at, 0.025f, height, Leaf, g, false);
        Make.Ball("Bloom", at + Vector3.up * height, new Vector3(0.26f, 0.12f, 0.26f), color, g);
        Make.Ball("Middle", at + Vector3.up * (height + 0.05f), Vector3.one * 0.09f, new Color(1f, 0.85f, 0.2f), g);
    }

    static void BuildClouds(Transform root)
    {
        var g = Make.Group("Clouds", root);
        var rng = new System.Random(3);
        for (int i = 0; i < 12; i++)
        {
            var cloud = Make.Group("Cloud", g);
            cloud.position = new Vector3((float)rng.NextDouble() * 240f - 120f, 32f + (float)rng.NextDouble() * 14f, (float)rng.NextDouble() * 240f - 100f);
            for (int p = 0; p < 4; p++)
            {
                var puff = Make.Ball("Puff", Vector3.zero, new Vector3(9f, 4f, 6f) * (1f - p * 0.15f), Color.white, cloud);
                puff.transform.localPosition = new Vector3(p * 4f - 6f, (p % 2) * 1.2f, (float)rng.NextDouble() * 2f);
                puff.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            cloud.gameObject.AddComponent<Drift>().speed = 0.6f + (float)rng.NextDouble();
        }
    }

    static void PlaceCandy(LevelWorld w)
    {
        Vector3[] spots =
        {
            // Along the path and in the flower beds.
            new Vector3(0f, 0.7f, -16f), new Vector3(0f, 0.7f, -12f), new Vector3(6f, 1.1f, -16f), new Vector3(-6f, 1.1f, -16f),
            // Bird bath, and high above the bouncy mushroom.
            new Vector3(0f, 1.9f, -4f), new Vector3(6f, 6.5f, -10f),
            // Pond: lily pads and the big rock.
            new Vector3(-12.5f, 0.85f, 0.5f), new Vector3(-17f, 0.85f, 1.5f), new Vector3(-14f, 1.4f, 3f),
            // Crates and the low hedge.
            new Vector3(-22f, 3f, -18f), new Vector3(20f, 1.8f, -16f),
            // Flower pots, shed roof, the moving plank.
            new Vector3(7.6f, 2.2f, 3f), new Vector3(9.3f, 3.1f, 3.6f), new Vector3(14f, 3.9f, 7.5f), new Vector3(16.6f, 3.9f, 10.4f), new Vector3(14f, 4.9f, 15.5f),
            // Oak branches.
            new Vector3(16.2f, 5.7f, 22f), new Vector3(11.8f, 8.4f, 22f),
            // Along the top of the tall hedge.
            new Vector3(-18f, 4.6f, 18f), new Vector3(-13f, 4.6f, 18f), new Vector3(-8f, 4.6f, 18f),
            // The leaf lift and trellis.
            new Vector3(-4f, 3f, 24f), new Vector3(-5.6f, 5.85f, 26.5f), new Vector3(-2.4f, 5.85f, 26.5f),
        };
        Kit.Sweets(w, spots);

        // Golden sweets on the oak branches below the nest.
        Vector3[] golden = { new Vector3(14f, 4.35f, 20.2f), new Vector3(14f, 7.05f, 24f), new Vector3(14f, 9.75f, 20f) };
        Kit.Golden(w, golden);
    }




}
