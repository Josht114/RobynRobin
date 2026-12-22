using UnityEngine;

/// <summary>
/// The Moon: low gravity, so everyone jumps high and floats down slowly. Hop between craters and moon rocks,
/// climb the lander, and get up the gantry to the nest at the top of the rocket. A little moon buggy trundles
/// about, and the Earth hangs in the black sky.
/// </summary>
public static class MoonLevel
{
    static readonly Color Space = new Color(0.02f, 0.02f, 0.06f);
    static readonly Color Dust = new Color(0.62f, 0.62f, 0.64f);
    static readonly Color DustDark = new Color(0.48f, 0.48f, 0.52f);
    static readonly Color Rock = new Color(0.40f, 0.40f, 0.44f);
    static readonly Color Foil = new Color(0.95f, 0.78f, 0.30f);
    static readonly Color White = new Color(0.95f, 0.95f, 0.96f);
    static readonly Color RocketRed = new Color(0.88f, 0.22f, 0.20f);
    static readonly Color Metal = new Color(0.65f, 0.67f, 0.72f);

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(35f, 60f, 0f), new Color(1f, 1f, 0.97f), 1.3f,
            new Color(0.30f, 0.32f, 0.45f), new Color(0.26f, 0.26f, 0.32f), new Color(0.15f, 0.15f, 0.18f), Space, 60f, 160f, 0.9f);

        var g = Make.Group("Moon", root);
        Make.Cyl("Moon Ground", new Vector3(0f, -1f, 0f), 30f, 1f, Dust, g);
        // Invisible walls in a ring so nobody floats off the edge.
        for (int i = 0; i < 24; i++)
        {
            float a = i / 24f * 360f;
            Vector3 dir = Quaternion.Euler(0f, a, 0f) * Vector3.forward;
            Make.Wall("Edge", dir * 28.5f + Vector3.up * 20f, new Vector3(8f, 40f, 1f), g);
            g.GetChild(g.childCount - 1).localRotation = Quaternion.Euler(0f, a, 0f);
            Make.Ball("Edge Rock", dir * 27.5f + Vector3.up * 0.3f, new Vector3(6f, 2.5f + (i % 3), 3f), i % 2 == 0 ? Rock : DustDark, g)
                .transform.localRotation = Quaternion.Euler(0f, a, 0f);
        }

        BuildSky(g);
        BuildCraters(g);
        BuildRocks(g);
        BuildLander(g);
        BuildRocket(w, g);
        BuildBuggy(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(2f, 0.1f, -14f);
    }

    static void BuildSky(Transform g)
    {
        // The Earth.
        var earth = Make.Ball("Earth", new Vector3(-60f, 55f, 120f), Vector3.one * 28f, new Color(0.25f, 0.5f, 0.95f), g);
        earth.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.25f, 0.5f, 0.95f), 0.9f);
        var land = Make.Ball("Continent", new Vector3(-56f, 58f, 106.5f), new Vector3(9f, 7f, 1f), new Color(0.3f, 0.75f, 0.35f), g);
        land.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.3f, 0.75f, 0.35f), 0.9f);
        var cloud = Make.Ball("Cloud", new Vector3(-65f, 50f, 106.8f), new Vector3(8f, 2.5f, 1f), Color.white, g);
        cloud.GetComponent<Renderer>().sharedMaterial = Make.Glow(Color.white, 0.9f);
        foreach (var r in new[] { earth, land, cloud }) r.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;

        // Stars on a big dome.
        var stars = Make.Group("Stars", g);
        var rng = new System.Random(11);
        var starMat = Make.Glow(Color.white, 2f);
        for (int i = 0; i < 160; i++)
        {
            Vector3 dir = new Vector3((float)rng.NextDouble() * 2f - 1f, (float)rng.NextDouble() * 0.9f + 0.1f, (float)rng.NextDouble() * 2f - 1f).normalized;
            var star = Make.Prim(PrimitiveType.Cube, "Star", dir * 140f, Vector3.one * (0.4f + (float)rng.NextDouble() * 0.6f), Color.white, stars, false);
            var r = star.GetComponent<Renderer>();
            r.sharedMaterial = starMat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        RenderSettings.fogStartDistance = 200f;
        RenderSettings.fogEndDistance = 400f;
    }

    /// <summary>Craters: a raised rim to stand on, with a dip in the middle. One has a springy moon-jelly in it.</summary>
    static void BuildCraters(Transform g)
    {
        Crater(g, new Vector3(-12f, 0f, -6f), 4f);
        Crater(g, new Vector3(10f, 0f, -10f), 3f);
        Crater(g, new Vector3(-6f, 0f, 14f), 5f);
        Crater(g, new Vector3(18f, 0f, 10f), 3.5f);

        var blob = Make.Ball("Moon Jelly", new Vector3(-6f, 0.4f, 14f), new Vector3(2.2f, 0.9f, 2.2f), new Color(0.5f, 1f, 0.8f), g, 0.9f);
        blob.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.5f, 1f, 0.8f), 0.8f, 0.9f);
        Kit.Bouncer(g, new Vector3(-6f, 0f, 14f), 1.1f, 0.6f, 13f, blob.transform);
    }

    static void Crater(Transform g, Vector3 at, float r)
    {
        Make.Cyl("Crater Floor", at + Vector3.down * 0.02f, r, 0.05f, DustDark, g, false);
        int parts = Mathf.RoundToInt(r * 4f);
        for (int i = 0; i < parts; i++)
        {
            float a = i / (float)parts * 360f;
            Vector3 dir = Quaternion.Euler(0f, a, 0f) * Vector3.forward;
            Make.Box("Crater Rim", at + dir * r + Vector3.up * 0.3f, new Vector3(1.8f, 0.9f, 1.2f), Dust, g, true, new Vector3(0f, a, 0f));
        }
    }

    static void BuildRocks(Transform g)
    {
        // A trail of moon rocks, each a bit higher, from the start to the lander.
        Vector3[] rocks =
        {
            new Vector3(-3f, 0f, -8f), new Vector3(-6.5f, 0f, -2f), new Vector3(-9f, 0f, 3.5f), new Vector3(-13f, 0f, 7f),
            new Vector3(4f, 0f, 4f), new Vector3(13f, 0f, 1f), new Vector3(20f, 0f, -4f),
        };
        float[] heights = { 1.5f, 2.6f, 3.8f, 2.2f, 1.8f, 3f, 4.2f };
        for (int i = 0; i < rocks.Length; i++)
        {
            Make.Box("Moon Rock", rocks[i] + Vector3.up * heights[i] * 0.5f, new Vector3(2.4f, heights[i], 2.2f), i % 2 == 0 ? Rock : DustDark, g, true, new Vector3(0f, i * 37f, 0f));
            Make.Ball("Rock Lump", rocks[i] + new Vector3(0.6f, heights[i], 0.3f), new Vector3(1.2f, 0.5f, 1f), Rock, g);
        }

        // Floating space rocks that drift up and down, near the rocket.
        for (int i = 0; i < 3; i++)
        {
            var floater = Make.Group("Floating Rock", g);
            Make.Box("Floating Rock", Vector3.zero, new Vector3(2f, 0.6f, 2f), DustDark, floater, true, new Vector3(0f, i * 40f, 0f));
            Vector3 a = new Vector3(6f - i * 3f, 4f + i * 2.4f, 17f + i * 0.5f);
            Kit.Mover(floater.gameObject, a, a + Vector3.up * 1.2f, 5f + i);
        }
    }

    /// <summary>A golden-foil lunar lander on four legs. Land on the top hatch to beep its radio.</summary>
    static void BuildLander(Transform g)
    {
        Vector3 at = new Vector3(-14f, 0f, 12f);
        foreach (var leg in new[] { new Vector3(-2f, 0f, -2f), new Vector3(2f, 0f, -2f), new Vector3(-2f, 0f, 2f), new Vector3(2f, 0f, 2f) })
        {
            Make.Cyl("Lander Foot", at + leg, 0.5f, 0.15f, Metal, g, false);
            var strut = Make.Box("Lander Leg", at + leg * 0.75f + Vector3.up * 1.3f, new Vector3(0.15f, 2.8f, 0.15f), Metal, g, false);
            strut.transform.LookAt(at + Vector3.up * 2.6f);
            strut.transform.Rotate(90f, 0f, 0f);
        }
        Make.Box("Lander Base", at + Vector3.up * 3f, new Vector3(3.4f, 1.6f, 3.4f), Foil, g);
        Make.Box("Lander Cabin", at + Vector3.up * 4.7f, new Vector3(2.4f, 1.8f, 2.4f), White, g);
        var window = Make.Box("Lander Window", at + new Vector3(0f, 5f, -1.22f), new Vector3(0.8f, 0.6f, 0.05f), new Color(0.4f, 0.8f, 1f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 0.8f, 1f), 1.2f);
        Make.Cyl("Antenna", at + new Vector3(0.7f, 5.6f, 0.7f), 0.05f, 1.2f, Metal, g, false);
        var dish = Make.Ball("Dish", at + new Vector3(0.7f, 6.8f, 0.7f), new Vector3(0.9f, 0.2f, 0.9f), White, g);
        Make.Cyl("Hatch", at + Vector3.up * 5.6f, 0.6f, 0.12f, Metal, g, false);
        TouchSwitch.Create(g, "Lander Radio", at + Vector3.up * 6f, new Vector3(2.2f, 0.8f, 2.2f), () =>
        {
            Sfx.Play(Sfx.Tune("Radio Beeps", 0.07f, 1760f, 0f, 1760f, 0f, 2349f), 0.35f);
            CandyPop.Spawn(at + Vector3.up * 7f, new Color(0.4f, 0.8f, 1f), 10, 2f, 0.1f);
        }, dish.transform);

        // A flag beside it.
        Make.Cyl("Flag Pole", at + new Vector3(4f, 0f, -3f), 0.08f, 4.5f, Metal, g);
        Make.Box("Flag", at + new Vector3(4.9f, 4f, -3f), new Vector3(1.7f, 1f, 0.05f), RocketRed, g, false);
        Make.Ball("Flag Robin", at + new Vector3(4.9f, 4f, -3.04f), new Vector3(0.5f, 0.5f, 0.02f), White, g);
    }

    /// <summary>The rocket on its launch pad, with a gantry of platforms and the nest in the nose.</summary>
    static void BuildRocket(LevelWorld w, Transform g)
    {
        Vector3 at = new Vector3(4f, 0f, 22f);
        Make.Cyl("Launch Pad", at, 5f, 0.6f, Metal, g);
        Make.Cyl("Rocket Body", at + Vector3.up * 0.6f, 2f, 11f, White, g, true, 0.6f);
        for (int i = 0; i < 3; i++)
            Make.Cyl("Rocket Stripe", at + Vector3.up * (2.5f + i * 3.5f), 2.03f, 0.5f, RocketRed, g, false);
        for (int i = 0; i < 4; i++)
        {
            float a = i * 90f + 45f;
            Vector3 dir = Quaternion.Euler(0f, a, 0f) * Vector3.forward;
            Make.Box("Rocket Fin", at + dir * 2.4f + Vector3.up * 2f, new Vector3(0.25f, 2.8f, 1.6f), RocketRed, g, false, new Vector3(0f, a + 90f, 0f));
        }
        var porthole = Make.Cyl("Porthole", at + new Vector3(0f, 8f, -2.02f), 0.6f, 0.05f, new Color(0.4f, 0.8f, 1f), g, false);
        porthole.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        porthole.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 0.8f, 1f), 1.2f);
        // Nose cone: stacked shrinking cylinders, with the nest sat on a flat top.
        for (int i = 0; i < 4; i++)
            Make.Cyl("Nose Cone", at + Vector3.up * (11.6f + i * 0.5f), 1.9f - i * 0.4f, 0.5f, RocketRed, g);
        Kit.Nest(w, at + Vector3.up * 14.3f, 180f);

        // The gantry beside it: a tower with platforms every few metres.
        Vector3 tower = at + new Vector3(5f, 0f, 0f);
        foreach (var c in new[] { new Vector3(-1.2f, 0f, -1.2f), new Vector3(1.2f, 0f, -1.2f), new Vector3(-1.2f, 0f, 1.2f), new Vector3(1.2f, 0f, 1.2f) })
            Make.Box("Gantry Post", tower + c + Vector3.up * 6.5f, new Vector3(0.25f, 13f, 0.25f), RocketRed, g, false);
        for (int i = 0; i < 5; i++)
        {
            float h = 2.4f + i * 2.4f;
            Vector3 offset = i % 2 == 0 ? new Vector3(0f, 0f, -1.4f) : new Vector3(0f, 0f, 1.4f);
            Make.Box("Gantry Platform", tower + offset + Vector3.up * h, new Vector3(3f, 0.25f, 2.2f), Metal, g);
        }
        Make.Box("Gantry Arm", tower + new Vector3(-2.4f, 12.6f, 0f), new Vector3(2.8f, 0.25f, 1.4f), Metal, g);

        // The big red launch button: press it and the engines roar (with a rocket-blast lift beside the pad).
        var jet = WaterJet.Create(g, at + new Vector3(-6.5f, 0.05f, -2f), 10f, 10f, new Color(1f, 0.6f, 0.2f));
        Make.Box("Control Box", at + new Vector3(-8f, 0.6f, -6f), new Vector3(1.6f, 1.2f, 1.2f), Metal, g);
        var button = Make.Cyl("Launch Button", at + new Vector3(-8f, 1.2f, -6f), 0.45f, 0.25f, RocketRed, g, false);
        var flame = Kit.PointLight(g, at + new Vector3(0f, 0.8f, 0f), new Color(1f, 0.6f, 0.2f), 14f, 0f, true);
        TouchSwitch.Create(g, "Launch Button", at + new Vector3(-8f, 1.6f, -6f), new Vector3(1.2f, 0.8f, 1.2f), () =>
        {
            jet.TurnOn(12f);
            flame.intensity = 3f;
            Sfx.Play(Sfx.Tune("Countdown", 0.25f, 523f, 0f, 523f, 0f, 523f, 0f, 1046f), 0.4f);
        }, button.transform);
    }

    /// <summary>A little moon buggy that drives back and forth. Don't get run over!</summary>
    static void BuildBuggy(Transform root)
    {
        var b = Patroller.Create(Make.Group("Moon Buggy", root), "Moon Buggy", new Vector3(-16f, 0f, -19f), new Vector3(16f, 0f, -19f), 14f, 1.2f, 1.6f);
        b.popColor = Dust;
        b.waddle = 2f;
        b.sound = Sfx.Tune("Buggy Beep", 0.06f, 880f, 660f);
        Make.Box("Buggy Body", new Vector3(0f, 0.9f, 0f), new Vector3(1.6f, 0.5f, 2.4f), White, b.art);
        Make.Box("Buggy Seat", new Vector3(0f, 1.35f, -0.3f), new Vector3(1.2f, 0.4f, 0.8f), Foil, b.art);
        foreach (var wheel in new[] { new Vector3(-0.95f, 0.45f, -0.85f), new Vector3(0.95f, 0.45f, -0.85f), new Vector3(-0.95f, 0.45f, 0.85f), new Vector3(0.95f, 0.45f, 0.85f) })
            Make.Prim(PrimitiveType.Cylinder, "Wheel", wheel, new Vector3(0.9f, 0.15f, 0.9f), Rock, b.art, false, new Vector3(0f, 0f, 90f));
        Make.Cyl("Aerial", new Vector3(0.6f, 1.1f, -1f), 0.03f, 1.4f, Metal, b.art, false);
        var tip = Make.Ball("Aerial Light", new Vector3(0.6f, 2.55f, -1f), Vector3.one * 0.2f, RocketRed, b.art);
        tip.GetComponent<Renderer>().sharedMaterial = Make.Glow(RocketRed, 2f);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Vector3 rocket = new Vector3(4f, 0f, 22f), tower = rocket + new Vector3(5f, 0f, 0f);
        Kit.Sweets(w,
            // Ground and craters.
            new Vector3(0f, 0.7f, -6f), new Vector3(-12f, 0.7f, -6f), new Vector3(10f, 0.7f, -10f), new Vector3(18f, 0.7f, 10f), new Vector3(-16f, 0.7f, -1f), new Vector3(14f, 0.7f, -16f),
            // Moon rocks.
            new Vector3(-3f, 2.1f, -8f), new Vector3(-6.5f, 3.2f, -2f), new Vector3(-9f, 4.4f, 3.5f), new Vector3(4f, 2.4f, 4f), new Vector3(13f, 3.6f, 1f), new Vector3(20f, 4.8f, -4f),
            // High up off the moon jelly.
            new Vector3(-6f, 6f, 14f),
            // The lander.
            new Vector3(-14f, 4.4f, 10.5f), new Vector3(-14f, 6.3f, 12f),
            // The gantry.
            tower + new Vector3(0f, 3f, -1.4f), tower + new Vector3(0f, 5.4f, 1.4f), tower + new Vector3(0f, 7.8f, -1.4f), tower + new Vector3(0f, 10.2f, 1.4f), tower + new Vector3(0f, 12.6f, -1.4f),
            // On the floating rocks.
            new Vector3(6f, 6.2f, 17f), new Vector3(3f, 8.6f, 17.5f), new Vector3(0f, 11f, 18f));
        Kit.Golden(w, new Vector3(-14f, 8f, 12f), rocket + new Vector3(-6.5f, 9f, -2f), new Vector3(20f, 8f, -4f));
    }
}
