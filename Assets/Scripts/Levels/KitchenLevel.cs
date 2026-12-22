using UnityEngine;

/// <summary>
/// The Kitchen: a big family kitchen seen from a robin's height. Climb the chairs to the table, hop the
/// worktop past the bubbling pans, ride the steam from the kettle, and get up to the nest on top of the
/// dresser. A runaway wind-up toaster roams the floor.
/// </summary>
public static class KitchenLevel
{
    static readonly Color Sky = new Color(0.98f, 0.95f, 0.88f);
    static readonly Color TileA = new Color(0.95f, 0.93f, 0.88f);
    static readonly Color TileB = new Color(0.30f, 0.32f, 0.38f);
    static readonly Color Wall = new Color(0.98f, 0.90f, 0.70f);
    static readonly Color Cupboard = new Color(0.45f, 0.65f, 0.60f);
    static readonly Color Worktop = new Color(0.85f, 0.80f, 0.72f);
    static readonly Color Oak = new Color(0.72f, 0.52f, 0.32f);
    static readonly Color Steel = new Color(0.78f, 0.80f, 0.82f);
    static readonly Color Black = new Color(0.15f, 0.15f, 0.17f);
    static readonly Color Red = new Color(0.90f, 0.25f, 0.22f);

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(50f, 140f, 0f), new Color(1f, 0.95f, 0.85f), 1.05f,
            new Color(0.86f, 0.84f, 0.78f), new Color(0.72f, 0.66f, 0.56f), new Color(0.42f, 0.38f, 0.32f), Sky, 50f, 130f, 0.5f);

        var g = Make.Group("Kitchen", root);
        for (int ix = 0; ix < 12; ix++)
            for (int iz = 0; iz < 10; iz++)
                Make.Box("Floor Tile", new Vector3(-16.5f + ix * 3f, -0.5f, -13.5f + iz * 3f), new Vector3(3f, 1f, 3f), (ix + iz) % 2 == 0 ? TileA : TileB, g);
        Kit.Room(root, new Vector2(-18f, -15f), new Vector2(18f, 15f), 12f, 1f, Wall);
        var window = Make.Box("Window", new Vector3(0f, 7.5f, 14.95f), new Vector3(8f, 4f, 0.1f), new Color(0.7f, 0.88f, 1f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.7f, 0.88f, 1f), 0.25f);

        BuildWorktop(w, g);
        BuildTable(g);
        BuildDresser(w, g);
        BuildToaster(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(-2f, 0.1f, -10f);
    }

    /// <summary>Cupboards and worktop along the north wall, with the sink, hob, kettle and mixer.</summary>
    static void BuildWorktop(LevelWorld w, Transform g)
    {
        Make.Box("Cupboards", new Vector3(0f, 2f, 13f), new Vector3(30f, 4f, 4f), Cupboard, g);
        Make.Box("Worktop", new Vector3(0f, 4.1f, 13f), new Vector3(30.4f, 0.2f, 4.2f), Worktop, g);
        for (int i = 0; i < 10; i++)
        {
            Make.Box("Cupboard Door", new Vector3(-13.5f + i * 3f, 2f, 10.98f), new Vector3(2.8f, 3.6f, 0.05f), Customisation.Darker(Cupboard, 0.9f), g, false);
            Make.Box("Handle", new Vector3(-12.5f + i * 3f, 3.2f, 10.92f), new Vector3(0.1f, 0.8f, 0.08f), Steel, g, false);
        }
        // Wall cupboards up high: a ledge to land on.
        Make.Box("Wall Cupboards", new Vector3(-11.5f, 9.5f, 13.5f), new Vector3(7f, 3f, 3f), Cupboard, g);

        // A row of step-up tins from the floor at the west end.
        Make.Box("Biscuit Tin", new Vector3(-14f, 0.75f, 9.5f), new Vector3(2f, 1.5f, 2f), Red, g);
        Make.Box("Flour Bag", new Vector3(-14f, 1.5f, 7.2f), new Vector3(1.6f, 3f, 1.4f), Color.white, g);
        Make.Ball("Flour Label", new Vector3(-14f, 1.6f, 6.48f), new Vector3(0.8f, 0.8f, 0.05f), new Color(0.3f, 0.5f, 0.9f), g);

        // Sink with a dripping tap.
        Make.Box("Sink", new Vector3(0f, 4.1f, 13f), new Vector3(4f, 0.25f, 3f), Steel, g, false);
        Make.Box("Sink Water", new Vector3(0f, 4.15f, 13f), new Vector3(3.6f, 0.05f, 2.6f), new Color(0.6f, 0.8f, 1f), g, false);
        Make.Cyl("Tap", new Vector3(0f, 4.2f, 14.6f), 0.15f, 1.6f, Steel, g, false, 0.9f);
        Make.Box("Tap Spout", new Vector3(0f, 5.8f, 14.1f), new Vector3(0.25f, 0.25f, 1.1f), Steel, g, false);
        var drip = WaterJet.Create(g, new Vector3(0f, 4.2f, 13.6f), 6f, 8f, new Color(0.6f, 0.85f, 1f));
        var tapHandle = Make.Box("Tap Handle", new Vector3(0.8f, 5.3f, 14.6f), new Vector3(0.6f, 0.15f, 0.15f), Red, g, false);
        TouchSwitch.Create(g, "Tap Switch", new Vector3(0.8f, 5.3f, 14.3f), new Vector3(1f, 1f, 1f), () => drip.TurnOn(10f), tapHandle.transform);

        // The hob with two bubbling pans. Pans are safe to stand on.
        Make.Box("Hob", new Vector3(8f, 4.22f, 13f), new Vector3(5f, 0.05f, 3.4f), Black, g, false);
        Pan(g, new Vector3(6.8f, 4.2f, 12.6f), new Color(0.9f, 0.5f, 0.2f));
        Pan(g, new Vector3(9.2f, 4.2f, 13.4f), new Color(0.6f, 0.85f, 0.4f));

        // The kettle: jump on it to boil it, and ride the steam up to the wall cupboards.
        Make.Cyl("Kettle", new Vector3(-6f, 4.2f, 13f), 0.9f, 1.6f, Red, g, true, 0.8f);
        Make.Box("Kettle Spout", new Vector3(-5f, 5.2f, 13f), new Vector3(0.8f, 0.3f, 0.3f), Red, g, false, new Vector3(0f, 0f, 30f));
        var lid = Make.Cyl("Kettle Lid", new Vector3(-6f, 5.8f, 13f), 0.5f, 0.2f, Black, g, false);
        var steam = WaterJet.Create(g, new Vector3(-6f, 6f, 13f), 5f, 8f, new Color(0.95f, 0.95f, 0.98f));
        TouchSwitch.Create(g, "Kettle Switch", new Vector3(-6f, 6.2f, 13f), new Vector3(1.6f, 0.8f, 1.6f), () =>
        {
            steam.TurnOn(10f);
            Sfx.Play(Sfx.Tune("Kettle Whistle", 0.12f, 1760f, 1975f, 2093f, 2349f), 0.3f);
        }, lid.transform);

        // The food mixer: bump it and it whirrs.
        Make.Box("Mixer Base", new Vector3(13f, 4.7f, 13f), new Vector3(1.4f, 1f, 1.6f), Color.white, g);
        var bowl = Make.Cyl("Mixer Bowl", new Vector3(13f, 4.2f, 11.8f), 0.8f, 0.9f, Steel, g, false, 0.9f);
        Make.Box("Mixer Arm", new Vector3(13f, 6f, 12.6f), new Vector3(1f, 0.8f, 2.2f), Color.white, g);
        var spin = bowl.AddComponent<SpinDown>();
        TouchSwitch.Create(g, "Mixer Switch", new Vector3(13f, 5f, 11.5f), new Vector3(1.8f, 1.6f, 1.2f), () =>
        {
            spin.Kick(720f);
            Sfx.Play(Sfx.Tune("Whirr", 0.04f, 300f, 330f, 360f, 390f, 360f, 330f, 300f), 0.3f);
            CandyPop.Spawn(new Vector3(13f, 5.4f, 11.8f), new Color(1f, 0.9f, 0.7f), 10, 2f, 0.1f);
        });
    }

    static void Pan(Transform g, Vector3 at, Color soup)
    {
        Make.Cyl("Pan", at, 0.9f, 0.7f, Black, g, true, 0.6f);
        Make.Box("Pan Handle", at + new Vector3(0f, 0.55f, -1.3f), new Vector3(0.2f, 0.15f, 1.2f), Black, g, false);
        var top = Make.Cyl("Soup", at + Vector3.up * 0.68f, 0.8f, 0.04f, soup, g, false, 0.8f);
        top.GetComponent<Renderer>().sharedMaterial = Make.Glow(soup, 0.25f, 0.8f);
        for (int i = 0; i < 3; i++)
        {
            var bubble = Make.Ball("Bubble", at + new Vector3(Mathf.Cos(i * 2.1f) * 0.4f, 0.8f, Mathf.Sin(i * 2.1f) * 0.4f), Vector3.one * 0.2f, soup, g, 0.9f);
            bubble.AddComponent<Hover>().radius = 0.08f;
        }
    }

    /// <summary>The kitchen table and chairs in the middle of the room.</summary>
    static void BuildTable(Transform g)
    {
        Make.Box("Table Top", new Vector3(0f, 4.4f, -1f), new Vector3(10f, 0.3f, 6f), Oak, g);
        foreach (var leg in new[] { new Vector3(-4.6f, 0f, -3.6f), new Vector3(4.6f, 0f, -3.6f), new Vector3(-4.6f, 0f, 1.6f), new Vector3(4.6f, 0f, 1.6f) })
            Make.Box("Table Leg", leg + Vector3.up * 2.12f, new Vector3(0.4f, 4.25f, 0.4f), Oak, g);
        Make.Box("Tablecloth Stripe", new Vector3(0f, 4.56f, -1f), new Vector3(10f, 0.02f, 1.5f), Red, g, false);

        // Chairs: seat then back. Hop seat to table.
        foreach (var c in new[] { new Vector3(-2.5f, 0f, -5.4f), new Vector3(2.5f, 0f, -5.4f), new Vector3(-2.5f, 0f, 3.4f), new Vector3(2.5f, 0f, 3.4f) })
        {
            float back = c.z < 0f ? -1f : 1f;
            Make.Box("Chair Seat", c + new Vector3(0f, 2.6f, 0f), new Vector3(2.2f, 0.25f, 2.2f), Oak, g);
            Make.Box("Chair Back", c + new Vector3(0f, 4.4f, back * 1f), new Vector3(2.2f, 3.4f, 0.2f), Oak, g);
            Make.Box("Chair Legs", c + new Vector3(0f, 1.25f, 0f), new Vector3(1.8f, 2.5f, 1.8f), Customisation.Darker(Oak, 0.85f), g);
        }

        // On the table: a cake, a fruit bowl (bouncy jelly), cereal box tower, and a teapot.
        Make.Cyl("Cake", new Vector3(-3f, 4.55f, -1f), 1.1f, 1f, new Color(0.98f, 0.85f, 0.75f), g);
        Make.Cyl("Icing", new Vector3(-3f, 5.55f, -1f), 1.12f, 0.15f, new Color(1f, 0.55f, 0.7f), g, false);
        var cherry = Make.Ball("Cherry", new Vector3(-3f, 5.85f, -1f), Vector3.one * 0.35f, Red, g, 0.9f);
        Make.Box("Cereal Box", new Vector3(3.5f, 6.55f, -0.5f), new Vector3(1.6f, 4f, 0.8f), new Color(1f, 0.75f, 0.2f), g);
        Make.Ball("Cereal Sun", new Vector3(3.5f, 7.2f, -0.94f), new Vector3(0.9f, 0.9f, 0.05f), Red, g);
        var jelly = Make.Ball("Jelly", new Vector3(0.5f, 4.9f, -2.5f), new Vector3(1.6f, 0.9f, 1.6f), new Color(0.4f, 0.85f, 0.4f), g, 0.9f);
        jelly.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 0.85f, 0.4f), 0.3f, 0.9f);
        Kit.Bouncer(g, new Vector3(0.5f, 4.55f, -2.5f), 0.8f, 0.6f, 14f, jelly.transform);
        Make.Cyl("Teapot", new Vector3(0.5f, 4.55f, 0.8f), 0.7f, 1f, new Color(0.4f, 0.6f, 0.95f), g);
        var bell = Make.Ball("Teapot Lid", new Vector3(0.5f, 5.65f, 0.8f), new Vector3(0.7f, 0.35f, 0.7f), new Color(0.4f, 0.6f, 0.95f), g);
        TouchSwitch.Create(g, "Teapot Lid", new Vector3(0.5f, 5.9f, 0.8f), new Vector3(1f, 0.8f, 1f),
            () => Sfx.Play(Sfx.Tune("Teapot Rattle", 0.04f, 1200f, 900f, 1200f, 900f), 0.3f), bell.transform);
        cherry.AddComponent<Hover>().radius = 0.03f;
    }

    /// <summary>A tall dresser with plates on the east wall, with the nest on top.</summary>
    static void BuildDresser(LevelWorld w, Transform g)
    {
        Make.Box("Dresser Base", new Vector3(16f, 2f, -4f), new Vector3(3f, 4f, 8f), Oak, g);
        Make.Box("Dresser Top", new Vector3(16.8f, 7f, -4f), new Vector3(1.4f, 6f, 8f), Oak, g);
        for (int s = 0; s < 3; s++)
        {
            Make.Box("Shelf", new Vector3(15.6f, 5.6f + s * 2f, -4f), new Vector3(1.2f, 0.15f, 8f), Oak, g);
            // The plates stand on the lower two shelves; the top one is too close to the crown to fit them.
            for (int p = 0; p < 4 && s < 2; p++)
                Make.Cyl("Plate", new Vector3(16.05f, 6.36f + s * 2f, -6.9f + p * 1.9f), 0.7f, 0.08f, p % 2 == 0 ? Color.white : new Color(0.5f, 0.7f, 1f), g, false)
                    .transform.localRotation = Quaternion.Euler(0f, 0f, 75f);
        }
        Make.Box("Dresser Crown", new Vector3(16.5f, 10.1f, -4f), new Vector3(2f, 0.2f, 8.2f), Oak, g);
        Kit.Nest(w, new Vector3(16.3f, 10.3f, -4f), -90f);

        // Stepping stones up: bin, stool, then the dresser shelves.
        Make.Cyl("Pedal Bin", new Vector3(13f, 0f, -11f), 1f, 2.5f, Steel, g, true, 0.9f);
        var binLid = Make.Cyl("Bin Lid", new Vector3(13f, 2.5f, -11f), 1.05f, 0.15f, Steel, g, false, 0.9f);
        TouchSwitch.Create(g, "Bin Pedal", new Vector3(13f, 0.4f, -12.1f), new Vector3(1f, 0.8f, 0.6f),
            () => Sfx.Play(Sfx.Tune("Bin Clang", 0.05f, 180f, 140f), 0.4f), binLid.transform);
        Make.Cyl("Kitchen Stool", new Vector3(13f, 0f, -7f), 0.9f, 3.8f, Red, g);
    }

    /// <summary>A wind-up toaster that marches up and down the floor. Bump into it and it pings you away.</summary>
    static void BuildToaster(Transform root)
    {
        var t = Patroller.Create(Make.Group("Wind-up Toaster", root), "Wind-up Toaster", new Vector3(-12f, 0f, -11f), new Vector3(8f, 0f, -11f), 10f, 0.9f, 1.4f);
        t.popColor = Steel;
        t.sound = Sfx.Tune("Toaster Ping", 0.08f, 1568f, 1046.5f);
        Make.Box("Toaster Body", new Vector3(0f, 0.75f, 0f), new Vector3(1.5f, 1.2f, 1f), Steel, t.art);
        Make.Box("Slot", new Vector3(0f, 1.36f, 0.2f), new Vector3(1f, 0.04f, 0.15f), Black, t.art, false);
        Make.Box("Slot", new Vector3(0f, 1.36f, -0.2f), new Vector3(1f, 0.04f, 0.15f), Black, t.art, false);
        Make.Box("Toast", new Vector3(0f, 1.55f, 0.2f), new Vector3(0.8f, 0.5f, 0.1f), new Color(0.85f, 0.6f, 0.3f), t.art, false);
        Make.Box("Wind-up Key", new Vector3(0f, 0.8f, -0.7f), new Vector3(0.7f, 0.5f, 0.08f), Kit.Gold, t.art, false);
        foreach (float x in new[] { -0.4f, 0.4f })
        {
            Make.Ball("Eye", new Vector3(x, 0.95f, 0.52f), Vector3.one * 0.3f, Color.white, t.art);
            Make.Ball("Pupil", new Vector3(x, 0.95f, 0.66f), Vector3.one * 0.14f, Black, t.art);
            Make.Cyl("Foot", new Vector3(x, 0f, 0f), 0.2f, 0.15f, Black, t.art, false);
        }
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Floor.
            new Vector3(-10f, 0.7f, -6f), new Vector3(8f, 0.7f, 6f), new Vector3(-8f, 0.7f, 6f), new Vector3(0f, 0.7f, -8f), new Vector3(10f, 0.7f, -2f),
            // Chairs and table.
            new Vector3(-2.5f, 3.3f, -5.4f), new Vector3(2.5f, 3.3f, 3.4f), new Vector3(-1f, 5.2f, -1f), new Vector3(3.5f, 9.2f, -0.5f), new Vector3(-3f, 6.6f, -1f),
            // Worktop.
            new Vector3(-14f, 2.2f, 9.5f), new Vector3(-14f, 3.6f, 7.2f), new Vector3(-12f, 4.9f, 12.5f), new Vector3(-3f, 4.9f, 12f), new Vector3(4f, 4.9f, 12f),
            new Vector3(6.8f, 5.6f, 12.6f), new Vector3(9.2f, 5.6f, 13.4f), new Vector3(13f, 6.9f, 13f),
            // Up the steam and on the wall cupboards.
            new Vector3(-6f, 8f, 13f), new Vector3(-9.5f, 11.6f, 13.5f), new Vector3(-13f, 11.6f, 13.5f),
            // Up to the dresser.
            new Vector3(13f, 3.3f, -11f), new Vector3(13f, 4.6f, -7f), new Vector3(15.6f, 6.3f, -2f), new Vector3(15.6f, 8.3f, -6f));
        Kit.Golden(w, new Vector3(0.5f, 9f, -2.5f), new Vector3(-6f, 11.8f, 13f), new Vector3(0f, 9.5f, 13.6f));
    }
}
