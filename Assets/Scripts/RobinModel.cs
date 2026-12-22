using UnityEngine;

/// <summary>The robin's body, built from spheres and boxes, with a little procedural animation.</summary>
public class RobinModel : CharacterModel
{
    Transform body, head, tail, leftWing, rightWing;
    float time, hopPhase, flapTimer, squash, wingAngle, sink;

    static readonly Color Beak = new Color(0.33f, 0.23f, 0.15f);
    static readonly Color Cream = new Color(0.96f, 0.92f, 0.84f);
    static readonly Color Black = new Color(0.05f, 0.05f, 0.06f);
    static readonly Color Leg = new Color(0.55f, 0.38f, 0.30f);

    public static RobinModel Build(Transform parent)
    {
        var root = Make.Group("Robin Model", parent);
        var m = root.gameObject.AddComponent<RobinModel>();
        Color Brown = Customisation.RobinBodyColor;
        Color DarkBrown = Customisation.Darker(Brown);
        Color Orange = Customisation.RobinBreastColor;

        var b = m.body = Make.Group("Body", root);
        Make.Ball("Torso", new Vector3(0f, 0.42f, -0.02f), new Vector3(0.55f, 0.5f, 0.7f), Brown, b);
        Make.Ball("Breast", new Vector3(0f, 0.42f, 0.16f), new Vector3(0.47f, 0.44f, 0.42f), Orange, b);
        Make.Ball("Belly", new Vector3(0f, 0.27f, 0.05f), new Vector3(0.38f, 0.22f, 0.44f), Cream, b);

        var h = m.head = Make.Group("Head", b);
        h.localPosition = new Vector3(0f, 0.74f, 0.16f);
        Make.Ball("Skull", new Vector3(0f, 0.02f, 0f), new Vector3(0.38f, 0.36f, 0.38f), Brown, h);
        Make.Ball("Face", new Vector3(0f, -0.03f, 0.08f), new Vector3(0.29f, 0.27f, 0.27f), Orange, h);
        for (int side = -1; side <= 1; side += 2)
        {
            Make.Ball("Eye", new Vector3(side * 0.1f, 0.05f, 0.16f), Vector3.one * 0.075f, Black, h, 0.8f);
            Make.Ball("Shine", new Vector3(side * 0.1f + 0.012f, 0.068f, 0.19f), Vector3.one * 0.025f, Color.white, h);
        }
        Make.Prim(PrimitiveType.Cube, "Beak", new Vector3(0f, 0f, 0.25f), new Vector3(0.06f, 0.06f, 0.16f), Beak, h, false, new Vector3(0f, 0f, 45f));

        var t = m.tail = Make.Group("Tail", b);
        t.localPosition = new Vector3(0f, 0.45f, -0.33f);
        Make.Box("Feathers", new Vector3(0f, 0f, -0.16f), new Vector3(0.22f, 0.05f, 0.34f), DarkBrown, t, false);

        Hats.Build(Customisation.RobinHat, h, new Vector3(0f, 0.19f, -0.01f), 1f);

        m.leftWing = MakeWing(b, -1, DarkBrown);
        m.rightWing = MakeWing(b, 1, DarkBrown);

        for (int side = -1; side <= 1; side += 2)
        {
            Make.Cyl("Leg", new Vector3(side * 0.09f, 0f, 0.02f), 0.025f, 0.2f, Leg, b, false);
            Make.Box("Foot", new Vector3(side * 0.09f, 0.01f, 0.08f), new Vector3(0.08f, 0.02f, 0.13f), Leg, b, false);
        }
        if (Look.New) CustomDress.Robin(b, h, t, m.leftWing, m.rightWing);
        return m;
    }

    static Transform MakeWing(Transform body, int side, Color DarkBrown)
    {
        var pivot = Make.Group(side < 0 ? "Left Wing" : "Right Wing", body);
        pivot.localPosition = new Vector3(side * 0.24f, 0.56f, 0.02f);
        Make.Ball("Feathers", new Vector3(side * 0.04f, -0.1f, -0.12f), new Vector3(0.1f, 0.32f, 0.5f), DarkBrown, pivot);
        return pivot;
    }

    public override void Jump() => squash = -0.6f;
    public override void Land() => squash = 0.7f;
    public override void Flap()
    {
        flapTimer = 0.35f;
        squash = -0.3f;
    }

    public override void Tick(float speed01, bool grounded, float verticalSpeed, bool gliding, bool inWater, float dt)
    {
        time += dt;
        float bob = 0f, pitch = 0f;
        if (grounded)
        {
            if (speed01 > 0.05f)
            {
                // Robins hop rather than walk.
                hopPhase += dt * (8f + 7f * speed01);
                bob = Mathf.Abs(Mathf.Sin(hopPhase)) * 0.12f * Mathf.Clamp01(speed01 * 1.5f);
                pitch = 8f * speed01;
            }
            else
            {
                hopPhase = 0f;
                bob = Mathf.Sin(time * 2f) * 0.01f;
            }
        }
        else
        {
            pitch = Mathf.Clamp(-verticalSpeed * 2f, -20f, 25f);
        }

        sink = Mathf.MoveTowards(sink, inWater ? 0.15f : 0f, dt * 1.5f);
        squash = Mathf.MoveTowards(squash, 0f, dt * 4f);
        body.localScale = new Vector3(1f + 0.25f * squash, 1f - 0.3f * squash, 1f + 0.25f * squash);
        body.localPosition = new Vector3(0f, bob - sink + (inWater ? Mathf.Sin(time * 3f) * 0.02f : 0f), 0f);
        body.localRotation = Quaternion.Euler(pitch, 0f, 0f);

        float target;
        flapTimer -= dt;
        if (flapTimer > 0f) target = 45f + Mathf.Sin(flapTimer * 45f) * 45f;
        else if (gliding) target = 80f + Mathf.Sin(time * 6f) * 5f;
        else if (!grounded) target = 25f + Mathf.Sin(time * 20f) * 15f;
        else target = 0f;
        wingAngle = Mathf.Lerp(wingAngle, target, 1f - Mathf.Exp(-dt * 25f));
        leftWing.localRotation = Quaternion.Euler(0f, 0f, -wingAngle);
        rightWing.localRotation = Quaternion.Euler(0f, 0f, wingAngle);

        float tailLift = grounded ? 0f : Mathf.Clamp(-verticalSpeed * 1.5f, -15f, 20f);
        tail.localRotation = Quaternion.Euler(20f + Mathf.Sin(time * 3f) * 5f + tailLift, 0f, 0f);

        // The curious head tilt.
        float idle = grounded && speed01 < 0.05f ? 1f : 0.2f;
        head.localRotation = Quaternion.Euler(0f, Mathf.Sin(time * 0.7f) * 12f * idle, Mathf.Sin(time * 1.3f) * 8f * idle);
    }
}
