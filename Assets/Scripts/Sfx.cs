using UnityEngine;

/// <summary>Tiny sound effects made in code. The New look swaps in Kenney/OpenGameArt CC0 recordings where it has one.</summary>
public static class Sfx
{
    const int Rate = 44100;
    static AudioSource source;
    public static AudioClip Jump, Flap, BearJump, Collect, Bounce, AllFound, Win, Splash, Boo, Door, Bonk, Pop, Boom, Blip;

    public static void Init(GameObject host)
    {
        source = host.GetComponent<AudioSource>();
        if (source == null) source = host.AddComponent<AudioSource>();
        source.playOnAwake = false;
        source.spatialBlend = 0f;
        EnsureClips();
    }

    public static void Play(AudioClip clip, float volume = 0.5f)
    {
        if (source != null && clip != null) source.PlayOneShot(clip, volume);
    }

    public static void EnsureClips()
    {
        if (Jump != null) return;
        Jump = Sweep("Jump", 1400f, 2600f, 0.09f, 0f);
        Flap = Sweep("Flap", 2200f, 3200f, 0.07f, 0f);
        BearJump = Sweep("Bear Jump", 260f, 520f, 0.14f, 0.05f);
        Bounce = Sweep("Bounce", 180f, 620f, 0.32f, 0.08f);
        Collect = Notes("Collect", 0.07f, 1046.5f, 1568f);
        AllFound = Notes("All Found", 0.1f, 783.99f, 1046.5f, 783.99f, 1046.5f);
        Win = Notes("Win", 0.13f, 523.25f, 659.25f, 783.99f, 1046.5f, 1318.5f);
        Splash = Noise("Splash", 0.28f);
        Boo = Sweep("Boo", 520f, 170f, 0.55f, 0.12f);
        Bonk = Sweep("Bonk", 320f, 110f, 0.22f, 0.02f);
        Door = Notes("Door", 0.06f, 523.25f, 783.99f, 1046.5f);
        Pop = Noise("Pop", 0.07f);
        Boom = Sweep("Boom", 150f, 38f, 0.55f, 0.06f);
        Blip = Sweep("Blip", 900f, 1700f, 0.06f, 0f);
        foreach (var f in ClipFields()) classic[f.Name] = (AudioClip)f.GetValue(null);
        ApplyLook();
    }

    static readonly System.Collections.Generic.Dictionary<string, AudioClip> classic = new System.Collections.Generic.Dictionary<string, AudioClip>();

    static System.Collections.Generic.IEnumerable<System.Reflection.FieldInfo> ClipFields()
    {
        foreach (var f in typeof(Sfx).GetFields(System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static))
            if (f.FieldType == typeof(AudioClip)) yield return f;
    }

    /// <summary>Use the recorded sounds (New look) or the made-in-code ones (Classic look).</summary>
    public static void ApplyLook()
    {
        if (classic.Count == 0) return;
        bool recorded = Look.New;
        foreach (var f in ClipFields())
        {
            if (!classic.TryGetValue(f.Name, out var original)) continue;
            var clip = recorded ? Resources.Load<AudioClip>("FreeAssets/Audio/Sfx/" + f.Name) : null;
            f.SetValue(null, clip != null ? clip : original);
        }
    }

    static readonly System.Collections.Generic.Dictionary<string, AudioClip> tunes = new System.Collections.Generic.Dictionary<string, AudioClip>();

    /// <summary>A little tune (or a single note), made once and then reused.</summary>
    public static AudioClip Tune(string name, float noteLength, params float[] freqs)
    {
        if (!tunes.TryGetValue(name, out var clip) || clip == null)
            tunes[name] = clip = Notes(name, noteLength, freqs);
        return clip;
    }

    static AudioClip Sweep(string name, float from, float to, float duration, float vibrato)
    {
        int n = Mathf.CeilToInt(Rate * duration);
        var data = new float[n];
        double phase = 0;
        for (int i = 0; i < n; i++)
        {
            float t = i / (float)n;
            float f = from * Mathf.Pow(to / from, t);
            if (vibrato > 0f) f *= 1f + vibrato * Mathf.Sin(i / (float)Rate * Mathf.PI * 2f * 18f);
            phase += 2.0 * Mathf.PI * f / Rate;
            float env = Mathf.Min(1f, i / (Rate * 0.004f)) * (1f - t) * (1f - t);
            data[i] = (float)System.Math.Sin(phase) * env * 0.6f;
        }
        return Clip(name, data);
    }

    static AudioClip Notes(string name, float noteLength, params float[] freqs)
    {
        int per = Mathf.CeilToInt(Rate * noteLength);
        int tailLength = per * 3;
        var data = new float[per * (freqs.Length - 1) + tailLength];
        for (int k = 0; k < freqs.Length; k++)
        {
            int start = k * per;
            int len = k == freqs.Length - 1 ? tailLength : per * 2;
            for (int i = 0; i < len && start + i < data.Length; i++)
            {
                float t = i / (float)Rate;
                float env = Mathf.Min(1f, i / (Rate * 0.003f)) * Mathf.Exp(-t * 9f);
                float w = Mathf.Sin(2f * Mathf.PI * freqs[k] * t) + 0.3f * Mathf.Sin(4f * Mathf.PI * freqs[k] * t);
                data[start + i] += w * env * 0.35f;
            }
        }
        return Clip(name, data);
    }

    static AudioClip Noise(string name, float duration)
    {
        int n = Mathf.CeilToInt(Rate * duration);
        var data = new float[n];
        var rng = new System.Random(7);
        float y = 0f;
        for (int i = 0; i < n; i++)
        {
            float t = i / (float)n;
            y += ((float)rng.NextDouble() * 2f - 1f - y) * 0.12f;
            data[i] = y * Mathf.Pow(1f - t, 3f) * 1.6f;
        }
        return Clip(name, data);
    }

    static AudioClip Clip(string name, float[] data)
    {
        var clip = AudioClip.Create(name, data.Length, 1, Rate, false);
        clip.SetData(data, 0);
        return clip;
    }
}
