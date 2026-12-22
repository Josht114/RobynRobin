using UnityEngine;

/// <summary>The robin's and bear's outfit choices, saved between games.</summary>
public static class Customisation
{
    public struct Swatch
    {
        public string name;
        public Color color;
        public Swatch(string name, Color color) { this.name = name; this.color = color; }
    }

    public static readonly Swatch[] RobinBodies =
    {
        new Swatch("Brown", new Color(0.45f, 0.32f, 0.21f)),
        new Swatch("Grey", new Color(0.46f, 0.47f, 0.52f)),
        new Swatch("Sooty", new Color(0.20f, 0.19f, 0.22f)),
        new Swatch("Sandy", new Color(0.78f, 0.62f, 0.40f)),
        new Swatch("Sky Blue", new Color(0.36f, 0.56f, 0.82f)),
        new Swatch("Lilac", new Color(0.62f, 0.50f, 0.76f)),
    };

    public static readonly Swatch[] RobinBreasts =
    {
        new Swatch("Orange", new Color(0.95f, 0.40f, 0.12f)),
        new Swatch("Red", new Color(0.86f, 0.14f, 0.14f)),
        new Swatch("Pink", new Color(1f, 0.52f, 0.70f)),
        new Swatch("Yellow", new Color(1f, 0.82f, 0.20f)),
        new Swatch("Teal", new Color(0.18f, 0.75f, 0.72f)),
        new Swatch("Purple", new Color(0.62f, 0.30f, 0.86f)),
    };

    public static readonly Swatch[] BearFurs =
    {
        new Swatch("Snow White", new Color(0.97f, 0.97f, 0.96f)),
        new Swatch("Cream", new Color(0.98f, 0.92f, 0.78f)),
        new Swatch("Honey", new Color(0.86f, 0.64f, 0.36f)),
        new Swatch("Pink", new Color(1f, 0.80f, 0.86f)),
        new Swatch("Mint", new Color(0.76f, 0.95f, 0.85f)),
        new Swatch("Cocoa", new Color(0.50f, 0.34f, 0.24f)),
    };

    public static readonly Swatch[] Scarves =
    {
        new Swatch("None", Color.clear),
        new Swatch("Red", new Color(0.86f, 0.16f, 0.18f)),
        new Swatch("Blue", new Color(0.22f, 0.45f, 0.90f)),
        new Swatch("Green", new Color(0.25f, 0.70f, 0.30f)),
        new Swatch("Yellow", new Color(1f, 0.80f, 0.15f)),
        new Swatch("Purple", new Color(0.58f, 0.30f, 0.80f)),
    };

    public static int RobinBody { get => Get("robin_body"); set => Set("robin_body", value, RobinBodies.Length); }
    public static int RobinBreast { get => Get("robin_breast"); set => Set("robin_breast", value, RobinBreasts.Length); }
    public static int RobinHat { get => Get("robin_hat"); set => Set("robin_hat", value, Hats.Names.Length); }
    public static int BearFur { get => Get("bear_fur"); set => Set("bear_fur", value, BearFurs.Length); }
    public static int BearHat { get => Get("bear_hat"); set => Set("bear_hat", value, Hats.Names.Length); }
    public static int BearScarf { get => Get("bear_scarf"); set => Set("bear_scarf", value, Scarves.Length); }

    public static Color RobinBodyColor => RobinBodies[Mathf.Clamp(RobinBody, 0, RobinBodies.Length - 1)].color;
    public static Color RobinBreastColor => RobinBreasts[Mathf.Clamp(RobinBreast, 0, RobinBreasts.Length - 1)].color;
    public static Color BearFurColor => BearFurs[Mathf.Clamp(BearFur, 0, BearFurs.Length - 1)].color;
    public static Color BearScarfColor => Scarves[Mathf.Clamp(BearScarf, 0, Scarves.Length - 1)].color;

    static int Get(string key) => PlayerPrefs.GetInt("look_" + key, 0);

    static void Set(string key, int value, int count)
    {
        PlayerPrefs.SetInt("look_" + key, ((value % count) + count) % count);
        PlayerPrefs.Save();
    }

    public static Color Darker(Color c, float f = 0.72f) => new Color(c.r * f, c.g * f, c.b * f);
}

/// <summary>Little hats the robin and bear can wear.</summary>
public static class Hats
{
    public static readonly string[] Names = { "None", "Party Hat", "Top Hat", "Crown", "Beanie", "Bow", "Flower", "Witch Hat" };

    /// <summary>Puts hat number <paramref name="hat"/> on a head. <paramref name="top"/> is the top of the head in its local space.</summary>
    public static void Build(int hat, Transform head, Vector3 top, float scale)
    {
        if (hat <= 0 || hat >= Names.Length) return;
        var g = Make.Group("Hat", head);
        g.localPosition = top;
        g.localScale = Vector3.one * scale;

        switch (hat)
        {
            case 1: // party hat: a stack of shrinking stripes with a pompom
                Color[] stripes = { new Color(1f, 0.35f, 0.55f), new Color(0.3f, 0.7f, 1f), new Color(1f, 0.85f, 0.2f) };
                for (int i = 0; i < 6; i++)
                {
                    float r = 0.13f - i * 0.02f;
                    Make.Cyl("Party Hat", new Vector3(0f, i * 0.05f - 0.02f, 0f), r, 0.05f, stripes[i % 3], g, false);
                }
                Make.Ball("Pompom", new Vector3(0f, 0.31f, 0f), Vector3.one * 0.07f, Color.white, g);
                g.localRotation = Quaternion.Euler(0f, 0f, -12f);
                break;

            case 2: // top hat
                Color black = new Color(0.08f, 0.08f, 0.1f);
                Make.Cyl("Brim", new Vector3(0f, -0.02f, 0f), 0.2f, 0.025f, black, g, false, 0.5f);
                Make.Cyl("Crown", Vector3.zero, 0.12f, 0.24f, black, g, false, 0.5f);
                Make.Cyl("Band", new Vector3(0f, 0.01f, 0f), 0.125f, 0.05f, new Color(0.75f, 0.12f, 0.15f), g, false);
                break;

            case 3: // crown
                Color gold = new Color(1f, 0.80f, 0.2f);
                Make.Cyl("Crown", new Vector3(0f, -0.03f, 0f), 0.14f, 0.08f, gold, g, false, 0.9f);
                for (int i = 0; i < 5; i++)
                {
                    float a = i / 5f * Mathf.PI * 2f;
                    Make.Prim(PrimitiveType.Cube, "Point", new Vector3(Mathf.Cos(a) * 0.12f, 0.07f, Mathf.Sin(a) * 0.12f), new Vector3(0.05f, 0.05f, 0.05f), gold, g, false, new Vector3(45f, a * Mathf.Rad2Deg, 45f), 0.9f);
                    Make.Ball("Jewel", new Vector3(Mathf.Cos(a) * 0.135f, 0.01f, Mathf.Sin(a) * 0.135f), Vector3.one * 0.03f, i % 2 == 0 ? new Color(0.9f, 0.1f, 0.2f) : new Color(0.2f, 0.4f, 1f), g, 0.9f);
                }
                break;

            case 4: // woolly beanie with a bobble
                Color wool = new Color(0.25f, 0.55f, 0.85f);
                Make.Ball("Beanie", new Vector3(0f, -0.04f, 0f), new Vector3(0.3f, 0.2f, 0.3f), wool, g);
                Make.Cyl("Turn-up", new Vector3(0f, -0.08f, 0f), 0.155f, 0.06f, Customisation.Darker(wool, 0.8f), g, false);
                Make.Ball("Bobble", new Vector3(0f, 0.08f, 0f), Vector3.one * 0.09f, Color.white, g);
                break;

            case 5: // a big bow
                Color bow = new Color(1f, 0.35f, 0.6f);
                Make.Ball("Bow Loop", new Vector3(-0.08f, 0f, 0f), new Vector3(0.14f, 0.1f, 0.06f), bow, g, 0.4f);
                Make.Ball("Bow Loop", new Vector3(0.08f, 0f, 0f), new Vector3(0.14f, 0.1f, 0.06f), bow, g, 0.4f);
                Make.Ball("Knot", Vector3.zero, Vector3.one * 0.06f, Customisation.Darker(bow, 0.85f), g, 0.4f);
                break;

            case 6: // a daisy
                for (int i = 0; i < 8; i++)
                {
                    float a = i / 8f * Mathf.PI * 2f;
                    Make.Ball("Petal", new Vector3(Mathf.Cos(a) * 0.07f, 0f, Mathf.Sin(a) * 0.07f), new Vector3(0.08f, 0.02f, 0.05f), Color.white, g);
                }
                Make.Ball("Middle", new Vector3(0f, 0.01f, 0f), new Vector3(0.07f, 0.03f, 0.07f), new Color(1f, 0.8f, 0.15f), g);
                g.localRotation = Quaternion.Euler(0f, 0f, 20f);
                g.localPosition = top + new Vector3(0.08f, -0.03f, 0f);
                break;

            case 7: // witch hat
                Color purple = new Color(0.30f, 0.16f, 0.42f);
                Make.Cyl("Brim", new Vector3(0f, -0.02f, 0f), 0.24f, 0.02f, purple, g, false);
                for (int i = 0; i < 6; i++)
                    Make.Cyl("Cone", new Vector3(0.012f * i, i * 0.06f, 0f), 0.12f - i * 0.019f, 0.06f, purple, g, false);
                Make.Cyl("Band", Vector3.zero, 0.122f, 0.04f, new Color(0.4f, 0.85f, 0.3f), g, false);
                break;
        }
        if (Look.New) CustomDress.Hat(g, hat);
    }
}
