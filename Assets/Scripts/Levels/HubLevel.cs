using UnityEngine;

/// <summary>
/// Robin's Meadow: the hub. A round lawn with a door to each level, and a wardrobe corner where you can
/// dress up the robin and the bear.
/// </summary>
public static class HubLevel
{
    static readonly Color Sky = new Color(0.62f, 0.82f, 0.98f);
    static readonly Color Lawn = new Color(0.45f, 0.74f, 0.32f);
    static readonly Color LawnDark = new Color(0.38f, 0.66f, 0.28f);
    static readonly Color Hedge = new Color(0.22f, 0.50f, 0.22f);
    static readonly Color Stone = new Color(0.80f, 0.78f, 0.74f);
    static readonly Color Wood = new Color(0.62f, 0.44f, 0.28f);
    static readonly Color Water = new Color(0.45f, 0.72f, 0.95f);

    public const float DoorRadius = 14.5f;
    // The doors spread in a wide arc round the north of the meadow; the wardrobe sits off to the south-west.
    const float FirstDoorAngle = -122f, LastDoorAngle = 122f;
    const float WardrobeAngle = -150f;

    static float DoorAngle(int i, int count) => count <= 1 ? 0f : Mathf.Lerp(FirstDoorAngle, LastDoorAngle, i / (float)(count - 1));

    public static void Build(LevelWorld w)
    {
        var root = w.root;
        Kit.Lighting(w, new Vector3(50f, -30f, 0f), new Color(1f, 0.96f, 0.88f), 1.15f,
            new Color(0.62f, 0.74f, 0.88f), new Color(0.58f, 0.66f, 0.56f), new Color(0.34f, 0.36f, 0.26f), Sky, 50f, 140f);

        var g = Make.Group("Meadow", root);
        Make.Cyl("Lawn", new Vector3(0f, -1f, 0f), 18f, 1f, Lawn, g);
        Make.Cyl("Mown Circle", new Vector3(0f, 0f, 0f), 5f, 0.02f, LawnDark, g, false);

        // A ring of hedge all the way round, with invisible walls above it.
        for (int i = 0; i < 28; i++)
        {
            float a = i / 28f * 360f;
            Vector3 dir = Quaternion.Euler(0f, a, 0f) * Vector3.forward;
            Make.Box("Hedge", dir * 17.5f + Vector3.up * 1.2f, new Vector3(4.2f, 2.4f, 1.6f), Hedge, g, true, new Vector3(0f, a, 0f));
            Make.Wall("Invisible Wall", dir * 17.5f + Vector3.up * 20f, new Vector3(4.2f, 40f, 1.6f), g);
            g.GetChild(g.childCount - 1).localRotation = Quaternion.Euler(0f, a, 0f);
        }

        // A little fountain in the middle.
        Make.Cyl("Fountain", new Vector3(0f, 0f, 2f), 2f, 0.6f, Stone, g);
        Make.Cyl("Fountain Water", new Vector3(0f, 0.6f, 2f), 1.7f, 0.02f, Water, g, false, 0.9f);
        Make.Cyl("Fountain Pillar", new Vector3(0f, 0.6f, 2f), 0.3f, 1.2f, Stone, g);
        Make.Cyl("Fountain Top", new Vector3(0f, 1.8f, 2f), 0.7f, 0.2f, Stone, g);
        var spout = Make.Ball("Splash", new Vector3(0f, 2.3f, 2f), new Vector3(0.6f, 0.8f, 0.6f), Water, g, 0.9f);
        spout.GetComponent<Renderer>().sharedMaterial = Make.Glow(Water, 0.4f, 0.9f);

        // Flowers scattered round the edge.
        var rng = new System.Random(3);
        Color[] petals = { new Color(1f, 0.4f, 0.55f), new Color(1f, 0.85f, 0.25f), new Color(0.7f, 0.5f, 1f), Color.white };
        for (int i = 0; i < 60; i++)
        {
            float a = (float)rng.NextDouble() * Mathf.PI * 2f;
            float r = 16f + (float)rng.NextDouble() * 0.8f;
            var p = new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
            Make.Cyl("Stem", p, 0.03f, 0.5f, Hedge, g, false);
            Make.Ball("Flower", p + Vector3.up * 0.55f, Vector3.one * 0.25f, petals[i % petals.Length], g);
        }

        BuildDoors(w, g);
        BuildWardrobe(w, g);

        // A couple of bouncy mushrooms just for fun.
        foreach (var p in new[] { new Vector3(5f, 0f, -3f), new Vector3(-5f, 0f, -3f) })
        {
            Make.Cyl("Stem", p, 0.3f, 0.7f, new Color(0.96f, 0.92f, 0.84f), g);
            var cap = Make.Ball("Cap", p + Vector3.up * 0.75f, new Vector3(2f, 0.6f, 2f), new Color(0.9f, 0.2f, 0.2f), g, 0.3f);
            Kit.Bouncer(g, p + Vector3.up * 0.75f, 0.95f, 0.3f, 14f, cap.transform);
        }

        w.robinStart = new Vector3(0f, 0.1f, -7f);
        w.bearStart = new Vector3(1.4f, 0.1f, -7.6f);
        w.startYaw = 0f;
        w.nestCenter = new Vector3(0f, -100f, 0f); // no nest in the hub
    }

    static void BuildDoors(LevelWorld w, Transform g)
    {
        for (int i = 0; i < Levels.All.Length; i++)
        {
            var level = Levels.All[i];
            var rot = Quaternion.Euler(0f, DoorAngle(i, Levels.All.Length), 0f);
            Vector3 pos = rot * Vector3.forward * DoorRadius;

            var door = Make.Group(level.title + " Door", g);
            door.localPosition = pos;
            door.localRotation = rot; // its front (-z) faces the middle of the meadow

            Color frame = Customisation.Darker(level.doorColor, 0.6f);
            Make.Box("Step", new Vector3(0f, 0.1f, 0f), new Vector3(3.6f, 0.2f, 1.6f), Stone, door);
            Make.Box("Post", new Vector3(-1.5f, 2.1f, 0f), new Vector3(0.5f, 4f, 0.8f), frame, door);
            Make.Box("Post", new Vector3(1.5f, 2.1f, 0f), new Vector3(0.5f, 4f, 0.8f), frame, door);
            Make.Box("Lintel", new Vector3(0f, 4.3f, 0f), new Vector3(3.6f, 0.6f, 0.9f), frame, door);
            var portal = Make.Box("Portal", new Vector3(0f, 2.15f, 0.05f), new Vector3(2.5f, 3.9f, 0.1f), level.doorColor, door, false);
            portal.GetComponent<Renderer>().sharedMaterial = Make.Glow(level.doorColor, 0.9f);
            portal.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            Make.Box("Back", new Vector3(0f, 2.15f, 0.25f), new Vector3(2.6f, 4f, 0.3f), frame, door);
            Kit.PointLight(door, new Vector3(0f, 2f, -1f), level.doorColor, 5f, 1.5f, false);

            // A golden star on top once the level has been finished.
            if (Levels.Completed(level))
            {
                var star = Make.Prim(PrimitiveType.Cube, "Star", new Vector3(0f, 5.1f, 0f), Vector3.one * 0.5f, Kit.Gold, door, false, new Vector3(45f, 0f, 45f));
                star.GetComponent<Renderer>().sharedMaterial = Make.Glow(Kit.Gold, 1.2f);
                star.AddComponent<Spin>().degreesPerSecond = 90f;
            }

            // Walking into the glowing doorway takes you to the level.
            var trigger = new GameObject("Door Trigger");
            trigger.transform.SetParent(door, false);
            trigger.transform.localPosition = new Vector3(0f, 1.5f, -0.3f);
            var box = trigger.AddComponent<BoxCollider>();
            box.isTrigger = true;
            box.size = new Vector3(2.4f, 3f, 0.8f);
            trigger.AddComponent<Rigidbody>().isKinematic = true;
            var hubDoor = trigger.AddComponent<HubDoor>();
            hubDoor.level = level;
            hubDoor.labelPoint = door.position + Vector3.up * 5.6f;
            w.doors.Add(hubDoor);
        }
    }

    static void BuildWardrobe(LevelWorld w, Transform g)
    {
        var corner = Make.Group("Wardrobe Corner", g);
        var facing = Quaternion.Euler(0f, WardrobeAngle, 0f);
        corner.localPosition = facing * Vector3.forward * 11f;
        corner.localRotation = facing; // its front faces the middle of the meadow

        // The wardrobe itself.
        Make.Box("Wardrobe", new Vector3(0f, 1.8f, 1.5f), new Vector3(3f, 3.6f, 1.2f), Wood, corner);
        Make.Box("Wardrobe Door", new Vector3(-0.73f, 1.8f, 0.88f), new Vector3(1.4f, 3.3f, 0.05f), Customisation.Darker(Wood, 0.85f), corner, false);
        Make.Box("Wardrobe Door", new Vector3(0.73f, 1.8f, 0.88f), new Vector3(1.4f, 3.3f, 0.05f), Customisation.Darker(Wood, 0.85f), corner, false);
        Make.Ball("Knob", new Vector3(-0.15f, 1.8f, 0.84f), Vector3.one * 0.12f, Kit.Gold, corner, 0.8f);
        Make.Ball("Knob", new Vector3(0.15f, 1.8f, 0.84f), Vector3.one * 0.12f, Kit.Gold, corner, 0.8f);
        var hanger = Make.Box("Hanger Sign", new Vector3(0f, 3.95f, 1.5f), new Vector3(1.6f, 0.5f, 0.1f), new Color(1f, 0.55f, 0.7f), corner, false);
        hanger.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.55f, 0.7f), 0.5f);

        // Stand on the pad to open the wardrobe.
        var pad = Make.Cyl("Dressing Pad", new Vector3(0f, 0f, -0.5f), 1f, 0.08f, new Color(1f, 0.55f, 0.7f), corner, false);
        pad.GetComponent<Renderer>().sharedMaterial = Make.Glow(new Color(1f, 0.55f, 0.7f), 0.6f);
        var trigger = new GameObject("Dressing Trigger");
        trigger.transform.SetParent(corner, false);
        trigger.transform.localPosition = new Vector3(0f, 0.8f, -0.5f);
        var col = trigger.AddComponent<CapsuleCollider>();
        col.isTrigger = true;
        col.radius = 0.9f;
        col.height = 1.6f;
        trigger.AddComponent<Rigidbody>().isKinematic = true;
        trigger.AddComponent<DressingPad>();

        // Statues on plinths that show the current outfits.
        foreach (int who in new[] { 0, 1 })
        {
            float x = who == 0 ? -2.6f : 2.6f;
            Make.Cyl("Plinth", new Vector3(x, 0f, 0.6f), 0.7f, 1f, Stone, corner);
            var holder = Make.Group(who == 0 ? "Robin Statue" : "Bear Statue", corner);
            holder.localPosition = new Vector3(x, 1f, 0.6f);
            holder.localScale = Vector3.one * 1.6f;
            var display = holder.gameObject.AddComponent<DisplayModel>();
            display.player = who;
            display.Refresh();
            w.displays.Add(display);
        }
    }
}

/// <summary>A glowing doorway in the hub that takes you to a level.</summary>
public class HubDoor : MonoBehaviour
{
    public LevelInfo level;
    public Vector3 labelPoint;

    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<PlayerController>() != null && RobinGame.Instance != null)
            RobinGame.Instance.EnterDoor(level);
    }
}

/// <summary>Stand here to open the wardrobe and change outfits.</summary>
public class DressingPad : MonoBehaviour
{
    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<PlayerController>() != null && RobinGame.Instance != null)
            RobinGame.Instance.OpenWardrobe();
    }
}

/// <summary>A statue of the robin or bear showing its current outfit. It turns slowly and idles.</summary>
public class DisplayModel : MonoBehaviour
{
    public int player;
    CharacterModel model;

    public void Refresh()
    {
        if (model != null)
        {
            if (Application.isPlaying) Destroy(model.gameObject);
            else DestroyImmediate(model.gameObject);
        }
        model = player == 0 ? (CharacterModel)RobinModel.Build(transform) : BearModel.Build(transform);
    }

    void Update()
    {
        transform.Rotate(0f, 25f * Time.deltaTime, 0f, Space.Self);
        if (model != null) model.Tick(0f, true, 0f, false, false, Time.deltaTime);
    }
}
