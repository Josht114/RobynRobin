using UnityEngine;

/// <summary>
/// Upstairs: a giant bedroom. Bounce on the bed up to the shelves over the headboard and onto the wardrobe,
/// where the nest is. Climb the toy blocks to the chest of drawers, ride the toy car, and dodge the wind-up robot.
/// </summary>
public static class UpstairsLevel
{
    static readonly Color Wallpaper = new Color(0.80f, 0.88f, 0.98f);
    static readonly Color Carpet = new Color(0.62f, 0.55f, 0.75f);
    static readonly Color Wood = new Color(0.78f, 0.60f, 0.42f);
    static readonly Color WoodDark = new Color(0.55f, 0.40f, 0.28f);
    static readonly Color Duvet = new Color(0.98f, 0.70f, 0.30f);
    static readonly Color White = new Color(0.97f, 0.97f, 0.97f);
    static readonly Color[] Toy = { new Color(0.95f, 0.30f, 0.30f), new Color(0.30f, 0.55f, 0.95f), new Color(1f, 0.82f, 0.25f), new Color(0.35f, 0.78f, 0.40f) };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(40f, -60f, 0f), new Color(1f, 0.95f, 0.85f), 1.05f,
            new Color(0.85f, 0.85f, 0.92f), new Color(0.70f, 0.66f, 0.72f), new Color(0.45f, 0.40f, 0.45f), Wallpaper, 50f, 130f, 0.55f);

        var g = Make.Group("Bedroom", root);
        Make.Box("Carpet", new Vector3(0f, -0.5f, 0f), new Vector3(30f, 1f, 30f), Carpet, g);
        Kit.Room(root, new Vector2(-15f, -15f), new Vector2(15f, 15f), 12f, 1f, Wallpaper);
        Make.Cyl("Rug", new Vector3(2f, 0f, -2f), 5f, 0.02f, new Color(0.95f, 0.85f, 0.45f), g, false);
        var win = Make.Box("Window", new Vector3(14.95f, 7f, 2f), new Vector3(0.1f, 5f, 6f), new Color(0.65f, 0.85f, 1f), g, false);
        win.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.65f, 0.85f, 1f), 0.6f);
        Make.Box("Curtain", new Vector3(14.8f, 7f, -1.6f), new Vector3(0.2f, 6f, 1.4f), new Color(0.4f, 0.6f, 0.9f), g, false);
        Make.Box("Curtain", new Vector3(14.8f, 7f, 5.6f), new Vector3(0.2f, 6f, 1.4f), new Color(0.4f, 0.6f, 0.9f), g, false);
        Make.Box("Poster", new Vector3(-14.95f, 7f, -4f), new Vector3(0.1f, 3f, 2.2f), new Color(0.9f, 0.5f, 0.6f), g, false);
        Make.Box("Poster", new Vector3(4f, 7f, -14.95f), new Vector3(3f, 2.2f, 0.1f), new Color(0.5f, 0.8f, 0.6f), g, false);

        BuildBedAndShelves(w, g);
        BuildDrawersAndBlocks(g);
        BuildDesk(g);
        BuildToys(root, g);
        PlaceCandy(w);
        w.bearStart = new Vector3(2f, 0.1f, -2f);
    }

    static void BuildBedAndShelves(LevelWorld w, Transform g)
    {
        // The bed: its middle is extra bouncy.
        Make.Box("Bed", new Vector3(-10.5f, 1.3f, 9.5f), new Vector3(7f, 2.6f, 11f), WoodDark, g);
        Make.Box("Duvet", new Vector3(-10.5f, 2.62f, 8.5f), new Vector3(7.1f, 0.06f, 9f), Duvet, g, false);
        Make.Box("Headboard", new Vector3(-10.5f, 2.5f, 14.75f), new Vector3(7f, 5f, 0.5f), Wood, g);
        foreach (float x in new[] { -12.5f, -8.5f })
            Make.Ball("Pillow", new Vector3(x, 2.9f, 13.6f), new Vector3(2.4f, 0.6f, 1.2f), White, g);
        var spring = Make.Cyl("Bouncy Spot", new Vector3(-10.5f, 2.6f, 11.5f), 1.6f, 0.08f, new Color(1f, 0.45f, 0.6f), g, false);
        Kit.Bouncer(g, new Vector3(-10.5f, 2.6f, 11.5f), 1.6f, 0.3f, 15f, spring.transform);

        // Shelves on the wall above the headboard lead to the wardrobe.
        Make.Box("Wall Shelf", new Vector3(-10f, 6.35f, 14.5f), new Vector3(4f, 0.3f, 1f), Wood, g);
        Make.Box("Wall Shelf", new Vector3(-6f, 7.65f, 14.5f), new Vector3(1.6f, 0.3f, 1f), Wood, g);
        Make.Box("Book", new Vector3(-11.3f, 7f, 14.6f), new Vector3(0.3f, 1f, 0.7f), Toy[0], g, false);
        Make.Box("Book", new Vector3(-10.9f, 7f, 14.6f), new Vector3(0.3f, 1f, 0.7f), Toy[1], g, false);

        Make.Box("Wardrobe", new Vector3(-2f, 4.5f, 13.5f), new Vector3(5f, 9f, 3f), Wood, g);
        Make.Box("Wardrobe Door", new Vector3(-3.25f, 4.6f, 11.98f), new Vector3(2.3f, 8.2f, 0.05f), WoodDark, g, false);
        Make.Box("Wardrobe Door", new Vector3(-0.75f, 4.6f, 11.98f), new Vector3(2.3f, 8.2f, 0.05f), WoodDark, g, false);
        Make.Ball("Knob", new Vector3(-2.3f, 4.5f, 11.9f), Vector3.one * 0.2f, Kit.Gold, g, 0.8f);
        Make.Ball("Knob", new Vector3(-1.7f, 4.5f, 11.9f), Vector3.one * 0.2f, Kit.Gold, g, 0.8f);
        Kit.Nest(w, new Vector3(-2f, 9.6f, 13.5f), 200f);

        // Toy box to climb onto the bed.
        Make.Box("Toy Box", new Vector3(-6f, 0.7f, 6f), new Vector3(1.8f, 1.4f, 1.8f), Toy[1], g);
        Make.Box("Toy Box Lid", new Vector3(-6f, 1.42f, 6f), new Vector3(1.9f, 0.06f, 1.9f), Toy[2], g, false);
    }

    static void BuildDrawersAndBlocks(Transform g)
    {
        Make.Box("Chest of Drawers", new Vector3(12f, 2f, 10f), new Vector3(4f, 4f, 4f), White, g);
        for (int i = 0; i < 3; i++)
        {
            Make.Box("Drawer", new Vector3(9.98f, 0.7f + i * 1.25f, 10f), new Vector3(0.05f, 1f, 3.4f), new Color(0.9f, 0.9f, 0.88f), g, false);
            Make.Ball("Handle", new Vector3(9.93f, 0.7f + i * 1.25f, 10f), new Vector3(0.1f, 0.15f, 0.4f), Kit.Gold, g, 0.8f);
        }
        // A lamp on top: its shade is a tricky climb.
        Make.Cyl("Lamp Base", new Vector3(12.5f, 4f, 11f), 0.4f, 0.2f, WoodDark, g);
        Make.Cyl("Lamp Pole", new Vector3(12.5f, 4.2f, 11f), 0.06f, 1.8f, White, g, false);
        var shade = Make.Cyl("Lampshade", new Vector3(12.5f, 6f, 11f), 0.9f, 0.6f, new Color(1f, 0.85f, 0.6f), g);
        shade.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.85f, 0.6f), 0.6f, 0.2f);
        Kit.PointLight(g, new Vector3(12.5f, 5.7f, 11f), new Color(1f, 0.85f, 0.6f), 8f, 1.2f, false);

        // A teddy on top of the drawers.
        Color fur = new Color(0.65f, 0.45f, 0.28f);
        Vector3 t = new Vector3(10.8f, 4f, 11.2f);
        Make.Ball("Teddy", t + new Vector3(0f, 0.45f, 0f), new Vector3(0.8f, 0.9f, 0.7f), fur, g);
        var teddyHead = Make.Ball("Teddy Head", t + new Vector3(0f, 1.15f, 0f), Vector3.one * 0.6f, fur, g);
        TouchSwitch.Create(g, "Teddy Squeeze", t + new Vector3(0f, 0.8f, 0f), new Vector3(1.3f, 1.6f, 1.3f), () =>
        {
            Sfx.Play(Sfx.Tune("Squeak", 0.05f, 1400f, 1800f, 1400f), 0.4f);
            CandyPop.Spawn(t + Vector3.up * 1.6f, new Color(1f, 0.5f, 0.7f), 8, 2.5f, 0.1f);
        }, teddyHead.transform);
        Make.Ball("Teddy Ear", t + new Vector3(-0.22f, 1.42f, 0f), Vector3.one * 0.22f, fur, g);
        Make.Ball("Teddy Ear", t + new Vector3(0.22f, 1.42f, 0f), Vector3.one * 0.22f, fur, g);
        Make.Ball("Teddy Nose", t + new Vector3(0f, 1.1f, -0.28f), Vector3.one * 0.12f, new Color(0.15f, 0.1f, 0.08f), g);

        // Alphabet blocks as steps up to the drawers.
        Block(g, new Vector3(7.4f, 0f, 9f), 0);
        Block(g, new Vector3(8.6f, 0f, 9f), 1);
        Block(g, new Vector3(8.6f, 1.2f, 9f), 2);
        Block(g, new Vector3(-6f, 0f, -12f), 3);
        Block(g, new Vector3(-7.2f, 0f, -12.6f), 0);
        Block(g, new Vector3(-6.6f, 1.2f, -12.3f), 2);
    }

    static void Block(Transform g, Vector3 bottom, int colour)
    {
        Make.Box("Toy Block", bottom + Vector3.up * 0.6f, Vector3.one * 1.2f, Toy[colour % Toy.Length], g);
        Make.Box("Letter", bottom + new Vector3(0f, 0.6f, -0.61f), new Vector3(0.6f, 0.6f, 0.02f), White, g, false);
    }

    static void BuildDesk(Transform g)
    {
        Make.Box("Desk", new Vector3(10f, 3.1f, -6f), new Vector3(4f, 0.2f, 2.5f), Wood, g);
        foreach (float x in new[] { 8.2f, 11.8f })
            foreach (float z in new[] { -7f, -5f })
                Make.Box("Desk Leg", new Vector3(x, 1.5f, z), new Vector3(0.2f, 3f, 0.2f), Wood, g);
        Make.Box("Chair Seat", new Vector3(7f, 1.5f, -6f), new Vector3(1.6f, 0.2f, 1.6f), Toy[0], g);
        foreach (float x in new[] { 6.4f, 7.6f })
            foreach (float z in new[] { -6.6f, -5.4f })
                Make.Box("Chair Leg", new Vector3(x, 0.7f, z), new Vector3(0.15f, 1.4f, 0.15f), Toy[0], g);
        Make.Box("Chair Back", new Vector3(6.25f, 2.5f, -6f), new Vector3(0.15f, 1.8f, 1.6f), Toy[0], g);
        Make.Box("Laptop", new Vector3(10.5f, 3.25f, -6.3f), new Vector3(1.4f, 0.08f, 1f), new Color(0.3f, 0.3f, 0.35f), g, false);
        var screen = Make.Box("Laptop Screen", new Vector3(10.5f, 3.75f, -6.8f), new Vector3(1.4f, 0.9f, 0.05f), new Color(0.4f, 0.7f, 1f), g, false, new Vector3(-10f, 0f, 0f));
        screen.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 0.7f, 1f), 0.8f);
        Make.Cyl("Pencil Pot", new Vector3(8.8f, 3.2f, -6.6f), 0.25f, 0.6f, Toy[3], g);
        Make.Box("Shelf", new Vector3(14.2f, 5f, -6f), new Vector3(1.6f, 0.3f, 3f), Wood, g);
    }

    static void BuildToys(Transform root, Transform g)
    {
        // A toy car that drives up and down.
        var car = Make.Box("Toy Car", Vector3.zero, new Vector3(1.6f, 0.8f, 2.4f), Toy[0], g);
        Make.Box("Car Roof", new Vector3(0f, 0.8f, -0.1f), new Vector3(0.8f, 0.8f, 0.5f), Toy[0], car.transform, false);
        var glass = Make.Box("Windscreen", new Vector3(0f, 0.8f, 0.16f), new Vector3(0.75f, 0.6f, 0.02f), new Color(0.7f, 0.9f, 1f), car.transform, false);
        foreach (float x in new[] { -0.52f, 0.52f })
            foreach (float z in new[] { -0.32f, 0.32f })
                Make.Prim(PrimitiveType.Cylinder, "Wheel", new Vector3(x, -0.45f, z), new Vector3(0.3f, 0.06f, 0.25f), new Color(0.12f, 0.12f, 0.12f), car.transform, false, new Vector3(0f, 0f, 90f));
        Kit.Mover(car, new Vector3(0f, 0.45f, -12f), new Vector3(0f, 0.45f, 2f), 8f);

        // A big bouncy ball.
        Vector3 ball = new Vector3(2f, 0f, -8f);
        var b = Make.Prim(PrimitiveType.Sphere, "Bouncy Ball", ball + Vector3.up * 0.8f, Vector3.one * 1.6f, Toy[2], g, true, null, 0.6f);
        Make.Box("Ball Stripe", ball + Vector3.up * 0.8f, new Vector3(1.62f, 0.3f, 1.62f), Toy[1], g, false);
        Kit.Bouncer(g, ball + Vector3.up * 1.45f, 0.6f, 0.25f, 16f, b.transform);

        // A wind-up robot that marches about. Don't bump into it!
        var robot = Patroller.Create(Make.Group("Robot", root), "Wind-up Robot", new Vector3(-3f, 0f, -2f), new Vector3(-3f, 0f, -12f), 7f, 0.45f, 1.6f);
        robot.popColor = new Color(0.8f, 0.8f, 0.9f);
        var art = robot.art;
        Color metal = new Color(0.72f, 0.75f, 0.80f);
        Make.Box("Robot Body", new Vector3(0f, 0.75f, 0f), new Vector3(0.7f, 0.8f, 0.5f), metal, art, false);
        Make.Box("Robot Head", new Vector3(0f, 1.35f, 0f), new Vector3(0.5f, 0.4f, 0.45f), metal, art, false);
        foreach (float x in new[] { -0.12f, 0.12f })
        {
            var eye = Make.Ball("Robot Eye", new Vector3(x, 1.38f, 0.23f), Vector3.one * 0.1f, Toy[0], art);
            eye.GetComponent<Renderer>().sharedMaterial = Make.Glow(Toy[0], 2f);
            Make.Box("Robot Foot", new Vector3(x * 1.6f, 0.15f, 0.05f), new Vector3(0.25f, 0.3f, 0.4f), new Color(0.4f, 0.4f, 0.45f), art, false);
        }
        Make.Cyl("Antenna", new Vector3(0f, 1.55f, 0f), 0.03f, 0.3f, metal, art, false);
        var tip = Make.Ball("Antenna Light", new Vector3(0f, 1.9f, 0f), Vector3.one * 0.1f, Toy[2], art);
        tip.GetComponent<Renderer>().sharedMaterial = Make.Glow(Toy[2], 2f);
        Make.Box("Wind-up Key", new Vector3(0f, 0.8f, -0.35f), new Vector3(0.4f, 0.25f, 0.05f), Kit.Gold, art, false);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Floor.
            new Vector3(0f, 0.7f, 6f), new Vector3(-10f, 0.7f, 0f), new Vector3(6f, 0.7f, -12f), new Vector3(-12f, 0.7f, -12f), new Vector3(12f, 0.7f, 2f),
            new Vector3(-3f, 0.7f, -7f), new Vector3(-6.6f, 3f, -12.3f),
            // Toy box, bed and shelves.
            new Vector3(-6f, 2f, 6f), new Vector3(-12.5f, 3.2f, 6f), new Vector3(-8.5f, 3.2f, 8f), new Vector3(-10.5f, 4.8f, 11.5f),
            new Vector3(-10f, 7.1f, 14.5f), new Vector3(-6f, 8.4f, 14.5f),
            // Blocks and drawers.
            new Vector3(7.4f, 1.8f, 9f), new Vector3(8.6f, 3f, 9f), new Vector3(12f, 4.6f, 8.8f),
            // Desk.
            new Vector3(7f, 2.2f, -6f), new Vector3(9f, 3.8f, -6f), new Vector3(11.6f, 3.8f, -5.4f), new Vector3(14.2f, 5.75f, -6f),
            // Riding the toy car.
            new Vector3(0f, 1.5f, -9f), new Vector3(0f, 1.5f, -3f));
        Kit.Golden(w, new Vector3(12.5f, 7.2f, 11f), new Vector3(2f, 6.6f, -8f), new Vector3(-13f, 5.6f, 14.75f));
    }
}
