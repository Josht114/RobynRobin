using UnityEngine;

/// <summary>
/// Something that walks back and forth between two points (a grumpy snowman, a wind-up robot...).
/// Bumping into it knocks you back. The level builds its look under <see cref="art"/>.
/// </summary>
public class Patroller : MonoBehaviour
{
    public Vector3 pointA, pointB;
    public float period = 6f;
    public float waddle = 6f;
    public Color popColor = Color.white;
    public AudioClip sound;
    public Transform art;
    float phase;
    Vector3 lastPos;

    public static Patroller Create(Transform parent, string name, Vector3 a, Vector3 b, float period, float radius, float height)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.position = a;
        var trigger = go.AddComponent<CapsuleCollider>();
        trigger.isTrigger = true;
        trigger.radius = radius;
        trigger.height = height;
        trigger.center = new Vector3(0f, height * 0.5f, 0f);
        go.AddComponent<Rigidbody>().isKinematic = true;

        var p = go.AddComponent<Patroller>();
        p.pointA = a;
        p.pointB = b;
        p.period = period;
        p.phase = Random.value * period;
        p.lastPos = a;
        p.art = Make.Group("Art", go.transform);
        return p;
    }

    void Update()
    {
        float t = (1f - Mathf.Cos((Time.time + phase) * 2f * Mathf.PI / period)) * 0.5f;
        Vector3 pos = Vector3.Lerp(pointA, pointB, t);
        Vector3 move = pos - lastPos;
        move.y = 0f;
        if (move.sqrMagnitude > 0.000001f)
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(move), Time.deltaTime * 6f);
        lastPos = pos;
        transform.position = pos;
        art.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(Time.time * 7f + phase) * waddle);
    }

    void OnTriggerEnter(Collider other)
    {
        var player = other.GetComponent<PlayerController>();
        if (player == null) return;
        if (player.Knockback(other.transform.position - transform.position))
        {
            Sfx.Play(sound != null ? sound : Sfx.Bonk, 0.6f);
            CandyPop.Spawn(transform.position + Vector3.up, popColor, 10, 3f, 0.1f);
        }
    }
}

/// <summary>Gently falling snow over an area. Flakes wrap back to the top when they reach the ground.</summary>
public class Snowfall : MonoBehaviour
{
    Transform[] flakes;
    float[] speeds, seeds;
    Vector3 min, max;

    public static Snowfall Create(Transform parent, Vector3 min, Vector3 max, int count)
    {
        var go = new GameObject("Snowfall");
        go.transform.SetParent(parent, false);
        var s = go.AddComponent<Snowfall>();
        s.min = min;
        s.max = max;
        s.flakes = new Transform[count];
        s.speeds = new float[count];
        s.seeds = new float[count];
        var mat = Make.Glow(Color.white, 0.5f, 0.2f);
        for (int i = 0; i < count; i++)
        {
            var f = Make.Ball("Snowflake", new Vector3(Random.Range(min.x, max.x), Random.Range(min.y, max.y), Random.Range(min.z, max.z)),
                Vector3.one * Random.Range(0.08f, 0.16f), Color.white, go.transform);
            var r = f.GetComponent<Renderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            s.flakes[i] = f.transform;
            s.speeds[i] = Random.Range(0.8f, 1.8f);
            s.seeds[i] = Random.value * 100f;
        }
        return s;
    }

    void Update()
    {
        float dt = Time.deltaTime, t = Time.time;
        for (int i = 0; i < flakes.Length; i++)
        {
            Vector3 p = flakes[i].localPosition;
            p.y -= speeds[i] * dt;
            p.x += Mathf.Sin(t * 0.8f + seeds[i]) * 0.4f * dt;
            if (p.y < min.y) p = new Vector3(Random.Range(min.x, max.x), max.y, Random.Range(min.z, max.z));
            flakes[i].localPosition = p;
        }
    }
}

/// <summary>Drifts gently around its starting point (fireflies, floating toys, balloons).</summary>
public class Hover : MonoBehaviour
{
    public float radius = 0.5f, speed = 1f;
    Vector3 home;
    float seed;

    void Start()
    {
        home = transform.localPosition;
        seed = Random.value * 100f;
    }

    void Update()
    {
        float t = Time.time * speed + seed;
        transform.localPosition = home + new Vector3(Mathf.Sin(t * 1.1f), Mathf.Sin(t * 1.7f) * 0.5f, Mathf.Cos(t * 0.9f)) * radius;
    }
}
