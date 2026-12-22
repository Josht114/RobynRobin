using UnityEngine;

/// <summary>
/// The house: you're tiny in a big living room and kitchen. Climb the sofa (its cushions are bouncy), the wall shelves
/// and the bookcase, ride the toy train, and pop off the toaster onto the fridge. The nest is on top of the bookcase.
/// </summary>
public static class HouseLevel
{
    static readonly Color Ceiling = new Color(0.93f, 0.89f, 0.82f);
    static readonly Color Wallpaper = new Color(0.95f, 0.90f, 0.80f);
    static readonly Color Oak = new Color(0.72f, 0.52f, 0.33f);
    static readonly Color OakDark = new Color(0.62f, 0.44f, 0.28f);
    static readonly Color Walnut = new Color(0.42f, 0.28f, 0.18f);
    static readonly Color SofaBlue = new Color(0.33f, 0.50f, 0.76f);
    static readonly Color TileA = new Color(0.92f, 0.92f, 0.90f);
    static readonly Color TileB = new Color(0.55f, 0.70f, 0.72f);
    static readonly Color Counter = new Color(0.90f, 0.88f, 0.84f);
    static readonly Color Cupboard = new Color(0.50f, 0.68f, 0.58f);
    static readonly Color Steel = new Color(0.78f, 0.80f, 0.82f);
    static readonly Color Lampshade = new Color(1f, 0.90f, 0.65f);

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(45f, 120f, 0f), new Color(1f, 0.93f, 0.80f), 1.05f,
            new Color(0.85f, 0.80f, 0.72f), new Color(0.70f, 0.64f, 0.56f), new Color(0.45f, 0.38f, 0.30f), Ceiling, 50f, 140f, 0.55f);

        BuildRoom(root);
        BuildLivingRoom(root);
        BuildBookcase(w);
        BuildKitchen(root);
        BuildTrain(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(-4f, 0.1f, 7f);
    }

    static void BuildRoom(Transform root)
    {
        var g = Make.Group("Room", root);
        // Floorboards in the living room, tiles in the kitchen.
        for (int i = 0; i < 12; i++)
            Make.Box("Floorboard", new Vector3(-9f, -0.5f, -13.75f + i * 2.5f), new Vector3(18f, 1f, 2.5f), i % 2 == 0 ? Oak : OakDark, g);
        for (int ix = 0; ix < 6; ix++)
            for (int iz = 0; iz < 10; iz++)
                Make.Box("Tile", new Vector3(1.5f + ix * 3f, -0.5f, -13.5f + iz * 3f), new Vector3(3f, 1f, 3f), (ix + iz) % 2 == 0 ? TileA : TileB, g);

        Kit.Room(root, new Vector2(-18f, -15f), new Vector2(18f, 15f), 14f, 1f, Wallpaper);
        Make.Box("Skirting", new Vector3(0f, 0.3f, 14.95f), new Vector3(36f, 0.6f, 0.1f), Color.white, g, false);
        Make.Box("Skirting", new Vector3(0f, 0.3f, -14.95f), new Vector3(36f, 0.6f, 0.1f), Color.white, g, false);
        Make.Box("Skirting", new Vector3(-17.95f, 0.3f, 0f), new Vector3(0.1f, 0.6f, 30f), Color.white, g, false);
        Make.Box("Skirting", new Vector3(17.95f, 0.3f, 0f), new Vector3(0.1f, 0.6f, 30f), Color.white, g, false);

        // A big window on the back wall, and a picture.
        var window = Make.Box("Window", new Vector3(-4f, 8f, 14.95f), new Vector3(8f, 6f, 0.1f), new Color(0.65f, 0.85f, 1f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.65f, 0.85f, 1f), 0.6f);
        Make.Box("Window Frame", new Vector3(-4f, 8f, 14.9f), new Vector3(0.3f, 6f, 0.15f), Color.white, g, false);
        Make.Box("Window Frame", new Vector3(-4f, 8f, 14.9f), new Vector3(8f, 0.3f, 0.15f), Color.white, g, false);
        Make.Box("Curtain", new Vector3(-8.8f, 7.5f, 14.7f), new Vector3(1.6f, 8f, 0.3f), new Color(0.85f, 0.4f, 0.4f), g, false);
        Make.Box("Curtain", new Vector3(0.8f, 7.5f, 14.7f), new Vector3(1.6f, 8f, 0.3f), new Color(0.85f, 0.4f, 0.4f), g, false);
        Make.Box("Picture Frame", new Vector3(-17.95f, 9f, -6f), new Vector3(0.1f, 3f, 4f), Walnut, g, false);
        Make.Box("Picture", new Vector3(-17.9f, 9f, -6f), new Vector3(0.1f, 2.5f, 3.5f), new Color(0.5f, 0.75f, 0.55f), g, false);
    }

    static void BuildLivingRoom(Transform root)
    {
        var g = Make.Group("Living Room", root);
        Make.Cyl("Rug", new Vector3(-9f, 0.005f, 0f), 6f, 0.02f, new Color(0.75f, 0.35f, 0.3f), g, false);
        Make.Cyl("Rug Pattern", new Vector3(-9f, 0.01f, 0f), 4.5f, 0.02f, new Color(0.95f, 0.8f, 0.5f), g, false);

        // The sofa against the west wall. Its cushions are bouncy.
        Make.Box("Sofa Seat", new Vector3(-14.5f, 1f, 0f), new Vector3(5f, 2f, 12f), SofaBlue, g);
        Make.Box("Sofa Back", new Vector3(-17.5f, 2f, 0f), new Vector3(1f, 4f, 12f), SofaBlue, g);
        Make.Box("Sofa Arm", new Vector3(-15f, 1.5f, -6.5f), new Vector3(6f, 3f, 1f), SofaBlue, g);
        Make.Box("Sofa Arm", new Vector3(-15f, 1.5f, 6.5f), new Vector3(6f, 3f, 1f), SofaBlue, g);
        foreach (float z in new[] { -3f, 3f })
        {
            var cushion = Make.Prim(PrimitiveType.Cube, "Cushion", new Vector3(-14.5f, 2.2f, z), new Vector3(2.6f, 0.5f, 2.6f), z < 0 ? new Color(1f, 0.75f, 0.3f) : new Color(0.95f, 0.5f, 0.6f), g, false, null, 0.3f);
            Kit.Bouncer(g, new Vector3(-14.5f, 2f, z), 1.2f, 0.4f, 11f, cushion.transform);
        }
        Make.Cyl("Pouffe", new Vector3(-10.3f, 0f, -4.8f), 1.1f, 1.2f, new Color(0.55f, 0.75f, 0.45f), g, true, 0.3f);

        // Shelves on the wall above the sofa, leading to the bookcase.
        Make.Box("Wall Shelf", new Vector3(-17.2f, 5.175f, 8.5f), new Vector3(1.6f, 0.25f, 2f), Walnut, g);
        Make.Box("Wall Shelf", new Vector3(-17.2f, 6.475f, 10.5f), new Vector3(1.6f, 0.25f, 1.8f), Walnut, g);
        Make.Ball("Little Plant", new Vector3(-17.5f, 5.6f, 9.2f), new Vector3(0.5f, 0.6f, 0.5f), new Color(0.3f, 0.6f, 0.3f), g);

        // Coffee table, a pile of books to climb onto it, and a mug.
        Make.Box("Coffee Table", new Vector3(-7f, 1.5f, 0f), new Vector3(4f, 0.2f, 6f), Walnut, g);
        foreach (float x in new[] { -8.7f, -5.3f })
            foreach (float z in new[] { -2.7f, 2.7f })
                Make.Box("Table Leg", new Vector3(x, 0.7f, z), new Vector3(0.3f, 1.4f, 0.3f), Walnut, g);
        Make.Box("Book", new Vector3(-7f, 0.15f, 4.8f), new Vector3(2f, 0.3f, 1.4f), new Color(0.7f, 0.2f, 0.25f), g);
        Make.Box("Book", new Vector3(-7f, 0.45f, 4.8f), new Vector3(1.8f, 0.3f, 1.3f), new Color(0.2f, 0.45f, 0.7f), g);
        Make.Box("Book", new Vector3(-7f, 0.75f, 4.8f), new Vector3(1.9f, 0.3f, 1.35f), new Color(0.9f, 0.75f, 0.3f), g);
        Make.Cyl("Mug", new Vector3(-6f, 1.6f, 1f), 0.5f, 0.9f, new Color(0.95f, 0.95f, 0.98f), g, true, 0.6f);
        Make.Cyl("Tea", new Vector3(-6f, 2.45f, 1f), 0.42f, 0.02f, new Color(0.55f, 0.35f, 0.2f), g, false);

        // Side table with a tall lamp; the top of the shade is a tricky jump from the sofa arm.
        Make.Box("Side Table", new Vector3(-11f, 2.5f, -9f), new Vector3(2f, 0.2f, 2f), Walnut, g);
        foreach (float x in new[] { -11.8f, -10.2f })
            foreach (float z in new[] { -9.8f, -8.2f })
                Make.Box("Table Leg", new Vector3(x, 1.2f, z), new Vector3(0.2f, 2.4f, 0.2f), Walnut, g);
        Make.Cyl("Lamp Base", new Vector3(-11f, 2.6f, -9f), 0.4f, 0.3f, Walnut, g);
        Make.Cyl("Lamp Pole", new Vector3(-11f, 2.9f, -9f), 0.08f, 1.8f, Steel, g, false);
        var shade = Make.Cyl("Lampshade", new Vector3(-11f, 4.7f, -9f), 1.2f, 0.7f, Lampshade, g);
        shade.GetComponent<Renderer>().sharedMaterial = Make.Glow(Lampshade, 0.5f, 0.2f);
        Kit.PointLight(g, new Vector3(-11f, 4.3f, -9f), new Color(1f, 0.85f, 0.6f), 9f, 1.2f, false);

        // TV unit along the south wall.
        Make.Box("TV Unit", new Vector3(-8f, 0.7f, -14f), new Vector3(8f, 1.4f, 2f), Walnut, g);
        Make.Box("TV", new Vector3(-8f, 3f, -14.2f), new Vector3(5f, 3.2f, 0.4f), new Color(0.1f, 0.1f, 0.12f), g);
        var screen = Make.Box("Screen", new Vector3(-8f, 3f, -13.98f), new Vector3(4.6f, 2.8f, 0.05f), new Color(0.35f, 0.55f, 0.9f), g, false);
        screen.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.35f, 0.55f, 0.9f), 0.7f);

        // A giant TV remote on the coffee table: jump on it to change the channel.
        var remote = Make.Box("TV Remote", new Vector3(-6f, 1.65f, -1.6f), new Vector3(0.5f, 0.1f, 1.2f), new Color(0.12f, 0.12f, 0.14f), g, false);
        Make.Box("Remote Button", new Vector3(-6f, 1.72f, -1.25f), new Vector3(0.2f, 0.05f, 0.2f), new Color(0.9f, 0.2f, 0.2f), g, false);
        Color[] channels = { new Color(0.35f, 0.55f, 0.9f), new Color(0.95f, 0.45f, 0.6f), new Color(0.4f, 0.85f, 0.45f), new Color(1f, 0.8f, 0.3f), new Color(0.7f, 0.5f, 1f) };
        int channel = 0;
        var screenRenderer = screen.GetComponent<Renderer>();
        TouchSwitch.Create(g, "Remote Switch", new Vector3(-6f, 2.1f, -1.6f), new Vector3(0.9f, 1f, 1.5f), () =>
        {
            channel = (channel + 1) % channels.Length;
            screenRenderer.sharedMaterial = Make.Glow(channels[channel], 0.8f);
            Sfx.Play(Sfx.Tune("Channel " + channel, 0.06f, 660f + channel * 110f, 880f + channel * 110f), 0.4f);
        }, remote.transform);

        // A big pot plant.
        Make.Cyl("Plant Pot", new Vector3(-2f, 0f, -12f), 1f, 2f, new Color(0.8f, 0.45f, 0.3f), g);
        foreach (var leaf in new[] { new Vector3(-2f, 3f, -12f), new Vector3(-2.8f, 2.6f, -11.5f), new Vector3(-1.2f, 2.8f, -12.5f) })
            Make.Ball("Leaves", leaf, new Vector3(1.6f, 2f, 1.6f), new Color(0.3f, 0.6f, 0.3f), g);
    }

    static void BuildBookcase(LevelWorld w)
    {
        var g = Make.Group("Bookcase", w.root);
        Make.Box("Bookcase", new Vector3(-15.5f, 3.95f, 13.5f), new Vector3(5f, 7.9f, 3f), Walnut, g);
        Color[] covers = { new Color(0.7f, 0.2f, 0.25f), new Color(0.2f, 0.45f, 0.7f), new Color(0.9f, 0.75f, 0.3f), new Color(0.3f, 0.6f, 0.35f), new Color(0.55f, 0.35f, 0.65f) };
        var rng = new System.Random(9);
        for (int shelf = 0; shelf < 4; shelf++)
        {
            float y = 0.4f + shelf * 1.85f;
            Make.Box("Shelf Edge", new Vector3(-15.5f, y, 11.95f), new Vector3(4.8f, 0.15f, 0.12f), OakDark, g, false);
            float x = -17.7f;
            int i = 0;
            while (x < -13.5f)
            {
                float width = 0.25f + (float)rng.NextDouble() * 0.2f;
                float height = 1.1f + (float)rng.NextDouble() * 0.5f;
                Make.Box("Book", new Vector3(x + width * 0.5f, y + 0.08f + height * 0.5f, 11.93f), new Vector3(width - 0.03f, height, 0.1f), covers[(i + shelf) % covers.Length], g, false);
                x += width;
                i++;
            }
        }
        Kit.Nest(w, new Vector3(-15.5f, 8.5f, 13.5f), 140f);
    }

    static void BuildKitchen(Transform root)
    {
        var g = Make.Group("Kitchen", root);

        // Table and chairs.
        Make.Box("Kitchen Table", new Vector3(7f, 2.9f, 1f), new Vector3(6f, 0.2f, 6f), Oak, g);
        foreach (float x in new[] { 4.4f, 9.6f })
            foreach (float z in new[] { -1.6f, 3.6f })
                Make.Box("Table Leg", new Vector3(x, 1.4f, z), new Vector3(0.3f, 2.8f, 0.3f), Oak, g);
        Make.Cyl("Fruit Bowl", new Vector3(7.5f, 3f, 2.5f), 0.9f, 0.4f, Color.white, g, true, 0.6f);
        foreach (var a in new[] { new Vector3(7.3f, 3.5f, 2.3f), new Vector3(7.8f, 3.5f, 2.7f), new Vector3(7.5f, 3.75f, 2.5f) })
            Make.Ball("Apple", a, Vector3.one * 0.45f, new Color(0.85f, 0.15f, 0.15f), g, 0.6f);
        Chair(g, new Vector3(2.5f, 0f, 1f), -1);
        Chair(g, new Vector3(11.5f, 0f, 1f), 1);

        // A stool, then the counters along the east wall.
        Make.Cyl("Stool", new Vector3(12.8f, 0f, -3.5f), 0.8f, 2.4f, new Color(0.85f, 0.3f, 0.3f), g, true, 0.4f);
        Make.Box("Counter", new Vector3(16f, 1.8f, -2f), new Vector3(4f, 3.6f, 20f), Cupboard, g);
        Make.Box("Worktop", new Vector3(15.95f, 3.55f, -2f), new Vector3(4.2f, 0.12f, 20.1f), Counter, g, false);
        for (float z = -11f; z <= 7f; z += 2f)
            Make.Box("Cupboard Door Line", new Vector3(13.98f, 1.7f, z), new Vector3(0.04f, 3f, 0.05f), new Color(0.38f, 0.52f, 0.45f), g, false);
        Make.Box("Sink", new Vector3(16f, 3.6f, -1f), new Vector3(2.4f, 0.05f, 2.6f), Steel, g, false);
        Make.Cyl("Tap", new Vector3(17.3f, 3.6f, -1f), 0.1f, 1.2f, Steel, g, false);
        foreach (float z in new[] { -10f, -8f })
            Make.Cyl("Hob Ring", new Vector3(16f, 3.6f, z), 0.6f, 0.03f, new Color(0.1f, 0.1f, 0.1f), g, false);
        var window = Make.Box("Kitchen Window", new Vector3(17.95f, 7.5f, -2f), new Vector3(0.1f, 4f, 6f), new Color(0.65f, 0.85f, 1f), g, false);
        window.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.65f, 0.85f, 1f), 0.6f);

        // A cereal box to climb, and the toaster that pops you up to the top of the fridge.
        Make.Box("Cereal Box", new Vector3(16.5f, 4.6f, -6f), new Vector3(1.2f, 2f, 0.6f), new Color(1f, 0.8f, 0.2f), g);
        Make.Box("Cereal Picture", new Vector3(15.88f, 4.7f, -6f), new Vector3(0.02f, 0.8f, 0.4f), new Color(0.9f, 0.3f, 0.3f), g, false);
        var toaster = Make.Prim(PrimitiveType.Cube, "Toaster", new Vector3(16f, 4f, 6f), new Vector3(1.6f, 0.8f, 1.2f), Steel, g, false, null, 0.8f);
        Make.Box("Toaster Slot", new Vector3(16f, 4.41f, 5.8f), new Vector3(1f, 0.02f, 0.15f), new Color(0.15f, 0.15f, 0.15f), g, false);
        Make.Box("Toaster Slot", new Vector3(16f, 4.41f, 6.2f), new Vector3(1f, 0.02f, 0.15f), new Color(0.15f, 0.15f, 0.15f), g, false);
        Kit.Bouncer(g, new Vector3(16f, 3.6f, 6f), 0.75f, 0.85f, 13f, toaster.transform);

        BuildFridge(g);
    }

    /// <summary>
    /// The fridge: bump the door and it swings open. Inside, the light comes on and there are staggered shelves
    /// to hop up, with sweets on them. You can still pop up onto the top of it from the toaster.
    /// </summary>
    static void BuildFridge(Transform g)
    {
        Color white = new Color(0.96f, 0.96f, 0.97f);
        Color inside = new Color(0.86f, 0.93f, 0.98f);
        Color glass = new Color(0.80f, 0.92f, 1f);
        Make.Box("Fridge Back", new Vector3(17.9f, 3.5f, 11.5f), new Vector3(0.2f, 7f, 6f), white, g);
        Make.Box("Fridge Side", new Vector3(16f, 3.5f, 8.6f), new Vector3(4f, 7f, 0.2f), white, g);
        Make.Box("Fridge Side", new Vector3(16f, 3.5f, 14.4f), new Vector3(4f, 7f, 0.2f), white, g);
        Make.Box("Fridge Top", new Vector3(16f, 6.9f, 11.5f), new Vector3(4f, 0.2f, 6f), white, g);
        Make.Box("Fridge Floor", new Vector3(16f, 0.15f, 11.5f), new Vector3(4f, 0.3f, 6f), inside, g);
        Make.Box("Fridge Lining", new Vector3(17.78f, 3.5f, 11.5f), new Vector3(0.04f, 6.6f, 5.6f), inside, g, false);
        // Staggered glass shelves, so you can hop from one to the next.
        Make.Box("Fridge Shelf", new Vector3(16f, 1.925f, 10f), new Vector3(3.8f, 0.15f, 2.6f), glass, g);
        Make.Box("Fridge Shelf", new Vector3(16f, 3.525f, 13f), new Vector3(3.8f, 0.15f, 2.6f), glass, g);
        Make.Box("Fridge Shelf", new Vector3(16f, 5.125f, 10f), new Vector3(3.8f, 0.15f, 2.6f), glass, g);

        // Food: a milk carton to climb, cheese, jelly and bottles.
        Make.Box("Milk Carton", new Vector3(16.5f, 0.8f, 13f), new Vector3(1f, 1f, 1f), Color.white, g);
        Make.Box("Milk Label", new Vector3(15.99f, 0.8f, 13f), new Vector3(0.02f, 0.5f, 0.8f), new Color(0.3f, 0.5f, 0.95f), g, false);
        Make.Box("Cheese", new Vector3(17.1f, 2.25f, 9.4f), new Vector3(1f, 0.5f, 0.8f), new Color(1f, 0.85f, 0.3f), g, false);
        var jelly = Make.Ball("Jelly", new Vector3(17f, 3.95f, 13.4f), new Vector3(0.9f, 0.7f, 0.9f), new Color(1f, 0.3f, 0.45f), g, 0.9f);
        jelly.AddComponent<Hover>().radius = 0.02f;
        foreach (float z in new[] { 9.2f, 9.8f, 10.4f })
            Make.Cyl("Bottle", new Vector3(17.3f, 5.2f, z), 0.22f, 1.1f, new Color(0.4f, 0.8f, 0.5f), g, false, 0.9f);

        var light = Kit.PointLight(g, new Vector3(15.6f, 6.2f, 11.5f), new Color(0.9f, 0.97f, 1f), 7f, 1.6f, false);
        light.enabled = false;

        // The door, hinged at its south edge. Bump into it to open it.
        var hinge = Make.Group("Fridge Door Hinge", g);
        hinge.localPosition = new Vector3(14f, 0f, 8.5f);
        Make.Box("Fridge Door", new Vector3(-0.1f, 3.5f, 3f), new Vector3(0.2f, 7f, 6f), white, hinge);
        Make.Box("Door Lining", new Vector3(0.02f, 3.5f, 3f), new Vector3(0.04f, 6.6f, 5.6f), inside, hinge, false);
        Make.Box("Fridge Handle", new Vector3(-0.3f, 3.8f, 5.3f), new Vector3(0.15f, 2f, 0.2f), Steel, hinge, false);
        Make.Box("Fridge Line", new Vector3(-0.23f, 4.6f, 3f), new Vector3(0.04f, 0.05f, 6f), Steel, hinge, false);
        Color[] magnets = { new Color(1f, 0.4f, 0.5f), new Color(0.4f, 0.7f, 1f), new Color(1f, 0.85f, 0.3f) };
        for (int i = 0; i < 3; i++)
            Make.Box("Fridge Magnet", new Vector3(-0.25f, 5.5f + i * 0.4f, 2f + i * 0.9f), new Vector3(0.06f, 0.3f, 0.3f), magnets[i], hinge, false);
        var door = hinge.gameObject.AddComponent<SwingDoor>();
        door.openAngle = -105f;
        door.insideLight = light;
        TouchSwitch.Create(g, "Fridge Door Bump", new Vector3(13.3f, 1.5f, 11.5f), new Vector3(1f, 3f, 5f), door.Open);
    }

    static void Chair(Transform g, Vector3 at, int backSide)
    {
        Make.Box("Chair Seat", at + new Vector3(0f, 1.3f, 0f), new Vector3(2f, 0.2f, 2f), OakDark, g);
        foreach (float x in new[] { -0.85f, 0.85f })
            foreach (float z in new[] { -0.85f, 0.85f })
                Make.Box("Chair Leg", at + new Vector3(x, 0.6f, z), new Vector3(0.2f, 1.2f, 0.2f), OakDark, g);
        Make.Box("Chair Back", at + new Vector3(backSide * 0.9f, 2.6f, 0f), new Vector3(0.2f, 2.4f, 2f), OakDark, g);
    }

    static void BuildTrain(Transform root)
    {
        var g = Make.Group("Toy Train", root);
        foreach (float z in new[] { -9.5f, -8.5f })
            Make.Box("Track", new Vector3(3f, 0.04f, z), new Vector3(17f, 0.08f, 0.15f), new Color(0.5f, 0.5f, 0.55f), g, false);
        for (float x = -5f; x <= 11f; x += 1f)
            Make.Box("Sleeper", new Vector3(x, 0.02f, -9f), new Vector3(0.3f, 0.04f, 1.6f), Walnut, g, false);

        var train = Make.Box("Toy Train", Vector3.zero, new Vector3(2.4f, 0.9f, 1.6f), new Color(0.9f, 0.25f, 0.25f), g);
        Make.Box("Cab", new Vector3(-0.3f, 1.0f, 0f), new Vector3(0.35f, 1.1f, 0.9f), new Color(0.2f, 0.4f, 0.8f), train.transform, false);
        Make.Cyl("Chimney", new Vector3(0.3f, 0.5f, 0f), 0.1f, 0.6f, new Color(0.15f, 0.15f, 0.15f), train.transform, false);
        foreach (float x in new[] { -0.3f, 0.3f })
            foreach (float z in new[] { -0.55f, 0.55f })
                Make.Prim(PrimitiveType.Cylinder, "Wheel", new Vector3(x, -0.45f, z), new Vector3(0.25f, 0.05f, 0.4f), new Color(0.15f, 0.15f, 0.15f), train.transform, false, new Vector3(90f, 0f, 0f));
        Kit.Mover(train, new Vector3(-4f, 0.45f, -9f), new Vector3(10f, 0.45f, -9f), 9f);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // On the floor.
            new Vector3(-3f, 0.7f, 5f), new Vector3(12f, 0.7f, 12f), new Vector3(-14f, 0.7f, -12f), new Vector3(3f, 0.7f, 10f),
            // Living room.
            new Vector3(-7f, 1.5f, 4.8f), new Vector3(-8f, 2.2f, -1f), new Vector3(-6f, 3.1f, 1f), new Vector3(-10.3f, 1.8f, -4.8f),
            new Vector3(-14.5f, 2.6f, 0f), new Vector3(-17.5f, 4.6f, -3f), new Vector3(-17.2f, 5.9f, 8.5f), new Vector3(-17.2f, 7.2f, 10.5f),
            new Vector3(-10.4f, 3.2f, -8.4f), new Vector3(-11f, 2f, -14f), new Vector3(-5f, 2f, -14f),
            // Kitchen.
            new Vector3(2.5f, 2f, 1f), new Vector3(6f, 3.6f, 0f), new Vector3(8.5f, 3.6f, -0.5f), new Vector3(12.8f, 3f, -3.5f),
            new Vector3(16f, 4.2f, -9f), new Vector3(16f, 4.2f, 2f), new Vector3(16.5f, 6.2f, -6f),
            // Along the train track.
            new Vector3(-1f, 1.6f, -9f), new Vector3(3f, 1.6f, -9f), new Vector3(7f, 1.6f, -9f));
        Kit.Golden(w, new Vector3(-11f, 6f, -9f), new Vector3(16f, 7.6f, 11.5f), new Vector3(-17.5f, 6f, 0f));
        // Inside the fridge (open the door first).
        Kit.Sweets(w, new Vector3(15.2f, 0.9f, 10f), new Vector3(15.3f, 2.6f, 10f), new Vector3(15.3f, 4.2f, 13f), new Vector3(15.3f, 5.8f, 10f));
    }
}
