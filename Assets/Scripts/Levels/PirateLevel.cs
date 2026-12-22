using UnityEngine;

/// <summary>
/// Pirate Cove: a sandy beach, a pirate ship at the end of the jetty, Skull Rock and a palm island. Climb the
/// rigging to the nest in the crow's nest. Turn the ship's wheel to make the whale blow, dig where X marks the
/// spot, and mind the skeleton pirate, the pirate crab and the shark.
/// </summary>
public static class PirateLevel
{
    static readonly Color Sky = new Color(0.55f, 0.82f, 0.95f);
    static readonly Color Sand = new Color(0.95f, 0.85f, 0.60f);
    static readonly Color SandDark = new Color(0.86f, 0.74f, 0.50f);
    static readonly Color Sea = new Color(0.12f, 0.58f, 0.75f);
    static readonly Color Hull = new Color(0.45f, 0.28f, 0.17f);
    static readonly Color Deck = new Color(0.74f, 0.55f, 0.35f);
    static readonly Color Timber = new Color(0.55f, 0.38f, 0.23f);
    static readonly Color Red = new Color(0.78f, 0.16f, 0.16f);
    static readonly Color Canvas = new Color(0.96f, 0.92f, 0.82f);
    static readonly Color Black = new Color(0.10f, 0.10f, 0.12f);
    static readonly Color Bone = new Color(0.94f, 0.92f, 0.84f);
    static readonly Color Stone = new Color(0.62f, 0.60f, 0.56f);
    static readonly Color Leaf = new Color(0.28f, 0.62f, 0.28f);

    // The ship lies along x with its bow to the east. Heights you stand on:
    const float ShipZ = 8f;
    const float MainDeck = 3.1f, QuarterDeck = 5.3f, ForeDeck = 4.7f, NestFloor = 12.2f;
    static readonly Vector3 Mast = new Vector3(-2f, MainDeck, ShipZ);
    static readonly Vector3 SkullIsland = new Vector3(22f, 0.3f, 18f);
    static readonly Vector3 PalmIsland = new Vector3(-22f, 0.3f, 18f);
    static readonly Vector3 Whale = new Vector3(-9f, -0.3f, -1f);

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(48f, -35f, 0f), new Color(1f, 0.95f, 0.82f), 1.15f,
            new Color(0.60f, 0.76f, 0.88f), new Color(0.62f, 0.66f, 0.60f), new Color(0.45f, 0.40f, 0.30f), Sky, 50f, 150f);

        BuildSeaAndBeach(root);
        BuildJetty(root);
        BuildShip(root);
        BuildRigging(w);
        BuildWheelAndWhale(root);
        BuildBeachThings(root);
        BuildSkullIsland(root);
        BuildPalmIsland(root);
        BuildSkyLife(root);
        BuildSkeleton(root);
        BuildCrab(root);
        BuildShark(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(3f, 0.1f, -13f);
    }

    // ---------- sea, beach and jetty ----------

    static void BuildSeaAndBeach(Transform root)
    {
        var g = Make.Group("Cove", root);
        Make.Box("Beach", new Vector3(0f, -0.5f, -28f), new Vector3(160f, 1f, 40f), Sand, g);
        Make.Box("Sea Bed", new Vector3(0f, -1.1f, 31f), new Vector3(160f, 1f, 78f), SandDark, g);
        Make.Ramp("Shore", new Vector3(0f, -0.6f, -5f), new Vector3(0f, 0f, -8f), 160f, 0.3f, SandDark, g);
        var water = Make.Box("Sea", new Vector3(0f, -0.17f, 31f), new Vector3(160f, 0.04f, 78f), Sea, g, false);
        water.GetComponent<Renderer>().sharedMaterial = Make.Glow(Sea, 0.2f, 0.95f);
        water.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        Kit.SlowZone(g, new Vector3(0f, -0.4f, 11f), new Vector3(60f, 0.5f, 38f), new Color(0.7f, 0.93f, 1f));

        // Nobody can leave the cove; a ring of rocks and dunes shows where it ends.
        Make.Wall("Invisible N", new Vector3(0f, 25f, 30.5f), new Vector3(62f, 60f, 1f), g);
        Make.Wall("Invisible S", new Vector3(0f, 25f, -30.5f), new Vector3(62f, 60f, 1f), g);
        Make.Wall("Invisible E", new Vector3(30.5f, 25f, 0f), new Vector3(1f, 60f, 62f), g);
        Make.Wall("Invisible W", new Vector3(-30.5f, 25f, 0f), new Vector3(1f, 60f, 62f), g);

        var edge = Make.Group("Edge", root);
        var rng = new System.Random(12);
        float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
        for (float x = -30f; x <= 30f; x += 4.6f) SeaRock(edge, new Vector3(x, -0.3f, 32f + R(0f, 1.5f)), R(0f, 360f), R(0.8f, 1.5f));
        for (float z = -4f; z < 31f; z += 4.6f)
            foreach (float s in new[] { -1f, 1f }) SeaRock(edge, new Vector3(s * (32f + R(0f, 1.5f)), -0.3f, z), R(0f, 360f), R(0.8f, 1.5f));
        for (float x = -36f; x <= 36f; x += 9f) Make.Ball("Dune", new Vector3(x, 0f, -36f + R(-1f, 1f)), new Vector3(15f, R(4f, 7f), 9f), Sand, edge);
        foreach (float s in new[] { -1f, 1f })
            for (float z = -28f; z < -8f; z += 7f) Make.Ball("Dune", new Vector3(s * 36f, 0f, z), new Vector3(9f, R(3f, 5f), 11f), Sand, edge);
        for (int i = 0; i < 7; i++) Palm(edge, new Vector3(-30f + i * 10f, 1.5f, -33.5f), R(6f, 8f), R(0f, 360f), false);
        // Faraway islands on the horizon.
        foreach (var p in new[] { new Vector3(-45f, -1f, 62f), new Vector3(8f, -1f, 66f), new Vector3(52f, -1f, 55f) })
            Make.Ball("Far Island", p, new Vector3(22f, 9f, 12f), Leaf, edge);
    }

    static void SeaRock(Transform g, Vector3 at, float yaw, float scale) =>
        Make.Prim(PrimitiveType.Sphere, "Sea Rock", at, new Vector3(4f, 2.6f, 3f) * scale, Stone, g, false, new Vector3(0f, yaw, 0f));

    static void BuildJetty(Transform root)
    {
        var g = Make.Group("Jetty", root);
        Make.Box("Jetty Step", new Vector3(0f, 0.14f, -9.5f), new Vector3(2.4f, 0.28f, 1f), Timber, g);
        Make.Box("Jetty Deck", new Vector3(0f, 0.45f, -4.2f), new Vector3(2.4f, 0.2f, 9.6f), Timber, g);
        for (int i = 0; i < 4; i++)
            foreach (float x in new[] { -1.25f, 1.25f })
                Make.Cyl("Jetty Post", new Vector3(x, -0.8f, -8f + i * 2.6f), 0.16f, 2f, Hull, g);
        Make.Ramp("Gangplank", new Vector3(0f, 0.55f, 0f), new Vector3(0f, MainDeck, 4.2f), 1.5f, 0.15f, Deck, g);
    }

    // ---------- the ship ----------

    static void BuildShip(Transform root)
    {
        var g = Make.Group("Ship", root);
        Make.Box("Hull", new Vector3(0f, 1f, ShipZ), new Vector3(24f, 3.8f, 8f), Hull, g);
        Make.Box("Main Deck", new Vector3(0f, MainDeck - 0.1f, ShipZ), new Vector3(24f, 0.2f, 8f), Deck, g);
        // The pointed bow is a square block turned to stand on its corner.
        Make.Box("Bow", new Vector3(12f, 0.99f, ShipZ), new Vector3(5.65f, 3.76f, 5.65f), Hull, g, true, new Vector3(0f, 45f, 0f));
        Make.Box("Bow Deck", new Vector3(12f, MainDeck - 0.13f, ShipZ), new Vector3(5.65f, 0.2f, 5.65f), Deck, g, true, new Vector3(0f, 45f, 0f));
        Make.Box("Bowsprit", new Vector3(17.5f, 3.6f, ShipZ), new Vector3(7f, 0.4f, 0.6f), Timber, g);

        // Quarterdeck at the stern, over the captain's cabin, with steps up to it.
        Make.Box("Cabin", new Vector3(-9f, 4.1f, ShipZ), new Vector3(6f, 2f, 8f), Red, g);
        Make.Box("Quarter Deck", new Vector3(-9f, QuarterDeck - 0.1f, ShipZ), new Vector3(6f, 0.2f, 8f), Deck, g);
        Make.Box("Step", new Vector3(-4.3f, MainDeck + 0.375f, 10.5f), new Vector3(1.1f, 0.75f, 2f), Timber, g);
        Make.Box("Step", new Vector3(-5.4f, MainDeck + 0.75f, 10.5f), new Vector3(1.2f, 1.5f, 2f), Timber, g);
        Make.Box("Cabin Door", new Vector3(-5.97f, 4f, 7.6f), new Vector3(0.08f, 1.7f, 1.2f), Hull, g, false);
        Color glow = new Color(1f, 0.82f, 0.45f);
        foreach (var p in new[] { new Vector3(-5.97f, 4.2f, 5.4f), new Vector3(-12.03f, 4.1f, 6f), new Vector3(-12.03f, 4.1f, 8f), new Vector3(-12.03f, 4.1f, 10f) })
            Make.Box("Cabin Window", p, new Vector3(0.08f, 0.9f, 1.1f), glow, g, false).GetComponent<Renderer>().sharedMaterial = Make.Glow(glow, 0.8f);

        // Forecastle at the front, with a crate to hop up on.
        Make.Box("Forecastle", new Vector3(9.5f, 3.8f, ShipZ), new Vector3(5f, 1.4f, 8f), Red, g);
        Make.Box("Fore Deck", new Vector3(9.5f, ForeDeck - 0.1f, ShipZ), new Vector3(5f, 0.2f, 8f), Deck, g);
        Make.Box("Crate", new Vector3(6.3f, MainDeck + 0.4f, 10f), new Vector3(0.9f, 0.8f, 0.9f), Timber, g);
        Make.Cyl("Barrel", new Vector3(-5.3f, MainDeck, 5f), 0.45f, 1.1f, Timber, g);
        Make.Cyl("Barrel", new Vector3(-4.3f, MainDeck, 4.8f), 0.45f, 1.1f, Timber, g);

        // Rails, with a gap where the gangplank comes aboard.
        float south = ShipZ - 3.9f, north = ShipZ + 3.9f;
        Rail(g, -3.75f, MainDeck, south, 4.5f);
        Rail(g, 4.25f, MainDeck, south, 5.5f);
        Rail(g, -2.75f, MainDeck, north, 6.5f);
        Rail(g, 3.75f, MainDeck, north, 6.5f);
        foreach (float z in new[] { south, north })
        {
            Rail(g, -9f, QuarterDeck, z, 6f);
            Rail(g, 9.5f, ForeDeck, z, 5f);
        }
        Make.Box("Stern Rail", new Vector3(-11.92f, QuarterDeck + 0.35f, ShipZ), new Vector3(0.16f, 0.7f, 7.6f), Timber, g);

        // Front and back masts with their sails (just for looks above deck height).
        Make.Cyl("Mast", new Vector3(9.5f, ForeDeck, ShipZ), 0.32f, 12.5f, Timber, g);
        Sail(g, new Vector3(9.9f, 10f, ShipZ), 4.5f, 7.5f);
        Sail(g, new Vector3(9.9f, 14.6f, ShipZ), 3.2f, 5.5f);
        Make.Cyl("Mast", new Vector3(-10.6f, QuarterDeck, ShipZ), 0.28f, 8.6f, Timber, g);
        Sail(g, new Vector3(-10.25f, 10.9f, ShipZ), 4f, 5.5f);

        // Stern lantern.
        var lantern = Make.Ball("Lantern", new Vector3(-11.9f, 6.9f, 5f), Vector3.one * 0.45f, glow, g);
        lantern.GetComponent<Renderer>().sharedMaterial = Make.Glow(glow, 1.5f);
        Make.Cyl("Lantern Post", new Vector3(-11.9f, 6f, 5f), 0.05f, 0.7f, Black, g, false);
        Kit.PointLight(g, new Vector3(-11.5f, 6.9f, 5f), glow, 6f, 1f, true);

        // A cargo net platform that is hauled up and down.
        var lift = Make.Box("Cargo Lift", Vector3.zero, new Vector3(1.6f, 0.3f, 1.6f), Timber, g);
        Kit.Mover(lift, new Vector3(4.8f, 3.3f, 5.8f), new Vector3(4.8f, 8.5f, 5.8f), 8f);

        // Ship's bell: jump into it to ring it.
        Make.Box("Bell Post", new Vector3(8f, ForeDeck + 0.9f, 4.7f), new Vector3(0.15f, 1.8f, 0.15f), Timber, g, false);
        Make.Box("Bell Arm", new Vector3(8f, ForeDeck + 1.8f, 5.05f), new Vector3(0.15f, 0.15f, 0.9f), Timber, g, false);
        var bell = Make.Ball("Ship's Bell", new Vector3(8f, ForeDeck + 1.4f, 5.3f), new Vector3(0.6f, 0.7f, 0.6f), Kit.Gold, g, 0.8f);
        TouchSwitch.Create(g, "Bell Switch", new Vector3(8f, ForeDeck + 0.9f, 5.3f), new Vector3(1f, 1.8f, 1f),
            () => Sfx.Play(Sfx.Tune("Ship's Bell", 0.16f, 1568f, 1568f, 0f, 1568f, 1568f), 0.4f), bell.transform).cooldown = 1f;

        BuildParrot(g, new Vector3(-11.92f, 6f, 10.4f));
    }

    static void Rail(Transform g, float x, float deck, float z, float length) =>
        Make.Box("Ship Rail", new Vector3(x, deck + 0.35f, z), new Vector3(length, 0.7f, 0.16f), Timber, g);

    /// <summary>A square sail hanging from its yard. Nothing to bump into.</summary>
    static void Sail(Transform g, Vector3 centre, float height, float width)
    {
        Make.Box("Sail", centre, new Vector3(0.15f, height, width), Canvas, g, false);
        Make.Prim(PrimitiveType.Cylinder, "Yard", centre + Vector3.up * (height * 0.5f + 0.1f), new Vector3(0.25f, width * 0.5f + 0.4f, 0.25f), Timber, g, false, new Vector3(90f, 0f, 0f));
    }

    static void BuildParrot(Transform g, Vector3 at)
    {
        var p = Make.Group("Parrot", g);
        p.localPosition = at;
        p.localRotation = Quaternion.Euler(0f, 90f, 0f); // looking forward along the ship
        Color green = new Color(0.20f, 0.75f, 0.30f), blue = new Color(0.20f, 0.45f, 0.95f), beak = new Color(1f, 0.75f, 0.2f);
        Make.Ball("Body", new Vector3(0f, 0.32f, 0f), new Vector3(0.42f, 0.62f, 0.42f), green, p);
        Make.Ball("Head", new Vector3(0f, 0.72f, 0.05f), Vector3.one * 0.36f, Red, p);
        Make.Ball("Beak", new Vector3(0f, 0.68f, 0.25f), new Vector3(0.12f, 0.16f, 0.18f), beak, p);
        Make.Box("Tail", new Vector3(0f, 0.05f, -0.25f), new Vector3(0.14f, 0.06f, 0.5f), blue, p, false, new Vector3(-35f, 0f, 0f));
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Wing", new Vector3(s * 0.21f, 0.35f, -0.03f), new Vector3(0.12f, 0.46f, 0.32f), blue, p);
            Make.Ball("Eye", new Vector3(s * 0.12f, 0.78f, 0.18f), Vector3.one * 0.07f, Color.black, p);
        }
        Vector3 pop = at + Vector3.up * 0.6f;
        TouchSwitch.Create(g, "Parrot Switch", at + new Vector3(0.7f, 0.2f, 0f), new Vector3(1.4f, 1.6f, 1.4f), () =>
        {
            Sfx.Play(Sfx.Tune("Squawk", 0.06f, 1900f, 1300f, 2100f, 1200f, 1700f), 0.3f);
            CandyPop.Spawn(pop, green, 8, 2.5f, 0.1f);
        }, p).cooldown = 1f;
    }

    /// <summary>The main mast: boards spiral up it to the crow's nest, where the robin's own nest is.</summary>
    static void BuildRigging(LevelWorld w)
    {
        var g = Make.Group("Rigging", w.root);
        Make.Cyl("Main Mast", Mast, 0.45f, NestFloor - 0.3f - MainDeck, Timber, g);

        // Each board is 1.3 m above the last, a quarter turn round. The top two stand further out, so the
        // bear can jump straight from one to the other without bumping its head on the crow's nest.
        Vector3[] dirs = { Vector3.back, Vector3.right, Vector3.forward, Vector3.left };
        for (int i = 0; i < 6; i++)
        {
            Vector3 d = dirs[i % 4];
            bool outer = i >= 4;
            Vector3 size = outer ? new Vector3(2f, 0.3f, 2f)
                : Mathf.Abs(d.x) > 0.5f ? new Vector3(1.2f, 0.3f, 2.2f) : new Vector3(2.2f, 0.3f, 1.2f);
            Make.Box(outer ? "Top Board" : Mathf.Abs(d.x) > 0.5f ? "Mast Board Side" : "Mast Board",
                Mast + d * (outer ? 3f : 1.5f) + Vector3.up * (1.3f * (i + 1) - 0.15f), size, Deck, g);
        }
        Make.Cyl("Crow's Nest", new Vector3(Mast.x, NestFloor - 0.3f, Mast.z), 1.7f, 0.3f, Timber, g);
        Kit.Nest(w, new Vector3(Mast.x, NestFloor + 0.6f, Mast.z), 180f);

        // The Jolly Roger.
        Vector3 pole = new Vector3(Mast.x, NestFloor, Mast.z + 1.5f);
        Make.Cyl("Flag Pole", pole, 0.06f, 4f, Timber, g, false);
        Make.Box("Pirate Flag", pole + new Vector3(-1.1f, 3.3f, 0f), new Vector3(2.1f, 1.3f, 0.06f), Black, g, false);
        foreach (float z in new[] { -0.05f, 0.05f })
        {
            Make.Ball("Flag Skull", pole + new Vector3(-1.1f, 3.42f, z), new Vector3(0.5f, 0.5f, 0.06f), Bone, g);
            foreach (float tilt in new[] { -30f, 30f })
                Make.Box("Flag Bone", pole + new Vector3(-1.1f, 3.05f, z), new Vector3(0.95f, 0.1f, 0.04f), Bone, g, false, new Vector3(0f, 0f, tilt));
        }
    }

    /// <summary>Turn the ship's wheel and the whale beside the ship blows: ride the water up to the sweets.</summary>
    static void BuildWheelAndWhale(Transform root)
    {
        var g = Make.Group("Helm", root);
        Vector3 at = new Vector3(-8f, QuarterDeck, ShipZ);
        Make.Box("Wheel Stand", at + new Vector3(-0.35f, 0.5f, 0f), new Vector3(0.35f, 1f, 0.5f), Timber, g);
        var wheel = Make.Group("Ship's Wheel", g);
        wheel.localPosition = at + new Vector3(-0.08f, 1.05f, 0f);
        wheel.localRotation = Quaternion.Euler(0f, 0f, 90f); // its axle (local y) points along the ship
        Make.Cyl("Wheel Rim", new Vector3(0f, -0.06f, 0f), 0.65f, 0.12f, Timber, wheel, false);
        for (int i = 0; i < 4; i++)
            Make.Box("Wheel Spoke", Vector3.zero, new Vector3(0.1f, 0.16f, 1.8f), Hull, wheel, false, new Vector3(0f, i * 45f, 0f));
        var spin = wheel.gameObject.AddComponent<SpinDown>();

        var pod = Make.Group("Whale", root);
        Color blue = new Color(0.25f, 0.42f, 0.68f);
        var body = Make.Ball("Whale Body", Whale, new Vector3(6f, 2.4f, 3.4f), blue, pod, 0.5f);
        body.AddComponent<MeshCollider>().sharedMesh = body.GetComponent<MeshFilter>().sharedMesh; // you can stand on its back
        Make.Ball("Whale Belly", Whale + new Vector3(0.35f, -0.12f, 0f), new Vector3(5.6f, 2.1f, 3.3f), new Color(0.85f, 0.92f, 0.96f), pod);
        foreach (float s in new[] { -1f, 1f })
        {
            Make.Ball("Whale Eye", Whale + new Vector3(2.1f, 0.42f, s * 1.08f), Vector3.one * 0.28f, Color.black, pod, 0.8f);
            Make.Prim(PrimitiveType.Sphere, "Whale Tail", Whale + new Vector3(-3.7f, 1.2f, s * 0.75f), new Vector3(0.9f, 0.25f, 1.7f), blue, pod, false, new Vector3(0f, s * 25f, 0f));
        }
        Make.Prim(PrimitiveType.Sphere, "Whale Tail Stem", Whale + new Vector3(-3f, 0.7f, 0f), new Vector3(1.9f, 0.7f, 0.8f), blue, pod, false, new Vector3(0f, 0f, -35f));
        Make.Cyl("Blowhole", Whale + new Vector3(0f, 1.18f, 0f), 0.25f, 0.05f, Black, pod, false);

        var jet = WaterJet.Create(pod, Whale + Vector3.up * 1.2f, 7.5f, 8.5f, new Color(0.7f, 0.92f, 1f));
        TouchSwitch.Create(g, "Wheel Switch", at + new Vector3(0.4f, 0.9f, 0f), new Vector3(1.4f, 1.8f, 1.8f), () =>
        {
            spin.Kick(420f);
            jet.TurnOn(15f);
            Sfx.Play(Sfx.Tune("Whale Song", 0.22f, 330f, 392f, 294f), 0.35f);
        });
    }

    // ---------- the beach ----------

    static void BuildBeachThings(Transform root)
    {
        var g = Make.Group("Beach Things", root);

        // Stacked crates to climb.
        const float c = 1.3f;
        for (int col = 0; col < 3; col++)
            for (int row = 0; row <= col; row++)
                Make.Box("Crate", new Vector3(-9f - col * 1.4f, c * (row + 0.5f), -20f), Vector3.one * c, Timber, g);
        foreach (var p in new[] { new Vector3(-7f, 0f, -21f), new Vector3(-13.6f, 0f, -18.4f), new Vector3(4f, 0f, -25f) })
            Make.Cyl("Barrel", p, 0.55f, 1.3f, Timber, g);

        // A giant sandcastle.
        var castle = new Vector3(15f, 0f, -20f);
        Make.Box("Sandcastle Base", castle + Vector3.up * 0.6f, new Vector3(5.4f, 1.2f, 5.4f), SandDark, g);
        Make.Box("Sandcastle Middle", castle + Vector3.up * 1.8f, new Vector3(3.4f, 1.2f, 3.4f), SandDark, g);
        Make.Cyl("Sandcastle Tower", castle + Vector3.up * 2.4f, 0.9f, 1.2f, SandDark, g);
        foreach (float x in new[] { -2.2f, 2.2f })
            foreach (float z in new[] { -2.2f, 2.2f })
                Make.Cyl("Sandcastle Turret", castle + new Vector3(x, 1.2f, z), 0.4f, 0.6f, SandDark, g);

        Drum(g, new Vector3(8f, 0f, -15f), 15f);
        Palm(g, new Vector3(-25f, 0f, -24f), 7f, 40f, true);
        Palm(g, new Vector3(-16f, 0f, -26f), 6f, 200f, true);
        Palm(g, new Vector3(24f, 0f, -14f), 7.5f, 120f, true);
        Palm(g, new Vector3(25f, 0f, -26f), 6.5f, 300f, true);

        // X marks the spot: stand on it to dig up the treasure.
        var x0 = new Vector3(-1f, 0f, -22f);
        foreach (float yaw in new[] { 45f, -45f })
            Make.Box("X Marks The Spot", x0 + Vector3.up * (yaw > 0f ? 0.02f : 0.025f), new Vector3(2.4f, 0.04f, 0.4f), Red, g, false, new Vector3(0f, yaw, 0f));
        TreasureChest.Create(g, x0 + new Vector3(0f, 0f, -1.9f), 0f, true, x0 + Vector3.up * 0.6f);

        // A rowing boat that ferries you to Skull Rock.
        var boat = Make.Box("Rowing Boat", Vector3.zero, new Vector3(1.6f, 0.5f, 2.8f), Red, g);
        Kit.Mover(boat, new Vector3(22f, -0.1f, -4.6f), new Vector3(22f, -0.1f, 9.8f), 14f);
    }

    /// <summary>A pirate's drum: jump on the skin to be bounced into the air.</summary>
    static void Drum(Transform g, Vector3 at, float launch)
    {
        Make.Cyl("Drum", at, 1f, 0.8f, Red, g);
        var skin = Make.Cyl("Drum Skin", at + Vector3.up * 0.8f, 0.95f, 0.1f, Canvas, g, false);
        Kit.Bouncer(g, at + Vector3.up * 0.8f, 0.95f, 0.12f, launch, skin.transform);
    }

    static void Palm(Transform g, Vector3 at, float height, float yaw, bool solid)
    {
        Make.Cyl("Palm Trunk", at, 0.28f, height, Timber, g, solid);
        Vector3 top = at + Vector3.up * height;
        for (int i = 0; i < 7; i++)
        {
            var rot = Quaternion.Euler(24f, yaw + i * 360f / 7f, 0f);
            Make.Box("Palm Frond", top + rot * Vector3.forward * 1.4f, new Vector3(0.8f, 0.08f, 3f), Leaf, g, false, rot.eulerAngles);
        }
        for (int i = 0; i < 3; i++)
            Make.Ball("Coconut", top + Quaternion.Euler(0f, yaw + i * 120f, 0f) * new Vector3(0f, -0.2f, 0.35f), Vector3.one * 0.34f, Hull, g);
    }

    // ---------- the two islands ----------

    static void BuildSkullIsland(Transform root)
    {
        var g = Make.Group("Skull Island", root);
        Vector3 c = SkullIsland;
        Make.Cyl("Island", new Vector3(c.x, -0.8f, c.z), 6.5f, 1.1f, Sand, g);

        // Rocks step up beside the great stone skull.
        for (int i = 0; i < 3; i++)
            Make.Cyl("Rock Step", new Vector3(18.4f, c.y, 15.2f + i * 2.3f), 0.95f, 1.2f * (i + 1), Stone, g);
        Vector3 skull = new Vector3(22.5f, c.y + 2.5f, 19.2f);
        Make.Box("Skull", skull, new Vector3(5f, 5f, 4.4f), Stone, g);
        float face = skull.z - 2.2f;
        foreach (float s in new[] { -1f, 1f })
        {
            Make.Ball("Skull Eye", new Vector3(skull.x + s * 1.15f, skull.y + 0.7f, face), new Vector3(1.4f, 1.5f, 0.5f), Black, g);
            var ember = Make.Ball("Skull Glow", new Vector3(skull.x + s * 1.15f, skull.y + 0.7f, face - 0.2f), Vector3.one * 0.4f, new Color(0.4f, 1f, 0.6f), g);
            ember.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 1f, 0.6f), 1.2f);
        }
        Make.Ball("Skull Nose", new Vector3(skull.x, skull.y - 0.45f, face), new Vector3(0.6f, 0.8f, 0.4f), Black, g);
        for (int i = 0; i < 5; i++)
            Make.Box("Skull Tooth", new Vector3(skull.x - 1.4f + i * 0.7f, skull.y - 1.75f, face - 0.05f), new Vector3(0.55f, 0.8f, 0.2f), Bone, g, false);

        var chest = new Vector3(22.5f, c.y, 15f);
        TreasureChest.Create(g, chest, 180f, false, chest + new Vector3(0f, 0.7f, -1f));
    }

    static void BuildPalmIsland(Transform root)
    {
        var g = Make.Group("Palm Island", root);
        Vector3 c = PalmIsland;
        Make.Cyl("Island", new Vector3(c.x, -0.8f, c.z), 6f, 1.1f, Sand, g);
        Palm(g, c + new Vector3(-3.4f, 0f, 1.5f), 7f, 15f, true);
        Palm(g, c + new Vector3(2.4f, 0f, 3.8f), 6f, 75f, true);
        Drum(g, c + new Vector3(0f, 0f, -2.6f), 17f);

        // A little campfire.
        Vector3 fire = c + new Vector3(3.6f, 0f, -1.2f);
        for (int i = 0; i < 6; i++)
            Make.Ball("Fire Stone", fire + Quaternion.Euler(0f, i * 60f, 0f) * Vector3.forward * 0.55f, new Vector3(0.35f, 0.25f, 0.35f), Stone, g);
        Color flame = new Color(1f, 0.6f, 0.15f);
        Make.Ball("Flame", fire + Vector3.up * 0.35f, new Vector3(0.45f, 0.8f, 0.45f), flame, g).GetComponent<Renderer>().sharedMaterial = Make.Glow(flame, 1.6f);
        Kit.PointLight(g, fire + Vector3.up * 0.8f, flame, 6f, 1.2f, true);
    }

    static void BuildSkyLife(Transform root)
    {
        // Seagulls circling over the ship.
        var flock = Make.Group("Seagulls", root);
        flock.localPosition = new Vector3(0f, 19f, ShipZ);
        for (int i = 0; i < 5; i++)
        {
            var gull = Make.Group("Seagull", flock);
            var rot = Quaternion.Euler(0f, i * 72f, 0f);
            gull.localPosition = rot * new Vector3(0f, (i % 3) * 1.3f, 9f + i * 1.5f);
            gull.localRotation = rot * Quaternion.Euler(0f, 90f, 0f); // facing the way it circles
            Make.Ball("Gull Body", Vector3.zero, new Vector3(0.3f, 0.26f, 0.9f), Color.white, gull);
            foreach (float s in new[] { -1f, 1f })
                Make.Box("Gull Wing", new Vector3(s * 0.6f, 0.12f, 0f), new Vector3(1.1f, 0.05f, 0.35f), new Color(0.85f, 0.88f, 0.92f), gull, false, new Vector3(0f, 0f, s * 16f));
        }
        flock.gameObject.AddComponent<Spin>().degreesPerSecond = 14f;

        var clouds = Make.Group("Clouds", root);
        var rng = new System.Random(6);
        for (int i = 0; i < 8; i++)
        {
            var cloud = Make.Group("Cloud", clouds);
            cloud.localPosition = new Vector3((float)rng.NextDouble() * 180f - 90f, 34f + (float)rng.NextDouble() * 12f, (float)rng.NextDouble() * 120f - 40f);
            for (int k = 0; k < 4; k++)
                Make.Ball("Puff", new Vector3(k * 3f - 4.5f, k % 2 * 0.8f, 0f), new Vector3(6f, 3f, 4f), Color.white, cloud)
                    .GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            cloud.gameObject.AddComponent<Drift>().speed = 0.6f + (float)rng.NextDouble();
        }
    }

    // ---------- the baddies ----------

    static void Hat(Transform art, Vector3 at, float size)
    {
        Make.Ball("Hat Brim", at, new Vector3(1.05f, 0.16f, 0.62f) * size, Black, art);
        Make.Ball("Hat Top", at + Vector3.up * 0.14f * size, new Vector3(0.66f, 0.5f, 0.42f) * size, Black, art);
        Make.Ball("Hat Badge", at + new Vector3(0f, 0.18f, 0.2f) * size, new Vector3(0.18f, 0.18f, 0.06f) * size, Bone, art);
    }

    static void BuildSkeleton(Transform root)
    {
        var p = Patroller.Create(Make.Group("Skeleton", root), "Skeleton Pirate", new Vector3(-2.4f, MainDeck, 10.4f), new Vector3(4.4f, MainDeck, 10.4f), 7f, 0.5f, 1.7f);
        p.popColor = Bone;
        p.waddle = 7f;
        var art = p.art;
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Cyl("Leg", new Vector3(s * 0.15f, 0f, 0f), 0.05f, 0.55f, Bone, art, false);
            Make.Ball("Boot", new Vector3(s * 0.15f, 0.07f, 0.06f), new Vector3(0.18f, 0.16f, 0.32f), Black, art);
            Make.Box("Arm", new Vector3(s * 0.36f, 0.85f, 0.1f), new Vector3(0.08f, 0.5f, 0.08f), Bone, art, false, new Vector3(-30f, 0f, s * 20f));
            Make.Ball("Eye", new Vector3(s * 0.11f, 1.37f, 0.2f), new Vector3(0.13f, 0.15f, 0.08f), Black, art);
        }
        Make.Ball("Hips", new Vector3(0f, 0.58f, 0f), new Vector3(0.42f, 0.2f, 0.26f), Bone, art);
        Make.Cyl("Spine", new Vector3(0f, 0.6f, 0f), 0.05f, 0.55f, Bone, art, false);
        for (int i = 0; i < 3; i++) Make.Ball("Rib", new Vector3(0f, 0.8f + i * 0.13f, 0f), new Vector3(0.44f + i * 0.04f, 0.07f, 0.3f), Bone, art);
        Make.Box("Sash", new Vector3(0f, 0.68f, 0f), new Vector3(0.46f, 0.1f, 0.3f), Red, art, false);
        Make.Ball("Head", new Vector3(0f, 1.36f, 0f), new Vector3(0.48f, 0.46f, 0.44f), Bone, art);
        Make.Box("Jaw", new Vector3(0f, 1.15f, 0.06f), new Vector3(0.26f, 0.1f, 0.26f), Bone, art, false);
        Make.Box("Cutlass", new Vector3(0.48f, 0.85f, 0.5f), new Vector3(0.05f, 0.12f, 0.75f), new Color(0.82f, 0.85f, 0.9f), art, false, new Vector3(-25f, 0f, 0f));
        Hat(art, new Vector3(0f, 1.6f, 0f), 0.75f);
    }

    static void BuildCrab(Transform root)
    {
        var crab = Patroller.Create(Make.Group("Pirate Crab", root), "Captain Crab", new Vector3(4f, 0f, -11.2f), new Vector3(18f, 0f, -11.2f), 10f, 0.6f, 1.1f);
        Color orange = new Color(0.95f, 0.42f, 0.18f);
        crab.popColor = orange;
        crab.waddle = 9f;
        var art = crab.art;
        Make.Ball("Shell", new Vector3(0f, 0.42f, 0f), new Vector3(1.1f, 0.6f, 0.85f), orange, art);
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Claw", new Vector3(s * 0.62f, 0.5f, 0.42f), new Vector3(0.42f, 0.3f, 0.36f), orange, art);
            Make.Cyl("Eye Stalk", new Vector3(s * 0.16f, 0.6f, 0.3f), 0.03f, 0.25f, orange, art, false);
            Make.Ball("Eye", new Vector3(s * 0.16f, 0.88f, 0.3f), Vector3.one * 0.16f, s > 0 ? Black : Color.white, art); // an eye patch on one side
            for (int leg = 0; leg < 3; leg++)
                Make.Box("Leg", new Vector3(s * 0.6f, 0.16f, -0.25f + leg * 0.22f), new Vector3(0.45f, 0.07f, 0.07f), orange, art, false, new Vector3(0f, 0f, s * -30f));
        }
        Make.Ball("Pupil", new Vector3(-0.16f, 0.88f, 0.37f), Vector3.one * 0.07f, Color.black, art);
        Hat(art, new Vector3(0f, 0.78f, -0.08f), 0.8f);
    }

    static void BuildShark(Transform root)
    {
        var shark = Patroller.Create(Make.Group("Shark", root), "Hungry Shark", new Vector3(5f, -0.6f, -2f), new Vector3(18f, -0.6f, -2f), 11f, 0.7f, 1.5f);
        Color grey = new Color(0.45f, 0.52f, 0.60f);
        shark.popColor = new Color(0.7f, 0.93f, 1f);
        shark.waddle = 5f;
        var art = shark.art;
        Make.Ball("Shark Body", new Vector3(0f, 0.4f, 0f), new Vector3(0.95f, 0.8f, 2.6f), grey, art, 0.5f);
        Make.Box("Shark Fin", new Vector3(0f, 0.95f, -0.1f), new Vector3(0.1f, 0.7f, 0.7f), grey, art, false, new Vector3(-35f, 0f, 0f));
        Make.Box("Shark Tail", new Vector3(0f, 0.6f, -1.4f), new Vector3(0.1f, 0.8f, 0.4f), grey, art, false, new Vector3(-30f, 0f, 0f));
        for (int s = -1; s <= 1; s += 2)
        {
            Make.Ball("Eye", new Vector3(s * 0.3f, 0.62f, 0.8f), Vector3.one * 0.18f, Color.white, art);
            Make.Ball("Pupil", new Vector3(s * 0.34f, 0.64f, 0.87f), Vector3.one * 0.09f, Color.black, art);
        }
    }

    // ---------- candy ----------

    static void PlaceCandy(LevelWorld w)
    {
        Vector3 OnMast(Vector3 dir, float outwards, int board) => Mast + dir * outwards + Vector3.up * (1.3f * board + 0.65f);
        Kit.Sweets(w,
            // The beach: crates, sandcastle, drum and jetty.
            new Vector3(-9f, 2f, -20f), new Vector3(-10.4f, 3.3f, -20f), new Vector3(-11.8f, 4.6f, -20f),
            new Vector3(15f, 4.3f, -20f), new Vector3(12.8f, 1.9f, -20f), new Vector3(8f, 4.6f, -15f),
            new Vector3(-22f, 0.7f, -12f), new Vector3(0f, 1.2f, -5f), new Vector3(20f, 0.7f, -24f),
            // The deck, the lift and both ends of the ship.
            new Vector3(3f, MainDeck + 0.7f, 7f), new Vector3(4.8f, 9.9f, 5.8f), new Vector3(-9f, QuarterDeck + 0.7f, 5.2f),
            new Vector3(-9f, QuarterDeck + 0.7f, 10.8f), new Vector3(10.8f, ForeDeck + 0.7f, 10.4f), new Vector3(13f, 3.8f, 6.8f),
            // Up the rigging.
            OnMast(Vector3.back, 1.5f, 1), OnMast(Vector3.right, 1.5f, 2), OnMast(Vector3.forward, 1.5f, 3),
            OnMast(Vector3.left, 1.5f, 4), OnMast(Vector3.back, 3f, 5), OnMast(Vector3.right, 3f, 6),
            // In the sea, over the whale, and on the islands.
            new Vector3(12f, 0f, -1f), new Vector3(-9f, 5f, -1f), new Vector3(18.4f, 2.2f, 15.2f), new Vector3(18.4f, 4.6f, 19.8f),
            new Vector3(25.5f, 1f, 15f), new Vector3(-24f, 1f, 15f), new Vector3(-20f, 1f, 20f));
        Kit.Golden(w,
            new Vector3(20.4f, 4.6f, ShipZ),                         // the end of the bowsprit
            new Vector3(22.5f, 6.2f, 19.2f),                         // on top of the skull
            Whale + Vector3.up * 9f,                                 // the top of the whale's spout
            PalmIsland + new Vector3(0f, 6.4f, -2.6f));              // high over the drum
    }
}

/// <summary>
/// A treasure chest whose lid flies open in a shower of gold coins when you come near. A buried one first
/// rises up out of the sand.
/// </summary>
public class TreasureChest : MonoBehaviour
{
    const float Buried = -1.35f;
    Transform art, lid;
    float rise = 1f, open, nextCoins;
    bool found;
    int coins;

    /// <param name="trigger">Where to stand to find it.</param>
    public static TreasureChest Create(Transform parent, Vector3 at, float yaw, bool buried, Vector3 trigger)
    {
        var go = new GameObject("Treasure Chest");
        go.transform.SetParent(parent, false);
        go.transform.localPosition = at;
        go.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
        var chest = go.AddComponent<TreasureChest>();
        chest.rise = buried ? 0f : 1f;

        Color wood = new Color(0.50f, 0.30f, 0.16f);
        chest.art = Make.Group("Chest", go.transform);
        if (buried) chest.art.localPosition = Vector3.up * Buried;
        Make.Box("Chest Body", new Vector3(0f, 0.4f, 0f), new Vector3(1.6f, 0.8f, 1f), wood, chest.art, !buried);
        var gold = Make.Ball("Gold", new Vector3(0f, 0.8f, 0f), new Vector3(1.3f, 0.5f, 0.75f), Kit.Gold, chest.art, 0.8f);
        gold.GetComponent<Renderer>().sharedMaterial = Make.Glow(Kit.Gold, 0.5f);
        chest.lid = Make.Group("Lid", chest.art);
        chest.lid.localPosition = new Vector3(0f, 0.8f, -0.5f); // hinged along the back
        Make.Box("Chest Lid", new Vector3(0f, 0.18f, 0.5f), new Vector3(1.6f, 0.36f, 1f), wood, chest.lid, false);
        Make.Box("Chest Lock", new Vector3(0f, 0f, 1.02f), new Vector3(0.24f, 0.28f, 0.08f), Kit.Gold, chest.lid, false);

        TouchSwitch.Create(parent, "Treasure Switch", trigger, new Vector3(1.8f, 1.6f, 1.6f), chest.Find);
        return chest;
    }

    void Find()
    {
        if (found) return;
        found = true;
        coins = 4;
        nextCoins = Time.time + (rise < 1f ? 0.9f : 0.3f);
        if (rise < 1f) CandyPop.Spawn(transform.position + Vector3.up * 0.2f, new Color(0.95f, 0.85f, 0.60f), 20, 4f, 0.16f);
        Sfx.Play(Sfx.Tune("Treasure", 0.1f, 523.25f, 659.25f, 783.99f, 1046.5f, 1318.5f), 0.4f);
    }

    void Update()
    {
        if (!found) return;
        if (rise < 1f)
        {
            rise = Mathf.MoveTowards(rise, 1f, Time.deltaTime * 1.5f);
            art.localPosition = Vector3.up * Mathf.Lerp(Buried, 0f, Mathf.SmoothStep(0f, 1f, rise));
            return;
        }
        open = Mathf.MoveTowards(open, 1f, Time.deltaTime * 2.5f);
        lid.localRotation = Quaternion.Euler(-105f * Mathf.SmoothStep(0f, 1f, open), 0f, 0f);
        if (coins > 0 && Time.time > nextCoins)
        {
            coins--;
            nextCoins = Time.time + 0.35f;
            CandyPop.Spawn(transform.position + Vector3.up, Kit.Gold, 14, 5f, 0.12f);
        }
    }
}
