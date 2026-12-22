using UnityEngine;

/// <summary>A little polar bear built from spheres, with a waddling walk.</summary>
public class BearModel : CharacterModel
{
    Transform body, head;
    readonly Transform[] legs = new Transform[4];
    float time, walkPhase, squash, sink;

    static readonly Color Muzzle = new Color(0.94f, 0.91f, 0.85f);
    static readonly Color Black = new Color(0.06f, 0.06f, 0.08f);
    static readonly Color Pink = new Color(1f, 0.72f, 0.75f);

    public static BearModel Build(Transform parent)
    {
        var root = Make.Group("Bear Model", parent);
        var m = root.gameObject.AddComponent<BearModel>();
        Color Fur = Customisation.BearFurColor;
        Color Shade = Customisation.Darker(Fur, 0.9f);

        var b = m.body = Make.Group("Body", root);
        Make.Ball("Torso", new Vector3(0f, 0.48f, -0.02f), new Vector3(0.75f, 0.62f, 0.95f), Fur, b);
        Make.Ball("Tail", new Vector3(0f, 0.55f, -0.48f), Vector3.one * 0.15f, Fur, b);

        var h = m.head = Make.Group("Head", b);
        h.localPosition = new Vector3(0f, 0.8f, 0.36f);
        Make.Ball("Skull", Vector3.zero, new Vector3(0.56f, 0.52f, 0.52f), Fur, h);
        Make.Ball("Muzzle", new Vector3(0f, -0.08f, 0.23f), new Vector3(0.28f, 0.21f, 0.24f), Muzzle, h);
        Make.Ball("Nose", new Vector3(0f, -0.03f, 0.35f), new Vector3(0.11f, 0.08f, 0.08f), Black, h, 0.8f);
        for (int side = -1; side <= 1; side += 2)
        {
            Make.Ball("Eye", new Vector3(side * 0.12f, 0.07f, 0.22f), Vector3.one * 0.07f, Black, h, 0.8f);
            Make.Ball("Shine", new Vector3(side * 0.12f + 0.012f, 0.088f, 0.25f), Vector3.one * 0.022f, Color.white, h);
            Make.Ball("Ear", new Vector3(side * 0.19f, 0.23f, -0.03f), new Vector3(0.17f, 0.17f, 0.1f), Fur, h);
            Make.Ball("Inner Ear", new Vector3(side * 0.19f, 0.23f, 0.01f), new Vector3(0.09f, 0.09f, 0.06f), Pink, h);
            Make.Ball("Cheek", new Vector3(side * 0.17f, -0.07f, 0.17f), new Vector3(0.08f, 0.05f, 0.04f), Pink, h);
        }

        Hats.Build(Customisation.BearHat, h, new Vector3(0f, 0.24f, -0.02f), 1.35f);

        // A scarf round the neck.
        if (Customisation.BearScarf > 0)
        {
            Color scarf = Customisation.BearScarfColor;
            Make.Prim(PrimitiveType.Cylinder, "Scarf", new Vector3(0f, 0.64f, 0.26f), new Vector3(0.6f, 0.06f, 0.5f), scarf, b, false, new Vector3(-30f, 0f, 0f));
            Make.Box("Scarf End", new Vector3(0.16f, 0.5f, 0.42f), new Vector3(0.1f, 0.26f, 0.04f), scarf, b, false, new Vector3(-10f, 0f, 12f));
            Make.Box("Scarf Stripe", new Vector3(0.16f, 0.42f, 0.44f), new Vector3(0.105f, 0.04f, 0.045f), Color.white, b, false, new Vector3(-10f, 0f, 12f));
        }

        // Legs: front left, front right, back left, back right.
        int i = 0;
        foreach (float z in new[] { 0.25f, -0.25f })
            foreach (int side in new[] { -1, 1 })
            {
                var pivot = Make.Group("Leg", b);
                pivot.localPosition = new Vector3(side * 0.2f, 0.3f, z);
                Make.Ball("Leg", new Vector3(0f, -0.15f, 0f), new Vector3(0.24f, 0.34f, 0.26f), Fur, pivot);
                Make.Ball("Paw", new Vector3(0f, -0.29f, 0.04f), new Vector3(0.2f, 0.07f, 0.2f), Shade, pivot);
                m.legs[i++] = pivot;
            }
        if (Look.New) CustomDress.Bear(b, h, m.legs);
        return m;
    }

    public override void Jump() => squash = -0.5f;
    public override void Land() => squash = 0.6f;
    public override void Flap() => squash = -0.4f; // only happens on bouncy mushrooms

    public override void Tick(float speed01, bool grounded, float verticalSpeed, bool gliding, bool inWater, float dt)
    {
        time += dt;
        float bob = 0f, roll = 0f, swing = 0f;
        if (grounded)
        {
            if (speed01 > 0.05f)
            {
                walkPhase += dt * (6f + 8f * speed01);
                bob = Mathf.Abs(Mathf.Sin(walkPhase)) * 0.05f * speed01;
                roll = Mathf.Sin(walkPhase) * 6f * speed01;
                swing = Mathf.Sin(walkPhase) * 35f * Mathf.Clamp01(speed01 * 1.5f);
            }
            else
            {
                walkPhase = 0f;
                bob = Mathf.Sin(time * 1.8f) * 0.008f;
            }
        }

        // Diagonal pairs move together, like a real four-legged walk; in the air the legs splay.
        float air = grounded ? 0f : -25f;
        legs[0].localRotation = Quaternion.Euler(swing + air, 0f, 0f);
        legs[3].localRotation = Quaternion.Euler(swing - air, 0f, 0f);
        legs[1].localRotation = Quaternion.Euler(-swing + air, 0f, 0f);
        legs[2].localRotation = Quaternion.Euler(-swing - air, 0f, 0f);

        sink = Mathf.MoveTowards(sink, inWater ? 0.2f : 0f, dt * 1.5f);
        squash = Mathf.MoveTowards(squash, 0f, dt * 4f);
        body.localScale = new Vector3(1f + 0.2f * squash, 1f - 0.25f * squash, 1f + 0.2f * squash);
        body.localPosition = new Vector3(0f, bob - sink, 0f);
        float pitch = grounded ? 0f : Mathf.Clamp(-verticalSpeed * 1.5f, -15f, 15f);
        body.localRotation = Quaternion.Euler(pitch, 0f, roll);

        float idle = grounded && speed01 < 0.05f ? 1f : 0.2f;
        head.localRotation = Quaternion.Euler(Mathf.Sin(time * 0.9f) * 5f * idle, Mathf.Sin(time * 0.6f) * 15f * idle, 0f);
    }
}
