using UnityEngine;

/// <summary>
/// The Circus: inside a stripy big top. Climb the boards round the tall mast and walk the high wire to the nest,
/// with a bouncy safety net below in case you fall. There is a carousel to ride, a trapeze, a high striker and an
/// elephant that squirts water when you find its peanuts. Mind the clown, the cheeky lion and the runaway ball.
/// </summary>
public static class CircusLevel
{
    static readonly Color Dusk = new Color(0.30f, 0.24f, 0.42f);
    static readonly Color Red = new Color(0.85f, 0.16f, 0.20f);
    static readonly Color Cream = new Color(0.98f, 0.93f, 0.80f);
    static readonly Color Blue = new Color(0.18f, 0.42f, 0.85f);
    static readonly Color Yellow = new Color(1f, 0.80f, 0.18f);
    static readonly Color Purple = new Color(0.52f, 0.28f, 0.75f);
    static readonly Color Teal = new Color(0.12f, 0.68f, 0.66f);
    static readonly Color Sawdust = new Color(0.80f, 0.62f, 0.40f);
    static readonly Color SawdustPale = new Color(0.93f, 0.79f, 0.55f);
    static readonly Color Timber = new Color(0.66f, 0.46f, 0.28f);
    static readonly Color Grey = new Color(0.58f, 0.60f, 0.68f);
    static readonly Color Dark = new Color(0.12f, 0.11f, 0.14f);
    static readonly Color Skin = new Color(1f, 0.88f, 0.78f);

    const int Sides = 20;                 // the big top is a 20-sided tent
    const float TentRadius = 25f, WallHeight = 12f, TentTop = 22f;
    const float WireHeight = 10.4f, WireZ = 14f, MastX = 12f;
    static readonly Vector3 Elephant = new Vector3(-17f, 0f, 2f);
    static readonly Vector3 Carousel = new Vector3(13f, 0f, -15f);

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(58f, -30f, 0f), new Color(1f, 0.93f, 0.80f), 0.95f,
            new Color(0.72f, 0.62f, 0.66f), new Color(0.62f, 0.52f, 0.52f), new Color(0.44f, 0.34f, 0.28f), Dusk, 60f, 160f);

        BuildTent(root);
        BuildRing(root);
        BuildHighWire(w);
        BuildAcrobats(root);
        BuildElephant(root);
        BuildCarousel(root);
        BuildStrikerAndPopcorn(root);
        BuildStands(root);
        BuildClown(root);
        BuildLion(root);
        BuildRunawayBall(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(-3.5f, 0.1f, -19.5f);
    }

    static GameObject NoShadow(GameObject go)
    {
        go.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        return go;
    }

    // ---------- the big top ----------

    static void BuildTent(Transform root)
    {
        var g = Make.Group("Big Top", root);
        Make.Box("Sawdust", new Vector3(0f, -0.5f, 0f), new Vector3(62f, 1f, 62f), Sawdust, g);

        // Stripy canvas walls, with invisible ones above so nobody bounces out. The canvas lets the light through.
        float width = 2f * TentRadius * Mathf.Tan(Mathf.PI / Sides) + 0.2f;
        for (int i = 0; i < Sides; i++)
        {
            var rot = Quaternion.Euler(0f, i * 360f / Sides, 0f);
            Vector3 at = rot * Vector3.forward * (TentRadius + 0.2f);
            NoShadow(Make.Box("Tent Wall", at + Vector3.up * WallHeight * 0.5f, new Vector3(width, WallHeight, 0.4f), i % 2 == 0 ? Red : Cream, g, true, rot.eulerAngles));
            Make.Wall("Invisible Wall", at + Vector3.up * (WallHeight + 20f), new Vector3(width, 40f, 0.4f), g);
            g.GetChild(g.childCount - 1).localRotation = rot;
            RoofPanel(g, i, i % 2 == 0 ? Red : Cream);
        }

        // Strings of coloured bulbs from the top of the tent.
        for (int s = 0; s < 8; s++)
        {
            Vector3 end = Quaternion.Euler(0f, s * 45f + 22.5f, 0f) * Vector3.forward * 23.5f + Vector3.up * 11.2f;
            Vector3 top = new Vector3(0f, TentTop - 1.6f, 0f);
            for (int b = 1; b <= 9; b++)
            {
                float t = b / 9.5f;
                Vector3 p = Vector3.Lerp(top, end, t) + Vector3.down * Mathf.Sin(t * Mathf.PI) * 1.6f;
                Color c = Toys.Party[(s + b) % Toys.Party.Length];
                NoShadow(Make.Ball("Festoon Bulb", p, Vector3.one * 0.34f, c, g)).GetComponent<Renderer>().sharedMaterial = Make.Glow(c, 1.1f);
            }
        }

        // The way in: a velvet curtain under a golden star.
        Make.Box("Curtain", new Vector3(0f, 3f, -24.75f), new Vector3(5.6f, 6f, 0.3f), Purple, g, false);
        Make.Box("Curtain Rail", new Vector3(0f, 6.1f, -24.65f), new Vector3(6.2f, 0.3f, 0.4f), Kit.Gold, g, false);
        foreach (float tilt in new[] { 0f, 45f })
            Make.Box("Entrance Star", new Vector3(0f, 7.4f, -24.6f), new Vector3(1.2f, 1.2f, 0.12f), Kit.Gold, g, false, new Vector3(0f, 0f, tilt))
                .GetComponent<Renderer>().sharedMaterial = Make.Glow(Kit.Gold, 0.9f);

        Kit.PointLight(g, new Vector3(0f, 9f, 0f), new Color(1f, 0.90f, 0.65f), 18f, 1.1f, false);
        Kit.PointLight(g, new Vector3(0f, 14f, WireZ - 3f), new Color(1f, 0.75f, 0.85f), 15f, 0.9f, false);
    }

    /// <summary>One triangle of the tent roof, only seen from inside so it never hides the view from a high camera. Nothing up there to bump into.</summary>
    static void RoofPanel(Transform g, int side, Color color)
    {
        float half = 180f / Sides, r = (TentRadius + 0.6f) / Mathf.Cos(half * Mathf.Deg2Rad);
        Vector3 Corner(float angle) => Quaternion.Euler(0f, angle, 0f) * Vector3.forward * r + Vector3.up * (WallHeight - 0.2f);
        float mid = side * 360f / Sides;
        Vector3 a = Corner(mid - half), b = Corner(mid + half), top = Vector3.up * TentTop;
        var mesh = new Mesh { name = "Tent Roof" };
        mesh.vertices = new[] { a, b, top };
        mesh.triangles = new[] { 0, 2, 1 };
        mesh.RecalculateNormals();
        mesh.RecalculateBounds();
        var go = new GameObject("Tent Roof");
        go.transform.SetParent(g, false);
        go.AddComponent<MeshFilter>().sharedMesh = mesh;
        go.AddComponent<MeshRenderer>().sharedMaterial = Make.Mat(color);
        NoShadow(go);
    }

    // ---------- the circus ring ----------

    static void BuildRing(Transform root)
    {
        var g = Make.Group("Circus Ring", root);
        Make.Cyl("Ring Floor", new Vector3(0f, 0f, 0f), 8f, 0.03f, SawdustPale, g, false);
        const int n = 24;
        for (int i = 0; i < n; i++)
        {
            // Gaps to walk in through at the front and the back.
            if (i == 0 || i == n / 2) continue;
            var rot = Quaternion.Euler(0f, i * 360f / n, 0f);
            Make.Box("Ring Curb", rot * Vector3.forward * 8f + Vector3.up * 0.225f, new Vector3(2.05f, 0.45f, 0.7f), i % 2 == 0 ? Red : Blue, g, true, rot.eulerAngles);
        }

        // The ringmaster's podium: three tubs piled up.
        Make.Cyl("Podium Low", Vector3.zero, 2.4f, 1.2f, Blue, g);
        Make.Cyl("Podium Middle", Vector3.up * 1.2f, 1.6f, 1.2f, Red, g);
        Make.Cyl("Podium Top", Vector3.up * 2.4f, 0.9f, 1.2f, Yellow, g);
    }

    // ---------- the high wire ----------

    static void BuildHighWire(LevelWorld w)
    {
        var g = Make.Group("High Wire", w.root);
        foreach (float s in new[] { -1f, 1f })
        {
            Make.Cyl("Wire Mast", new Vector3(s * MastX, 0f, WireZ), 0.4f, 14.5f, s < 0f ? Red : Blue, g);
            Make.Box("Wire Platform", new Vector3(s * 9.1f, WireHeight - 0.15f, WireZ), new Vector3(3.6f, 0.3f, 3.6f), Timber, g);
        }

        // Boards wind up the left mast, each 1.3 m above the last and a quarter turn round. The platform is off to
        // the right, so there is always open air above the next jump.
        Vector3[] dirs = { Vector3.forward, Vector3.left, Vector3.back, Vector3.right };
        for (int i = 0; i < 7; i++)
        {
            Vector3 d = dirs[i % 4];
            bool side = Mathf.Abs(d.x) > 0.5f;
            Make.Box(side ? "Climbing Board Side" : "Climbing Board", new Vector3(-MastX, 1.3f * (i + 1) - 0.15f, WireZ) + d * 1.5f,
                side ? new Vector3(1.2f, 0.3f, 2.2f) : new Vector3(2.2f, 0.3f, 1.2f), Toys.Party[i % Toys.Party.Length], g);
        }

        // The wire itself, nice and wide for little feet.
        Make.Box("Tightrope", new Vector3(0f, WireHeight - 0.1f, WireZ), new Vector3(14.8f, 0.2f, 0.7f), Cream, g);

        // The safety net bounces you.
        var net = Make.Box("Safety Net", new Vector3(0f, 1.6f, WireZ), new Vector3(14f, 0.15f, 5f), Teal, g);
        net.AddComponent<BouncePad>().launchSpeed = 16f;
        foreach (float x in new[] { -7f, 7f })
            foreach (float z in new[] { -2.5f, 2.5f })
                Make.Cyl("Net Post", new Vector3(x, 0f, WireZ + z), 0.12f, 1.9f, Yellow, g);

        Kit.Nest(w, new Vector3(9.3f, WireHeight + 0.6f, WireZ), 214f);
    }

    // ---------- trampoline and trapeze ----------

    static void Trampoline(Transform g, Vector3 at, float launch, Color frame)
    {
        Make.Cyl("Trampoline Frame", at, 1.35f, 0.45f, frame, g, false, 0.35f);
        var skin = Make.Cyl("Trampoline Mat", at + Vector3.up * 0.45f, 1.15f, 0.06f, Dark, g, false);
        Kit.Bouncer(g, at + Vector3.up * 0.4f, 1.1f, 0.15f, launch, skin.transform);
    }

    static void BuildAcrobats(Transform root)
    {
        var g = Make.Group("Acrobats", root);
        Trampoline(g, new Vector3(14f, 0f, -2f), 15f, Purple);   // up to the trapeze
        Trampoline(g, new Vector3(7f, 0f, -15.5f), 17f, Teal);   // up to the carousel's roof

        var swing = Make.Group("Trapeze", g);
        Make.Box("Trapeze Bar", Vector3.zero, new Vector3(2.2f, 0.25f, 1.4f), Yellow, swing);
        foreach (float x in new[] { -0.95f, 0.95f })
            Make.Cyl("Trapeze Rope", new Vector3(x, 0.1f, 0f), 0.04f, 12f, Cream, swing, false);
        Kit.Mover(swing.gameObject, new Vector3(17f, 3.5f, -6f), new Vector3(17f, 3.5f, 4f), 10f);

        Make.Cyl("Acrobat Stand", new Vector3(17f, 0f, 7.2f), 1.4f, 4.8f, Purple, g);
        // The human cannonball's target (the cannon is in LevelExtras).
        Make.Cyl("Star Podium", new Vector3(-17f, 0f, -10f), 1.8f, 5f, Blue, g);
    }

    // ---------- the elephant ----------

    static void BuildElephant(Transform root)
    {
        var g = Make.Group("Elephant", root);
        Vector3 e = Elephant;
        Color inner = new Color(0.92f, 0.66f, 0.72f);

        // It looks towards the ring. You can stand on its saddle and its head.
        var body = Make.Ball("Elephant Body", e + new Vector3(0f, 2.5f, 0f), new Vector3(4.6f, 3.2f, 3f), Grey, g);
        var head = Make.Ball("Elephant Head", e + new Vector3(2.6f, 3.3f, 0f), new Vector3(2.2f, 2.2f, 2.2f), Grey, g);
        foreach (var part in new[] { body, head })
            part.AddComponent<MeshCollider>().sharedMesh = part.GetComponent<MeshFilter>().sharedMesh;
        Make.Box("Saddle", e + new Vector3(0f, 4.15f, 0f), new Vector3(2.2f, 0.2f, 1.8f), Red, g);
        foreach (float x in new[] { -1.3f, 1.3f })
            foreach (float z in new[] { -0.8f, 0.8f })
                Make.Cyl("Elephant Leg", e + new Vector3(x, 0f, z), 0.5f, 1.6f, Grey, g);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Prim(PrimitiveType.Sphere, "Elephant Ear", e + new Vector3(2.2f, 3.4f, s * 1.45f), new Vector3(0.3f, 1.9f, 1.6f), Grey, g, false, new Vector3(0f, s * 25f, 0f));
            Make.Prim(PrimitiveType.Sphere, "Ear Inside", e + new Vector3(2.3f, 3.4f, s * 1.5f), new Vector3(0.25f, 1.4f, 1.15f), inner, g, false, new Vector3(0f, s * 25f, 0f));
            Make.Ball("Elephant Eye", e + new Vector3(3.5f, 3.65f, s * 0.55f), Vector3.one * 0.24f, Color.black, g, 0.8f);
            Make.Prim(PrimitiveType.Capsule, "Tusk", e + new Vector3(3.6f, 2.6f, s * 0.45f), new Vector3(0.18f, 0.4f, 0.18f), Color.white, g, false, new Vector3(0f, 0f, 60f));
        }
        // The trunk curls up over its head.
        Vector3[] trunk = { new Vector3(3.6f, 3.1f, 0f), new Vector3(3.95f, 3.05f, 0f), new Vector3(4.25f, 3.2f, 0f), new Vector3(4.45f, 3.5f, 0f), new Vector3(4.5f, 3.85f, 0f),
            new Vector3(4.42f, 4.2f, 0f), new Vector3(4.2f, 4.48f, 0f), new Vector3(3.9f, 4.65f, 0f), new Vector3(3.55f, 4.7f, 0f), new Vector3(3.25f, 4.62f, 0f) };
        for (int i = 0; i < trunk.Length; i++)
            Make.Ball("Trunk", e + trunk[i], Vector3.one * Mathf.Lerp(0.72f, 0.42f, i / (trunk.Length - 1f)), Grey, g);
        Make.Cyl("Elephant Tail", e + new Vector3(-2.35f, 1.7f, 0f), 0.06f, 1.2f, Grey, g, false);

        // Circus tubs to climb up by.
        Make.Cyl("Tub", e + new Vector3(-2.2f, 0f, -3.4f), 1.1f, 1.4f, Yellow, g);
        Make.Cyl("Tall Tub", e + new Vector3(0.3f, 0f, -3.2f), 0.95f, 2.8f, Blue, g);

        // Peanuts! They make it blow a fountain of water that carries you up from the top of its head.
        var jet = WaterJet.Create(g, e + new Vector3(3.1f, 4.5f, 0f), 6.5f, 8.5f, new Color(0.7f, 0.92f, 1f));
        Vector3 at = new Vector3(-12.6f, 0f, -1.8f);
        var bucket = Make.Cyl("Peanut Bucket", at, 0.55f, 0.8f, Red, g, false);
        for (int i = 0; i < 7; i++)
            Make.Ball("Peanut", at + Quaternion.Euler(0f, i * 51f, 0f) * new Vector3(0f, 0.85f, i == 0 ? 0f : 0.28f), new Vector3(0.22f, 0.18f, 0.34f), new Color(0.82f, 0.62f, 0.34f), g);
        TouchSwitch.Create(g, "Peanut Switch", at + Vector3.up * 0.8f, new Vector3(1.8f, 1.6f, 1.8f), () =>
        {
            jet.TurnOn(16f);
            Sfx.Play(Sfx.Tune("Elephant", 0.13f, 311f, 466f, 622f, 587f, 622f), 0.35f);
        }, bucket.transform);
    }

    // ---------- the carousel ----------

    static void BuildCarousel(Transform root)
    {
        var g = Make.Group("Carousel", root);
        Vector3 c = Carousel;
        Make.Cyl("Carousel Base", c, 4.2f, 0.4f, Red, g);
        Make.Cyl("Carousel Column", c + Vector3.up * 0.4f, 0.9f, 4.3f, Yellow, g);
        Make.Cyl("Carousel Roof", c + Vector3.up * 4.7f, 4.2f, 0.3f, Cream, g);
        for (int i = 0; i < 12; i++)
        {
            Color bulb = Toys.Party[i % Toys.Party.Length];
            NoShadow(Make.Ball("Carousel Bulb", c + Quaternion.Euler(0f, i * 30f, 0f) * new Vector3(0f, 4.6f, 4.15f), Vector3.one * 0.26f, bulb, g))
                .GetComponent<Renderer>().sharedMaterial = Make.Glow(bulb, 1.1f);
        }

        // Five horses go round and up and down. Stand on one for a ride.
        Color[] coats = { Cream, new Color(0.62f, 0.42f, 0.30f), new Color(0.75f, 0.80f, 0.95f), new Color(1f, 0.72f, 0.80f), new Color(0.35f, 0.30f, 0.34f) };
        for (int i = 0; i < coats.Length; i++)
        {
            var horse = Make.Group("Carousel Horse", g);
            Make.Box("Horse Body", Vector3.zero, new Vector3(0.9f, 0.7f, 1.7f), coats[i], horse);
            Make.Box("Horse Neck", new Vector3(0f, 0.55f, 0.85f), new Vector3(0.36f, 0.95f, 0.42f), coats[i], horse, false, new Vector3(25f, 0f, 0f));
            Make.Box("Horse Head", new Vector3(0f, 1.0f, 1.22f), new Vector3(0.34f, 0.36f, 0.75f), coats[i], horse, false, new Vector3(18f, 0f, 0f));
            Make.Box("Horse Tail", new Vector3(0f, 0f, -0.98f), new Vector3(0.18f, 0.7f, 0.18f), Dark, horse, false, new Vector3(-20f, 0f, 0f));
            foreach (float x in new[] { -0.28f, 0.28f })
                foreach (float z in new[] { -0.6f, 0.6f })
                    Make.Box("Horse Leg", new Vector3(x, -0.55f, z), new Vector3(0.18f, 0.55f, 0.18f), coats[i], horse, false, new Vector3(z > 0f ? -25f : 25f, 0f, 0f));
            Make.Cyl("Horse Pole", new Vector3(0f, 0.3f, 0.5f), 0.05f, 3.0f, Kit.Gold, horse, false, 0.8f);

            var ride = horse.gameObject.AddComponent<MovingPlatform>();
            ride.pointA = c + Vector3.up * 1.5f;
            ride.orbitRadius = 3f;
            ride.orbitStart = i / (float)coats.Length;
            ride.orbitBob = 0.15f;
            ride.period = 16f;
        }
    }

    // ---------- high striker and popcorn ----------

    static void BuildStrikerAndPopcorn(Transform root)
    {
        var g = Make.Group("Sideshow", root);

        // Jump on the pad to send the puck up to the bell.
        Vector3 s = new Vector3(-9f, 0f, -18.9f);
        Make.Box("Striker Tower", s + Vector3.up * 4f, new Vector3(1.3f, 8f, 0.4f), Blue, g);
        for (int i = 0; i < 6; i++)
        {
            Color c = Color.Lerp(Yellow, Red, i / 5f);
            Make.Box("Striker Mark", s + new Vector3(0f, 1.4f + i * 1.1f, 0.21f), new Vector3(0.9f, 0.14f, 0.04f), c, g, false).GetComponent<Renderer>().sharedMaterial = Make.Glow(c, 0.7f);
        }
        var puck = Make.Ball("Striker Puck", s + new Vector3(0f, 0.8f, 0.34f), new Vector3(0.45f, 0.45f, 0.3f), Red, g, 0.7f);
        var bell = Make.Ball("Striker Bell", s + new Vector3(0f, 8.4f, 0.1f), new Vector3(1.1f, 0.9f, 1.1f), Kit.Gold, g, 0.8f);
        var pad = Make.Cyl("Striker Pad", new Vector3(s.x, 0f, -17.3f), 0.85f, 0.25f, Red, g);
        var striker = puck.AddComponent<HighStriker>();
        striker.bell = bell.transform;
        striker.top = 7.7f;
        TouchSwitch.Create(g, "Striker Switch", new Vector3(s.x, 0.8f, -17.3f), new Vector3(1.4f, 1.2f, 1.4f), striker.Hit, pad.transform).cooldown = 2f;

        // The popcorn cart: hop up on the crate, then on to its roof.
        Vector3 p = new Vector3(8f, 0f, -21f);
        Make.Box("Popcorn Cart", p + Vector3.up * 0.75f, new Vector3(2.4f, 1.5f, 1.4f), Red, g);
        var corn = Make.Box("Popcorn Case", p + Vector3.up * 2.1f, new Vector3(2.2f, 1.2f, 1.2f), new Color(1f, 0.93f, 0.65f), g);
        corn.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.90f, 0.55f), 0.35f);
        Make.Box("Popcorn Roof", p + Vector3.up * 2.8f, new Vector3(2.6f, 0.2f, 1.8f), Cream, g);
        Make.Box("Crate", new Vector3(5.9f, 0.7f, -21.4f), Vector3.one * 1.4f, Timber, g);
        TouchSwitch.Create(g, "Popcorn Switch", p + new Vector3(0f, 1f, 1.3f), new Vector3(2.4f, 2f, 1.2f), () =>
        {
            Sfx.Play(Sfx.Pop, 0.6f);
            CandyPop.Spawn(p + new Vector3(0f, 3.1f, 0.4f), new Color(1f, 0.97f, 0.85f), 26, 5f, 0.18f);
            CandyPop.Spawn(p + new Vector3(0f, 3.1f, 0.4f), new Color(1f, 0.85f, 0.45f), 12, 4f, 0.14f);
        }, corn.transform).cooldown = 1f;
    }

    // ---------- the audience ----------

    static void BuildStands(Transform root)
    {
        var g = Make.Group("Audience Stands", root);
        Color[] rows = { Red, Blue, Red };
        var crowd = Make.Group("Crowd", g);
        crowd.gameObject.AddComponent<Crowd>();
        for (int row = 0; row < 3; row++)
        {
            float top = 0.8f * (row + 1), z = 19.2f + row * 1.4f;
            Make.Box("Stand Row", new Vector3(0f, top * 0.5f, z), new Vector3(16f, top, 1.4f), rows[row], g);
            for (int i = 0; i < 8; i++)
            {
                float x = -7f + i * 2f + (row % 2) * 0.35f;
                // Keep the seats with sweets on them free.
                if (row == 0 && Mathf.Abs(x) < 1.2f || row == 2 && Mathf.Abs(Mathf.Abs(x) - 6f) < 1.2f) continue;
                Spectator(crowd, new Vector3(x, top, z + 0.2f), i + row * 3);
            }
        }
    }

    /// <summary>A round little person in a party hat. Just for show.</summary>
    static void Spectator(Transform crowd, Vector3 at, int n)
    {
        var p = Make.Group("Spectator", crowd);
        p.localPosition = at;
        Color shirt = Toys.Party[n % Toys.Party.Length];
        Color[] skins = { Skin, new Color(0.85f, 0.64f, 0.46f), new Color(0.55f, 0.37f, 0.26f) };
        Make.Ball("Shirt", new Vector3(0f, 0.4f, 0f), new Vector3(0.75f, 0.85f, 0.65f), shirt, p);
        Make.Ball("Face", new Vector3(0f, 1.0f, 0f), Vector3.one * 0.55f, skins[n % skins.Length], p);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Eye", new Vector3(s * 0.11f, 1.05f, -0.24f), Vector3.one * 0.08f, Color.black, p);
            Make.Ball("Hand", new Vector3(s * 0.45f, 0.75f, -0.1f), Vector3.one * 0.2f, skins[n % skins.Length], p);
        }
        Make.Cyl("Party Hat", new Vector3(0f, 1.24f, 0f), 0.16f, 0.32f, Toys.Party[(n + 3) % Toys.Party.Length], p, false);
    }

    // ---------- the baddies ----------

    static void BuildClown(Transform root)
    {
        var clown = Patroller.Create(Make.Group("Clown", root), "Grumpy Clown", new Vector3(-5f, 0f, -4.6f), new Vector3(5f, 0f, -4.6f), 8f, 0.55f, 2.4f);
        clown.popColor = Yellow;
        clown.waddle = 8f;
        var art = clown.art;

        // Riding a unicycle and juggling.
        var wheel = Make.Group("Wheel", art);
        wheel.localPosition = new Vector3(0f, 0.42f, 0f);
        Make.Prim(PrimitiveType.Cylinder, "Tyre", Vector3.zero, new Vector3(0.84f, 0.06f, 0.84f), Dark, wheel, false, new Vector3(0f, 0f, 90f));
        Make.Prim(PrimitiveType.Cylinder, "Hub", Vector3.zero, new Vector3(0.5f, 0.07f, 0.5f), Yellow, wheel, false, new Vector3(0f, 0f, 90f));
        for (int i = 0; i < 2; i++) Make.Box("Spoke", Vector3.zero, new Vector3(0.15f, 0.7f, 0.06f), Red, wheel, false, new Vector3(i * 90f, 0f, 0f));
        wheel.gameObject.AddComponent<Roller>().radius = 0.42f;
        Make.Cyl("Seat Post", new Vector3(0f, 0.8f, 0f), 0.05f, 0.35f, Grey, art, false);
        Make.Ball("Body", new Vector3(0f, 1.42f, 0f), new Vector3(0.85f, 0.95f, 0.75f), Blue, art);
        Make.Ball("Ruff", new Vector3(0f, 1.82f, 0f), new Vector3(0.8f, 0.16f, 0.8f), Cream, art);
        Make.Ball("Head", new Vector3(0f, 2.12f, 0f), Vector3.one * 0.62f, Skin, art);
        Make.Ball("Nose", new Vector3(0f, 2.1f, 0.33f), Vector3.one * 0.2f, Red, art, 0.7f);
        Make.Ball("Mouth", new Vector3(0f, 1.95f, 0.26f), new Vector3(0.34f, 0.1f, 0.1f), Red, art);
        for (int i = 0; i < 3; i++) Make.Ball("Button", new Vector3(0f, 1.25f + i * 0.17f, 0.37f), Vector3.one * 0.1f, Yellow, art);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Hair", new Vector3(s * 0.34f, 2.2f, -0.05f), Vector3.one * 0.36f, new Color(1f, 0.45f, 0.10f), art);
            Make.Ball("Eye", new Vector3(s * 0.13f, 2.24f, 0.27f), new Vector3(0.12f, 0.16f, 0.08f), Color.black, art);
            Make.Box("Cross Eyebrow", new Vector3(s * 0.13f, 2.36f, 0.28f), new Vector3(0.2f, 0.05f, 0.05f), Dark, art, false, new Vector3(0f, 0f, s * 22f));
            Make.Box("Leg", new Vector3(s * 0.2f, 0.85f, 0.1f), new Vector3(0.16f, 0.6f, 0.16f), Blue, art, false);
            Make.Ball("Shoe", new Vector3(s * 0.22f, 0.52f, 0.22f), new Vector3(0.24f, 0.18f, 0.55f), Red, art);
            Make.Box("Arm", new Vector3(s * 0.5f, 1.55f, 0.2f), new Vector3(0.14f, 0.14f, 0.55f), Blue, art, false, new Vector3(-30f, s * 15f, 0f));
        }
        Make.Cyl("Little Hat", new Vector3(0f, 2.38f, 0f), 0.17f, 0.24f, Purple, art, false);
        Make.Cyl("Hat Brim", new Vector3(0f, 2.37f, 0f), 0.28f, 0.04f, Purple, art, false);

        // Three balls going round and round in front of it.
        var juggle = Make.Group("Juggling", art);
        juggle.localPosition = new Vector3(0f, 2.25f, 0.62f);
        juggle.localRotation = Quaternion.Euler(90f, 0f, 0f); // Spin turns about local up, so stand the circle upright
        var hands = Make.Group("Juggling Balls", juggle);
        for (int i = 0; i < 3; i++)
            Make.Ball("Juggling Ball", Quaternion.Euler(0f, i * 120f, 0f) * Vector3.forward * 0.55f, Vector3.one * 0.24f, Toys.Party[i * 2 % Toys.Party.Length], hands);
        hands.gameObject.AddComponent<Spin>().degreesPerSecond = 200f;
    }

    static void BuildLion(Transform root)
    {
        var lion = Patroller.Create(Make.Group("Lion", root), "Cheeky Lion", new Vector3(-10f, 0f, -12.5f), new Vector3(3f, 0f, -12.5f), 9f, 0.75f, 1.7f);
        Color fur = new Color(0.95f, 0.70f, 0.30f), mane = new Color(0.68f, 0.34f, 0.12f), muzzle = new Color(1f, 0.90f, 0.72f);
        lion.popColor = mane;
        lion.waddle = 5f;
        var art = lion.art;
        Make.Ball("Body", new Vector3(0f, 0.75f, -0.15f), new Vector3(0.95f, 0.9f, 1.5f), fur, art);
        for (int i = 0; i < 10; i++)
        {
            float a = i / 10f * Mathf.PI * 2f;
            Make.Ball("Mane", new Vector3(Mathf.Cos(a) * 0.46f, 1.15f + Mathf.Sin(a) * 0.46f, 0.55f), Vector3.one * 0.46f, mane, art);
        }
        Make.Ball("Head", new Vector3(0f, 1.15f, 0.75f), new Vector3(0.85f, 0.82f, 0.7f), fur, art);
        Make.Ball("Muzzle", new Vector3(0f, 1.0f, 1.05f), new Vector3(0.46f, 0.32f, 0.32f), muzzle, art);
        Make.Ball("Nose", new Vector3(0f, 1.12f, 1.2f), new Vector3(0.17f, 0.12f, 0.1f), Dark, art);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Eye", new Vector3(s * 0.2f, 1.3f, 1.03f), new Vector3(0.13f, 0.16f, 0.09f), Color.black, art);
            Make.Ball("Ear", new Vector3(s * 0.38f, 1.55f, 0.6f), Vector3.one * 0.26f, fur, art);
            foreach (float z in new[] { -0.6f, 0.4f })
            {
                Make.Cyl("Leg", new Vector3(s * 0.28f, 0.05f, z), 0.13f, 0.5f, fur, art, false);
                Make.Ball("Paw", new Vector3(s * 0.28f, 0.1f, z + 0.08f), new Vector3(0.32f, 0.2f, 0.4f), muzzle, art);
            }
        }
        Make.Box("Tail", new Vector3(0f, 1.0f, -1.05f), new Vector3(0.09f, 0.09f, 0.8f), fur, art, false, new Vector3(35f, 0f, 0f));
        Make.Ball("Tail Tuft", new Vector3(0f, 1.24f, -1.4f), Vector3.one * 0.26f, mane, art);
    }

    static void BuildRunawayBall(Transform root)
    {
        var ball = Patroller.Create(Make.Group("Runaway Ball", root), "Runaway Ball", new Vector3(11f, 0f, -6f), new Vector3(11f, 0f, 8f), 9f, 0.95f, 1.9f);
        ball.popColor = Yellow;
        ball.waddle = 0f;
        var roll = Make.Group("Rolling", ball.art);
        roll.localPosition = Vector3.up * 0.95f;
        Make.Ball("Big Ball", Vector3.zero, Vector3.one * 1.9f, Red, roll, 0.6f);
        for (int i = 0; i < 3; i++)
            Make.Prim(PrimitiveType.Cylinder, "Ball Band", Vector3.zero, new Vector3(1.93f, 0.09f, 1.93f), i == 1 ? Cream : Yellow, roll, false, new Vector3(0f, 0f, 90f + (i - 1) * 50f), 0.6f);
        roll.gameObject.AddComponent<Roller>().radius = 0.95f;
    }

    // ---------- candy ----------

    static void PlaceCandy(LevelWorld w)
    {
        Vector3 OnCarousel(float angle) => Carousel + Quaternion.Euler(0f, angle, 0f) * Vector3.forward * 3f + Vector3.up * 2.7f;
        Kit.Sweets(w,
            // Up the mast and along the high wire.
            new Vector3(-13.5f, 3.25f, WireZ), new Vector3(-10.5f, 5.85f, WireZ), new Vector3(-13.5f, 8.45f, WireZ), new Vector3(-9.1f, 11.1f, WireZ),
            new Vector3(-4.5f, 11.1f, WireZ), new Vector3(0f, 11.1f, WireZ), new Vector3(4.5f, 11.1f, WireZ),
            // Over the net, and in the ring.
            new Vector3(-3f, 5.4f, WireZ), new Vector3(3f, 5.4f, WireZ),
            new Vector3(-4.5f, 0.7f, 4.5f), new Vector3(5f, 0.7f, 3.5f), new Vector3(0f, 4.3f, 0f),
            // The elephant's saddle and its fountain; the trampoline and trapeze.
            Elephant + new Vector3(0f, 5f, 0f), Elephant + new Vector3(3.1f, 7.5f, 0f),
            new Vector3(14f, 4.2f, -2f), new Vector3(17f, 4.35f, -1f),
            // Round and round on the carousel.
            OnCarousel(30f), OnCarousel(150f), OnCarousel(270f),
            // In the stands, on the popcorn cart, and round the edge of the tent.
            new Vector3(-6f, 3.1f, 22f), new Vector3(6f, 3.1f, 22f), new Vector3(0f, 1.5f, 19.2f), new Vector3(8f, 3.6f, -21f),
            new Vector3(-22f, 0.7f, 6f), new Vector3(21.5f, 0.7f, -6f), new Vector3(-12.5f, 0.7f, 19.5f), new Vector3(-6.3f, 0.7f, -17.3f), new Vector3(0f, 0.7f, -20.8f));
        Kit.Golden(w,
            new Vector3(17f, 5.7f, 7.2f),                 // the acrobats' stand, off the end of the trapeze
            new Vector3(-17f, 5.9f, -10f),                // the star podium: be a human cannonball
            Carousel + Vector3.up * 5.9f,                 // on the carousel's roof
            Elephant + new Vector3(3.1f, 11.4f, 0f));     // the top of the elephant's fountain
    }
}

/// <summary>Turns a wheel or ball by however far it has moved along the ground.</summary>
public class Roller : MonoBehaviour
{
    public float radius = 0.5f;
    Vector3 last;

    void Start() => last = transform.position;

    void LateUpdate()
    {
        Vector3 moved = transform.position - last;
        last = transform.position;
        float along = Vector3.Dot(moved, transform.parent.forward);
        transform.Rotate(along / radius * Mathf.Rad2Deg, 0f, 0f, Space.Self);
    }
}

/// <summary>The puck of a high striker: shoots up the tower when the pad is hit, rings the bell and drops back.</summary>
public class HighStriker : MonoBehaviour
{
    const float Up = 0.55f, Down = 1.1f;
    public Transform bell;
    public float top = 7.7f;
    Vector3 rest;
    float hitAt = -10f, rungAt = -10f;
    bool rung = true;

    void Awake() => rest = transform.localPosition;

    public void Hit()
    {
        hitAt = Time.time;
        rung = false;
        Sfx.Play(Sfx.Bonk, 0.5f);
    }

    void Update()
    {
        float t = Time.time - hitAt, h = 0f;
        if (t < Up) h = 1f - (1f - t / Up) * (1f - t / Up);
        else if (t < Up + Down) h = 1f - (t - Up) / Down * ((t - Up) / Down);
        transform.localPosition = new Vector3(rest.x, Mathf.Lerp(rest.y, top, h), rest.z);

        if (!rung && t >= Up)
        {
            rung = true;
            rungAt = Time.time;
            Sfx.Play(Sfx.Tune("High Striker", 0.09f, 1046.5f, 1318.5f, 1568f, 2093f, 1568f, 2093f), 0.4f);
            CandyPop.Spawn(bell.position, Kit.Gold, 18, 5f, 0.14f);
        }
        float since = Time.time - rungAt;
        bell.localRotation = Quaternion.Euler(0f, 0f, since < 1f ? Mathf.Sin(since * 40f) * 14f * (1f - since) : 0f);
    }
}

/// <summary>Everyone sitting in the stands bobs up and down, enjoying the show.</summary>
public class Crowd : MonoBehaviour
{
    Transform[] people;
    Vector3[] seats;

    void Start()
    {
        people = new Transform[transform.childCount];
        seats = new Vector3[people.Length];
        for (int i = 0; i < people.Length; i++)
        {
            people[i] = transform.GetChild(i);
            seats[i] = people[i].localPosition;
        }
    }

    void Update()
    {
        for (int i = 0; i < people.Length; i++)
        {
            float phase = i * 1.7f;
            people[i].localPosition = seats[i] + Vector3.up * Mathf.Abs(Mathf.Sin(Time.time * 3f + phase)) * 0.14f;
            people[i].localRotation = Quaternion.Euler(0f, Mathf.Sin(Time.time * 0.7f + phase) * 20f, Mathf.Sin(Time.time * 3f + phase) * 5f);
        }
    }
}
