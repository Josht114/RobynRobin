using UnityEngine;

/// <summary>
/// A trail of glowing sparkles that flows from the robin towards a target (the nearest sweet left to find).
/// It curves up and over things in the way, so it shows the direction rather than an exact path.
/// </summary>
public class HintTrail : MonoBehaviour
{
    public Transform from;
    public Transform target;

    const int MaxDots = 40;
    const float Spacing = 0.9f, FlowSpeed = 2.2f;
    static readonly Color Sparkle = new Color(1f, 0.92f, 0.45f);

    readonly Transform[] dots = new Transform[MaxDots];
    Light headLight;
    float fade;

    public static HintTrail Create(Transform parent)
    {
        var go = new GameObject("Hint Trail");
        go.transform.SetParent(parent, false);
        var trail = go.AddComponent<HintTrail>();
        var mat = Make.Glow(Sparkle, 1.6f);
        for (int i = 0; i < MaxDots; i++)
        {
            var dot = Make.Ball("Sparkle", Vector3.zero, Vector3.one * 0.16f, Sparkle, go.transform);
            var r = dot.GetComponent<Renderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            dot.SetActive(false);
            trail.dots[i] = dot.transform;
        }
        trail.headLight = Kit.PointLight(go.transform, Vector3.zero, Sparkle, 3f, 1.5f, false);
        trail.headLight.enabled = false;
        return trail;
    }

    public bool Active => from != null && target != null;

    void LateUpdate()
    {
        fade = Mathf.MoveTowards(fade, Active ? 1f : 0f, Time.deltaTime * 2f);
        if (fade <= 0f || from == null || target == null)
        {
            foreach (var d in dots) d.gameObject.SetActive(false);
            headLight.enabled = false;
            return;
        }

        Vector3 a = from.position + Vector3.up * 0.6f;
        Vector3 b = target.position;
        float straight = Vector3.Distance(a, b);
        // Arc up over whatever is in between: higher for longer trails.
        Vector3 control = (a + b) * 0.5f + Vector3.up * Mathf.Clamp(straight * 0.3f, 0.5f, 6f);
        float length = straight * 1.15f;
        int count = Mathf.Min(MaxDots, Mathf.CeilToInt(length / Spacing));
        float offset = (Time.time * FlowSpeed) % Spacing;

        for (int i = 0; i < MaxDots; i++)
        {
            var d = dots[i];
            if (i >= count) { d.gameObject.SetActive(false); continue; }
            float t = Mathf.Clamp01((i * Spacing + offset) / length);
            // Quadratic Bezier curve from the robin to the sweet.
            Vector3 p = (1f - t) * (1f - t) * a + 2f * (1f - t) * t * control + t * t * b;
            d.gameObject.SetActive(true);
            d.position = p + Vector3.up * Mathf.Sin(Time.time * 6f + i) * 0.05f;
            // Small near the robin, growing and twinkling towards the sweet; gaps fade in and out at both ends.
            float ends = Mathf.Clamp01(t * 8f) * Mathf.Clamp01((1f - t) * 8f);
            float size = (0.09f + 0.12f * t) * ends * fade * (0.8f + 0.2f * Mathf.Sin(Time.time * 9f + i * 1.7f));
            d.localScale = Vector3.one * size;
        }

        headLight.enabled = true;
        headLight.transform.position = Vector3.Lerp(a, control, 0.35f);
        headLight.intensity = 1.5f * fade;
    }
}
