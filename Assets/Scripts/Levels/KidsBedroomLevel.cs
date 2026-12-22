using UnityEngine;

/// <summary>
/// Kids' Bedroom: a playroom full of toys. Climb the bunk bed ladder, ride the toy train, bounce off the
/// jack-in-the-box, and scale the toy castle to the nest on its tallest tower. A wind-up robot patrols the rug.
/// </summary>
public static class KidsBedroomLevel
{
    static readonly Color Sky = new Color(0.90f, 0.92f, 1f);
    static readonly Color Floor = new Color(0.78f, 0.62f, 0.45f);
    static readonly Color Wall = new Color(0.70f, 0.85f, 1f);
    static readonly Color Pine = new Color(0.85f, 0.70f, 0.48f);
    static readonly Color Castle = new Color(0.80f, 0.78f, 0.88f);
    static readonly Color Roof = new Color(0.55f, 0.35f, 0.85f);
    static readonly Color Duvet = new Color(1f, 0.55f, 0.35f);
    static readonly Color Duvet2 = new Color(0.35f, 0.70f, 0.95f);
    static readonly Color Black = new Color(0.12f, 0.12f, 0.14f);
    static readonly Color[] Toys = { new Color(1f, 0.3f, 0.35f), new Color(0.3f, 0.6f, 1f), new Color(1f, 0.85f, 0.2f), new Color(0.35f, 0.8f, 0.4f), new Color(0.75f, 0.45f, 1f), new Color(1f, 0.55f, 0.2f) };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(55f, 210f, 0f), new Color(1f, 0.96f, 0.9f), 1.05f,
            new Color(0.80f, 0.84f, 0.95f), new Color(0.72f, 0.68f, 0.70f), new Color(0.42f, 0.36f, 0.32f), Sky, 50f, 130f, 0.5f);

        var g = Make.Group("Bedroom", root);
        for (int i = 0; i < 16; i++)
            Make.Box("Floorboard", new Vector3(-15f + i * 2f, -0.5f, 0f), new Vector3(2f, 1f, 26f), i % 2 == 0 ? Floor : Customisation.Darker(Floor, 0.93f), g);
        Kit.Room(root, new Vector2(-16f, -13f), new Vector2(16f, 13f), 11f, 1f, Wall);
        Make.Cyl("Rug", new Vector3(0f, 0f, -1f), 6f, 0.04f, new Color(1f, 0.85f, 0.4f), g, false);
        Make.Cyl("Rug Ring", new Vector3(0f, 0.01f, -1f), 4f, 0.04f, new Color(0.95f, 0.5f, 0.6f), g, false);
        var window = Make.Box("Window", new Vector3(0f, 6.5f, 12.95f), new Vector3(6f, 4f, 0.1f), new Color(0.75f, 0.9f, 1f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.75f, 0.9f, 1f), 0.25f);
        // Wallpaper dots.
        for (int i = 0; i < 24; i++)
            Make.Ball("Wallpaper Spot", new Vector3(-15f + (i % 12) * 2.7f, 3f + (i / 12) * 4f + (i % 2), -12.95f), new Vector3(0.6f, 0.6f, 0.05f), Toys[i % Toys.Length], g);

        BuildCastle(w, g);
        BuildBunkBed(g);
        BuildTrain(g);
        BuildToys(g);
        BuildRobot(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(1.5f, 0.1f, -6f);
    }

    /// <summary>A big toy castle in the north-west corner: walls, then towers, each a bit taller.</summary>
    static void BuildCastle(LevelWorld w, Transform g)
    {
        // Two ABC blocks to start the climb.
        Block(g, new Vector3(-4.8f, 0f, 6f), 1.4f, 0);
        Block(g, new Vector3(-4.8f, 1.4f, 6f), 1.4f, 1);
        Block(g, new Vector3(-6.2f, 0f, 6f), 1.4f, 2);

        Make.Box("Castle Wall", new Vector3(-10f, 1.5f, 6.5f), new Vector3(6f, 3f, 1.2f), Castle, g);
        for (int i = 0; i < 5; i++)
            Make.Box("Battlement", new Vector3(-12.6f + i * 1.3f, 3.25f, 6.0f), new Vector3(0.6f, 0.5f, 0.3f), Castle, g, false);
        Make.Box("Castle Gate", new Vector3(-10f, 1f, 5.88f), new Vector3(1.6f, 2f, 0.05f), Pine, g, false);
        Tower(g, new Vector3(-13.5f, 0f, 6.5f), 1.4f, 4.6f);
        Tower(g, new Vector3(-13.5f, 0f, 9.5f), 1.4f, 6.2f);
        Make.Box("Castle Wall", new Vector3(-13.5f, 1.5f, 11f), new Vector3(1.2f, 3f, 3f), Castle, g);
        Tower(g, new Vector3(-11f, 0f, 10.5f), 1.8f, 7.8f);
        Kit.Nest(w, new Vector3(-11f, 8.4f, 10.5f), 135f);
        // A flag on the keep.
        Make.Cyl("Flag Pole", new Vector3(-12.3f, 7.8f, 11.6f), 0.05f, 2f, Pine, g, false);
        Make.Box("Flag", new Vector3(-11.8f, 9.4f, 11.6f), new Vector3(0.9f, 0.5f, 0.04f), Toys[0], g, false);
    }

    static void Tower(Transform g, Vector3 at, float r, float height)
    {
        Make.Cyl("Castle Tower", at, r, height, Castle, g);
        for (int i = 0; i < 6; i++)
        {
            float a = i / 6f * Mathf.PI * 2f;
            Make.Box("Battlement", at + new Vector3(Mathf.Cos(a) * (r - 0.15f), height + 0.2f, Mathf.Sin(a) * (r - 0.15f)), new Vector3(0.35f, 0.4f, 0.35f), Castle, g, false);
        }
        var window = Make.Box("Tower Window", at + new Vector3(0f, height - 1.2f, -r - 0.01f), new Vector3(0.4f, 0.7f, 0.04f), new Color(1f, 0.85f, 0.4f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.85f, 0.4f), 0.8f);
    }

    static void Block(Transform g, Vector3 bottom, float size, int i)
    {
        Make.Box("Toy Block", bottom + Vector3.up * size * 0.5f, Vector3.one * size, Toys[i % Toys.Length], g);
        Make.Box("Block Letter", bottom + new Vector3(0f, size * 0.5f, -size * 0.5f - 0.01f), new Vector3(size * 0.5f, size * 0.5f, 0.03f), Color.white, g, false);
    }

    /// <summary>Bunk beds on the east wall with a ladder up to the top bunk.</summary>
    static void BuildBunkBed(Transform g)
    {
        Vector3 c = new Vector3(13f, 0f, 6f); // middle of the bed, on the floor
        foreach (var corner in new[] { new Vector3(-2.1f, 0f, -4.1f), new Vector3(2.1f, 0f, -4.1f), new Vector3(-2.1f, 0f, 4.1f), new Vector3(2.1f, 0f, 4.1f) })
            Make.Box("Bunk Post", c + corner + Vector3.up * 3.6f, new Vector3(0.35f, 7.2f, 0.35f), Pine, g);
        Make.Box("Bottom Bunk", c + Vector3.up * 0.9f, new Vector3(4f, 1.2f, 8f), Pine, g);
        Make.Box("Bottom Duvet", c + Vector3.up * 1.75f, new Vector3(3.8f, 0.5f, 7.8f), Duvet, g);
        Make.Ball("Pillow", c + new Vector3(0f, 2.15f, 3.2f), new Vector3(2.4f, 0.5f, 1.2f), Color.white, g);
        Make.Box("Top Bunk", c + Vector3.up * 4.4f, new Vector3(4f, 0.4f, 8f), Pine, g);
        Make.Box("Top Duvet", c + Vector3.up * 4.85f, new Vector3(3.8f, 0.5f, 7.8f), Duvet2, g);
        Make.Ball("Pillow", c + new Vector3(0f, 5.25f, 3.2f), new Vector3(2.4f, 0.5f, 1.2f), Color.white, g);
        Make.Box("Safety Rail", c + new Vector3(-1.95f, 5.6f, 0.8f), new Vector3(0.2f, 0.6f, 5f), Pine, g);
        // Ladder at the foot of the bed: rungs stick out so you can hop up them.
        for (int i = 0; i < 4; i++)
            Make.Box("Ladder Rung", c + new Vector3(-0.8f, 1.3f * (i + 1) - 0.2f, -4.6f), new Vector3(1.4f, 0.2f, 0.8f), Customisation.Darker(Pine, 0.85f), g);
        // A shelf above the top bunk, with a row of toy cars.
        Make.Box("Shelf", new Vector3(15.2f, 7.4f, 6f), new Vector3(1.6f, 0.2f, 6f), Pine, g);
        for (int i = 0; i < 4; i++)
            Make.Box("Toy Car", new Vector3(15.3f, 7.75f, 3.8f + i * 1.4f), new Vector3(0.6f, 0.5f, 1f), Toys[i], g, false);
    }

    /// <summary>A toy train that runs back and forth along its track. Ride it!</summary>
    static void BuildTrain(Transform g)
    {
        float z = -9.5f;
        Make.Box("Rail", new Vector3(0f, 0.05f, z - 0.6f), new Vector3(24f, 0.1f, 0.15f), new Color(0.5f, 0.5f, 0.55f), g, false);
        Make.Box("Rail", new Vector3(0f, 0.05f, z + 0.6f), new Vector3(24f, 0.1f, 0.15f), new Color(0.5f, 0.5f, 0.55f), g, false);
        for (int i = 0; i < 24; i++)
            Make.Box("Sleeper", new Vector3(-11.5f + i, 0.03f, z), new Vector3(0.4f, 0.06f, 1.8f), Pine, g, false);

        var train = Make.Group("Toy Train", g);
        Make.Box("Engine", new Vector3(1.4f, 0.9f, 0f), new Vector3(2f, 1.3f, 1.6f), Toys[0], train);
        Make.Box("Cab", new Vector3(0.7f, 2f, 0f), new Vector3(0.9f, 1f, 1.5f), Toys[1], train);
        Make.Cyl("Chimney", new Vector3(2f, 1.55f, 0f), 0.25f, 0.7f, Black, train, false);
        Make.Box("Carriage", new Vector3(-1.2f, 0.75f, 0f), new Vector3(2.4f, 1f, 1.6f), Toys[2], train);
        Make.Box("Carriage 2", new Vector3(-3.8f, 0.75f, 0f), new Vector3(2.4f, 1f, 1.6f), Toys[3], train);
        foreach (float x in new[] { -4.6f, -3f, -2f, -0.4f, 0.8f, 2f })
            foreach (float side in new[] { -0.85f, 0.85f })
                Make.Prim(PrimitiveType.Cylinder, "Wheel", new Vector3(x, 0.3f, side), new Vector3(0.5f, 0.06f, 0.5f), Black, train, false, new Vector3(90f, 0f, 0f));
        Kit.Mover(train.gameObject, new Vector3(-6f, 0f, z), new Vector3(8f, 0f, z), 9f);

        // A whistle button at the end of the track.
        var button = Make.Cyl("Whistle Button", new Vector3(13f, 0f, z), 0.5f, 0.25f, Toys[0], g, false);
        TouchSwitch.Create(g, "Whistle Button", new Vector3(13f, 0.6f, z), new Vector3(1.2f, 1.2f, 1.2f),
            () => Sfx.Play(Sfx.Tune("Choo Choo", 0.18f, 880f, 0f, 784f, 0f, 880f, 784f), 0.35f), button.transform);
    }

    static void BuildToys(Transform g)
    {
        // Jack-in-the-box: jump on the lid and he springs up and throws you high.
        Vector3 j = new Vector3(4f, 0f, 4f);
        Make.Box("Jack Box", j + Vector3.up * 0.8f, new Vector3(1.8f, 1.6f, 1.8f), Toys[4], g);
        var jack = Make.Group("Jack", g);
        jack.localPosition = j + Vector3.up * 1.6f;
        Make.Ball("Jack Head", new Vector3(0f, 0.35f, 0f), new Vector3(1f, 0.7f, 1f), new Color(1f, 0.85f, 0.75f), jack);
        Make.Ball("Jack Nose", new Vector3(0f, 0.4f, -0.5f), Vector3.one * 0.25f, Toys[0], jack);
        Make.Cyl("Jack Hat", new Vector3(0f, 0.65f, 0f), 0.35f, 0.5f, Toys[2], jack, false);
        Kit.Bouncer(g, j + Vector3.up * 1.6f, 0.85f, 0.25f, 15f, jack);
        TouchSwitch.Create(g, "Jack Tune", j + Vector3.up * 2.1f, new Vector3(1.8f, 0.8f, 1.8f),
            () => Sfx.Play(Sfx.Tune("Jack Pop", 0.1f, 523f, 659f, 784f, 1046f), 0.35f)).cooldown = 1f;

        // A big spinning top: bump it to spin it.
        var top = Make.Group("Spinning Top", g);
        top.localPosition = new Vector3(-3f, 0f, -3f);
        Make.Cyl("Top Point", Vector3.zero, 0.2f, 0.4f, Black, top, false);
        Make.Ball("Top Body", new Vector3(0f, 0.9f, 0f), new Vector3(2f, 1.2f, 2f), Toys[5], top);
        Make.Ball("Top Stripe", new Vector3(0f, 0.9f, 0f), new Vector3(2.05f, 0.3f, 2.05f), Toys[1], top);
        Make.Cyl("Top Handle", new Vector3(0f, 1.4f, 0f), 0.12f, 0.8f, Black, top, false);
        Make.Box("Top Marker", new Vector3(0.7f, 1.2f, 0f), new Vector3(0.4f, 0.1f, 0.2f), Color.white, top, false);
        var spin = top.gameObject.AddComponent<SpinDown>();
        TouchSwitch.Create(g, "Top Bump", new Vector3(-3f, 1f, -3f), new Vector3(2.4f, 2f, 2.4f), () =>
        {
            spin.Kick(720f);
            Sfx.Play(Sfx.Tune("Top Hum", 0.05f, 392f, 440f, 494f, 523f), 0.3f);
        });

        // A toy box to climb on, with a teddy peeping out.
        Make.Box("Toy Box", new Vector3(-12f, 1.1f, -6f), new Vector3(4f, 2.2f, 2.6f), Toys[1], g);
        Make.Box("Toy Box Lid", new Vector3(-12f, 3f, -7.4f), new Vector3(4f, 1.8f, 0.2f), Toys[1], g, false, new Vector3(-20f, 0f, 0f));
        Make.Ball("Teddy Ear", new Vector3(-11f, 2.6f, -6f), Vector3.one * 0.5f, new Color(0.7f, 0.5f, 0.3f), g);
        Make.Ball("Ball", new Vector3(-13.2f, 2.6f, -5.5f), Vector3.one * 0.8f, Toys[0], g);

        // A rocking horse.
        Vector3 h = new Vector3(8f, 0f, -3f);
        Make.Box("Rocker", h + new Vector3(0f, 0.2f, -0.55f), new Vector3(3f, 0.3f, 0.2f), Pine, g, false);
        Make.Box("Rocker", h + new Vector3(0f, 0.2f, 0.55f), new Vector3(3f, 0.3f, 0.2f), Pine, g, false);
        Make.Box("Horse Legs", h + new Vector3(0f, 0.9f, 0f), new Vector3(2f, 1.2f, 1f), Pine, g);
        Make.Ball("Horse Body", h + new Vector3(0f, 1.8f, 0f), new Vector3(2.6f, 1.1f, 1.1f), Color.white, g);
        Make.Box("Horse Back", h + new Vector3(0f, 2f, 0f), new Vector3(2.2f, 0.5f, 1f), Color.white, g);
        Make.Box("Saddle", h + new Vector3(-0.1f, 2.3f, 0f), new Vector3(0.9f, 0.1f, 1.05f), Toys[0], g, false);
        Make.Box("Horse Neck", h + new Vector3(1.2f, 2.7f, 0f), new Vector3(0.6f, 1.4f, 0.6f), Color.white, g, true, new Vector3(0f, 0f, -20f));
        Make.Box("Horse Head", h + new Vector3(1.6f, 3.3f, 0f), new Vector3(1f, 0.6f, 0.6f), Color.white, g);
        Make.Box("Mane", h + new Vector3(1.05f, 3f, 0f), new Vector3(0.3f, 1.4f, 0.3f), new Color(0.6f, 0.35f, 0.2f), g, false, new Vector3(0f, 0f, -20f));
        TouchSwitch.Create(g, "Horse Neigh", h + new Vector3(0f, 2.6f, 0f), new Vector3(2.4f, 0.8f, 1.3f),
            () => Sfx.Play(Sfx.Tune("Neigh", 0.06f, 900f, 1100f, 1000f, 1200f, 900f, 700f), 0.35f)).cooldown = 1.2f;

        // The star night-light: jump on it and stars glow on the walls.
        Make.Box("Bedside Table", new Vector3(13f, 1.2f, -2f), new Vector3(2f, 2.4f, 2f), Pine, g);
        var lamp = Make.Ball("Night Light", new Vector3(13f, 2.9f, -2f), new Vector3(1f, 1f, 1f), new Color(1f, 0.9f, 0.5f), g);
        lamp.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.9f, 0.5f), 0.6f);
        var stars = Make.Group("Wall Stars", g);
        var rng = new System.Random(5);
        for (int i = 0; i < 40; i++)
        {
            float x = (float)rng.NextDouble() * 30f - 15f, y = 4f + (float)rng.NextDouble() * 6.5f;
            var star = Make.Prim(PrimitiveType.Cube, "Glow Star", new Vector3(x, y, -12.94f), new Vector3(0.35f, 0.35f, 0.02f), Kit.Gold, stars, false, new Vector3(0f, 0f, 45f));
            star.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.95f, 0.6f), 2f);
        }
        stars.gameObject.SetActive(false);
        var glow = Kit.PointLight(g, new Vector3(13f, 3.6f, -2f), new Color(1f, 0.85f, 0.5f), 9f, 0f, false);
        TouchSwitch.Create(g, "Night Light Switch", new Vector3(13f, 3f, -2f), new Vector3(1.4f, 1.4f, 1.4f), () =>
        {
            bool on = !stars.gameObject.activeSelf;
            stars.gameObject.SetActive(on);
            glow.intensity = on ? 2.5f : 0f;
            Sfx.Play(Sfx.Tune(on ? "Twinkle On" : "Twinkle Off", 0.08f, on ? new[] { 1046f, 1318f, 1568f, 2093f } : new[] { 2093f, 1568f, 1318f, 1046f }), 0.3f);
        }, lamp.transform).cooldown = 0.8f;

        // A toy xylophone on the floor: step along it to play a tune.
        FloorPiano.Build(g, new Vector3(-10f, 0f, -12f), 1.2f, 1.6f, Toys);
    }

    /// <summary>A clockwork robot that marches across the rug. Bump into it and it bumps you back.</summary>
    static void BuildRobot(Transform root)
    {
        var r = Patroller.Create(Make.Group("Clockwork Robot", root), "Clockwork Robot", new Vector3(-8f, 0f, 0f), new Vector3(8f, 0f, 0f), 10f, 0.8f, 2.2f);
        r.popColor = new Color(0.7f, 0.75f, 0.8f);
        r.sound = Sfx.Tune("Robot Beep", 0.07f, 600f, 400f, 800f);
        Color tin = new Color(0.70f, 0.75f, 0.82f);
        Make.Box("Robot Legs", new Vector3(0f, 0.45f, 0f), new Vector3(0.9f, 0.9f, 0.6f), Customisation.Darker(tin, 0.8f), r.art);
        Make.Box("Robot Body", new Vector3(0f, 1.3f, 0f), new Vector3(1.2f, 1f, 0.8f), tin, r.art);
        Make.Box("Robot Head", new Vector3(0f, 2.05f, 0f), new Vector3(0.8f, 0.6f, 0.7f), tin, r.art);
        foreach (float x in new[] { -0.2f, 0.2f })
        {
            var eye = Make.Ball("Robot Eye", new Vector3(x, 2.1f, 0.36f), Vector3.one * 0.18f, Toys[0], r.art);
            eye.GetComponent<Renderer>().sharedMaterial = Make.Glow(Toys[0], 2f);
        }
        Make.Box("Robot Arm", new Vector3(-0.75f, 1.3f, 0.1f), new Vector3(0.25f, 0.9f, 0.25f), tin, r.art, false);
        Make.Box("Robot Arm", new Vector3(0.75f, 1.3f, 0.1f), new Vector3(0.25f, 0.9f, 0.25f), tin, r.art, false);
        Make.Cyl("Robot Aerial", new Vector3(0f, 2.35f, 0f), 0.04f, 0.4f, Black, r.art, false);
        Make.Box("Wind-up Key", new Vector3(0f, 1.4f, -0.55f), new Vector3(0.6f, 0.4f, 0.06f), Kit.Gold, r.art, false);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Floor and rug.
            new Vector3(0f, 0.7f, -1f), new Vector3(-8f, 0.7f, 2f), new Vector3(9f, 0.7f, 3f), new Vector3(-14f, 0.7f, 0f), new Vector3(6f, 0.7f, 11f), new Vector3(-2f, 0.7f, 10f),
            // Train.
            new Vector3(-2f, 2f, -9.5f), new Vector3(4f, 2f, -9.5f),
            // Toys.
            new Vector3(-12f, 2.9f, -6f), new Vector3(-3f, 2.6f, -3f), new Vector3(8f, 2.7f, -3f), new Vector3(13f, 3.8f, -2f),
            // Bunk bed.
            new Vector3(13f, 2.6f, 4f), new Vector3(12.2f, 3f, 0.4f), new Vector3(13f, 5.7f, 7f), new Vector3(13f, 5.7f, 3f), new Vector3(15.2f, 8.1f, 6f),
            // Castle.
            new Vector3(-4.8f, 3.4f, 6f), new Vector3(-9f, 3.6f, 6.5f), new Vector3(-13.5f, 5.2f, 6.5f), new Vector3(-13.5f, 6.8f, 9.5f));
        Kit.Golden(w, new Vector3(4f, 7.4f, 4f), new Vector3(15.2f, 8.4f, 3.4f), new Vector3(-6.2f, 5.2f, 6f));
    }
}
