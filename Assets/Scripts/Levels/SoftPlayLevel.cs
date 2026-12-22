using UnityEngine;

/// <summary>
/// Soft play: a bright play centre with a ball pit, foam blocks, rope bridges between padded towers, a slide,
/// trampolines and a lift, with the nest on top of the tallest tower.
/// </summary>
public static class SoftPlayLevel
{
    static readonly Color Sky = new Color(0.78f, 0.90f, 1f);
    static readonly Color Red = new Color(0.95f, 0.32f, 0.32f);
    static readonly Color Blue = new Color(0.28f, 0.56f, 0.95f);
    static readonly Color Yellow = new Color(1f, 0.85f, 0.25f);
    static readonly Color Green = new Color(0.38f, 0.80f, 0.42f);
    static readonly Color Purple = new Color(0.66f, 0.46f, 0.92f);
    static readonly Color Orange = new Color(1f, 0.60f, 0.22f);
    static readonly Color Net = new Color(0.95f, 0.95f, 0.95f);
    static readonly Color[] Bright = { Red, Blue, Yellow, Green, Purple, Orange };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(62f, -20f, 0f), new Color(1f, 0.98f, 0.94f), 1.0f,
            new Color(0.85f, 0.88f, 0.95f), new Color(0.75f, 0.75f, 0.78f), new Color(0.55f, 0.5f, 0.5f), Sky, 60f, 150f, 0.45f);

        BuildRoom(root);
        BuildBallPit(root);
        // A giant floor piano along the back wall: every key plays a note.
        FloorPiano.Build(root, new Vector3(-12f, 0f, 14.8f), 1.5f, 2.4f, Bright);
        BuildTowers(root);
        BuildFoamShapes(root);
        BuildTrampolinesAndLift(root);
        PlaceCandy(w);
        Kit.Nest(w, new Vector3(-6f, 8.9f, 11f), 160f);
        w.bearStart = new Vector3(-6f, 0.1f, 5f);
    }

    static GameObject Pad(string name, Vector3 center, Vector3 size, Color c, Transform g, bool collider = true)
        => Make.Prim(PrimitiveType.Cube, name, center, size, c, g, collider, null, 0.35f);

    static void BuildRoom(Transform root)
    {
        var g = Make.Group("Room", root);
        for (int ix = 0; ix < 6; ix++)
            for (int iz = 0; iz < 6; iz++)
                Pad("Floor Mat", new Vector3(-15f + ix * 6f, -0.5f, -15f + iz * 6f), new Vector3(6f, 1f, 6f), Bright[(ix + iz * 2) % 4], g);

        Kit.Room(root, new Vector2(-18f, -18f), new Vector2(18f, 18f), 10f, 1f, new Color(1f, 0.95f, 0.78f));

        // Padded strip round the walls, big windows, and balloons.
        Pad("Wall Pad", new Vector3(0f, 0.6f, 17.85f), new Vector3(36f, 1.2f, 0.3f), Purple, g, false);
        Pad("Wall Pad", new Vector3(0f, 0.6f, -17.85f), new Vector3(36f, 1.2f, 0.3f), Purple, g, false);
        Pad("Wall Pad", new Vector3(17.85f, 0.6f, 0f), new Vector3(0.3f, 1.2f, 36f), Purple, g, false);
        Pad("Wall Pad", new Vector3(-17.85f, 0.6f, 0f), new Vector3(0.3f, 1.2f, 36f), Purple, g, false);
        foreach (float x in new[] { -10f, 0f, 10f })
        {
            var pane = Make.Box("Window", new Vector3(x, 7f, -17.95f), new Vector3(5f, 3f, 0.1f), new Color(0.8f, 0.93f, 1f), g, false);
            pane.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.8f, 0.93f, 1f), 0.5f);
        }
        var rng = new System.Random(5);
        for (int i = 0; i < 14; i++)
        {
            bool northSouth = i % 2 == 0;
            float a = (float)rng.NextDouble() * 32f - 16f;
            Vector3 p = northSouth ? new Vector3(a, 7.5f + (float)rng.NextDouble() * 1.5f, 17.2f) : new Vector3(17.2f, 7.5f + (float)rng.NextDouble() * 1.5f, a);
            Make.Ball("Balloon", p, new Vector3(0.7f, 0.85f, 0.7f), Bright[i % Bright.Length], g, 0.8f);
            Make.Cyl("String", p + Vector3.down * 1.6f, 0.01f, 1.2f, Net, g, false);
        }
    }

    static void BuildBallPit(Transform root)
    {
        var g = Make.Group("Ball Pit", root);
        Pad("Rim", new Vector3(-10f, 0.4f, -3.7f), new Vector3(8.6f, 0.8f, 0.6f), Blue, g);
        Pad("Rim", new Vector3(-10f, 0.4f, -12.3f), new Vector3(8.6f, 0.8f, 0.6f), Blue, g);
        Pad("Rim", new Vector3(-5.7f, 0.4f, -8f), new Vector3(0.6f, 0.8f, 8f), Blue, g);
        Pad("Rim", new Vector3(-14.3f, 0.4f, -8f), new Vector3(0.6f, 0.8f, 8f), Blue, g);

        var rng = new System.Random(11);
        for (int i = 0; i < 220; i++)
        {
            var p = new Vector3(-13.7f + (float)rng.NextDouble() * 7.4f, 0.15f + (float)rng.NextDouble() * 0.45f, -11.7f + (float)rng.NextDouble() * 7.4f);
            var ball = Make.Ball("Ball", p, Vector3.one * 0.42f, Bright[i % Bright.Length], g, 0.85f);
            ball.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        Kit.SlowZone(g, new Vector3(-10f, 0.35f, -8f), new Vector3(7.4f, 0.7f, 7.4f), Yellow);
    }

    static void Tower(Transform g, Vector3 center, float top, Color deck, Color posts)
    {
        Pad("Deck", new Vector3(center.x, top - 0.15f, center.z), new Vector3(4f, 0.3f, 4f), deck, g);
        foreach (float dx in new[] { -1.7f, 1.7f })
            foreach (float dz in new[] { -1.7f, 1.7f })
                Make.Cyl("Post", new Vector3(center.x + dx, 0f, center.z + dz), 0.25f, top - 0.3f, posts, g, true, 0.35f);
        // Low padded rail on two sides, so it feels like a play frame.
        Pad("Rail", new Vector3(center.x, top + 0.35f, center.z + 1.9f), new Vector3(4f, 0.7f, 0.2f), posts, g, false);
    }

    static void Bridge(Transform g, Vector3 from, Vector3 to, float top)
    {
        Vector3 mid = (from + to) * 0.5f;
        float length = Vector3.Distance(from, to);
        bool alongX = Mathf.Abs(to.x - from.x) > Mathf.Abs(to.z - from.z);
        Vector3 size = alongX ? new Vector3(length, 0.2f, 1.4f) : new Vector3(1.4f, 0.2f, length);
        Make.Box("Rope Bridge", new Vector3(mid.x, top - 0.1f, mid.z), size, new Color(0.85f, 0.7f, 0.45f), g);
        // Net sides.
        for (int side = -1; side <= 1; side += 2)
        {
            Vector3 offset = alongX ? new Vector3(0f, 0.5f, side * 0.7f) : new Vector3(side * 0.7f, 0.5f, 0f);
            Vector3 railSize = alongX ? new Vector3(length, 0.06f, 0.06f) : new Vector3(0.06f, 0.06f, length);
            Make.Box("Net Rope", new Vector3(mid.x, top, mid.z) + offset + Vector3.up * 0.4f, railSize, Net, g, false);
            Make.Box("Net Rope", new Vector3(mid.x, top, mid.z) + offset, railSize, Net, g, false);
            int posts = Mathf.RoundToInt(length / 0.6f);
            for (int i = 0; i <= posts; i++)
            {
                Vector3 along = Vector3.Lerp(from, to, i / (float)posts);
                Make.Box("Net Rope", new Vector3(along.x, top + 0.45f, along.z) + new Vector3(offset.x, 0f, offset.z), new Vector3(0.04f, 0.9f, 0.04f), Net, g, false);
            }
        }
    }

    static void BuildTowers(Transform root)
    {
        var g = Make.Group("Play Frame", root);
        // Foam steps up to the first tower.
        Pad("Foam Step", new Vector3(-1.6f, 0.4f, -6f), Vector3.one * 1.6f, Yellow, g);
        Pad("Foam Step", new Vector3(0.6f, 0.8f, -6f), new Vector3(1.6f, 1.6f, 1.6f), Green, g);

        Tower(g, new Vector3(4f, 0f, -6f), 2.4f, Red, Blue);
        Bridge(g, new Vector3(6f, 0f, -6f), new Vector3(10f, 0f, -6f), 2.4f);
        Tower(g, new Vector3(12f, 0f, -6f), 2.4f, Orange, Purple);

        // The slide down from the second tower.
        Make.Ramp("Slide", new Vector3(12f, 0f, 4.5f), new Vector3(12f, 2.4f, -4f), 1.6f, 0.2f, Yellow, g);
        foreach (int side in new[] { -1, 1 })
            Make.Ramp("Slide Side", new Vector3(12f + side * 0.85f, 0.35f, 4.5f), new Vector3(12f + side * 0.85f, 2.75f, -4f), 0.12f, 0.35f, Red, g)
                .GetComponent<Collider>().enabled = false;

        // High towers, reached by trampoline.
        Tower(g, new Vector3(12f, 0f, 11f), 5f, Green, Red);
        Bridge(g, new Vector3(10f, 0f, 11f), new Vector3(4f, 0f, 11f), 5f);
        Tower(g, new Vector3(2f, 0f, 11f), 5f, Blue, Yellow);

        // Padded pillars stepping up to the top tower with the nest.
        Pad("Pillar", new Vector3(-1.2f, 3.1f, 11f), new Vector3(1.4f, 6.2f, 1.4f), Purple, g);
        Pad("Pillar", new Vector3(-3.2f, 3.7f, 12.2f), new Vector3(1.4f, 7.4f, 1.4f), Orange, g);
        Tower(g, new Vector3(-6f, 0f, 11f), 8.4f, Red, Green);
        Make.Cyl("Flag Pole", new Vector3(-7.7f, 8.4f, 12.7f), 0.06f, 3f, Net, g, false);
        Make.Box("Flag", new Vector3(-7.1f, 11f, 12.7f), new Vector3(1.1f, 0.7f, 0.04f), Yellow, g, false);
    }

    static void BuildFoamShapes(Transform root)
    {
        var g = Make.Group("Foam Shapes", root);
        // A foam ramp up to a big block, then a round pillar.
        Make.Ramp("Foam Ramp", new Vector3(-2f, 0f, -16f), new Vector3(-2f, 2f, -12f), 3f, 0.6f, Green, g);
        Pad("Foam Block", new Vector3(-2f, 1f, -10.5f), new Vector3(3f, 2f, 3f), Blue, g);
        Make.Cyl("Foam Pillar", new Vector3(1f, 0f, -10.5f), 0.9f, 3.2f, Red, g, true, 0.35f);

        // Rocker toys and soft shapes to dodge round.
        Make.Cyl("Soft Drum", new Vector3(6f, 0f, -14f), 1.2f, 1f, Purple, g, true, 0.35f);
        Make.Cyl("Soft Drum", new Vector3(9f, 0f, -15f), 0.9f, 1.6f, Yellow, g, true, 0.35f);
        Make.Prim(PrimitiveType.Sphere, "Big Soft Ball", new Vector3(15f, 1.2f, 0f), Vector3.one * 2.4f, Green, g, true, null, 0.5f);
        Make.Prim(PrimitiveType.Sphere, "Big Soft Ball", new Vector3(-14f, 1f, 14f), Vector3.one * 2f, Red, g, true, null, 0.5f);
    }

    static void BuildTrampolinesAndLift(Transform root)
    {
        var g = Make.Group("Trampolines", root);
        Trampoline(g, new Vector3(12f, 0f, 7f), 17f, Blue);  // up to the high towers
        Trampoline(g, new Vector3(-10f, 0f, 6f), 18f, Red);  // up to a golden sweet

        // A lift by the west wall up to a high shelf.
        var lift = Pad("Lift", Vector3.zero, new Vector3(2f, 0.3f, 2f), Orange, g);
        Kit.Mover(lift, new Vector3(-16f, 0.15f, 4f), new Vector3(-16f, 6.15f, 4f), 8f);
        Pad("High Shelf", new Vector3(-16.5f, 6.25f, 7.5f), new Vector3(3f, 0.3f, 3f), Yellow, g);
    }

    static void Trampoline(Transform g, Vector3 at, float launch, Color frame)
    {
        Make.Cyl("Trampoline Frame", at, 1.35f, 0.45f, frame, g, false, 0.35f);
        var mat = Make.Cyl("Trampoline Mat", at + Vector3.up * 0.45f, 1.15f, 0.06f, new Color(0.12f, 0.12f, 0.14f), g, false);
        Kit.Bouncer(g, at + Vector3.up * 0.4f, 1.1f, 0.15f, launch, mat.transform);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // On the floor.
            new Vector3(0f, 0.7f, 0f), new Vector3(6f, 0.7f, 2f), new Vector3(-6f, 0.7f, 2f), new Vector3(15f, 0.7f, -14f), new Vector3(-15f, 0.7f, -15f),
            // In the ball pit.
            new Vector3(-12f, 0.7f, -10f), new Vector3(-8f, 0.7f, -6f),
            // Foam steps, low towers, bridge and slide.
            new Vector3(-1.6f, 1.8f, -6f), new Vector3(0.6f, 2.2f, -6f), new Vector3(4f, 3f, -6f), new Vector3(8f, 3f, -6f), new Vector3(12f, 3f, -6f), new Vector3(12f, 1.9f, 0f),
            // Trampoline, high towers and pillar.
            new Vector3(12f, 3.5f, 7f), new Vector3(12f, 5.6f, 11f), new Vector3(7f, 5.6f, 11f), new Vector3(2f, 5.6f, 11f), new Vector3(-1.2f, 6.8f, 11f),
            // Foam block and pillar, and the lift.
            new Vector3(-2f, 2.6f, -10.5f), new Vector3(1f, 3.8f, -10.5f), new Vector3(-16f, 3.5f, 4f));
        Kit.Golden(w, new Vector3(-16.5f, 7f, 7.5f), new Vector3(-10f, 7f, 6f), new Vector3(-3.2f, 8f, 12.2f));
    }
}
