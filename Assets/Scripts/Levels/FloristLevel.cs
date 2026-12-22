using UnityEngine;

/// <summary>
/// The Florist: a flower shop. Climb the stepped flower stands, ride a hanging basket, bounce off a giant tulip,
/// and hop up the heads of the giant sunflowers to the nest. Busy bees buzz about.
/// </summary>
public static class FloristLevel
{
    static readonly Color Sky = new Color(0.93f, 0.97f, 0.90f);
    static readonly Color Floor = new Color(0.80f, 0.50f, 0.38f);
    static readonly Color FloorDark = new Color(0.72f, 0.44f, 0.33f);
    static readonly Color Wall = new Color(0.78f, 0.90f, 0.78f);
    static readonly Color Terracotta = new Color(0.82f, 0.45f, 0.30f);
    static readonly Color Stem = new Color(0.30f, 0.62f, 0.28f);
    static readonly Color Sunflower = new Color(1f, 0.80f, 0.15f);
    static readonly Color Seeds = new Color(0.40f, 0.26f, 0.12f);
    static readonly Color Wood = new Color(0.70f, 0.52f, 0.34f);
    static readonly Color[] Blooms = { new Color(1f, 0.35f, 0.5f), new Color(1f, 0.85f, 0.25f), new Color(0.7f, 0.45f, 1f), Color.white, new Color(1f, 0.55f, 0.2f), new Color(0.95f, 0.25f, 0.25f) };

    // Giant sunflower heads: centre and top, climbing in a spiral to the nest.
    static readonly Vector3[] Heads =
    {
        new Vector3(6.6f, 3.4f, -4.6f), new Vector3(8.8f, 4.8f, -3.8f), new Vector3(10f, 6.2f, -6f), new Vector3(8.6f, 7.6f, -8f), new Vector3(6f, 9f, -8.6f),
    };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(50f, -50f, 0f), new Color(1f, 0.97f, 0.88f), 1.1f,
            new Color(0.80f, 0.88f, 0.80f), new Color(0.70f, 0.72f, 0.62f), new Color(0.45f, 0.40f, 0.32f), Sky, 50f, 130f, 0.5f);

        var g = Make.Group("Shop", root);
        for (int ix = 0; ix < 17; ix++)
            for (int iz = 0; iz < 14; iz++)
                if ((ix + iz) % 2 == 0)
                    Make.Box("Floor Tile", new Vector3(-16f + ix * 2f, -0.5f, -13f + iz * 2f), new Vector3(2f, 1f, 2f), Floor, g);
                else
                    Make.Box("Floor Tile", new Vector3(-16f + ix * 2f, -0.5f, -13f + iz * 2f), new Vector3(2f, 1f, 2f), FloorDark, g);
        Kit.Room(root, new Vector2(-17f, -14f), new Vector2(17f, 14f), 11f, 1f, Wall);
        var window = Make.Box("Shop Window", new Vector3(8f, 5f, -13.95f), new Vector3(10f, 6f, 0.1f), new Color(0.8f, 0.95f, 1f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.8f, 0.95f, 1f), 0.25f);
        Make.Box("Shop Door", new Vector3(-4f, 3f, -13.95f), new Vector3(3f, 6f, 0.1f), Wood, g, false);

        BuildSunflowers(w, g);
        BuildStands(g);
        BuildCounter(w, g);
        BuildTulipAndCan(w, g);
        BuildBees(root);
        BuildBuckets(g);
        PlaceCandy(w);
        w.bearStart = new Vector3(0f, 0.1f, -2f);
    }

    static void BuildSunflowers(LevelWorld w, Transform g)
    {
        Make.Cyl("Giant Pot", new Vector3(8f, 0f, -6f), 2.2f, 2f, Terracotta, g);
        Make.Cyl("Pot Rim", new Vector3(8f, 1.7f, -6f), 2.4f, 0.3f, Terracotta, g, false);
        Make.Cyl("Soil", new Vector3(8f, 2f, -6f), 2.1f, 0.02f, Seeds, g, false);
        Make.Box("Crate", new Vector3(4.6f, 0.55f, -6f), new Vector3(1.4f, 1.1f, 1.4f), Wood, g);

        for (int i = 0; i < Heads.Length; i++)
        {
            Vector3 h = Heads[i];
            float r = i == Heads.Length - 1 ? 1.5f : 1.1f;
            Vector3 stemBase = new Vector3(8f + (h.x - 8f) * 0.3f, 2f, -6f + (h.z + 6f) * 0.3f);
            Vector3 stemTop = new Vector3(h.x, h.y - 0.3f, h.z);
            var stem = Make.Box("Stem", (stemBase + stemTop) * 0.5f, new Vector3(0.22f, 0.22f, Vector3.Distance(stemBase, stemTop)), Stem, g, false);
            stem.transform.rotation = Quaternion.LookRotation(stemTop - stemBase);
            Make.Ball("Leaf", Vector3.Lerp(stemBase, stemTop, 0.45f) + new Vector3(0.4f, 0f, 0f), new Vector3(0.9f, 0.1f, 0.45f), Stem, g);

            Make.Cyl("Sunflower Head", h + Vector3.down * 0.3f, r, 0.3f, Seeds, g);
            int petals = 14;
            for (int p = 0; p < petals; p++)
            {
                float a = p / (float)petals * Mathf.PI * 2f;
                Make.Ball("Petal", h + new Vector3(Mathf.Cos(a) * (r + 0.25f), -0.15f, Mathf.Sin(a) * (r + 0.25f)), new Vector3(0.6f, 0.08f, 0.3f), Sunflower, g)
                    .transform.rotation = Quaternion.Euler(0f, -a * Mathf.Rad2Deg, 0f);
            }
        }
        Kit.Nest(w, Heads[Heads.Length - 1] + Vector3.up * 0.6f, 90f);
    }

    static void BuildStands(Transform g)
    {
        // Stepped flower stands along the west wall.
        for (int k = 1; k <= 5; k++)
        {
            float x = -17f + 0.9f * (5 - k) + 0.45f;
            Make.Box("Flower Stand", new Vector3(x, k * 0.45f, -4f), new Vector3(0.9f, k * 0.9f, 12f), Wood, g);
            for (float z = -9.4f; z < 1.6f; z += 1.2f)
                Make.Ball("Flowers", new Vector3(x, k * 0.9f + 0.25f, z), new Vector3(0.6f, 0.4f, 0.6f), Blooms[(k + (int)(z * 3f + 30f)) % Blooms.Length], g);
        }

        // A hanging basket that swings across the shop on its chain.
        var basket = Make.Group("Hanging Basket", g);
        Make.Cyl("Basket", Vector3.zero, 0.9f, 0.5f, new Color(0.55f, 0.40f, 0.25f), basket);
        Make.Ball("Trailing Flowers", new Vector3(0f, -0.2f, 0f), new Vector3(1.9f, 0.7f, 1.9f), Blooms[2], basket);
        Make.Prim(PrimitiveType.Cylinder, "Chain", new Vector3(0f, 3.4f, 0f), new Vector3(0.05f, 2.9f, 0.05f), new Color(0.4f, 0.4f, 0.42f), basket, false);
        Kit.Mover(basket.gameObject, new Vector3(-14f, 4.85f, -4f), new Vector3(-8f, 4.85f, -4f), 6f);
    }

    static void BuildCounter(LevelWorld w, Transform g)
    {
        Make.Box("Counter", new Vector3(0f, 1.5f, 7f), new Vector3(12f, 3f, 2f), Wood, g);
        Make.Box("Counter Top", new Vector3(0f, 3.02f, 7f), new Vector3(12.2f, 0.06f, 2.2f), new Color(0.92f, 0.9f, 0.85f), g, false);
        Make.Cyl("Stool", new Vector3(-7.5f, 0f, 7f), 0.7f, 1.6f, new Color(0.85f, 0.35f, 0.35f), g);

        // The till: jump on it for a ka-ching!
        var till = Make.Box("Till", new Vector3(3f, 3.5f, 7.2f), new Vector3(1.6f, 1f, 1.2f), new Color(0.3f, 0.3f, 0.35f), g, false);
        var display = Make.Box("Till Display", new Vector3(3f, 4.15f, 7.5f), new Vector3(1f, 0.3f, 0.05f), new Color(0.4f, 1f, 0.5f), g, false);
        display.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 1f, 0.5f), 1.2f);
        TouchSwitch.Create(g, "Till", new Vector3(3f, 3.6f, 7.2f), new Vector3(1.8f, 1.2f, 1.4f), () =>
        {
            Sfx.Play(Sfx.Tune("Ka-ching", 0.05f, 1568f, 2093f, 2637f), 0.45f);
            CandyPop.Spawn(new Vector3(3f, 4.3f, 7.2f), Kit.Gold, 12, 3f, 0.1f);
        }, till.transform);

        // A tall vase on the end of the counter.
        Make.Cyl("Vase", new Vector3(5.2f, 3f, 7f), 0.45f, 2.5f, new Color(0.4f, 0.6f, 0.9f), g, true, 0.8f);
        for (int i = 0; i < 5; i++)
            Make.Ball("Rose", new Vector3(5.2f + Mathf.Cos(i) * 0.3f, 5.7f + (i % 2) * 0.2f, 7f + Mathf.Sin(i) * 0.3f), Vector3.one * 0.35f, Blooms[5], g);

        // The shop bell over the door.
        var bell = Make.Ball("Shop Bell", new Vector3(-4f, 6.3f, -13.6f), new Vector3(0.5f, 0.5f, 0.5f), Kit.Gold, g, 0.9f);
        TouchSwitch.Create(g, "Door Bell", new Vector3(-4f, 1.5f, -13f), new Vector3(3f, 3f, 1.4f),
            () => Sfx.Play(Sfx.Tune("Shop Bell", 0.08f, 1318.5f, 1046.5f), 0.4f), bell.transform);
    }

    static void BuildTulipAndCan(LevelWorld w, Transform g)
    {
        // A giant tulip: its cup is springy.
        Vector3 t = new Vector3(-4f, 0f, -8f);
        Make.Cyl("Tulip Stem", t, 0.2f, 0.9f, Stem, g);
        var cup = Make.Ball("Tulip Cup", t + Vector3.up * 1.05f, new Vector3(1.8f, 0.7f, 1.8f), Blooms[5], g, 0.4f);
        for (int i = 0; i < 4; i++)
        {
            float a = i * Mathf.PI * 0.5f;
            Make.Ball("Tulip Petal", t + new Vector3(Mathf.Cos(a) * 0.7f, 1.4f, Mathf.Sin(a) * 0.7f), new Vector3(0.5f, 0.7f, 0.5f), Blooms[5], g);
        }
        Kit.Bouncer(g, t + Vector3.up * 0.9f, 0.9f, 0.3f, 15f, cup.transform);

        // A giant watering can: bump it and a fountain of water shoots up beside it. Ride it!
        Vector3 c = new Vector3(12f, 0f, 8f);
        Make.Cyl("Watering Can", c, 1.2f, 2f, new Color(0.35f, 0.7f, 0.45f), g);
        Make.Box("Can Handle", c + new Vector3(0f, 2.5f, 0f), new Vector3(0.2f, 0.2f, 2f), new Color(0.35f, 0.7f, 0.45f), g, false);
        Make.Box("Can Spout", c + new Vector3(1.4f, 1.6f, 0.6f), new Vector3(1.8f, 0.25f, 0.25f), new Color(0.35f, 0.7f, 0.45f), g, false, new Vector3(0f, -20f, 35f));
        var jet = WaterJet.Create(g, new Vector3(14f, 0.05f, 9f), 6.5f, 8f, new Color(0.6f, 0.85f, 1f));
        TouchSwitch.Create(g, "Watering Can Bump", c + Vector3.up * 1f, new Vector3(3f, 2.2f, 3f), () => jet.TurnOn(12f));
    }

    static void BuildBees(Transform root)
    {
        var g = Make.Group("Bees", root);
        Bee(g, new Vector3(-10f, 1f, 11f), new Vector3(10f, 1f, 11f), 9f);
        Bee(g, new Vector3(13f, 1f, -12f), new Vector3(13f, 1f, 2f), 7f);
    }

    static void Bee(Transform g, Vector3 a, Vector3 b, float period)
    {
        var bee = Patroller.Create(g, "Busy Bee", a, b, period, 0.5f, 1f);
        bee.popColor = Sunflower;
        bee.sound = Sfx.Tune("Buzz", 0.03f, 220f, 233f, 220f, 233f, 220f, 233f);
        bee.waddle = 12f;
        var art = bee.art;
        Make.Ball("Bee Body", new Vector3(0f, 0.5f, 0f), new Vector3(0.6f, 0.55f, 0.85f), Sunflower, art);
        foreach (float z in new[] { -0.15f, 0.12f })
            Make.Ball("Stripe", new Vector3(0f, 0.5f, z), new Vector3(0.62f, 0.57f, 0.12f), Color.black, art);
        Make.Ball("Bee Head", new Vector3(0f, 0.55f, 0.45f), Vector3.one * 0.38f, Color.black, art);
        for (int s = -1; s <= 1; s += 2)
        {
            var wing = Make.Ball("Wing", new Vector3(s * 0.3f, 0.9f, -0.05f), new Vector3(0.45f, 0.08f, 0.3f), Color.white, art);
            wing.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.9f, 0.95f, 1f), 0.6f, 0.9f);
            Make.Ball("Eye", new Vector3(s * 0.1f, 0.62f, 0.62f), Vector3.one * 0.08f, Color.white, art);
        }
        Make.Prim(PrimitiveType.Cube, "Stinger", new Vector3(0f, 0.5f, -0.5f), new Vector3(0.06f, 0.06f, 0.2f), Color.black, art, false);
    }

    static void BuildBuckets(Transform g)
    {
        // Buckets of flowers round the shop.
        Vector3[] buckets = { new Vector3(-12f, 0f, 10f), new Vector3(-10f, 0f, 12f), new Vector3(10f, 0f, 12f), new Vector3(15f, 0f, -2f), new Vector3(0f, 0f, -12f), new Vector3(2f, 0f, -12.5f) };
        for (int i = 0; i < buckets.Length; i++)
        {
            Make.Cyl("Bucket", buckets[i], 0.7f, 1f, new Color(0.7f, 0.72f, 0.75f), g, true, 0.7f);
            for (int f = 0; f < 5; f++)
            {
                float a = f / 5f * Mathf.PI * 2f;
                Vector3 p = buckets[i] + new Vector3(Mathf.Cos(a) * 0.35f, 1.6f + (f % 2) * 0.3f, Mathf.Sin(a) * 0.35f);
                Make.Cyl("Flower Stem", buckets[i] + new Vector3(Mathf.Cos(a) * 0.3f, 1f, Mathf.Sin(a) * 0.3f), 0.03f, p.y - 1f, Stem, g, false);
                Make.Ball("Bloom", p, Vector3.one * 0.4f, Blooms[(i + f) % Blooms.Length], g);
            }
        }
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Floor.
            new Vector3(-8f, 0.7f, -12f), new Vector3(14f, 0.7f, 12f), new Vector3(-12f, 0.7f, 6f), new Vector3(0f, 0.7f, 0f), new Vector3(0f, 0.7f, -8f), new Vector3(6f, 0.7f, 11f),
            // Up the sunflowers.
            new Vector3(4.6f, 1.7f, -6f), new Vector3(9.5f, 2.6f, -7.5f), Heads[0] + Vector3.up * 0.6f, Heads[1] + Vector3.up * 0.6f, Heads[2] + Vector3.up * 0.6f, Heads[3] + Vector3.up * 0.6f,
            // Counter and stool.
            new Vector3(-7.5f, 2.2f, 7f), new Vector3(-4f, 3.6f, 7f), new Vector3(0f, 3.6f, 7f),
            // Flower stands and the hanging basket.
            new Vector3(-13.85f, 2.4f, -6f), new Vector3(-15.65f, 4.2f, -2f), new Vector3(-16.55f, 5.1f, 0f), new Vector3(-11f, 5.9f, -4f),
            // Riding the watering can fountain.
            new Vector3(14f, 3.5f, 9f), new Vector3(14f, 6.5f, 9f));
        Kit.Golden(w, new Vector3(-8f, 6f, -4f), new Vector3(-4f, 5.8f, -8f), new Vector3(5.2f, 6.1f, 7f));
    }
}
