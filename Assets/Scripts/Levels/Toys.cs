using System.Collections.Generic;
using UnityEngine;

/// <summary>Fun things that can go in any level: balloons, bubbles, cannons and butterflies.</summary>
public static class Toys
{
    public static readonly Color[] Party =
    {
        new Color(1f, 0.3f, 0.4f), new Color(0.3f, 0.6f, 1f), new Color(1f, 0.85f, 0.2f),
        new Color(0.4f, 0.85f, 0.4f), new Color(0.75f, 0.45f, 1f), new Color(1f, 0.55f, 0.2f),
    };

    /// <summary>A few balloons floating at the given spots (the spot is the bottom of the balloon).</summary>
    public static void Balloons(Transform parent, params Vector3[] spots)
    {
        var g = Make.Group("Balloons", parent);
        for (int i = 0; i < spots.Length; i++) Balloon.Create(g, spots[i], Party[i % Party.Length]);
    }

    /// <summary>Butterflies fluttering round a few spots.</summary>
    public static void Butterflies(Transform parent, params Vector3[] spots)
    {
        var g = Make.Group("Butterflies", parent);
        for (int i = 0; i < spots.Length; i++) Butterfly.Create(g, spots[i], Party[(i * 2 + 1) % Party.Length], i);
    }
}

/// <summary>
/// A party balloon bobbing in the air. Jump into it and it pops with a bang, throws you up high and
/// showers confetti. It blows back up a few seconds later.
/// </summary>
public class Balloon : MonoBehaviour
{
    public float lift = 13f;
    Transform art;
    Color color;
    Vector3 home;
    float poppedAt = -100f;
    bool popped;
    float phase;

    public static Balloon Create(Transform parent, Vector3 bottom, Color color)
    {
        var go = new GameObject("Balloon");
        go.transform.SetParent(parent, false);
        go.transform.position = bottom;
        var b = go.AddComponent<Balloon>();
        b.color = color;
        b.home = bottom;
        b.phase = bottom.x * 0.7f + bottom.z * 0.3f;
        b.art = Make.Group("Balloon Art", go.transform);
        Make.Ball("Balloon", new Vector3(0f, 0.75f, 0f), new Vector3(1.15f, 1.35f, 1.15f), color, b.art, 0.85f);
        Make.Ball("Shine", new Vector3(-0.25f, 1.05f, -0.42f), new Vector3(0.2f, 0.3f, 0.1f), Color.white, b.art, 0.9f)
            .GetComponent<Renderer>().sharedMaterial = Make.Glow(Color.white, 0.6f);
        Make.Cyl("Knot", new Vector3(0f, -0.02f, 0f), 0.08f, 0.12f, color, b.art, false);
        Make.Cyl("String", new Vector3(0f, -1.4f, 0f), 0.015f, 1.4f, Color.white, b.art, false);

        var trigger = go.AddComponent<SphereCollider>();
        trigger.isTrigger = true;
        trigger.radius = 0.75f;
        trigger.center = new Vector3(0f, 0.75f, 0f);
        go.AddComponent<Rigidbody>().isKinematic = true;
        return b;
    }

    void OnTriggerEnter(Collider other)
    {
        if (popped) return;
        var player = other.GetComponent<PlayerController>();
        if (player == null) return;
        popped = true;
        poppedAt = Time.time;
        art.gameObject.SetActive(false);
        player.Lift(lift);
        Sfx.Play(Sfx.Pop, 0.7f);
        Vector3 c = transform.position + Vector3.up * 0.75f;
        CandyPop.Spawn(c, color, 14, 4f, 0.12f);
        CandyPop.Spawn(c, Toys.Party[Random.Range(0, Toys.Party.Length)], 10, 3f, 0.1f);
    }

    void Update()
    {
        float t = Time.time;
        transform.position = home + new Vector3(Mathf.Sin(t * 0.8f + phase) * 0.12f, Mathf.Sin(t * 1.3f + phase) * 0.18f, 0f);
        art.localRotation = Quaternion.Euler(Mathf.Sin(t * 1.1f + phase) * 6f, t * 10f, Mathf.Cos(t * 0.9f + phase) * 6f);
        if (popped && t - poppedAt > 5f)
        {
            popped = false;
            art.gameObject.SetActive(true);
            Sfx.Play(Sfx.Blip, 0.2f);
        }
        // Blow up again with a little stretch.
        float since = t - poppedAt - 5f;
        art.localScale = since >= 0f && since < 0.4f ? Vector3.one * Mathf.SmoothStep(0.2f, 1f, since / 0.4f) : Vector3.one;
    }
}

/// <summary>
/// A floating bubble wand that blows bubbles. Bubbles drift up and wobble; land on one and it pops and
/// bounces you up, so you can hop from bubble to bubble. Touch the wand for a big burst.
/// </summary>
public class BubbleWand : MonoBehaviour
{
    public float interval = 0.9f;
    public int maxBubbles = 12;
    float next, burstUntil;
    Transform ring;
    readonly List<Bubble> bubbles = new List<Bubble>();
    static readonly Color[] Tints = { new Color(0.75f, 0.95f, 1f), new Color(1f, 0.8f, 0.95f), new Color(0.85f, 1f, 0.85f), new Color(1f, 0.95f, 0.75f) };

    public static BubbleWand Create(Transform parent, Vector3 at)
    {
        var go = new GameObject("Bubble Wand");
        go.transform.SetParent(parent, false);
        go.transform.position = at;
        var w = go.AddComponent<BubbleWand>();
        w.ring = Make.Group("Wand Ring", go.transform);
        for (int i = 0; i < 12; i++)
        {
            float a = i / 12f * Mathf.PI * 2f;
            Make.Ball("Ring Bead", new Vector3(Mathf.Cos(a) * 0.5f, Mathf.Sin(a) * 0.5f, 0f), Vector3.one * 0.14f, new Color(1f, 0.45f, 0.7f), w.ring, 0.8f);
        }
        Make.Box("Wand Handle", new Vector3(0f, -1.1f, 0f), new Vector3(0.12f, 1.2f, 0.12f), new Color(1f, 0.45f, 0.7f), w.ring, false);
        go.AddComponent<Hover>().radius = 0.15f;
        TouchSwitch.Create(go.transform, "Wand Burst", at, new Vector3(1.3f, 2.4f, 1.3f), () =>
        {
            w.burstUntil = Time.time + 6f;
            Sfx.Play(Sfx.Tune("Bubbles", 0.05f, 1046f, 1318f, 1568f, 1318f, 1760f), 0.3f);
        });
        return w;
    }

    void Update()
    {
        ring.localRotation = Quaternion.Euler(0f, Time.time * 40f, Mathf.Sin(Time.time) * 10f);
        bubbles.RemoveAll(b => b == null);
        bool burst = Time.time < burstUntil;
        if (Time.time < next || bubbles.Count >= (burst ? maxBubbles * 2 : maxBubbles)) return;
        next = Time.time + (burst ? 0.15f : interval);
        Vector3 at = ring.position + Random.insideUnitSphere * 0.3f;
        bubbles.Add(Bubble.Create(transform.parent, at, Tints[Random.Range(0, Tints.Length)], Random.Range(0.45f, 0.95f)));
    }
}

public class Bubble : MonoBehaviour
{
    Vector3 velocity;
    float born, life, size, phase;
    Color tint;

    /// <summary>Seconds before it pops by itself.</summary>
    public float TimeLeft => life - (Time.time - born);

    public static Bubble Create(Transform parent, Vector3 at, Color tint, float size)
    {
        var go = Make.Prim(PrimitiveType.Sphere, "Bubble", at, Vector3.one * size, tint, parent, false, null, 0.95f);
        var r = go.GetComponent<Renderer>();
        r.sharedMaterial = Make.Glow(tint, 0.35f, 0.95f);
        r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var trigger = go.AddComponent<SphereCollider>();
        trigger.isTrigger = true;
        trigger.radius = 0.6f;
        go.AddComponent<Rigidbody>().isKinematic = true;
        var b = go.AddComponent<Bubble>();
        b.tint = tint;
        b.size = size;
        b.born = Time.time;
        b.life = Random.Range(6f, 9f);
        b.phase = Random.value * 10f;
        b.velocity = new Vector3(Random.Range(-0.6f, 0.6f), Random.Range(0.5f, 1.1f), Random.Range(-0.6f, 0.6f));
        return b;
    }

    void OnTriggerEnter(Collider other)
    {
        var player = other.GetComponent<PlayerController>();
        if (player == null) return;
        // Coming down on top of it bounces you; bumping into it from the side just pops it.
        if (player.transform.position.y > transform.position.y - size * 0.3f) player.Lift(8.5f);
        Pop();
    }

    void Pop()
    {
        Sfx.Play(Sfx.Pop, 0.3f);
        CandyPop.Spawn(transform.position, tint, 8, 2.5f, 0.07f);
        Destroy(gameObject);
    }

    void Update()
    {
        float age = Time.time - born;
        if (age > life)
        {
            Pop();
            return;
        }
        transform.position += (velocity + new Vector3(Mathf.Sin(age * 2f + phase), 0f, Mathf.Cos(age * 1.7f + phase)) * 0.3f) * Time.deltaTime;
        float grow = Mathf.SmoothStep(0.3f, 1f, Mathf.Clamp01(age * 3f));
        float wobble = Mathf.Sin(age * 9f + phase) * 0.06f;
        transform.localScale = new Vector3(size * (1f + wobble), size * (1f - wobble), size * (1f + wobble)) * grow;
    }
}

/// <summary>
/// A cannon. Walk into the back of it and, after a short fuse, BOOM: you're fired through the air to the
/// landing spot.
/// </summary>
public class Cannon : MonoBehaviour
{
    public Vector3 mouth, target;
    public float flightTime = 1.4f;
    Transform barrel;
    PlayerController loaded;
    float fuseEnds;
    float lastShot = -10f;

    public static Cannon Create(Transform parent, Vector3 at, Vector3 target, Color color, float flightTime = 0f)
    {
        var g = Make.Group("Cannon", parent);
        g.position = at;
        Vector3 flat = target - at;
        flat.y = 0f;
        g.rotation = Quaternion.LookRotation(flat.sqrMagnitude > 0.01f ? flat : Vector3.forward);

        Color wood = new Color(0.55f, 0.36f, 0.22f), dark = new Color(0.15f, 0.15f, 0.18f);
        Make.Box("Cannon Carriage", new Vector3(0f, 0.5f, 0f), new Vector3(1.6f, 0.6f, 2.4f), wood, g);
        foreach (var w in new[] { new Vector3(-0.9f, 0.55f, 0.6f), new Vector3(0.9f, 0.55f, 0.6f), new Vector3(-0.9f, 0.55f, -0.7f), new Vector3(0.9f, 0.55f, -0.7f) })
        {
            var wheel = Make.Prim(PrimitiveType.Cylinder, "Cannon Wheel", w, new Vector3(1.1f, 0.08f, 1.1f), wood, g, false, new Vector3(0f, 0f, 90f));
            wheel.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
        }
        var barrel = Make.Group("Barrel", g);
        barrel.localPosition = new Vector3(0f, 1.1f, -0.2f);
        barrel.localRotation = Quaternion.Euler(-40f, 0f, 0f);
        var tube = Make.Prim(PrimitiveType.Cylinder, "Barrel Tube", new Vector3(0f, 0f, 1f), new Vector3(1f, 1.3f, 1f), color, barrel, false, new Vector3(90f, 0f, 0f), 0.7f);
        tube.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        var rim = Make.Prim(PrimitiveType.Cylinder, "Barrel Rim", new Vector3(0f, 0f, 2.25f), new Vector3(1.2f, 0.08f, 1.2f), Kit.Gold, barrel, false, null, 0.8f);
        rim.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        var hole = Make.Prim(PrimitiveType.Cylinder, "Barrel Hole", new Vector3(0f, 0f, 2.3f), new Vector3(0.8f, 0.03f, 0.8f), dark, barrel, false);
        hole.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        Make.Ball("Barrel End", new Vector3(0f, 0f, -0.3f), Vector3.one * 1f, color, barrel, 0.7f);
        Make.Cyl("Fuse", new Vector3(0f, 0.45f, -0.4f), 0.05f, 0.35f, new Color(0.9f, 0.85f, 0.6f), barrel, false);

        // A little step at the back to climb in.
        Make.Box("Cannon Step", new Vector3(0f, 0.15f, -1.7f), new Vector3(1.2f, 0.3f, 0.8f), wood, g);

        var trigger = new GameObject("Cannon Loader");
        trigger.transform.SetParent(g, false);
        trigger.transform.localPosition = new Vector3(0f, 1.2f, -1.4f);
        var box = trigger.AddComponent<BoxCollider>();
        box.isTrigger = true;
        box.size = new Vector3(1.4f, 1.6f, 1.2f);
        trigger.AddComponent<Rigidbody>().isKinematic = true;
        var c = trigger.AddComponent<Cannon>();
        c.barrel = barrel;
        c.mouth = barrel.TransformPoint(new Vector3(0f, 0f, 2.6f));
        c.target = target;
        float distance = flat.magnitude;
        c.flightTime = flightTime > 0f ? flightTime : Mathf.Clamp(distance / 11f, 1.1f, 2.4f);
        return c;
    }

    void OnTriggerEnter(Collider other)
    {
        if (loaded != null || Time.time - lastShot < 1.5f) return;
        var p = other.GetComponent<PlayerController>();
        if (p == null) return;
        loaded = p;
        fuseEnds = Time.time + 0.5f;
        Sfx.Play(Sfx.Tune("Fuse", 0.04f, 2000f, 2400f, 2000f, 2400f, 2000f, 2400f), 0.25f);
    }

    void Update()
    {
        float since = Time.time - lastShot;
        barrel.localScale = since < 0.4f ? Vector3.one * (1f + Mathf.Sin(since * 25f) * 0.08f * (1f - since / 0.4f)) : Vector3.one;
        if (loaded == null || Time.time < fuseEnds) return;

        // Work out the speed that lands the player on the target after flightTime seconds.
        var p = loaded;
        loaded = null;
        lastShot = Time.time;
        float t = flightTime;
        Vector3 v = (target - mouth) / t - 0.5f * new Vector3(0f, p.gravity, 0f) * t;
        p.Teleport(mouth);
        p.Launch(v, t);
        Sfx.Play(Sfx.Boom, 0.8f);
        CandyPop.Spawn(mouth, new Color(0.85f, 0.85f, 0.85f), 18, 4f, 0.2f);
        CandyPop.Spawn(mouth, Kit.Gold, 10, 6f, 0.1f);
    }
}

/// <summary>A butterfly that flutters round its spot, and darts away up into the air when someone comes close.</summary>
public class Butterfly : MonoBehaviour
{
    Vector3 home;
    Transform left, right;
    float phase, scared;

    public static Butterfly Create(Transform parent, Vector3 home, Color color, int seed)
    {
        var go = new GameObject("Butterfly");
        go.transform.SetParent(parent, false);
        go.transform.position = home;
        var b = go.AddComponent<Butterfly>();
        b.home = home;
        b.phase = seed * 1.7f;
        Make.Ball("Butterfly Body", Vector3.zero, new Vector3(0.06f, 0.06f, 0.3f), new Color(0.15f, 0.12f, 0.1f), go.transform);
        b.left = Make.Group("Left Wing", go.transform);
        b.right = Make.Group("Right Wing", go.transform);
        var mat = Make.Glow(color, 0.5f, 0.4f);
        foreach (var (wing, side) in new[] { (b.left, -1f), (b.right, 1f) })
        {
            var a = Make.Ball("Wing", new Vector3(side * 0.18f, 0f, 0.06f), new Vector3(0.34f, 0.02f, 0.28f), color, wing);
            var c = Make.Ball("Wing", new Vector3(side * 0.13f, 0f, -0.12f), new Vector3(0.22f, 0.02f, 0.2f), color, wing);
            a.GetComponent<Renderer>().sharedMaterial = mat;
            c.GetComponent<Renderer>().sharedMaterial = mat;
        }
        return b;
    }

    void Update()
    {
        float t = Time.time + phase;
        // Run from anyone who gets close.
        var game = RobinGame.Instance;
        if (game != null && game.World != null)
            foreach (var p in new[] { game.World.robin, game.World.bear })
                if (p != null && (p.transform.position - transform.position).sqrMagnitude < 4f) scared = 2.5f;
        scared = Mathf.Max(0f, scared - Time.deltaTime);

        Vector3 goal = home + new Vector3(Mathf.Sin(t * 0.6f) * 1.6f, Mathf.Sin(t * 1.3f) * 0.4f + (scared > 0f ? 2.5f : 0f), Mathf.Sin(t * 0.9f) * 1.2f);
        Vector3 pos = Vector3.MoveTowards(transform.position, goal, (scared > 0f ? 5f : 1.6f) * Time.deltaTime);
        Vector3 dir = pos - transform.position;
        dir.y = 0f;
        if (dir.sqrMagnitude > 0.00001f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(dir), Time.deltaTime * 6f);
        transform.position = pos;

        float flap = Mathf.Sin(t * (scared > 0f ? 40f : 22f)) * 60f;
        left.localRotation = Quaternion.Euler(0f, 0f, flap);
        right.localRotation = Quaternion.Euler(0f, 0f, -flap);
    }
}
