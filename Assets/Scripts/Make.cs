using System.Collections.Generic;
using UnityEngine;

/// <summary>Small helpers for building the garden out of Unity's primitive shapes.</summary>
public static class Make
{
    static Material baseMaterial;
    static readonly Dictionary<Vector4, Material> cache = new Dictionary<Vector4, Material>();

    /// <summary>A coloured copy of the default material, shared between everything of the same colour.</summary>
    public static Material Mat(Color c, float smoothness = 0.1f)
    {
        var key = new Vector4(c.r, c.g, c.b, smoothness);
        if (cache.TryGetValue(key, out var m) && m != null) return m;

        if (baseMaterial == null)
        {
            var probe = GameObject.CreatePrimitive(PrimitiveType.Cube);
            baseMaterial = probe.GetComponent<Renderer>().sharedMaterial;
            Object.DestroyImmediate(probe);
        }

        m = new Material(baseMaterial) { name = "Garden " + ColorUtility.ToHtmlStringRGB(c), color = c };
        if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", smoothness);
        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
        m.enableInstancing = true;
        cache[key] = m;
        return m;
    }

    static Material glowBase;
    static readonly Dictionary<Vector4, Material> glowCache = new Dictionary<Vector4, Material>();

    /// <summary>A shiny, self-lit (emissive) copy of the default material, for things that glow.</summary>
    public static Material Glow(Color c, float strength, float smoothness = 0.8f)
    {
        var key = new Vector4(c.r, c.g, c.b, strength);
        if (glowCache.TryGetValue(key, out var m) && m != null) return m;

        // Resources/CandyGlow.mat already has emission turned on, so builds keep the glowing shader variant.
        if (glowBase == null) glowBase = Resources.Load<Material>("CandyGlow");
        m = glowBase != null ? new Material(glowBase) : new Material(Mat(c, smoothness));
        m.name = "Glow " + ColorUtility.ToHtmlStringRGB(c);
        m.color = c;
        if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
        if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", smoothness);
        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
        m.EnableKeyword("_EMISSION");
        m.SetColor("_EmissionColor", c * strength);
        m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
        m.enableInstancing = true;
        glowCache[key] = m;
        return m;
    }

    public static Transform Group(string name, Transform parent)
    {
        var t = new GameObject(name).transform;
        t.SetParent(parent, false);
        return t;
    }

    public static GameObject Prim(PrimitiveType type, string name, Vector3 pos, Vector3 scale, Color color,
        Transform parent, bool collider = true, Vector3? euler = null, float smoothness = 0.1f)
    {
        var go = GameObject.CreatePrimitive(type);
        go.name = name;
        var t = go.transform;
        t.SetParent(parent, false);
        t.localPosition = pos;
        t.localScale = scale;
        t.localRotation = euler.HasValue ? Quaternion.Euler(euler.Value) : Quaternion.identity;
        go.GetComponent<Renderer>().sharedMaterial = Mat(color, smoothness);

        var col = go.GetComponent<Collider>();
        if (!collider)
        {
            // In play mode this can run inside a trigger callback, where immediate destroys are not allowed.
            if (Application.isPlaying)
            {
                col.enabled = false;
                Object.Destroy(col);
            }
            else Object.DestroyImmediate(col);
        }
        else if (type == PrimitiveType.Cylinder)
        {
            // The built-in capsule collider is wrong for flat discs, so use the real cylinder shape.
            Object.DestroyImmediate(col);
            var mc = go.AddComponent<MeshCollider>();
            mc.sharedMesh = go.GetComponent<MeshFilter>().sharedMesh;
            mc.convex = true;
        }
        return go;
    }

    /// <summary>A box given its centre and size.</summary>
    public static GameObject Box(string name, Vector3 center, Vector3 size, Color c, Transform parent, bool collider = true, Vector3? euler = null)
        => Prim(PrimitiveType.Cube, name, center, size, c, parent, collider, euler);

    /// <summary>An upright cylinder standing on <paramref name="bottom"/>.</summary>
    public static GameObject Cyl(string name, Vector3 bottom, float radius, float height, Color c, Transform parent, bool collider = true, float smoothness = 0.1f)
        => Prim(PrimitiveType.Cylinder, name, bottom + Vector3.up * (height * 0.5f), new Vector3(radius * 2f, height * 0.5f, radius * 2f), c, parent, collider, null, smoothness);

    /// <summary>A decorative ball (no collider).</summary>
    public static GameObject Ball(string name, Vector3 center, Vector3 size, Color c, Transform parent, float smoothness = 0.1f)
        => Prim(PrimitiveType.Sphere, name, center, size, c, parent, false, null, smoothness);

    /// <summary>A sloped slab whose top surface runs from <paramref name="from"/> up to <paramref name="to"/> (ramps, slides).</summary>
    public static GameObject Ramp(string name, Vector3 from, Vector3 to, float width, float thickness, Color c, Transform parent, bool visible = true)
    {
        Vector3 dir = to - from;
        Quaternion rot = Quaternion.LookRotation(dir.normalized, Vector3.up);
        Vector3 normal = rot * Vector3.up;
        Vector3 center = (from + to) * 0.5f - normal * (thickness * 0.5f);
        var go = Prim(PrimitiveType.Cube, name, center, new Vector3(width, thickness, dir.magnitude + 0.3f), c, parent, true, rot.eulerAngles);
        if (!visible) go.GetComponent<Renderer>().enabled = false;
        return go;
    }

    /// <summary>An invisible wall.</summary>
    public static void Wall(string name, Vector3 center, Vector3 size, Transform parent)
    {
        var go = new GameObject(name);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = center;
        go.AddComponent<BoxCollider>().size = size;
    }
}
