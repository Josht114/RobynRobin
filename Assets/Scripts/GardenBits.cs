using System.Collections.Generic;
using UnityEngine;

/// <summary>A little burst of coloured bits (candy collected, splashes, the win).</summary>
public class CandyPop : MonoBehaviour
{
    readonly List<Transform> bits = new List<Transform>();
    readonly List<Vector3> velocities = new List<Vector3>();
    readonly List<Vector3> spins = new List<Vector3>();
    float age;
    const float Life = 0.8f;
    float startScale;

    public static void Spawn(Vector3 position, Color color, int count, float speed, float size = 0.12f)
    {
        var go = new GameObject("Pop");
        go.transform.position = position;
        var pop = go.AddComponent<CandyPop>();
        pop.startScale = size;
        for (int i = 0; i < count; i++)
        {
            Color c = (i % 3 == 0) ? Color.white : Color.Lerp(color, Color.white, Random.value * 0.4f);
            var bit = Make.Prim(PrimitiveType.Cube, "Bit", Vector3.zero, Vector3.one * size, c, go.transform, false, null, 0.6f);
            bit.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            pop.bits.Add(bit.transform);
            Vector3 dir = Random.onUnitSphere;
            dir.y = Mathf.Abs(dir.y) + 0.3f;
            pop.velocities.Add(dir.normalized * speed * Random.Range(0.6f, 1.1f));
            pop.spins.Add(Random.insideUnitSphere * 720f);
        }
    }

    void Update()
    {
        float dt = Time.deltaTime;
        age += dt;
        float scale = startScale * Mathf.Clamp01(1f - age / Life);
        for (int i = 0; i < bits.Count; i++)
        {
            velocities[i] += Vector3.down * 9f * dt;
            bits[i].position += velocities[i] * dt;
            bits[i].Rotate(spins[i] * dt);
            bits[i].localScale = Vector3.one * scale;
        }
        if (age >= Life) Destroy(gameObject);
    }
}

/// <summary>
/// Glides back and forth between two points, or round and round <see cref="pointA"/> if it has an orbit radius
/// (carousel horses). Anything standing on it rides along.
/// </summary>
[DefaultExecutionOrder(-100)]
public class MovingPlatform : MonoBehaviour
{
    public Vector3 pointA, pointB;
    public float period = 6f;
    public float orbitRadius, orbitStart, orbitBob;
    public Vector3 Delta { get; private set; }

    void Start()
    {
        // Get onto the circle before anyone can be standing on it.
        if (orbitRadius > 0f) transform.position = OnOrbit();
    }

    Vector3 OnOrbit()
    {
        float turn = Time.time / period + orbitStart;
        Vector3 outward = Quaternion.Euler(0f, turn * 360f, 0f) * Vector3.forward;
        transform.rotation = Quaternion.LookRotation(Vector3.Cross(Vector3.up, outward)); // facing the way it goes
        return pointA + outward * orbitRadius + Vector3.up * Mathf.Sin((turn * 3f + orbitStart) * 2f * Mathf.PI) * orbitBob;
    }

    void Update()
    {
        if (orbitRadius > 0f)
        {
            Vector3 next = OnOrbit();
            Delta = next - transform.position;
            transform.position = next;
            Physics.SyncTransforms();
            return;
        }
        float t = (1f - Mathf.Cos(Time.time * 2f * Mathf.PI / period)) * 0.5f;
        Vector3 p = Vector3.Lerp(pointA, pointB, t);
        Delta = p - transform.position;
        transform.position = p;
        Physics.SyncTransforms();
    }
}

/// <summary>A springy mushroom that launches the robin into the air.</summary>
public class BouncePad : MonoBehaviour
{
    public float launchSpeed = 15f;
    public Transform visual;
    Vector3 visualScale;
    float squishTime = 1f;

    void Start()
    {
        if (visual != null) visualScale = visual.localScale;
    }

    public void Squish() => squishTime = 0f;

    void Update()
    {
        if (visual == null || squishTime >= 1f) return;
        squishTime = Mathf.Min(1f, squishTime + Time.deltaTime * 2.5f);
        float wobble = Mathf.Sin(squishTime * Mathf.PI * 3f) * (1f - squishTime) * 0.35f;
        visual.localScale = new Vector3(visualScale.x * (1f + wobble), visualScale.y * (1f - wobble), visualScale.z * (1f + wobble));
    }
}

/// <summary>Water or a ball pit: slows players down and makes a splash.</summary>
public class Water : MonoBehaviour
{
    public Color splashColor = new Color(0.55f, 0.8f, 1f);

    void OnTriggerEnter(Collider other)
    {
        var robin = other.GetComponent<PlayerController>();
        if (robin == null) return;
        robin.EnterWater();
        CandyPop.Spawn(other.transform.position + Vector3.up * 0.1f, splashColor, 10, 3f, 0.09f);
        Sfx.Play(Sfx.Splash, 0.4f);
    }

    void OnTriggerExit(Collider other)
    {
        var robin = other.GetComponent<PlayerController>();
        if (robin != null) robin.ExitWater();
    }
}

/// <summary>Slowly drifts across the sky.</summary>
public class Drift : MonoBehaviour
{
    public float speed = 1f;
    public float wrap = 140f;

    void Update()
    {
        Vector3 p = transform.position;
        p.x += speed * Time.deltaTime;
        if (p.x > wrap) p.x = -wrap;
        transform.position = p;
    }
}

/// <summary>Turns slowly around the vertical axis.</summary>
public class Spin : MonoBehaviour
{
    public float degreesPerSecond = 60f;

    void Update() => transform.Rotate(0f, degreesPerSecond * Time.deltaTime, 0f, Space.World);
}

/// <summary>Makes a light flicker like a candle flame.</summary>
public class Flicker : MonoBehaviour
{
    Light lamp;
    float baseIntensity, seed;

    void Start()
    {
        lamp = GetComponent<Light>();
        baseIntensity = lamp.intensity;
        seed = Random.value * 100f;
    }

    void Update() => lamp.intensity = baseIntensity * (0.75f + 0.35f * Mathf.PerlinNoise(seed, Time.time * 7f));
}

/// <summary>A friendly-ish ghost that floats back and forth. Touching it gives you a fright and knocks you back.</summary>
public class Ghost : MonoBehaviour
{
    public Vector3 pointA, pointB;
    public float period = 6f;
    Transform art;
    float phase;
    Vector3 lastPos;

    public static Ghost Create(Transform parent, Vector3 a, Vector3 b, float period)
    {
        var go = new GameObject("Ghost");
        go.transform.SetParent(parent, false);
        go.transform.position = a;
        var trigger = go.AddComponent<SphereCollider>();
        trigger.isTrigger = true;
        trigger.radius = 0.75f;
        trigger.center = new Vector3(0f, 0.5f, 0f);
        go.AddComponent<Rigidbody>().isKinematic = true;

        var ghost = go.AddComponent<Ghost>();
        ghost.pointA = a;
        ghost.pointB = b;
        ghost.period = period;
        ghost.phase = Random.value * 10f;

        var art = ghost.art = Make.Group("Art", go.transform);
        Color sheet = new Color(0.92f, 0.95f, 1f);
        Color eye = new Color(0.08f, 0.06f, 0.12f);
        var body = Make.Ball("Sheet", new Vector3(0f, 0.75f, 0f), new Vector3(1.2f, 1.1f, 1.2f), sheet, art);
        var skirt = Make.Cyl("Skirt", new Vector3(0f, 0.05f, 0f), 0.6f, 0.7f, sheet, art, false);
        for (int i = 0; i < 6; i++)
        {
            float ang = i / 6f * Mathf.PI * 2f;
            Make.Ball("Frill", new Vector3(Mathf.Cos(ang) * 0.45f, 0.08f, Mathf.Sin(ang) * 0.45f), new Vector3(0.36f, 0.3f, 0.36f), sheet, art);
        }
        Make.Ball("Eye", new Vector3(-0.2f, 0.9f, 0.52f), new Vector3(0.16f, 0.24f, 0.08f), eye, art);
        Make.Ball("Eye", new Vector3(0.2f, 0.9f, 0.52f), new Vector3(0.16f, 0.24f, 0.08f), eye, art);
        Make.Ball("Mouth", new Vector3(0f, 0.6f, 0.56f), new Vector3(0.22f, 0.28f, 0.06f), eye, art);
        foreach (var r in art.GetComponentsInChildren<Renderer>())
            if (r.sharedMaterial.color == sheet) r.sharedMaterial = Make.Glow(sheet, 0.35f, 0.3f);
        return ghost;
    }

    void Update()
    {
        float t = (1f - Mathf.Cos((Time.time + phase) * 2f * Mathf.PI / period)) * 0.5f;
        Vector3 p = Vector3.Lerp(pointA, pointB, t) + Vector3.up * (Mathf.Sin((Time.time + phase) * 2.5f) * 0.25f);
        Vector3 move = p - lastPos;
        move.y = 0f;
        if (move.sqrMagnitude > 0.00001f)
            art.rotation = Quaternion.Slerp(art.rotation, Quaternion.LookRotation(move), Time.deltaTime * 5f);
        lastPos = p;
        transform.position = p;
    }

    void OnTriggerEnter(Collider other)
    {
        var player = other.GetComponent<PlayerController>();
        if (player == null) return;
        Vector3 away = other.transform.position - transform.position;
        if (player.Knockback(away))
        {
            Sfx.Play(Sfx.Boo, 0.6f);
            CandyPop.Spawn(transform.position + Vector3.up * 0.8f, new Color(0.8f, 0.85f, 1f), 10, 3f, 0.1f);
        }
    }
}
