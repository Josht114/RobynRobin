using UnityEngine;

/// <summary>
/// Swimming Pool: an indoor pool hall. Splash through the water, ride the floating rings, bounce off the
/// diving board, dodge the snappy crab, and climb the stands to the nest on top of the waterslide tower.
/// </summary>
public static class PoolLevel
{
    static readonly Color Sky = new Color(0.85f, 0.93f, 0.98f);
    static readonly Color Tile = new Color(0.90f, 0.95f, 0.97f);
    static readonly Color TileBlue = new Color(0.45f, 0.75f, 0.90f);
    static readonly Color Water = new Color(0.25f, 0.75f, 0.90f);
    static readonly Color Wall = new Color(0.80f, 0.92f, 0.95f);
    static readonly Color Yellow = new Color(1f, 0.82f, 0.22f);
    static readonly Color Red = new Color(0.92f, 0.28f, 0.28f);
    static readonly Color Orange = new Color(1f, 0.55f, 0.20f);
    static readonly Color Steel = new Color(0.80f, 0.82f, 0.85f);

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(60f, -30f, 0f), new Color(1f, 0.98f, 0.95f), 1.0f,
            new Color(0.75f, 0.88f, 0.95f), new Color(0.65f, 0.78f, 0.82f), new Color(0.45f, 0.55f, 0.6f), Sky, 50f, 140f, 0.5f);

        BuildHallAndPool(root);
        BuildStandsAndSlide(w);
        BuildDiving(root);
        BuildPoolside(root);
        BuildFountain(w);
        BuildCrab(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(0f, 0.1f, 12f);
    }

    static void BuildHallAndPool(Transform root)
    {
        var g = Make.Group("Pool Hall", root);
        // Floor all round the pool (the pool is x -12..8, z -8..6).
        Make.Box("Floor", new Vector3(0f, -0.5f, -11.5f), new Vector3(40f, 1f, 7f), Tile, g);
        Make.Box("Floor", new Vector3(0f, -0.5f, 10.5f), new Vector3(40f, 1f, 9f), Tile, g);
        Make.Box("Floor", new Vector3(-16f, -0.5f, -1f), new Vector3(8f, 1f, 14f), Tile, g);
        Make.Box("Floor", new Vector3(14f, -0.5f, -1f), new Vector3(12f, 1f, 14f), Tile, g);
        Make.Box("Pool Bottom", new Vector3(-2f, -1.1f, -1f), new Vector3(20f, 1f, 14f), TileBlue, g);
        var water = Make.Box("Water", new Vector3(-2f, -0.17f, -1f), new Vector3(20f, 0.04f, 14f), Water, g, false);
        water.GetComponent<Renderer>().sharedMaterial = Make.Glow(Water, 0.2f, 0.95f);
        water.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        Kit.SlowZone(g, new Vector3(-2f, -0.4f, -1f), new Vector3(20f, 0.5f, 14f), new Color(0.6f, 0.9f, 1f));

        // Lane ropes and a tiled edge.
        foreach (float z in new[] { -4.5f, 2.5f })
            for (float x = -11.6f; x < 7.8f; x += 0.5f)
                Make.Ball("Lane Float", new Vector3(x, -0.12f, z), new Vector3(0.45f, 0.18f, 0.18f), ((int)(x * 2f) % 2 == 0) ? Red : Color.white, g);
        Make.Box("Pool Edge", new Vector3(-2f, 0.01f, -8.2f), new Vector3(20.8f, 0.02f, 0.4f), Color.white, g, false);
        Make.Box("Pool Edge", new Vector3(-2f, 0.01f, 6.2f), new Vector3(20.8f, 0.02f, 0.4f), Color.white, g, false);
        Make.Box("Pool Edge", new Vector3(-12.2f, 0.01f, -1f), new Vector3(0.4f, 0.02f, 14f), Color.white, g, false);
        Make.Box("Pool Edge", new Vector3(8.2f, 0.01f, -1f), new Vector3(0.4f, 0.02f, 14f), Color.white, g, false);
        foreach (float x in new[] { -0.5f, 0.5f })
            Make.Box("Ladder Rail", new Vector3(2f + x, 0.3f, 6.1f), new Vector3(0.08f, 1.4f, 0.08f), Steel, g, false);

        Kit.Room(root, new Vector2(-20f, -15f), new Vector2(20f, 15f), 12f, 1f, Wall);
        for (int i = 0; i < 4; i++)
        {
            var pane = Make.Box("Window", new Vector3(-15f + i * 10f, 7f, -14.95f), new Vector3(7f, 5f, 0.1f), new Color(0.8f, 0.93f, 1f), g, false);
            pane.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.8f, 0.93f, 1f), 0.6f);
        }
        Make.Box("Wall Stripe", new Vector3(0f, 1.5f, 14.95f), new Vector3(40f, 0.6f, 0.1f), TileBlue, g, false);
        Make.Box("Scoreboard", new Vector3(0f, 8f, 14.9f), new Vector3(6f, 2.5f, 0.2f), new Color(0.1f, 0.12f, 0.15f), g, false);
        var digits = Make.Box("Scoreboard Lights", new Vector3(0f, 8f, 14.78f), new Vector3(4.6f, 1.2f, 0.05f), Orange, g, false);
        digits.GetComponent<Renderer>().sharedMaterial = Make.Glow(Orange, 1.5f);
    }

    static void BuildStandsAndSlide(LevelWorld w)
    {
        var g = Make.Group("Stands and Slide", w.root);
        // Six rows of seats stepping up along the west wall.
        Color[] seats = { Red, Yellow, TileBlue };
        for (int k = 1; k <= 6; k++)
        {
            float x = -20f + 0.9f * (6 - k) + 0.45f;
            Make.Box("Stand", new Vector3(x, k * 0.5f, -9f), new Vector3(0.9f, k * 1f, 12f), Steel, g);
            for (float z = -14.4f; z < -3.4f; z += 1.1f)
                Make.Box("Seat", new Vector3(x, k + 0.08f, z), new Vector3(0.6f, 0.16f, 0.7f), seats[k % seats.Length], g, false);
        }

        // The waterslide tower, with the nest on top.
        Make.Box("Slide Tower", new Vector3(-18f, 3.75f, 0f), new Vector3(4f, 7.5f, 4f), Orange, g);
        for (int i = 0; i < 3; i++)
            Make.Box("Tower Stripe", new Vector3(-18f, 1.5f + i * 2.2f, 0f), new Vector3(4.05f, 0.4f, 4.05f), Color.white, g, false);
        Make.Ramp("Waterslide", new Vector3(-6.7f, -0.3f, 0f), new Vector3(-16f, 7.5f, 0f), 1.6f, 0.3f, Yellow, g);
        foreach (float z in new[] { -0.85f, 0.85f })
            Make.Ramp("Slide Side", new Vector3(-6.7f, 0.05f, z), new Vector3(-16f, 7.85f, z), 0.12f, 0.4f, TileBlue, g).GetComponent<Collider>().enabled = false;
        Kit.Nest(w, new Vector3(-18f, 8.1f, 0f), 90f);
    }

    static void BuildDiving(Transform root)
    {
        var g = Make.Group("Diving", root);
        Make.Box("Diving Deck", new Vector3(11f, 3.85f, 0f), new Vector3(3f, 0.3f, 3f), TileBlue, g);
        foreach (float x in new[] { 9.7f, 12.3f })
            foreach (float z in new[] { -1.3f, 1.3f })
                Make.Box("Deck Leg", new Vector3(x, 1.85f, z), new Vector3(0.25f, 3.7f, 0.25f), Steel, g);
        float[] tops = { 3.2f, 2.4f, 1.6f, 0.8f };
        for (int i = 0; i < tops.Length; i++)
            Make.Box("Step", new Vector3(11f, tops[i] * 0.5f, 2.5f + i), new Vector3(2f, tops[i], 1f), Steel, g);
        Make.Box("High Board", new Vector3(12.2f, 6.45f, 0f), new Vector3(1.2f, 0.3f, 1.2f), TileBlue, g);
        Make.Box("High Board Pole", new Vector3(12.2f, 5.1f, 0f), new Vector3(0.2f, 2.4f, 0.2f), Steel, g, false);

        var board = Make.Box("Diving Board", new Vector3(7.75f, 3.95f, 0f), new Vector3(3.5f, 0.15f, 0.9f), Color.white, g);
        Kit.Bouncer(g, new Vector3(6.5f, 4.025f, 0f), 0.45f, 0.12f, 15f, board.transform);
    }

    static void BuildPoolside(Transform root)
    {
        var g = Make.Group("Poolside", root);

        // Floating rings to ride across the water, and a lilo.
        foreach (var (a, b, c) in new[] { (new Vector3(-2f, -0.2f, -6f), new Vector3(-2f, -0.2f, 4f), Red), (new Vector3(4f, -0.2f, 4f), new Vector3(4f, -0.2f, -6f), Yellow) })
        {
            var ring = Make.Cyl("Swim Ring", Vector3.zero, 1f, 0.3f, c, g, true, 0.6f);
            Make.Prim(PrimitiveType.Cylinder, "Ring Hole", new Vector3(0f, 1f, 0f), new Vector3(0.45f, 0.05f, 0.45f), Water, ring.transform, false);
            Kit.Mover(ring, a, b, 9f);
        }
        Make.Box("Lilo", new Vector3(-9f, -0.25f, -5f), new Vector3(1.4f, 0.3f, 3f), new Color(1f, 0.55f, 0.75f), g);

        // Lifeguard chair.
        foreach (float x in new[] { 1.5f, 2.5f })
            foreach (float z in new[] { 7f, 8f })
                Make.Box("Chair Leg", new Vector3(x, 1.4f, z), new Vector3(0.12f, 2.8f, 0.12f), Color.white, g);
        Make.Box("Lifeguard Seat", new Vector3(2f, 2.9f, 7.5f), new Vector3(1.2f, 0.2f, 1.2f), Red, g);
        Make.Cyl("Umbrella Pole", new Vector3(2f, 3f, 8f), 0.05f, 2.2f, Color.white, g, false);
        Make.Cyl("Umbrella", new Vector3(2f, 5.1f, 8f), 1.3f, 0.15f, Yellow, g, false);

        // Sun loungers and towels.
        foreach (float z in new[] { -5f, -1f, 3f })
        {
            Make.Box("Sun Lounger", new Vector3(17f, 0.3f, z), new Vector3(1.2f, 0.6f, 3f), Color.white, g);
            Make.Box("Towel", new Vector3(17f, 0.61f, z), new Vector3(1f, 0.02f, 2f), z < 0 ? TileBlue : Red, g, false);
        }

        // Beach balls drifting about.
        for (int i = 0; i < 4; i++)
        {
            var ball = Make.Ball("Beach Ball", new Vector3(-8f + i * 5f, 0.3f, -2f + (i % 2) * 4f), Vector3.one * 0.7f, i % 2 == 0 ? Red : Yellow, g, 0.6f);
            Make.Prim(PrimitiveType.Sphere, "Stripe", Vector3.zero, new Vector3(1.01f, 0.35f, 1.01f), Color.white, ball.transform, false);
            var h = ball.AddComponent<Hover>();
            h.radius = 1.2f;
            h.speed = 0.3f;
        }
        foreach (var p in new[] { new Vector3(-18f, 0f, 13f), new Vector3(18f, 0f, 13f), new Vector3(18f, 0f, -13f) })
        {
            Make.Cyl("Plant Pot", p, 0.6f, 1f, Orange, g);
            Make.Ball("Plant", p + Vector3.up * 1.8f, new Vector3(1.4f, 1.8f, 1.4f), new Color(0.3f, 0.65f, 0.3f), g);
        }
    }

    /// <summary>A big button by the pool turns on a fountain in the water. Ride it up to the sweets above.</summary>
    static void BuildFountain(LevelWorld w)
    {
        var g = Make.Group("Pool Fountain", w.root);
        Make.Cyl("Fountain Nozzle", new Vector3(1.5f, -0.6f, -6f), 0.3f, 0.4f, Steel, g, false);
        var jet = WaterJet.Create(g, new Vector3(1.5f, -0.2f, -6f), 7.5f, 8.5f, new Color(0.6f, 0.9f, 1f));
        Make.Cyl("Button Base", new Vector3(1.5f, 0f, -10f), 0.7f, 0.2f, Steel, g);
        var button = Make.Cyl("Big Button", new Vector3(1.5f, 0.2f, -10f), 0.5f, 0.25f, Red, g, false, 0.6f);
        TouchSwitch.Create(g, "Fountain Button", new Vector3(1.5f, 0.6f, -10f), new Vector3(1.4f, 1.2f, 1.4f), () => jet.TurnOn(12f), button.transform);
        Kit.Sweets(w, new Vector3(1.5f, 4f, -6f), new Vector3(1.5f, 7.6f, -6f));
    }

    static void BuildCrab(Transform root)
    {
        var crab = Patroller.Create(Make.Group("Crab", root), "Snappy Crab", new Vector3(-10f, 0f, 9f), new Vector3(8f, 0f, 9f), 10f, 0.55f, 0.9f);
        crab.popColor = Red;
        crab.waddle = 10f;
        var art = crab.art;
        art.localRotation = Quaternion.identity;
        Make.Ball("Shell", new Vector3(0f, 0.4f, 0f), new Vector3(1f, 0.5f, 0.8f), Red, art);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Claw", new Vector3(s * 0.55f, 0.5f, 0.4f), new Vector3(0.35f, 0.25f, 0.3f), Red, art);
            Make.Cyl("Eye Stalk", new Vector3(s * 0.15f, 0.55f, 0.25f), 0.03f, 0.3f, Red, art, false);
            Make.Ball("Eye", new Vector3(s * 0.15f, 0.9f, 0.25f), Vector3.one * 0.12f, Color.white, art);
            Make.Ball("Pupil", new Vector3(s * 0.15f, 0.9f, 0.31f), Vector3.one * 0.05f, Color.black, art);
            for (int leg = 0; leg < 3; leg++)
                Make.Box("Leg", new Vector3(s * 0.55f, 0.15f, -0.2f + leg * 0.2f), new Vector3(0.4f, 0.06f, 0.06f), Red, art, false, new Vector3(0f, 0f, s * -30f));
        }
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Poolside.
            new Vector3(-14f, 0.7f, 4f), new Vector3(16f, 0.7f, -12f), new Vector3(0f, 0.7f, 11f), new Vector3(14f, 0.7f, 10f), new Vector3(-16f, 0.7f, 12f),
            // Up the stands.
            new Vector3(-15.95f, 2.6f, -9f), new Vector3(-17.75f, 4.6f, -6f), new Vector3(-19.55f, 6.6f, -4f),
            // In the pool.
            new Vector3(-9f, 0.5f, -5f), new Vector3(-2f, 0.6f, -1f), new Vector3(4f, 0.6f, -1f), new Vector3(2f, 0f, 3f), new Vector3(-6f, 0f, -6f),
            // Diving steps, deck and board.
            new Vector3(11f, 1.4f, 5.5f), new Vector3(11f, 3f, 3.5f), new Vector3(11f, 4.6f, 0f), new Vector3(8.2f, 4.6f, 0f),
            // Lifeguard chair, waterslide and loungers.
            new Vector3(2f, 3.6f, 7.5f), new Vector3(-10f, 3.1f, 0f), new Vector3(-13f, 5.6f, 0f), new Vector3(17f, 1.2f, -5f), new Vector3(17f, 1.2f, 3f));
        Kit.Golden(w, new Vector3(6.5f, 8.3f, 0f), new Vector3(12.2f, 7.2f, 0f), new Vector3(-18f, 10.2f, 0f));
    }
}
