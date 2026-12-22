using UnityEngine;

/// <summary>
/// Snowy Village: a Christmas night with falling snow. Hop up presents onto the cottage roofs, ride the flying
/// sleigh, dodge the grumpy snowmen and the big green yeti, and climb the giant Christmas tree to the nest under the star.
/// </summary>
public static class ChristmasLevel
{
    static readonly Color Sky = new Color(0.08f, 0.10f, 0.22f);
    static readonly Color Snow = new Color(0.93f, 0.95f, 1f);
    static readonly Color SnowShade = new Color(0.82f, 0.87f, 0.96f);
    static readonly Color Pine = new Color(0.12f, 0.42f, 0.22f);
    static readonly Color PineDark = new Color(0.09f, 0.33f, 0.18f);
    static readonly Color Gold = new Color(1f, 0.82f, 0.25f);
    static readonly Color WarmLight = new Color(1f, 0.78f, 0.42f);
    static readonly Color Red = new Color(0.85f, 0.12f, 0.16f);
    static readonly Color Coal = new Color(0.08f, 0.08f, 0.09f);
    static readonly Color[] Festive = { new Color(0.9f, 0.15f, 0.2f), Gold, new Color(0.3f, 0.55f, 1f), new Color(0.3f, 0.85f, 0.4f), new Color(0.9f, 0.4f, 0.9f) };

    // The tree is a stack of round tiers: (radius, top).
    static readonly Vector3 TreeCenter = new Vector3(0f, 0f, 6f);
    static readonly Vector2[] Tiers = { new Vector2(5f, 1.5f), new Vector2(4.2f, 3f), new Vector2(3.4f, 4.5f), new Vector2(2.6f, 7f), new Vector2(1.8f, 8.5f) };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(35f, 30f, 0f), new Color(0.6f, 0.7f, 1f), 0.5f,
            new Color(0.25f, 0.30f, 0.50f), new Color(0.20f, 0.22f, 0.35f), new Color(0.30f, 0.32f, 0.40f), Sky, 35f, 110f, 0.5f);

        var g = Make.Group("Village", root);
        Make.Box("Snow", new Vector3(0f, -0.5f, 0f), new Vector3(50f, 1f, 50f), Snow, g);
        Kit.Room(root, new Vector2(-25f, -25f), new Vector2(25f, 25f), 1.6f, 1.2f, SnowShade);
        var pond = Make.Cyl("Frozen Pond", new Vector3(-4f, 0f, -19f), 3.5f, 0.02f, new Color(0.65f, 0.85f, 1f), g, false, 0.95f);
        pond.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.65f, 0.85f, 1f), 0.15f, 0.95f);

        BuildTree(w, g);
        Cottage(g, new Vector3(-14f, 0f, -8f), new Color(0.75f, 0.35f, 0.30f), true);
        Cottage(g, new Vector3(14f, 0f, -8f), new Color(0.40f, 0.55f, 0.75f), true);
        Cottage(g, new Vector3(-14f, 0f, 14f), new Color(0.55f, 0.70f, 0.45f), false);
        Cottage(g, new Vector3(14f, 0f, 14f), new Color(0.85f, 0.70f, 0.40f), false);
        BuildSleigh(g);
        BuildPresentBouncer(g, new Vector3(8f, 0f, -3f), 15f);
        BuildLampsAndPines(g);
        BuildJingleBell(g);
        BuildSnowmen(root);
        BuildYeti(root);
        Snowfall.Create(root, new Vector3(-25f, 0f, -25f), new Vector3(25f, 18f, 25f), 220);
        PlaceCandy(w);
        w.bearStart = new Vector3(0f, 0.1f, -1.5f);
    }

    static void BuildTree(LevelWorld w, Transform g)
    {
        var t = Make.Group("Christmas Tree", g);
        float bottom = 0f;
        for (int i = 0; i < Tiers.Length; i++)
        {
            float r = Tiers[i].x, top = Tiers[i].y;
            Make.Cyl("Tree Tier", TreeCenter + Vector3.up * bottom, r, top - bottom, i % 2 == 0 ? Pine : PineDark, t);
            Make.Cyl("Snow On Branches", TreeCenter + Vector3.up * (top - 0.02f), r - 0.05f, 0.04f, Snow, t, false);
            // Fairy lights and baubles round the edge of each tier.
            int lights = Mathf.RoundToInt(r * 4f);
            for (int k = 0; k < lights; k++)
            {
                float a = (k + i * 0.5f) / lights * Mathf.PI * 2f;
                Vector3 edge = TreeCenter + new Vector3(Mathf.Cos(a) * r, top - 0.35f, Mathf.Sin(a) * r);
                Color c = Festive[(k + i) % Festive.Length];
                var bulb = Make.Ball(k % 3 == 0 ? "Bauble" : "Fairy Light", edge, Vector3.one * (k % 3 == 0 ? 0.35f : 0.15f), c, t, 0.9f);
                bulb.GetComponent<Renderer>().sharedMaterial = Make.Glow(c, k % 3 == 0 ? 0.4f : 1.6f);
                bulb.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            bottom = top;
            Kit.PointLight(t, TreeCenter + new Vector3(0f, top - 0.5f, 0f) + Quaternion.Euler(0f, i * 72f, 0f) * Vector3.forward * (r + 0.8f),
                Festive[i % Festive.Length], 5f, 1.2f, true);
        }

        // The star on top.
        var star = Make.Group("Star", t);
        star.localPosition = TreeCenter + Vector3.up * 11.8f;
        foreach (float roll in new[] { 0f, 36f })
        {
            var s = Make.Prim(PrimitiveType.Cube, "Star Point", Vector3.zero, new Vector3(0.9f, 0.9f, 0.2f), Gold, star, false, new Vector3(0f, 0f, 45f + roll));
            s.GetComponent<Renderer>().sharedMaterial = Make.Glow(Gold, 1.6f);
        }
        star.gameObject.AddComponent<Spin>().degreesPerSecond = 40f;
        Kit.PointLight(t, TreeCenter + Vector3.up * 11.5f, Gold, 12f, 2f, false);

        Kit.Nest(w, TreeCenter + Vector3.up * 9.1f, 180f);
    }

    /// <summary>A snowy cottage with a walkable pitched roof, a chimney, and presents stacked up the side facing the tree.</summary>
    static void Cottage(Transform g, Vector3 c, Color wall, bool presentsNorthSide)
    {
        var h = Make.Group("Cottage", g);
        int side = c.x < 0f ? 1 : -1; // which way the tree is
        Make.Box("Cottage", c + new Vector3(0f, 1.75f, 0f), new Vector3(6f, 3.5f, 5f), wall, h);
        Make.Ramp("Roof", c + new Vector3(-3.3f, 3.45f, 0f), c + new Vector3(0f, 5.3f, 0f), 5.6f, 0.3f, Snow, h);
        Make.Ramp("Roof", c + new Vector3(3.3f, 3.45f, 0f), c + new Vector3(0f, 5.3f, 0f), 5.6f, 0.3f, Snow, h);
        Make.Box("Gable", c + new Vector3(0f, 3.5f, 0f), new Vector3(2.4f, 2.4f, 4.9f), wall, h, false, new Vector3(0f, 0f, 45f));
        Make.Box("Chimney", c + new Vector3(-side * 1.5f, 5f, 1f), new Vector3(0.8f, 2f, 0.8f), new Color(0.55f, 0.30f, 0.25f), h);
        Make.Box("Chimney Snow", c + new Vector3(-side * 1.5f, 6.03f, 1f), new Vector3(0.9f, 0.06f, 0.9f), Snow, h, false);

        // Door and glowing windows on the side facing the tree.
        float face = c.x + side * 3.02f;
        Make.Box("Door", new Vector3(face, 1.1f, c.z + 1.2f), new Vector3(0.05f, 2.2f, 1.1f), new Color(0.35f, 0.2f, 0.12f), h, false);
        Make.Ball("Wreath", new Vector3(face + side * 0.04f, 1.75f, c.z + 1.2f), new Vector3(0.1f, 0.45f, 0.45f), Pine, h);
        foreach (float z in new[] { -1.2f })
        {
            var win = Make.Box("Window", new Vector3(face, 1.9f, c.z + z), new Vector3(0.05f, 1f, 1.1f), WarmLight, h, false);
            win.GetComponent<Renderer>().sharedMaterial = Make.Glow(WarmLight, 1.2f);
        }
        Kit.PointLight(h, new Vector3(face + side * 1.2f, 2f, c.z), WarmLight, 6f, 1.2f, false);

        // Presents to climb onto the roof.
        float px = c.x + side * 4.2f;
        float pz = presentsNorthSide ? 1.6f : -1.6f;
        Present(h, new Vector3(px, 0f, c.z + pz), new Vector3(1.4f, 1.2f, 1.4f), Festive[0], Festive[1]);
        Present(h, new Vector3(px, 0f, c.z), new Vector3(1.4f, 2.4f, 1.4f), Festive[2], Festive[4]);
    }

    static void Present(Transform g, Vector3 bottom, Vector3 size, Color paper, Color ribbon)
    {
        Make.Box("Present", bottom + Vector3.up * (size.y * 0.5f), size, paper, g);
        Make.Box("Ribbon", bottom + Vector3.up * (size.y * 0.5f), new Vector3(size.x + 0.02f, size.y + 0.02f, 0.2f), ribbon, g, false);
        Make.Box("Ribbon", bottom + Vector3.up * (size.y * 0.5f), new Vector3(0.2f, size.y + 0.02f, size.z + 0.02f), ribbon, g, false);
        Make.Ball("Bow", bottom + Vector3.up * (size.y + 0.08f), new Vector3(0.5f, 0.18f, 0.3f), ribbon, g, 0.5f);
    }

    static void BuildSleigh(Transform g)
    {
        var sleigh = Make.Box("Flying Sleigh", Vector3.zero, new Vector3(2f, 0.4f, 2.4f), Red, g);
        var t = sleigh.transform;
        Make.Box("Sleigh Back", new Vector3(0f, 1.6f, -0.45f), new Vector3(1f, 2.2f, 0.1f), Red, t, false);
        foreach (float x in new[] { -0.45f, 0.45f })
            Make.Box("Runner", new Vector3(x, -0.7f, 0f), new Vector3(0.05f, 0.3f, 1.15f), Gold, t, false);
        var lamp = Make.Ball("Sleigh Lamp", new Vector3(0.45f, 1.2f, 0.45f), Vector3.one * 0.12f, WarmLight, t);
        lamp.GetComponent<Renderer>().sharedMaterial = Make.Glow(WarmLight, 2f);
        Kit.Mover(sleigh, new Vector3(-14f, 5.4f, -3.5f), new Vector3(-14f, 5.4f, 9.5f), 7f);
    }

    static void BuildPresentBouncer(Transform g, Vector3 at, float launch)
    {
        Make.Box("Giant Present", at + Vector3.up * 0.55f, new Vector3(2.2f, 1.1f, 2.2f), Festive[3], g);
        var lid = Make.Box("Springy Lid", at + Vector3.up * 1.25f, new Vector3(2.35f, 0.3f, 2.35f), Festive[3], g, false);
        Make.Box("Ribbon", at + Vector3.up * 0.7f, new Vector3(2.37f, 1.42f, 0.3f), Gold, g, false);
        Make.Box("Ribbon", at + Vector3.up * 0.7f, new Vector3(0.3f, 1.42f, 2.37f), Gold, g, false);
        Make.Ball("Bow", Vector3.up * 0.7f, new Vector3(0.45f, 1.4f, 0.3f), Gold, lid.transform, 0.5f);
        Kit.Bouncer(g, at + Vector3.up * 1.1f, 1.1f, 0.3f, launch, lid.transform);
    }

    static void BuildLampsAndPines(Transform g)
    {
        foreach (var p in new[] { new Vector3(-7f, 0f, -14f), new Vector3(7f, 0f, -14f), new Vector3(-8f, 0f, 2f), new Vector3(8f, 0f, 8f), new Vector3(-5f, 0f, 20f), new Vector3(5f, 0f, 20f) })
        {
            Make.Cyl("Lamp Post", p, 0.12f, 3.5f, Coal, g);
            var head = Make.Box("Lamp", p + Vector3.up * 3.65f, new Vector3(0.45f, 0.5f, 0.45f), WarmLight, g, false);
            head.GetComponent<Renderer>().sharedMaterial = Make.Glow(WarmLight, 1.8f);
            Kit.PointLight(g, p + Vector3.up * 3.3f, WarmLight, 8f, 1.4f, true);
        }

        var rng = new System.Random(21);
        for (int i = 0; i < 16; i++)
        {
            float a = i / 16f * Mathf.PI * 2f + (float)rng.NextDouble() * 0.2f;
            Vector3 p = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 22.5f;
            // Not inside a cottage.
            if (Mathf.Abs(Mathf.Abs(p.x) - 14f) < 4.5f && (Mathf.Abs(p.z + 8f) < 4f || Mathf.Abs(p.z - 14f) < 4f)) continue;
            float s = 0.8f + (float)rng.NextDouble() * 0.6f;
            Make.Cyl("Pine Trunk", p, 0.3f * s, 1f, new Color(0.35f, 0.22f, 0.14f), g);
            for (int k = 0; k < 4; k++)
                Make.Cyl("Pine", p + Vector3.up * (0.8f + k * 0.9f) * s, (1.6f - k * 0.35f) * s, 1f * s, k % 2 == 0 ? Pine : PineDark, g, false);
            Make.Cyl("Pine Snow", p + Vector3.up * (0.8f + 3 * 0.9f + 1f) * s, 0.4f * s, 0.15f, Snow, g, false);
        }
    }

    /// <summary>A big bell on a post. Jump into it and it plays Jingle Bells.</summary>
    static void BuildJingleBell(Transform g)
    {
        Vector3 at = new Vector3(4f, 0f, -20f);
        Make.Cyl("Bell Post", at, 0.15f, 3f, new Color(0.35f, 0.22f, 0.14f), g);
        Make.Box("Bell Arm", at + new Vector3(0.6f, 3f, 0f), new Vector3(1.3f, 0.15f, 0.15f), new Color(0.35f, 0.22f, 0.14f), g, false);
        var bell = Make.Ball("Jingle Bell", at + new Vector3(1.1f, 2.4f, 0f), new Vector3(1f, 1.1f, 1f), Gold, g, 0.9f);
        bell.GetComponent<Renderer>().sharedMaterial = Make.Glow(Gold, 0.4f, 0.9f);
        Make.Ball("Bow", at + new Vector3(1.1f, 2.95f, 0f), new Vector3(0.5f, 0.2f, 0.3f), Red, g);
        TouchSwitch.Create(g, "Bell Switch", at + new Vector3(1.1f, 2f, 0f), new Vector3(1.6f, 4f, 1.6f), () =>
        {
            Sfx.Play(Sfx.Tune("Jingle Bells", 0.16f, 659.25f, 659.25f, 659.25f, 659.25f, 659.25f, 659.25f, 659.25f, 783.99f, 523.25f, 587.33f, 659.25f), 0.45f);
            CandyPop.Spawn(at + new Vector3(1.1f, 3f, 0f), Gold, 16, 4f, 0.12f);
        }, bell.transform).cooldown = 2.5f;
    }

    static void BuildSnowmen(Transform root)
    {
        var g = Make.Group("Grumpy Snowmen", root);
        Snowman(g, new Vector3(-8f, 0f, -12f), new Vector3(8f, 0f, -12f), 9f);
        Snowman(g, new Vector3(-9f, 0f, 0f), new Vector3(-9f, 0f, 12f), 8f);
        Snowman(g, new Vector3(9f, 0f, 13f), new Vector3(9f, 0f, 1f), 8.5f);
    }

    static void Snowman(Transform g, Vector3 a, Vector3 b, float period)
    {
        var p = Patroller.Create(g, "Grumpy Snowman", a, b, period, 0.5f, 1.9f);
        p.popColor = Color.white;
        var art = p.art;
        Make.Ball("Snow Base", new Vector3(0f, 0.45f, 0f), Vector3.one * 0.9f, Snow, art);
        Make.Ball("Snow Middle", new Vector3(0f, 1.1f, 0f), Vector3.one * 0.65f, Snow, art);
        var head = Make.Group("Head", art);
        head.localPosition = new Vector3(0f, 1.6f, 0f);
        Make.Ball("Snow Head", Vector3.zero, Vector3.one * 0.45f, Snow, head);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Coal Eye", new Vector3(s * 0.08f, 0.05f, 0.19f), Vector3.one * 0.06f, Coal, head);
            // Cross eyebrows make him look grumpy.
            Make.Box("Grumpy Brow", new Vector3(s * 0.08f, 0.12f, 0.2f), new Vector3(0.11f, 0.025f, 0.02f), Coal, head, false, new Vector3(0f, 0f, s * -25f));
            Make.Box("Stick Arm", new Vector3(s * 0.5f, 1.2f, 0f), new Vector3(0.55f, 0.05f, 0.05f), new Color(0.35f, 0.22f, 0.14f), art, false, new Vector3(0f, 0f, s * 25f));
            Make.Ball("Button", new Vector3(0f, 0.95f + s * 0.12f, 0.31f), Vector3.one * 0.06f, Coal, art);
        }
        Make.Prim(PrimitiveType.Cube, "Carrot Nose", new Vector3(0f, 0f, 0.27f), new Vector3(0.06f, 0.06f, 0.18f), new Color(1f, 0.5f, 0.1f), head, false);
        Make.Box("Frown", new Vector3(0f, -0.1f, 0.2f), new Vector3(0.12f, 0.02f, 0.02f), Coal, head, false);
        Make.Box("Scarf", new Vector3(0f, 1.38f, 0f), new Vector3(0.5f, 0.1f, 0.5f), Red, art, false);
        Hats.Build(2, head, new Vector3(0f, 0.2f, 0f), 1.5f);
    }

    /// <summary>A big shaggy green yeti in a Santa hat, stomping back and forth in front of the tree.</summary>
    static void BuildYeti(Transform root)
    {
        var yeti = Patroller.Create(Make.Group("Yeti", root), "Green Yeti", new Vector3(-8f, 0f, -5f), new Vector3(8f, 0f, -5f), 12f, 0.9f, 2.7f);
        yeti.popColor = new Color(0.45f, 0.85f, 0.35f);
        yeti.waddle = 8f;
        yeti.sound = Sfx.Boo;
        var art = yeti.art;
        Color fur = new Color(0.35f, 0.70f, 0.30f);
        Color furDark = new Color(0.25f, 0.55f, 0.22f);
        Color face = new Color(0.70f, 0.90f, 0.60f);

        // A big shaggy body: lots of overlapping fur balls.
        Make.Ball("Body", new Vector3(0f, 1.25f, 0f), new Vector3(1.7f, 1.9f, 1.4f), fur, art);
        for (int i = 0; i < 10; i++)
        {
            float a = i / 10f * Mathf.PI * 2f;
            Make.Ball("Fur Tuft", new Vector3(Mathf.Cos(a) * 0.75f, 0.5f + (i % 3) * 0.55f, Mathf.Sin(a) * 0.6f), Vector3.one * 0.55f, i % 2 == 0 ? fur : furDark, art);
        }
        Make.Ball("Belly", new Vector3(0f, 1.1f, 0.5f), new Vector3(1f, 1.2f, 0.5f), face, art);

        var head = Make.Group("Head", art);
        head.localPosition = new Vector3(0f, 2.25f, 0.15f);
        Make.Ball("Head", Vector3.zero, new Vector3(1.1f, 0.95f, 1f), fur, head);
        Make.Ball("Face", new Vector3(0f, -0.05f, 0.35f), new Vector3(0.75f, 0.6f, 0.4f), face, head);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Eye", new Vector3(s * 0.17f, 0.08f, 0.52f), Vector3.one * 0.18f, Color.white, head);
            Make.Ball("Pupil", new Vector3(s * 0.15f, 0.07f, 0.6f), Vector3.one * 0.08f, Coal, head);
            Make.Box("Bushy Brow", new Vector3(s * 0.17f, 0.22f, 0.52f), new Vector3(0.24f, 0.06f, 0.06f), furDark, head, false, new Vector3(0f, 0f, s * -18f));
            Make.Prim(PrimitiveType.Cube, "Fang", new Vector3(s * 0.12f, -0.22f, 0.53f), new Vector3(0.07f, 0.12f, 0.05f), Color.white, head, false);
            Make.Ball("Horn", new Vector3(s * 0.45f, 0.35f, 0f), new Vector3(0.14f, 0.35f, 0.14f), new Color(0.95f, 0.92f, 0.82f), head);
            // Long arms and big feet.
            Make.Ball("Arm", new Vector3(s * 0.95f, 1.15f, 0.1f), new Vector3(0.45f, 1.2f, 0.45f), furDark, art);
            Make.Ball("Hand", new Vector3(s * 1.0f, 0.5f, 0.2f), new Vector3(0.45f, 0.35f, 0.45f), face, art);
            Make.Ball("Foot", new Vector3(s * 0.4f, 0.1f, 0.25f), new Vector3(0.6f, 0.25f, 0.8f), face, art);
        }
        Make.Box("Mouth", new Vector3(0f, -0.17f, 0.54f), new Vector3(0.35f, 0.05f, 0.03f), Coal, head, false);

        // A Santa hat, slightly squashed and flopping to one side.
        var hat = Make.Group("Santa Hat", head);
        hat.localPosition = new Vector3(0f, 0.38f, 0f);
        hat.localRotation = Quaternion.Euler(0f, 0f, -18f);
        Make.Cyl("Hat Trim", new Vector3(0f, -0.06f, 0f), 0.5f, 0.16f, Snow, hat, false);
        for (int i = 0; i < 5; i++)
            Make.Cyl("Hat", new Vector3(0.03f * i, 0.1f + i * 0.13f, 0f), 0.44f - i * 0.085f, 0.14f, Red, hat, false);
        Make.Ball("Pompom", new Vector3(0.17f, 0.82f, 0f), Vector3.one * 0.22f, Snow, hat);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Round the village square.
            new Vector3(0f, 0.7f, -6f), new Vector3(-6f, 0.7f, -18f), new Vector3(6f, 0.7f, -18f), new Vector3(-20f, 0.7f, 2f), new Vector3(20f, 0.7f, 2f),
            new Vector3(0f, 0.7f, 18f), new Vector3(-12f, 0.7f, 3f), new Vector3(12f, 0.7f, 3f),
            // Up the tree.
            new Vector3(4.6f, 2.1f, 6f), new Vector3(-3.8f, 3.6f, 6f), new Vector3(0f, 5.1f, 9f), new Vector3(2.2f, 7.6f, 6f),
            // On the presents and roofs.
            new Vector3(-9.8f, 3f, -8f), new Vector3(9.8f, 3f, -8f), new Vector3(-9.8f, 3f, 14f), new Vector3(9.8f, 3f, 14f),
            new Vector3(-14f, 5.9f, -8f), new Vector3(14f, 5.9f, -8f), new Vector3(-14f, 5.9f, 14f), new Vector3(14f, 5.9f, 14f),
            // On two of the chimneys.
            new Vector3(-15.5f, 6.6f, -7f), new Vector3(15.5f, 6.6f, 15f));
        Kit.Golden(w, TreeCenter + Vector3.up * 10.5f, new Vector3(-14f, 6.3f, 3f), new Vector3(8f, 5.6f, -3f));
    }
}
