using UnityEngine;

/// <summary>A spinning, bobbing sweet. Touch it to collect it.</summary>
public class Candy : MonoBehaviour
{
    public enum Style { Wrapped, Lollipop, Golden }

    public Color color;
    /// <summary>Its number in the level, so saved games remember which sweets were found.</summary>
    public int id = -1;
    Light glow;
    float glowIntensity;
    Vector3 basePosition;
    float phase;
    bool taken;
    public bool Taken => taken;

    void Start()
    {
        basePosition = transform.position;
        phase = Random.value * 10f;
    }

    void Update()
    {
        transform.position = basePosition + Vector3.up * (Mathf.Sin(Time.time * 2.2f + phase) * 0.12f);
        transform.Rotate(0f, 100f * Time.deltaTime, 0f, Space.World);
        if (glow != null) glow.intensity = glowIntensity * (0.8f + 0.2f * Mathf.Sin(Time.time * 3f + phase));
    }

    void OnTriggerEnter(Collider other)
    {
        if (taken || other.GetComponent<PlayerController>() == null) return;
        taken = true;
        CandyPop.Spawn(transform.position, color, 12, 4f);
        if (RobinGame.Instance != null) RobinGame.Instance.CollectCandy(id);
        Destroy(gameObject);
    }

    public static Candy Create(Vector3 position, Style style, Color color, Transform parent)
    {
        var go = new GameObject(style + " Candy");
        go.transform.SetParent(parent, false);
        go.transform.position = position;

        var trigger = go.AddComponent<SphereCollider>();
        trigger.isTrigger = true;
        trigger.radius = 0.55f;
        go.AddComponent<Rigidbody>().isKinematic = true;

        var candy = go.AddComponent<Candy>();
        candy.color = color;

        var art = Make.Group("Art", go.transform);
        Color light = Color.Lerp(color, Color.white, 0.45f);
        switch (style)
        {
            case Style.Lollipop:
                Make.Cyl("Stick", new Vector3(0f, -0.5f, 0f), 0.03f, 0.55f, Color.white, art, false);
                Make.Prim(PrimitiveType.Cylinder, "Sweet", new Vector3(0f, 0.2f, 0f), new Vector3(0.6f, 0.04f, 0.6f), color, art, false, new Vector3(90f, 0f, 0f), 0.75f);
                Make.Prim(PrimitiveType.Cylinder, "Swirl", new Vector3(0f, 0.2f, 0f), new Vector3(0.36f, 0.05f, 0.36f), light, art, false, new Vector3(90f, 0f, 0f), 0.75f);
                Make.Prim(PrimitiveType.Cylinder, "Centre", new Vector3(0f, 0.2f, 0f), new Vector3(0.14f, 0.06f, 0.14f), color, art, false, new Vector3(90f, 0f, 0f), 0.75f);
                break;
            default:
                float size = style == Style.Golden ? 1.25f : 1f;
                art.localScale = Vector3.one * size;
                art.localRotation = Quaternion.Euler(0f, 0f, 20f);
                Make.Ball("Sweet", Vector3.zero, new Vector3(0.42f, 0.32f, 0.32f), color, art, 0.8f);
                for (int side = -1; side <= 1; side += 2)
                    Make.Prim(PrimitiveType.Cube, "Wrapper", new Vector3(side * 0.27f, 0f, 0f), new Vector3(0.1f, 0.24f, 0.24f), light, art, false, new Vector3(45f, 0f, 0f), 0.6f);
                break;
        }
        // Make it glow: the sweet itself shines, and a small coloured light pools on the ground around it.
        bool golden = style == Style.Golden;
        bool detailed = Look.New; // the homemade sweets glow more gently, so you can see their stripes
        foreach (var r in art.GetComponentsInChildren<Renderer>())
        {
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            Color c = r.sharedMaterial.color;
            r.sharedMaterial = Make.Glow(c, c == Color.white ? (detailed ? 0.15f : 0.35f) : detailed ? (golden ? 0.32f : 0.36f) : (golden ? 1.2f : 0.85f));
        }
        var lightGo = new GameObject("Glow");
        lightGo.transform.SetParent(go.transform, false);
        candy.glow = lightGo.AddComponent<Light>();
        candy.glow.type = LightType.Point;
        candy.glow.color = Color.Lerp(color, Color.white, 0.2f);
        candy.glow.range = golden ? 4f : 3.2f;
        candy.glowIntensity = (golden ? 2.6f : 2.0f) * (detailed ? (golden ? 0.42f : 0.55f) : 1f);
        candy.glow.intensity = candy.glowIntensity;
        candy.glow.shadows = LightShadows.None;
        return candy;
    }
}
