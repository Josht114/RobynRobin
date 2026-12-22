using UnityEngine;

/// <summary>
/// School: a giant classroom. Hop across the desks on pencil and ruler bridges, ride a paper aeroplane,
/// climb the teacher's desk and the blackboard ledge, and reach the nest on top of the tall cupboard.
/// Look out for the snappy stapler!
/// </summary>
public static class SchoolLevel
{
    static readonly Color Sky = new Color(0.95f, 0.92f, 0.82f);
    static readonly Color Floor = new Color(0.72f, 0.80f, 0.70f);
    static readonly Color FloorDark = new Color(0.64f, 0.72f, 0.62f);
    static readonly Color Wall = new Color(0.98f, 0.93f, 0.80f);
    static readonly Color Wood = new Color(0.78f, 0.58f, 0.36f);
    static readonly Color Metal = new Color(0.55f, 0.58f, 0.62f);
    static readonly Color Board = new Color(0.16f, 0.32f, 0.24f);
    static readonly Color Pencil = new Color(1f, 0.80f, 0.20f);
    static readonly Color Red = new Color(0.90f, 0.25f, 0.25f);
    static readonly Color Blue = new Color(0.28f, 0.50f, 0.90f);
    static readonly Color Green = new Color(0.35f, 0.75f, 0.40f);
    static readonly Color[] Bright = { Red, Blue, Pencil, Green, new Color(0.7f, 0.45f, 0.9f) };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(50f, 70f, 0f), new Color(1f, 0.96f, 0.86f), 1.05f,
            new Color(0.85f, 0.85f, 0.80f), new Color(0.72f, 0.70f, 0.62f), new Color(0.45f, 0.42f, 0.36f), Sky, 50f, 130f, 0.55f);

        var g = Make.Group("Classroom", root);
        for (int ix = 0; ix < 9; ix++)
            for (int iz = 0; iz < 8; iz++)
                Make.Box("Floor Tile", new Vector3(-16f + ix * 4f, -0.5f, -13.125f + iz * 3.75f), new Vector3(4f, 1f, 3.75f), (ix + iz) % 2 == 0 ? Floor : FloorDark, g);
        Kit.Room(root, new Vector2(-18f, -15f), new Vector2(18f, 15f), 14f, 1f, Wall);

        BuildWalls(g);
        BuildDesks(g);
        BuildFront(w, g);
        BuildLockersAndBall(g);
        BuildStapler(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(-4f, 0.1f, -11f);
    }

    static void BuildWalls(Transform g)
    {
        // Windows along the west wall, an alphabet frieze on the south wall, and a clock.
        foreach (float z in new[] { -10f, -3f, 4f })
        {
            var pane = Make.Box("Window", new Vector3(-17.95f, 8f, z), new Vector3(0.1f, 5f, 5f), new Color(0.7f, 0.88f, 1f), g, false);
            pane.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.7f, 0.88f, 1f), 0.6f);
        }
        for (int i = 0; i < 16; i++)
            Make.Box("Alphabet Card", new Vector3(-15f + i * 2f, 11f, -14.95f), new Vector3(1.6f, 1.6f, 0.08f), Bright[i % Bright.Length], g, false);
        Make.Cyl("Clock", new Vector3(0f, 11.5f, 14.95f), 1f, 0.1f, Color.white, g, false).transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        Make.Box("Clock Hand", new Vector3(0f, 11.8f, 14.85f), new Vector3(0.08f, 0.7f, 0.05f), Color.black, g, false);
        Make.Box("Clock Hand", new Vector3(0.25f, 11.5f, 14.85f), new Vector3(0.5f, 0.08f, 0.05f), Color.black, g, false);
        Make.Box("Poster", new Vector3(17.95f, 10f, 9f), new Vector3(0.1f, 3f, 4f), Green, g, false);
        Make.Box("Door", new Vector3(10f, 3.5f, -14.95f), new Vector3(3f, 7f, 0.1f), Wood, g, false);
    }

    static void BuildDesks(Transform g)
    {
        foreach (float z in new[] { -5f, 2f })
            foreach (float x in new[] { -8f, -1f, 6f })
            {
                Make.Box("Desk", new Vector3(x, 2.5f, z), new Vector3(3f, 0.2f, 2f), Wood, g);
                foreach (float dx in new[] { -1.35f, 1.35f })
                    foreach (float dz in new[] { -0.85f, 0.85f })
                        Make.Box("Desk Leg", new Vector3(x + dx, 1.2f, z + dz), new Vector3(0.15f, 2.4f, 0.15f), Metal, g);
                // A chair in front of each desk, with its back on the far side.
                Make.Box("Chair Seat", new Vector3(x, 1.4f, z - 2.2f), new Vector3(1.6f, 0.2f, 1.6f), Blue, g);
                foreach (float dx in new[] { -0.7f, 0.7f })
                    foreach (float dz in new[] { -0.7f, 0.7f })
                        Make.Box("Chair Leg", new Vector3(x + dx, 0.65f, z - 2.2f + dz), new Vector3(0.12f, 1.3f, 0.12f), Metal, g);
                Make.Box("Chair Back", new Vector3(x, 2.4f, z - 2.95f), new Vector3(1.6f, 1.8f, 0.15f), Blue, g);
                // Things on the desk.
                Make.Box("Exercise Book", new Vector3(x - 0.6f, 2.62f, z + 0.2f), new Vector3(0.9f, 0.04f, 1.2f), Bright[(int)(x + z + 20) % Bright.Length], g, false);
                Make.Box("Rubber", new Vector3(x + 0.9f, 2.68f, z - 0.4f), new Vector3(0.5f, 0.16f, 0.25f), new Color(1f, 0.6f, 0.7f), g, false);
            }

        // A giant pencil and a ruler make bridges between the back desks.
        Make.Box("Pencil Bridge", new Vector3(-4.5f, 2.5f, 2f), new Vector3(4.2f, 0.2f, 0.5f), Pencil, g);
        Make.Box("Pencil Tip", new Vector3(-2.3f, 2.5f, 2f), new Vector3(0.3f, 0.2f, 0.35f), new Color(0.95f, 0.85f, 0.65f), g, false);
        Make.Box("Pencil Rubber", new Vector3(-6.7f, 2.5f, 2f), new Vector3(0.3f, 0.2f, 0.5f), new Color(1f, 0.6f, 0.7f), g, false);
        Make.Box("Ruler Bridge", new Vector3(2.5f, 2.55f, 2f), new Vector3(4.2f, 0.1f, 0.8f), new Color(0.9f, 0.9f, 0.75f), g);
        for (int i = 0; i < 8; i++)
            Make.Box("Ruler Mark", new Vector3(0.8f + i * 0.5f, 2.61f, 1.7f), new Vector3(0.03f, 0.01f, 0.2f), Color.black, g, false);

        // A paper aeroplane glides between the back desk and the teacher's desk.
        var plane = Make.Box("Paper Aeroplane", Vector3.zero, new Vector3(1.6f, 0.1f, 2f), Color.white, g);
        Make.Box("Fold", new Vector3(0f, 1.5f, 0f), new Vector3(0.1f, 3f, 1f), Color.white, plane.transform, false);
        Kit.Mover(plane, new Vector3(6f, 3.05f, 4.5f), new Vector3(4.6f, 3.05f, 11.5f), 7f);
    }

    static void BuildFront(LevelWorld w, Transform g)
    {
        // Teacher's desk, chair and a pile of books to climb.
        Make.Box("Teacher's Desk", new Vector3(0f, 3.3f, 12f), new Vector3(7f, 0.2f, 3f), Wood, g);
        Make.Box("Desk Front", new Vector3(0f, 1.6f, 10.6f), new Vector3(6.6f, 3.2f, 0.15f), Wood, g);
        foreach (float x in new[] { -3.2f, 3.2f })
            Make.Box("Desk Side", new Vector3(x, 1.6f, 12f), new Vector3(0.2f, 3.2f, 2.8f), Wood, g);
        Make.Box("Teacher's Chair", new Vector3(-5.5f, 1.9f, 12f), new Vector3(2f, 0.2f, 2f), Red, g);
        Make.Cyl("Chair Post", new Vector3(-5.5f, 0f, 12f), 0.15f, 1.8f, Metal, g);
        Make.Box("Chair Back", new Vector3(-5.5f, 3f, 12.95f), new Vector3(2f, 2f, 0.15f), Red, g);
        Make.Box("Book Pile", new Vector3(-7.5f, 0.25f, 12f), new Vector3(1.4f, 0.5f, 1.4f), Blue, g);
        Make.Box("Book Pile", new Vector3(-7.5f, 0.75f, 12f), new Vector3(1.3f, 0.5f, 1.3f), Green, g);

        // On the teacher's desk: an apple, a stack of books and a globe.
        Make.Ball("Apple", new Vector3(-2f, 3.75f, 11.5f), Vector3.one * 0.7f, Red, g, 0.6f);
        Make.Box("Books", new Vector3(-2.5f, 3.6f, 12.8f), new Vector3(1.2f, 0.4f, 0.9f), Pencil, g, false);
        Make.Cyl("Globe Stand", new Vector3(2f, 3.4f, 12f), 0.35f, 0.5f, Metal, g);
        // Bump the globe to spin it.
        var globe = Make.Group("Globe", g);
        globe.localPosition = new Vector3(2f, 4.6f, 12f);
        Make.Prim(PrimitiveType.Sphere, "Globe", Vector3.zero, Vector3.one * 1.4f, Blue, globe, true, null, 0.6f);
        Make.Ball("Land", new Vector3(0.2f, 0.2f, -0.6f), new Vector3(0.6f, 0.5f, 0.3f), Green, globe);
        Make.Ball("Land", new Vector3(-0.45f, -0.1f, 0.45f), new Vector3(0.4f, 0.6f, 0.35f), Green, globe);
        var spin = globe.gameObject.AddComponent<SpinDown>();
        TouchSwitch.Create(g, "Globe Bump", new Vector3(2f, 4.6f, 12f), Vector3.one * 2f, () =>
        {
            spin.Kick(540f);
            Sfx.Play(Sfx.Tune("Whoosh", 0.05f, 400f, 600f, 800f), 0.3f);
        });

        // The school bell: jump on it to ring it.
        Make.Cyl("Bell Base", new Vector3(-1f, 3.4f, 11.4f), 0.45f, 0.1f, Wood, g);
        var bell = Make.Ball("School Bell", new Vector3(-1f, 3.75f, 11.4f), new Vector3(0.8f, 0.6f, 0.8f), Kit.Gold, g, 0.9f);
        TouchSwitch.Create(g, "Bell Switch", new Vector3(-1f, 4f, 11.4f), new Vector3(1f, 1f, 1f),
            () => Sfx.Play(Sfx.Tune("School Bell", 0.07f, 1568f, 1318.5f, 1568f, 1318.5f, 1568f, 1318.5f), 0.4f), bell.transform);

        // Blackboard with a chalk ledge, and shelves up to the tall cupboard.
        Make.Box("Blackboard", new Vector3(0f, 7.5f, 14.95f), new Vector3(14f, 5f, 0.1f), Board, g, false);
        Make.Box("Board Frame", new Vector3(0f, 7.5f, 14.97f), new Vector3(14.4f, 5.4f, 0.06f), Wood, g, false);
        Make.Box("Chalk Squiggle", new Vector3(-3f, 8f, 14.88f), new Vector3(3f, 0.1f, 0.02f), Color.white, g, false, new Vector3(0f, 0f, 10f));
        Make.Box("Chalk Squiggle", new Vector3(3f, 7f, 14.88f), new Vector3(2.4f, 0.1f, 0.02f), Color.white, g, false, new Vector3(0f, 0f, -15f));
        Make.Box("Chalk Ledge", new Vector3(0f, 4.5f, 14.6f), new Vector3(16f, 0.2f, 0.8f), Wood, g);
        Make.Box("Chalk", new Vector3(1f, 4.65f, 14.6f), new Vector3(0.5f, 0.1f, 0.1f), Color.white, g, false);
        Make.Box("Wall Shelf", new Vector3(-9.6f, 5.75f, 14.5f), new Vector3(1.6f, 0.3f, 1f), Wood, g);
        Make.Box("Wall Shelf", new Vector3(-12.2f, 7.05f, 14.5f), new Vector3(1.6f, 0.3f, 1f), Wood, g);
        Make.Box("High Shelf", new Vector3(10f, 6.25f, 14.5f), new Vector3(1.6f, 0.3f, 1f), Wood, g);

        Make.Box("Tall Cupboard", new Vector3(-15.9f, 4.25f, 12f), new Vector3(4.2f, 8.5f, 6f), new Color(0.62f, 0.45f, 0.30f), g);
        Make.Box("Cupboard Door", new Vector3(-13.78f, 4.2f, 10.5f), new Vector3(0.05f, 7.6f, 2.8f), Wood, g, false);
        Make.Box("Cupboard Door", new Vector3(-13.78f, 4.2f, 13.5f), new Vector3(0.05f, 7.6f, 2.8f), Wood, g, false);
        Kit.Nest(w, new Vector3(-15.9f, 9.1f, 12f), 135f);
    }

    static void BuildLockersAndBall(Transform g)
    {
        Make.Box("Lockers", new Vector3(17f, 3.5f, -4f), new Vector3(2f, 7f, 16f), Blue, g);
        for (float z = -11f; z <= 3f; z += 2f)
        {
            Make.Box("Locker Line", new Vector3(15.98f, 3.5f, z + 1f), new Vector3(0.04f, 6.8f, 0.06f), new Color(0.2f, 0.35f, 0.7f), g, false);
            Make.Box("Locker Vent", new Vector3(15.98f, 5.8f, z), new Vector3(0.04f, 0.6f, 1f), new Color(0.2f, 0.35f, 0.7f), g, false);
        }

        // A playground ball that bounces you up onto the lockers.
        Vector3 ball = new Vector3(13f, 0f, -8f);
        var b = Make.Prim(PrimitiveType.Sphere, "Playground Ball", ball + Vector3.up * 0.8f, Vector3.one * 1.6f, Red, g, true, null, 0.5f);
        Kit.Bouncer(g, ball + Vector3.up * 1.45f, 0.6f, 0.25f, 18.5f, b.transform);
    }

    static void BuildStapler(Transform root)
    {
        var s = Patroller.Create(Make.Group("Stapler", root), "Snappy Stapler", new Vector3(-11f, 0f, -2.5f), new Vector3(9f, 0f, -2.5f), 10f, 0.5f, 1f);
        s.popColor = Red;
        s.waddle = 4f;
        var art = s.art;
        Make.Box("Stapler Base", new Vector3(0f, 0.15f, 0f), new Vector3(0.6f, 0.3f, 1.3f), new Color(0.2f, 0.2f, 0.22f), art, false);
        Make.Box("Stapler Top", new Vector3(0f, 0.5f, -0.05f), new Vector3(0.55f, 0.3f, 1.25f), Red, art, false, new Vector3(-8f, 0f, 0f));
        for (int side = -1; side <= 1; side += 2)
        {
            Make.Ball("Eye", new Vector3(side * 0.13f, 0.78f, 0.45f), Vector3.one * 0.2f, Color.white, art);
            Make.Ball("Pupil", new Vector3(side * 0.13f, 0.78f, 0.55f), Vector3.one * 0.08f, Color.black, art);
            Make.Box("Brow", new Vector3(side * 0.13f, 0.92f, 0.5f), new Vector3(0.18f, 0.03f, 0.03f), Color.black, art, false, new Vector3(0f, 0f, side * -20f));
        }
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Floor.
            new Vector3(0f, 0.7f, -10f), new Vector3(-12f, 0.7f, -12f), new Vector3(12f, 0.7f, 12f), new Vector3(-12f, 0.7f, 4f), new Vector3(0f, 0.7f, -2.5f),
            // Chairs, desks and bridges.
            new Vector3(-8f, 2.1f, -7.2f), new Vector3(6f, 2.1f, -7.2f), new Vector3(-1f, 3.2f, -5f), new Vector3(-8f, 3.2f, 2f), new Vector3(6f, 3.2f, 2f),
            new Vector3(-4.5f, 3.2f, 2f), new Vector3(2.5f, 3.2f, 2f), new Vector3(5.3f, 3.7f, 8f),
            // Teacher's desk and the board.
            new Vector3(-7.5f, 1.6f, 12f), new Vector3(-5.5f, 2.6f, 12f), new Vector3(0f, 4f, 11f), new Vector3(-0.5f, 4f, 13f),
            new Vector3(-5f, 5.2f, 14.6f), new Vector3(5f, 5.2f, 14.6f),
            // Shelves and lockers.
            new Vector3(-9.6f, 6.5f, 14.5f), new Vector3(-12.2f, 7.8f, 14.5f), new Vector3(17f, 7.6f, 0f));
        Kit.Golden(w, new Vector3(2f, 5.8f, 12f), new Vector3(17f, 7.6f, -8f), new Vector3(10f, 7f, 14.5f));
    }
}
