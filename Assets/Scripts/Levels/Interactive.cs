using System;
using UnityEngine;

/// <summary>
/// Something that happens when a player walks or jumps into it: a tap, a button, a piano key, a fridge door.
/// The level says what happens in <see cref="onPress"/>.
/// </summary>
public class TouchSwitch : MonoBehaviour
{
    public Action onPress;
    public float cooldown = 0.6f;
    /// <summary>Optional: wobbles when pressed.</summary>
    public Transform wobble;
    float lastPress = -10f;
    Vector3 wobbleScale;

    public static TouchSwitch Create(Transform parent, string name, Vector3 center, Vector3 size, Action onPress, Transform wobble = null)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.position = center;
        var box = go.AddComponent<BoxCollider>();
        box.isTrigger = true;
        box.size = size;
        go.AddComponent<Rigidbody>().isKinematic = true;
        var s = go.AddComponent<TouchSwitch>();
        s.onPress = onPress;
        s.wobble = wobble;
        if (wobble != null) s.wobbleScale = wobble.localScale;
        return s;
    }

    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<PlayerController>() == null || Time.time - lastPress < cooldown) return;
        lastPress = Time.time;
        onPress?.Invoke();
    }

    void Update()
    {
        if (wobble == null) return;
        float t = Time.time - lastPress;
        float squash = t < 0.5f ? Mathf.Sin(t * 30f) * 0.15f * (1f - t / 0.5f) : 0f;
        wobble.localScale = new Vector3(wobbleScale.x * (1f + squash), wobbleScale.y * (1f - squash), wobbleScale.z * (1f + squash));
    }
}

/// <summary>A column of rushing water (or air) that carries players up while it is switched on.</summary>
public class Updraft : MonoBehaviour
{
    public float speed = 8f;
    public bool on;

    void OnTriggerStay(Collider other)
    {
        if (!on) return;
        var player = other.GetComponent<PlayerController>();
        if (player != null) player.Lift(speed);
    }
}

/// <summary>
/// A water jet: when switched on, sprays droplets up out of a nozzle for a while and lifts anyone standing in it.
/// Used for the garden hose and the pool fountain.
/// </summary>
public class WaterJet : MonoBehaviour
{
    public float height = 7f;
    Updraft lift;
    Transform[] drops;
    float[] seeds;
    float onUntil = -1f, strength, nextSplash;
    Light glow;

    public bool On => Time.time < onUntil;

    public static WaterJet Create(Transform parent, Vector3 nozzle, float height, float liftSpeed, Color water)
    {
        var go = new GameObject("Water Jet");
        go.transform.SetParent(parent, false);
        go.transform.position = nozzle;
        var jet = go.AddComponent<WaterJet>();
        jet.height = height;

        var zone = new GameObject("Jet Lift");
        zone.transform.SetParent(go.transform, false);
        zone.transform.localPosition = Vector3.up * (height * 0.5f);
        var box = zone.AddComponent<BoxCollider>();
        box.isTrigger = true;
        box.size = new Vector3(1.4f, height, 1.4f);
        zone.AddComponent<Rigidbody>().isKinematic = true;
        jet.lift = zone.AddComponent<Updraft>();
        jet.lift.speed = liftSpeed;

        var mat = Make.Glow(water, 0.5f, 0.95f);
        jet.drops = new Transform[60];
        jet.seeds = new float[jet.drops.Length];
        for (int i = 0; i < jet.drops.Length; i++)
        {
            var d = Make.Ball("Water Drop", Vector3.zero, Vector3.one * 0.2f, water, go.transform);
            d.GetComponent<Renderer>().sharedMaterial = mat;
            d.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            d.SetActive(false);
            jet.drops[i] = d.transform;
            jet.seeds[i] = UnityEngine.Random.value;
        }
        jet.glow = Kit.PointLight(go.transform, Vector3.up * 2f, water, 5f, 0.8f, false);
        jet.glow.enabled = false;
        return jet;
    }

    public void TurnOn(float seconds)
    {
        onUntil = Mathf.Max(onUntil, Time.time + seconds);
        Sfx.Play(Sfx.Splash, 0.5f);
    }

    void Update()
    {
        strength = Mathf.MoveTowards(strength, On ? 1f : 0f, Time.deltaTime * 2.5f);
        lift.on = strength > 0.6f;
        glow.enabled = strength > 0.01f;
        glow.intensity = 0.8f * strength;
        if (On && Time.time > nextSplash)
        {
            nextSplash = Time.time + 0.8f;
            Sfx.Play(Sfx.Splash, 0.15f);
        }

        // Each drop shoots up the column, then spills outwards and falls.
        for (int i = 0; i < drops.Length; i++)
        {
            var d = drops[i];
            if (strength <= 0.01f) { d.gameObject.SetActive(false); continue; }
            d.gameObject.SetActive(true);
            float t = (Time.time * 0.6f + seeds[i]) % 1f;
            float a = seeds[i] * Mathf.PI * 2f * 7f;
            float up = height * strength;
            Vector3 p;
            if (t < 0.6f)
            {
                float k = t / 0.6f;
                p = new Vector3(Mathf.Cos(a) * 0.25f, up * (1f - (1f - k) * (1f - k)), Mathf.Sin(a) * 0.25f);
            }
            else
            {
                float k = (t - 0.6f) / 0.4f;
                float r = 0.25f + k * 1.6f;
                p = new Vector3(Mathf.Cos(a) * r, up * (1f - k * k), Mathf.Sin(a) * r);
            }
            d.localPosition = p;
            d.localScale = Vector3.one * (0.12f + 0.12f * seeds[i]) * strength;
        }
    }
}

/// <summary>A door on a hinge that swings open (and stays open) when told to.</summary>
public class SwingDoor : MonoBehaviour
{
    public float openAngle = -105f;
    public Light insideLight;
    float angle, target;
    bool open;

    public bool IsOpen => open;

    public void Open()
    {
        if (open) return;
        open = true;
        target = openAngle;
        Sfx.Play(Sfx.Door, 0.6f);
        if (insideLight != null) insideLight.enabled = true;
    }

    void Update()
    {
        angle = Mathf.MoveTowards(angle, target, 160f * Time.deltaTime);
        transform.localRotation = Quaternion.Euler(0f, angle, 0f);
    }
}

/// <summary>A big floor piano: each key plays a note when you step on it.</summary>
public static class FloorPiano
{
    static readonly float[] Scale = { 523.25f, 587.33f, 659.25f, 698.46f, 783.99f, 880f, 987.77f, 1046.5f };

    /// <summary>Keys laid out along +x from <paramref name="start"/>, each <paramref name="keyWidth"/> wide.</summary>
    public static void Build(Transform parent, Vector3 start, float keyWidth, float keyLength, Color[] colors)
    {
        var g = Make.Group("Floor Piano", parent);
        for (int i = 0; i < Scale.Length; i++)
        {
            Vector3 c = start + new Vector3((i + 0.5f) * keyWidth, 0f, 0f);
            var key = Make.Box("Piano Key", c + Vector3.up * 0.03f, new Vector3(keyWidth - 0.08f, 0.06f, keyLength), colors[i % colors.Length], g, false);
            float f = Scale[i];
            int n = i;
            Color col = colors[i % colors.Length];
            TouchSwitch.Create(g, "Key Trigger", c + Vector3.up * 0.5f, new Vector3(keyWidth - 0.1f, 1f, keyLength), () =>
            {
                Sfx.Play(Sfx.Tune("Key " + n, 0.25f, f), 0.5f);
                CandyPop.Spawn(c + Vector3.up * 0.3f, col, 6, 2.5f, 0.1f);
            }, key.transform).cooldown = 0.2f;
        }
    }
}

/// <summary>Spins when kicked, then slowly winds down (a globe, a music box ballerina).</summary>
public class SpinDown : MonoBehaviour
{
    float speed;

    public void Kick(float degreesPerSecond) => speed = Mathf.Max(speed, degreesPerSecond);

    void Update()
    {
        if (speed <= 0f) return;
        transform.Rotate(0f, speed * Time.deltaTime, 0f, Space.Self);
        speed = Mathf.MoveTowards(speed, 0f, 90f * Time.deltaTime);
    }
}
