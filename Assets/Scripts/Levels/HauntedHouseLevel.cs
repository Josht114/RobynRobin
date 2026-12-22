using UnityEngine;

/// <summary>
/// The haunted house: a moonlit hall with a broken floor over a dark pit, a grand staircase up to the balcony,
/// floating coffins and picture frames, wandering ghosts, and the nest on the chandelier.
/// </summary>
public static class HauntedHouseLevel
{
    static readonly Color Sky = new Color(0.06f, 0.05f, 0.12f);
    static readonly Color TileDark = new Color(0.16f, 0.12f, 0.20f);
    static readonly Color TileLight = new Color(0.32f, 0.27f, 0.38f);
    static readonly Color Wallpaper = new Color(0.24f, 0.18f, 0.28f);
    static readonly Color Panelling = new Color(0.20f, 0.13f, 0.10f);
    static readonly Color OldWood = new Color(0.33f, 0.22f, 0.16f);
    static readonly Color DarkWood = new Color(0.22f, 0.14f, 0.10f);
    static readonly Color Brass = new Color(0.72f, 0.58f, 0.30f);
    static readonly Color Iron = new Color(0.18f, 0.18f, 0.20f);
    static readonly Color Moonlight = new Color(0.62f, 0.72f, 1f);
    static readonly Color Flame = new Color(1f, 0.62f, 0.22f);
    static readonly Color Wax = new Color(0.95f, 0.92f, 0.82f);
    static readonly Color PumpkinOrange = new Color(1f, 0.50f, 0.10f);
    static readonly Color Cobweb = new Color(0.85f, 0.85f, 0.9f);

    // The pit where the floor has fallen through.
    const float PitMinX = 4f, PitMaxX = 12f, PitMinZ = -16f, PitMaxZ = -8f;

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(40f, 150f, 0f), new Color(0.55f, 0.6f, 0.95f), 0.45f,
            new Color(0.16f, 0.13f, 0.26f), new Color(0.12f, 0.10f, 0.18f), new Color(0.06f, 0.05f, 0.08f), Sky, 30f, 90f, 0.5f);

        BuildFloorAndPit(root);
        BuildWalls(root);
        BuildStairsAndBalcony(root);
        BuildFurniture(root);
        BuildClimbToChandelier(w);
        BuildPumpkins(root);
        BuildGhosts(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(4f, 0.1f, 0f);
    }

    static void BuildFloorAndPit(Transform root)
    {
        var g = Make.Group("Floor", root);
        for (int ix = 0; ix < 10; ix++)
            for (int iz = 0; iz < 10; iz++)
            {
                float x0 = -20f + ix * 4f, z0 = -20f + iz * 4f;
                if (x0 >= PitMinX && x0 < PitMaxX && z0 >= PitMinZ && z0 < PitMaxZ) continue;
                Make.Box("Tile", new Vector3(x0 + 2f, -0.5f, z0 + 2f), new Vector3(4f, 1f, 4f), (ix + iz) % 2 == 0 ? TileDark : TileLight, g);
            }

        // A faint glow far down in the pit. Fall in and you pop back where you last stood.
        var glow = Make.Box("Pit Glow", new Vector3(8f, -9f, -12f), new Vector3(8f, 0.5f, 8f), new Color(0.35f, 0.1f, 0.5f), g, false);
        glow.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.35f, 0.1f, 0.5f), 0.8f);
        foreach (float x in new[] { PitMinX, PitMaxX })
            Make.Box("Broken Edge", new Vector3(x, -0.6f, -12f), new Vector3(0.3f, 1.2f, 8f), OldWood, g, false, new Vector3(0f, 0f, x < 8f ? 8f : -8f));

        // Floorboards left hanging over the pit; the middle one drifts back and forth.
        Make.Box("Floorboard", new Vector3(5.3f, -0.125f, -12f), new Vector3(1.4f, 0.25f, 1.4f), OldWood, g);
        Make.Box("Floorboard", new Vector3(10.5f, -0.125f, -12f), new Vector3(1.4f, 0.25f, 1.4f), OldWood, g);
        var drifting = Make.Box("Drifting Floorboard", Vector3.zero, new Vector3(1.4f, 0.25f, 1.4f), OldWood, g);
        Kit.Mover(drifting, new Vector3(7.9f, -0.125f, -14.5f), new Vector3(7.9f, -0.125f, -9.5f), 5f);
    }

    static void BuildWalls(Transform root)
    {
        Kit.Room(root, new Vector2(-20f, -20f), new Vector2(20f, 20f), 12f, 1f, Wallpaper);
        var g = Make.Group("Wall Details", root);

        // Wood panelling round the bottom of the walls.
        Make.Box("Panelling", new Vector3(0f, 0.75f, 19.95f), new Vector3(40f, 1.5f, 0.1f), Panelling, g, false);
        Make.Box("Panelling", new Vector3(0f, 0.75f, -19.95f), new Vector3(40f, 1.5f, 0.1f), Panelling, g, false);
        Make.Box("Panelling", new Vector3(19.95f, 0.75f, 0f), new Vector3(0.1f, 1.5f, 40f), Panelling, g, false);
        Make.Box("Panelling", new Vector3(-19.95f, 0.75f, 0f), new Vector3(0.1f, 1.5f, 40f), Panelling, g, false);

        // Tall moonlit windows.
        foreach (float z in new[] { -12f, -2f, 8f })
            foreach (int side in new[] { -1, 1 })
            {
                float x = side * 19.9f;
                var pane = Make.Box("Window", new Vector3(x, 6f, z), new Vector3(0.1f, 5f, 2.2f), Moonlight, g, false);
                pane.GetComponent<Renderer>().sharedMaterial = Make.Glow(Moonlight, 0.6f);
                Make.Box("Window Bar", new Vector3(x - side * 0.03f, 6f, z), new Vector3(0.1f, 5f, 0.12f), Iron, g, false);
                Make.Box("Window Bar", new Vector3(x - side * 0.03f, 6.5f, z), new Vector3(0.1f, 0.12f, 2.2f), Iron, g, false);
                Make.Box("Sill", new Vector3(x - side * 0.15f, 3.45f, z), new Vector3(0.4f, 0.12f, 2.6f), DarkWood, g, false);
            }

        // Spooky portraits on the back wall, above the balcony.
        Color[] faces = { new Color(0.5f, 0.35f, 0.3f), new Color(0.3f, 0.4f, 0.35f), new Color(0.45f, 0.3f, 0.45f) };
        for (int i = 0; i < 3; i++)
        {
            float x = -10f + i * 10f;
            Make.Box("Portrait Frame", new Vector3(x, 8f, 19.9f), new Vector3(2.4f, 3f, 0.15f), Brass, g, false);
            Make.Box("Portrait", new Vector3(x, 8f, 19.8f), new Vector3(2f, 2.6f, 0.1f), faces[i], g, false);
            Make.Ball("Painted Face", new Vector3(x, 8.4f, 19.74f), new Vector3(0.9f, 1.1f, 0.05f), new Color(0.85f, 0.75f, 0.65f), g);
            for (int e = -1; e <= 1; e += 2)
            {
                var eye = Make.Ball("Glowing Eye", new Vector3(x + e * 0.2f, 8.55f, 19.7f), new Vector3(0.12f, 0.08f, 0.04f), new Color(1f, 0.9f, 0.3f), g);
                eye.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.9f, 0.3f), 1.5f);
            }
        }

        // Cobwebs in the corners.
        foreach (var corner in new[] { new Vector3(-19.4f, 11f, -19.4f), new Vector3(19.4f, 11f, -19.4f), new Vector3(-19.4f, 11f, 19.4f), new Vector3(19.4f, 11f, 19.4f) })
            for (int i = 0; i < 4; i++)
                Make.Box("Cobweb", corner + Vector3.down * i * 0.35f, new Vector3(2.4f - i * 0.5f, 0.03f, 0.03f), Cobweb, g, false,
                    new Vector3(0f, corner.x * corner.z > 0f ? -45f : 45f, 0f));
    }

    static void BuildStairsAndBalcony(Transform root)
    {
        var g = Make.Group("Staircase", root);
        // Steps you can see; you walk up a smooth hidden ramp underneath.
        for (int i = 0; i < 10; i++)
        {
            float h = (i + 1) * 0.5f;
            Make.Box("Step", new Vector3(-14f, h * 0.5f, -7.5f + i), new Vector3(3f, h, 1f), i % 2 == 0 ? OldWood : DarkWood, g, false);
            Make.Box("Carpet", new Vector3(-14f, h + 0.01f, -7.5f + i), new Vector3(1.6f, 0.02f, 1f), new Color(0.55f, 0.1f, 0.15f), g, false);
        }
        Make.Ramp("Stair Ramp", new Vector3(-14f, 0.25f, -8f), new Vector3(-14f, 5.25f, 2f), 3f, 0.4f, OldWood, g, false);
        for (int i = 0; i <= 10; i++)
            Make.Cyl("Banister Post", new Vector3(-12.4f, i * 0.5f, -8f + i), 0.06f, 1f, DarkWood, g, false);
        Make.Ramp("Handrail", new Vector3(-12.4f, 1f, -8f), new Vector3(-12.4f, 6f, 2f), 0.12f, 0.1f, DarkWood, g).GetComponent<Collider>().enabled = false;

        // Landing at the top of the stairs, leading round to the balcony.
        Make.Box("Landing", new Vector3(-14f, 2.5f, 8f), new Vector3(4f, 5f, 12f), DarkWood, g);
        Make.Box("Landing Carpet", new Vector3(-14f, 5.01f, 8f), new Vector3(1.6f, 0.02f, 12f), new Color(0.55f, 0.1f, 0.15f), g, false);

        var b = Make.Group("Balcony", root);
        Make.Box("Balcony", new Vector3(0f, 4.75f, 17f), new Vector3(40f, 0.5f, 6f), OldWood, b);
        foreach (float x in new[] { -8f, 0f, 8f, 16f })
            Make.Cyl("Pillar", new Vector3(x, 0f, 14.4f), 0.4f, 4.5f, DarkWood, b);
        for (float x = -11.5f; x <= 19.5f; x += 1f)
            Make.Cyl("Rail Post", new Vector3(x, 5f, 14.15f), 0.05f, 0.9f, DarkWood, b, false);
        Make.Box("Rail", new Vector3(4f, 5.9f, 14.15f), new Vector3(31f, 0.1f, 0.1f), DarkWood, b, false);
    }

    static void BuildFurniture(Transform root)
    {
        var g = Make.Group("Furniture", root);

        // Long dining table with a candelabra.
        Make.Box("Table Top", new Vector3(6f, 1.3f, 4f), new Vector3(8f, 0.2f, 3f), DarkWood, g);
        foreach (float x in new[] { 2.4f, 9.6f })
            foreach (float z in new[] { 2.8f, 5.2f })
                Make.Box("Table Leg", new Vector3(x, 0.6f, z), new Vector3(0.25f, 1.2f, 0.25f), DarkWood, g);
        Make.Box("Tablecloth", new Vector3(6f, 1.41f, 4f), new Vector3(7f, 0.02f, 1.2f), new Color(0.45f, 0.08f, 0.12f), g, false);
        Candelabra(g, new Vector3(6f, 1.4f, 4f), 0.5f);

        // A dusty piano you can hop on.
        Make.Box("Piano", new Vector3(15f, 0.8f, 6f), new Vector3(4f, 1.6f, 2.5f), new Color(0.08f, 0.07f, 0.09f), g);
        var keys = Make.Box("Keys", new Vector3(15f, 1.1f, 4.65f), new Vector3(3.6f, 0.1f, 0.3f), Wax, g, false);
        TouchSwitch.Create(g, "Piano Lid", new Vector3(15f, 1.9f, 6f), new Vector3(4f, 0.6f, 2.5f), () =>
        {
            Sfx.Play(Sfx.Tune("Spooky Chord", 0.14f, 220f, 261.63f, 311.13f, 369.99f, 440f), 0.5f);
            CandyPop.Spawn(new Vector3(15f, 2.4f, 6f), new Color(0.7f, 0.5f, 1f), 12, 3f, 0.1f);
        }, keys.transform).cooldown = 1.2f;

        // Grandfather clock and armchairs.
        Make.Box("Grandfather Clock", new Vector3(-18.6f, 3f, -2f), new Vector3(1.4f, 6f, 1.2f), DarkWood, g);
        var face = Make.Prim(PrimitiveType.Cylinder, "Clock Face", new Vector3(-17.88f, 4.8f, -2f), new Vector3(0.9f, 0.02f, 0.9f), Wax, g, false, new Vector3(0f, 0f, 90f));
        face.GetComponent<Renderer>().sharedMaterial = Make.Glow(Wax, 0.25f);
        foreach (var p in new[] { new Vector3(-6f, 0f, 2f), new Vector3(-2f, 0f, 2f) })
        {
            Make.Box("Armchair Seat", p + new Vector3(0f, 0.5f, 0f), new Vector3(2f, 1f, 2f), new Color(0.35f, 0.12f, 0.18f), g);
            Make.Box("Armchair Back", p + new Vector3(0f, 1.5f, 0.85f), new Vector3(2f, 2f, 0.3f), new Color(0.35f, 0.12f, 0.18f), g);
        }
        Make.Cyl("Rug", new Vector3(-4f, 0.005f, -1f), 4f, 0.02f, new Color(0.3f, 0.1f, 0.15f), g, false);

        // Candelabras round the room.
        foreach (var p in new[] { new Vector3(-18f, 0f, -18f), new Vector3(18f, 0f, -18f), new Vector3(18f, 0f, 12f), new Vector3(-9f, 0f, 12f) })
            Candelabra(g, p, 1.6f);

        // A bubbling cauldron.
        Make.Cyl("Cauldron", new Vector3(-12f, 0f, -16f), 1.1f, 1.2f, Iron, g);
        var brew = Make.Cyl("Brew", new Vector3(-12f, 1.2f, -16f), 0.95f, 0.02f, new Color(0.3f, 1f, 0.4f), g, false);
        brew.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.3f, 1f, 0.4f), 1f);
        Kit.PointLight(g, new Vector3(-12f, 2f, -16f), new Color(0.4f, 1f, 0.5f), 6f, 1.2f, true);
    }

    static void Candelabra(Transform g, Vector3 at, float standHeight)
    {
        Make.Cyl("Candelabra Stand", at, 0.12f, standHeight, Iron, g, false);
        Make.Box("Candelabra Arm", at + Vector3.up * standHeight, new Vector3(1.0f, 0.06f, 0.06f), Iron, g, false);
        foreach (float x in new[] { -0.45f, 0f, 0.45f })
        {
            Vector3 c = at + new Vector3(x, standHeight + 0.03f, 0f);
            Make.Cyl("Candle", c, 0.06f, 0.3f, Wax, g, false);
            var flame = Make.Ball("Flame", c + Vector3.up * 0.38f, new Vector3(0.09f, 0.16f, 0.09f), Flame, g);
            flame.GetComponent<Renderer>().sharedMaterial = Make.Glow(Flame, 2f);
            flame.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        Kit.PointLight(g, at + Vector3.up * (standHeight + 0.6f), Flame, 7f, 1.3f, true);
    }

    static void BuildClimbToChandelier(LevelWorld w)
    {
        var g = Make.Group("Floating Things", w.root);

        // A coffin that floats up and down beside the balcony.
        var coffin = Make.Box("Floating Coffin", Vector3.zero, new Vector3(2f, 0.3f, 2f), DarkWood, g);
        Make.Box("Coffin Lid", new Vector3(0f, 0.7f, 0f), new Vector3(0.7f, 0.4f, 0.85f), OldWood, coffin.transform, false);
        Make.Box("Coffin Cross", new Vector3(0f, 1.0f, 0f), new Vector3(0.12f, 0.1f, 0.5f), Brass, coffin.transform, false);
        Kit.Mover(coffin, new Vector3(-6f, 5.0f, 12.8f), new Vector3(-6f, 7.2f, 12.8f), 6f);

        // Picture frames hanging in mid-air.
        Make.Box("Floating Frame", new Vector3(-3.5f, 7.85f, 10.6f), new Vector3(2f, 0.3f, 1.6f), Brass, g);
        Make.Box("Floating Frame", new Vector3(-1.6f, 8.55f, 7.8f), new Vector3(1.6f, 0.3f, 1.6f), Brass, g);
        // A candle shelf off the balcony, for the brave.
        Make.Box("Candle Shelf", new Vector3(14f, 6.85f, 11.5f), new Vector3(2f, 0.3f, 2f), DarkWood, g);

        // The chandelier, with the nest in it.
        var c = new Vector3(0f, 8.7f, 4.5f);
        Make.Cyl("Chandelier", c, 2.2f, 0.6f, Brass, g);
        for (int i = 0; i < 8; i++)
        {
            float a = i / 8f * Mathf.PI * 2f;
            Vector3 rim = c + new Vector3(Mathf.Cos(a) * 2.05f, 0.6f, Mathf.Sin(a) * 2.05f);
            Make.Cyl("Candle", rim, 0.07f, 0.35f, Wax, g, false);
            var flame = Make.Ball("Flame", rim + Vector3.up * 0.45f, new Vector3(0.1f, 0.18f, 0.1f), Flame, g);
            flame.GetComponent<Renderer>().sharedMaterial = Make.Glow(Flame, 2f);
            if (i % 2 == 0) Make.Cyl("Chain", rim + Vector3.up * 0.6f, 0.03f, 6f, Iron, g, false);
        }
        Make.Ball("Crystal", c + Vector3.down * 0.4f, new Vector3(0.6f, 0.8f, 0.6f), new Color(0.8f, 0.9f, 1f), g, 0.95f);
        Kit.PointLight(g, c + Vector3.up * 1.5f, Flame, 14f, 1.6f, true);

        Kit.Nest(w, new Vector3(0f, 9.8f, 4.5f), 180f);
    }

    static void BuildPumpkins(Transform root)
    {
        var g = Make.Group("Pumpkins", root);
        Pumpkin(g, new Vector3(6f, 0f, 11.5f), 15f);   // up to the balcony
        Pumpkin(g, new Vector3(-6f, 0f, -14f), 16.5f); // up to a golden sweet
        foreach (var p in new[] { new Vector3(-16f, 0f, 16f), new Vector3(17f, 0f, -8f) })
        {
            var small = Make.Ball("Little Pumpkin", p + Vector3.up * 0.35f, new Vector3(0.9f, 0.7f, 0.9f), PumpkinOrange, g);
            Make.Cyl("Stalk", p + Vector3.up * 0.65f, 0.06f, 0.2f, new Color(0.3f, 0.4f, 0.15f), g, false);
        }
    }

    static void Pumpkin(Transform g, Vector3 at, float launch)
    {
        var body = Make.Ball("Bouncy Pumpkin", at + Vector3.up * 0.65f, new Vector3(2.4f, 1.3f, 2.4f), PumpkinOrange, g, 0.3f);
        Make.Cyl("Stalk", at + Vector3.up * 1.25f, 0.12f, 0.35f, new Color(0.3f, 0.4f, 0.15f), g, false);
        // Jack-o'-lantern face, glowing from inside.
        Color glow = new Color(1f, 0.85f, 0.3f);
        foreach (var f in new[] { new Vector3(-0.35f, 0.85f, 1.15f), new Vector3(0.35f, 0.85f, 1.15f), new Vector3(0f, 0.45f, 1.18f) })
        {
            var hole = Make.Box("Face", at + f, f.y < 0.6f ? new Vector3(0.7f, 0.18f, 0.05f) : new Vector3(0.22f, 0.22f, 0.05f), glow, g, false);
            hole.GetComponent<Renderer>().sharedMaterial = Make.Glow(glow, 1.5f);
        }
        Kit.Bouncer(g, at + Vector3.up * 0.9f, 1.0f, 0.3f, launch, body.transform);
    }

    static void BuildGhosts(Transform root)
    {
        var g = Make.Group("Ghosts", root);
        Ghost.Create(g, new Vector3(-8f, 0.1f, -4f), new Vector3(2f, 0.1f, -4f), 7f);
        Ghost.Create(g, new Vector3(2f, 0.1f, -17f), new Vector3(2f, 0.1f, -7f), 6f);
        Ghost.Create(g, new Vector3(-14f, 5.1f, 17f), new Vector3(14f, 5.1f, 17f), 12f);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Round the hall.
            new Vector3(-10f, 0.7f, -16f), new Vector3(-2f, 0.7f, -8f), new Vector3(-10f, 0.7f, 0f), new Vector3(14f, 0.7f, -16f), new Vector3(16f, 0.7f, -4f),
            // Piano and dining table.
            new Vector3(15f, 2.2f, 6f), new Vector3(3.5f, 2f, 4f), new Vector3(8.5f, 2f, 4f),
            // Over the broken floor.
            new Vector3(5.3f, 0.7f, -12f), new Vector3(7.9f, 1.4f, -12f), new Vector3(10.5f, 0.7f, -12f),
            // Up the stairs.
            new Vector3(-14f, 2.35f, -5f), new Vector3(-14f, 4.85f, 0f), new Vector3(-14f, 5.6f, 8f),
            // Along the balcony.
            new Vector3(-8f, 5.7f, 17f), new Vector3(0f, 5.7f, 17f), new Vector3(8f, 5.7f, 17f),
            // Floating coffin and frames.
            new Vector3(-6f, 6.6f, 12.8f), new Vector3(-3.5f, 8.6f, 10.6f), new Vector3(-1.6f, 9.3f, 7.8f));
        Kit.Golden(w, new Vector3(17f, 5.8f, 18f), new Vector3(-6f, 6.3f, -14f), new Vector3(14f, 7.6f, 11.5f));
    }
}
