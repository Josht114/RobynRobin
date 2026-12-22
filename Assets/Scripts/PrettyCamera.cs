using UnityEngine;

/// <summary>
/// Screen effects on the main camera: bloom, so glowing candy, lamps and sparkles shine and spill light,
/// plus gentle colour grading and a soft vignette. Uses Resources/RobinPost.shader; if that can't run on this
/// machine, it switches itself off and the game looks as it did before.
/// </summary>
[RequireComponent(typeof(Camera))]
public class PrettyCamera : MonoBehaviour
{
    public float threshold = 1.4f;
    public float knee = 0.2f;
    public float bloom = 0.3f;
    public float saturation = 1.15f;
    public float contrast = 1.07f;
    public float vignette = 1.1f;
    public float exposure = 1.02f;
    public Color tint = new Color(1.02f, 1f, 0.97f);

    const int MaxLevels = 6;
    static Shader shader;
    Material mat;
    bool soft; // the new look keeps the detail in bright walls, floors and sweets
    readonly RenderTexture[] levels = new RenderTexture[MaxLevels];

    void OnEnable()
    {
        if (shader == null) shader = Shader.Find("Hidden/RobinPost");
        if (shader == null || !shader.isSupported)
        {
            enabled = false;
            return;
        }
        mat = new Material(shader) { hideFlags = HideFlags.HideAndDontSave };
        soft = Look.New;
    }

    void OnDisable()
    {
        if (mat == null) return;
        if (Application.isPlaying) Destroy(mat); else DestroyImmediate(mat);
        mat = null;
    }

    void OnRenderImage(RenderTexture src, RenderTexture dst)
    {
        if (mat == null)
        {
            Graphics.Blit(src, dst);
            return;
        }

        mat.SetFloat("_Threshold", threshold);
        mat.SetFloat("_Knee", knee);
        mat.SetFloat("_BloomIntensity", bloom);
        mat.SetFloat("_Saturation", saturation);
        mat.SetFloat("_Contrast", contrast);
        mat.SetFloat("_Vignette", vignette);
        mat.SetFloat("_Exposure", exposure);
        mat.SetColor("_Tint", tint);
        mat.SetFloat("_Shoulder", soft ? 0.8f : 1000f);

        // Blur the bright parts down through smaller and smaller copies, then add them back up.
        var format = src.format == RenderTextureFormat.ARGBHalf || src.format == RenderTextureFormat.DefaultHDR
            ? src.format : RenderTextureFormat.Default;
        int w = src.width / 2, h = src.height / 2;
        levels[0] = RenderTexture.GetTemporary(w, h, 0, format);
        Graphics.Blit(src, levels[0], mat, 0);
        int count = 1;
        for (; count < MaxLevels; count++)
        {
            w /= 2;
            h /= 2;
            if (w < 4 || h < 4) break;
            levels[count] = RenderTexture.GetTemporary(w, h, 0, format);
            Graphics.Blit(levels[count - 1], levels[count], mat, 1);
        }
        for (int i = count - 1; i > 0; i--)
            Graphics.Blit(levels[i], levels[i - 1], mat, 2);

        mat.SetTexture("_BloomTex", levels[0]);
        Graphics.Blit(src, dst, mat, 3);

        for (int i = 0; i < count; i++)
        {
            RenderTexture.ReleaseTemporary(levels[i]);
            levels[i] = null;
        }
    }
}

/// <summary>
/// Tiny glowing specks (pollen, dust in the sunlight) drifting in the air round the camera, so the air feels alive.
/// </summary>
public class Motes : MonoBehaviour
{
    public Transform follow;
    public float range = 12f;
    Transform[] motes;
    Vector3[] drift;
    float[] phase;

    public static Motes Create(Transform parent, Transform follow, Color color, int count)
    {
        var g = Make.Group("Motes", parent);
        var m = g.gameObject.AddComponent<Motes>();
        m.follow = follow;
        m.motes = new Transform[count];
        m.drift = new Vector3[count];
        m.phase = new float[count];
        var mat = Make.Glow(color, 0.8f);
        var rng = new System.Random(7);
        Vector3 c = follow != null ? follow.position : Vector3.zero;
        for (int i = 0; i < count; i++)
        {
            var speck = Make.Prim(PrimitiveType.Cube, "Mote", Vector3.zero, Vector3.one * (0.04f + (float)rng.NextDouble() * 0.05f), color, g, false);
            var r = speck.GetComponent<Renderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            speck.transform.position = c + new Vector3(R(rng) * m.range, R(rng) * 4f + 3f, R(rng) * m.range);
            m.motes[i] = speck.transform;
            m.drift[i] = new Vector3(R(rng), R(rng) * 0.3f + 0.1f, R(rng)) * 0.25f;
            m.phase[i] = (float)rng.NextDouble() * 10f;
        }
        return m;
    }

    static float R(System.Random rng) => (float)rng.NextDouble() * 2f - 1f;

    void Update()
    {
        if (follow == null || motes == null) return;
        Vector3 c = follow.position;
        float t = Time.time;
        for (int i = 0; i < motes.Length; i++)
        {
            var m = motes[i];
            Vector3 p = m.position + (drift[i] + new Vector3(Mathf.Sin(t * 0.7f + phase[i]), 0f, Mathf.Cos(t * 0.6f + phase[i])) * 0.15f) * Time.deltaTime;
            // Keep them in a box round the player: anything that wanders out comes back in on the other side.
            Vector3 d = p - c;
            if (d.x > range) p.x -= range * 2f; else if (d.x < -range) p.x += range * 2f;
            if (d.z > range) p.z -= range * 2f; else if (d.z < -range) p.z += range * 2f;
            if (d.y > 8f) p.y -= 8.5f; else if (d.y < -1f) p.y += 8.5f;
            m.position = p;
            m.localRotation = Quaternion.Euler(t * 40f + phase[i] * 30f, t * 55f, 0f);
        }
    }
}
