using UnityEngine;

/// <summary>
/// The Office: you're tiny among desks, swivel chairs and computers. Climb the printer and the box files
/// up to the nest on the bookshelf, ride the air vent, and keep clear of the robot vacuum.
/// </summary>
public static class OfficeLevel
{
    static readonly Color Sky = new Color(0.88f, 0.90f, 0.93f);
    static readonly Color Carpet = new Color(0.42f, 0.48f, 0.58f);
    static readonly Color CarpetDark = new Color(0.38f, 0.43f, 0.52f);
    static readonly Color Wall = new Color(0.93f, 0.93f, 0.90f);
    static readonly Color DeskTop = new Color(0.85f, 0.78f, 0.65f);
    static readonly Color Metal = new Color(0.60f, 0.62f, 0.66f);
    static readonly Color Black = new Color(0.12f, 0.12f, 0.14f);
    static readonly Color ChairBlue = new Color(0.20f, 0.35f, 0.65f);
    static readonly Color Cardboard = new Color(0.72f, 0.56f, 0.38f);
    static readonly Color[] Binders = { new Color(0.85f, 0.25f, 0.25f), new Color(0.25f, 0.5f, 0.85f), new Color(0.95f, 0.8f, 0.25f), new Color(0.35f, 0.7f, 0.4f) };

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(55f, 40f, 0f), new Color(1f, 0.98f, 0.94f), 1.0f,
            new Color(0.82f, 0.84f, 0.88f), new Color(0.68f, 0.70f, 0.72f), new Color(0.40f, 0.42f, 0.45f), Sky, 50f, 130f, 0.5f);

        var g = Make.Group("Office", root);
        for (int ix = 0; ix < 6; ix++)
            for (int iz = 0; iz < 5; iz++)
                Make.Box("Carpet Tile", new Vector3(-15f + ix * 6f, -0.5f, -12f + iz * 6f), new Vector3(6f, 1f, 6f), (ix + iz) % 2 == 0 ? Carpet : CarpetDark, g);
        Kit.Room(root, new Vector2(-18f, -15f), new Vector2(18f, 15f), 12f, 1f, Wall);
        foreach (float x in new[] { -10f, 0f, 10f })
        {
            var pane = Make.Box("Window", new Vector3(x, 7f, -14.95f), new Vector3(7f, 4f, 0.1f), new Color(0.7f, 0.85f, 1f), g, false);
            pane.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.7f, 0.85f, 1f), 0.25f);
        }
        Make.Box("Whiteboard", new Vector3(17.95f, 6f, 0f), new Vector3(0.1f, 3f, 6f), Color.white, g, false);
        Make.Box("Clock", new Vector3(-17.95f, 9f, 0f), new Vector3(0.1f, 1.5f, 1.5f), Color.white, g, false);

        foreach (var d in new[] { new Vector3(-10f, 0f, -6f), new Vector3(-10f, 0f, 4f), new Vector3(6f, 0f, -6f), new Vector3(6f, 0f, 4f) })
            Desk(g, d);
        BuildClimb(w, g);
        BuildGadgets(w, g);
        BuildVacuum(root);
        PlaceCandy(w);
        w.bearStart = new Vector3(0f, 0.1f, -10f);
    }

    /// <summary>A desk with a monitor and keyboard, and a swivel chair in front that spins when you bump it.</summary>
    static void Desk(Transform g, Vector3 at)
    {
        Make.Box("Desk", at + new Vector3(0f, 2.7f, 0f), new Vector3(5f, 0.2f, 3f), DeskTop, g);
        foreach (float dx in new[] { -2.35f, 2.35f })
            Make.Box("Desk Side", at + new Vector3(dx, 1.3f, 0f), new Vector3(0.2f, 2.6f, 2.8f), Metal, g);
        Make.Box("Monitor", at + new Vector3(0f, 3.5f, 0.9f), new Vector3(2.2f, 1.4f, 0.15f), Black, g);
        var screen = Make.Box("Screen", at + new Vector3(0f, 3.5f, 0.81f), new Vector3(2f, 1.2f, 0.02f), new Color(0.4f, 0.75f, 1f), g, false);
        screen.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.4f, 0.75f, 1f), 0.8f);
        Make.Box("Monitor Stand", at + new Vector3(0f, 2.95f, 1.05f), new Vector3(0.3f, 0.3f, 0.3f), Black, g, false);
        Make.Box("Keyboard", at + new Vector3(0f, 2.83f, 0f), new Vector3(1.8f, 0.06f, 0.6f), new Color(0.85f, 0.85f, 0.85f), g, false);
        Make.Cyl("Mug", at + new Vector3(2f, 2.8f, 0.9f), 0.25f, 0.5f, Binders[(int)(at.x + at.z + 30) % Binders.Length], g);

        // The swivel chair: bump it to spin it round.
        var chair = Make.Group("Swivel Chair", g);
        chair.localPosition = at + new Vector3(0f, 0f, -2.8f);
        Make.Cyl("Chair Base", Vector3.zero, 0.9f, 0.15f, Black, chair, false);
        Make.Cyl("Chair Post", Vector3.up * 0.15f, 0.12f, 1.45f, Metal, chair, false);
        Make.Cyl("Chair Seat", Vector3.up * 1.6f, 0.9f, 0.2f, ChairBlue, chair);
        Make.Box("Chair Back", new Vector3(0f, 2.6f, -0.8f), new Vector3(1.6f, 1.6f, 0.2f), ChairBlue, chair);
        var spin = chair.gameObject.AddComponent<SpinDown>();
        TouchSwitch.Create(g, "Chair Bump", chair.position + Vector3.up * 1.2f, new Vector3(2f, 2.4f, 2f), () =>
        {
            spin.Kick(360f);
            Sfx.Play(Sfx.Tune("Squeak Chair", 0.04f, 900f, 700f, 900f), 0.25f);
        });
    }

    static void BuildClimb(LevelWorld w, Transform g)
    {
        // From the desk: printer on a cabinet, a stack of ring binders, a tower of box files, then the bookshelf.
        Make.Box("Printer Cabinet", new Vector3(6f, 1.6f, 7.5f), new Vector3(2.4f, 3.2f, 2f), Metal, g);
        Make.Box("Printer", new Vector3(6f, 3.7f, 7.5f), new Vector3(2.4f, 1f, 2f), new Color(0.9f, 0.9f, 0.9f), g);
        Make.Box("Paper Tray", new Vector3(6f, 3.6f, 6.4f), new Vector3(1.6f, 0.05f, 0.4f), Color.white, g, false);
        for (int i = 0; i < 7; i++)
            Make.Box("Ring Binder", new Vector3(6f, 0.4f + i * 0.8f, 9.8f), new Vector3(1.6f, 0.8f, 1.2f), Binders[i % Binders.Length], g);
        for (int i = 0; i < 5; i++)
            Make.Box("Box File", new Vector3(6.2f, 0.7f + i * 1.4f, 11.4f), new Vector3(1.6f, 1.4f, 1f), i % 2 == 0 ? Cardboard : new Color(0.62f, 0.48f, 0.32f), g);

        Make.Box("Bookshelf", new Vector3(8f, 4.25f, 13.5f), new Vector3(6f, 8.5f, 3f), new Color(0.55f, 0.40f, 0.28f), g);
        for (int s = 0; s < 4; s++)
            for (int b = 0; b < 12; b++)
                Make.Box("Book", new Vector3(5.4f + b * 0.43f, 1f + s * 2f, 11.98f), new Vector3(0.38f, 1.5f, 0.04f), Binders[(b + s) % Binders.Length], g, false);
        Kit.Nest(w, new Vector3(8f, 9.1f, 13.5f), 200f);

        // Filing cabinets and a water cooler.
        for (int i = 0; i < 3; i++)
            Make.Box("Filing Cabinet", new Vector3(-16.9f, 1.5f + i * 0.5f, 8f + i * 2.1f), new Vector3(2f, 3f + i, 2f), Metal, g);
        Make.Box("Plant Pot", new Vector3(16f, 0.8f, 12f), new Vector3(1.6f, 1.6f, 1.6f), new Color(0.85f, 0.5f, 0.35f), g);
        Make.Ball("Plant", new Vector3(16f, 3f, 12f), new Vector3(2f, 3f, 2f), new Color(0.3f, 0.6f, 0.3f), g);
    }

    static void BuildGadgets(LevelWorld w, Transform g)
    {
        // A squishy stress ball on a desk that bounces you sky-high.
        var ball = Make.Prim(PrimitiveType.Sphere, "Stress Ball", new Vector3(-11.5f, 3.3f, -6.5f), Vector3.one * 1.1f, new Color(1f, 0.55f, 0.2f), g, false, null, 0.5f);
        Kit.Bouncer(g, new Vector3(-11.5f, 2.8f, -6.5f), 0.6f, 0.9f, 14f, ball.transform);

        // The water cooler: bump it for a glug.
        Make.Box("Water Cooler", new Vector3(14f, 1.2f, -12f), new Vector3(1.4f, 2.4f, 1.4f), Color.white, g);
        var bottle = Make.Cyl("Water Bottle", new Vector3(14f, 2.4f, -12f), 0.6f, 0.8f, new Color(0.5f, 0.8f, 1f), g, true, 0.9f);
        bottle.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.5f, 0.8f, 1f), 0.3f, 0.9f);
        TouchSwitch.Create(g, "Cooler Bump", new Vector3(14f, 1.6f, -12f), new Vector3(1.9f, 3.4f, 1.9f), () =>
        {
            Sfx.Play(Sfx.Tune("Glug", 0.08f, 300f, 240f, 300f, 220f), 0.4f);
            CandyPop.Spawn(new Vector3(14f, 3.4f, -12f), new Color(0.6f, 0.85f, 1f), 10, 2f, 0.1f);
        }, bottle.transform);

        // The photocopier: jump on it and it flashes and spits out paper.
        Make.Box("Photocopier", new Vector3(-14f, 1.25f, -12f), new Vector3(3f, 2.5f, 2f), new Color(0.88f, 0.88f, 0.86f), g);
        var flash = Kit.PointLight(g, new Vector3(-14f, 3.2f, -12f), new Color(0.7f, 1f, 0.8f), 7f, 0f, false);
        var lid = Make.Box("Copier Lid", new Vector3(-14f, 2.55f, -12f), new Vector3(2.8f, 0.1f, 1.8f), new Color(0.3f, 0.3f, 0.32f), g, false);
        TouchSwitch.Create(g, "Copier Button", new Vector3(-14f, 3f, -12f), new Vector3(3f, 1f, 2f), () =>
        {
            flash.intensity = 4f;
            Sfx.Play(Sfx.Tune("Copier", 0.05f, 440f, 554f, 659f, 880f), 0.35f);
            CandyPop.Spawn(new Vector3(-12.3f, 1.5f, -12f), Color.white, 14, 3f, 0.18f);
        }, lid.transform).cooldown = 1.5f;
        flash.gameObject.AddComponent<FadeLight>();

        // An air vent in the floor with a switch beside it: ride the breeze up.
        Make.Box("Vent Grille", new Vector3(0f, 0.02f, 0f), new Vector3(1.6f, 0.04f, 1.6f), Metal, g, false);
        var jet = WaterJet.Create(g, new Vector3(0f, 0.05f, 0f), 6f, 8f, new Color(0.95f, 0.97f, 1f));
        var button = Make.Cyl("Vent Switch", new Vector3(0f, 0f, -3f), 0.5f, 0.25f, new Color(0.3f, 0.8f, 0.4f), g, false);
        TouchSwitch.Create(g, "Vent Switch", new Vector3(0f, 0.6f, -3f), new Vector3(1.2f, 1.2f, 1.2f), () => jet.TurnOn(12f), button.transform);
    }

    /// <summary>A robot vacuum that trundles about the floor. Bump into it and it bumps you back.</summary>
    static void BuildVacuum(Transform root)
    {
        var v = Patroller.Create(Make.Group("Robot Vacuum", root), "Robot Vacuum", new Vector3(-3.5f, 0f, -12f), new Vector3(-3.5f, 0f, 10f), 11f, 0.85f, 0.6f);
        v.popColor = new Color(0.7f, 0.7f, 0.75f);
        v.waddle = 1f;
        Make.Cyl("Vacuum Body", Vector3.zero, 0.8f, 0.3f, Black, v.art, false, 0.6f);
        Make.Cyl("Vacuum Top", new Vector3(0f, 0.3f, 0f), 0.6f, 0.05f, Metal, v.art, false, 0.6f);
        var eye = Make.Ball("Vacuum Light", new Vector3(0f, 0.33f, 0.5f), new Vector3(0.3f, 0.1f, 0.15f), new Color(0.3f, 1f, 0.5f), v.art);
        eye.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(0.3f, 1f, 0.5f), 2f);
    }

    static void PlaceCandy(LevelWorld w)
    {
        Kit.Sweets(w,
            // Floor.
            new Vector3(-14f, 0.7f, 0f), new Vector3(14f, 0.7f, 0f), new Vector3(0f, 0.7f, -12f), new Vector3(12f, 0.7f, 10f), new Vector3(-6f, 0.7f, 12f),
            // Chairs and desks.
            new Vector3(-10f, 2.4f, -8.8f), new Vector3(6f, 2.4f, -8.8f), new Vector3(-10f, 2.4f, 1.2f), new Vector3(6f, 2.4f, 1.2f),
            new Vector3(-8.5f, 3.4f, -6.5f), new Vector3(-8.5f, 3.4f, 4f), new Vector3(7.5f, 3.4f, -6.5f), new Vector3(4.5f, 3.4f, 4f),
            // On top of two monitors.
            new Vector3(-10f, 4.8f, 4.9f), new Vector3(6f, 4.8f, -5.1f),
            // Up to the nest.
            new Vector3(6f, 4.8f, 7.5f), new Vector3(6f, 6.2f, 9.8f), new Vector3(6.2f, 7.6f, 11.4f), new Vector3(10f, 9.1f, 13.5f),
            // Photocopier and the air vent.
            new Vector3(-14f, 3.1f, -12f), new Vector3(0f, 3.5f, 0f), new Vector3(0f, 6.5f, 0f));
        Kit.Golden(w, new Vector3(-11.5f, 7.2f, -6.5f), new Vector3(14f, 3.9f, -12f), new Vector3(0f, 8.2f, 0f));
    }
}

/// <summary>A light that fades back to dark after being flashed on.</summary>
public class FadeLight : MonoBehaviour
{
    Light lamp;
    void Awake() => lamp = GetComponent<Light>();
    void Update()
    {
        if (lamp != null && lamp.intensity > 0f) lamp.intensity = Mathf.MoveTowards(lamp.intensity, 0f, Time.deltaTime * 5f);
    }
}
