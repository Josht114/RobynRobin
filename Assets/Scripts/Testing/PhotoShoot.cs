#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>
/// Editor-only: load one level and take pictures of it from a few set viewpoints, then stop. Much quicker than the
/// full sweep when you only want to look at one place. Start it by writing a level id into Temp/robin_photo.trigger.
/// Pictures go to Logs/photos/&lt;id&gt;_N.png and anything logged as a warning or error to Logs/photos/&lt;id&gt;.txt.
/// </summary>
[InitializeOnLoad]
public class PhotoShoot : MonoBehaviour
{
    const string TriggerFile = "Temp/robin_photo.trigger";
    const string LevelKey = "RobinPhotoLevel";
    // Write "dump" into the trigger to list every visible shape of every level instead (Logs/dump/<id>.txt).

    static PhotoShoot()
    {
        EditorApplication.update += () =>
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || !File.Exists(TriggerFile)) return;
            string id = File.ReadAllText(TriggerFile).Trim();
            File.Delete(TriggerFile);
            SessionState.SetString(LevelKey, string.IsNullOrEmpty(id) ? "garden" : id);
            EditorApplication.isPlaying = true;
        };
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void MaybeStart()
    {
        string id = SessionState.GetString(LevelKey, "");
        if (id == "") return;
        SessionState.EraseString(LevelKey);
        Application.runInBackground = true;
        var go = new GameObject("Photo Shoot");
        DontDestroyOnLoad(go);
        go.AddComponent<PhotoShoot>().id = id;
    }

    string id;
    readonly List<string> log = new List<string>();

    /// <summary>Viewpoints per level: camera position, then the point it looks at.</summary>
    static Vector3[] Views(string id)
    {
        switch (id)
        {
            case "garden":
                return new[]
                {
                    new Vector3(-8f, 26f, -30f), new Vector3(2f, 2f, 8f),        // the whole garden
                    new Vector3(2f, 8f, -2f), new Vector3(13f, 5f, 14f),         // oak and shed
                    new Vector3(6f, 9f, 30f), new Vector3(14f, 9f, 21f),         // up the oak from behind
                    new Vector3(-4f, 6f, -10f), new Vector3(-14f, 0.5f, 1f),     // pond
                    new Vector3(-6f, 5f, 8f), new Vector3(-8f, 2.5f, 22f),       // hedge, trellis, leaf lift
                    new Vector3(2f, 4.5f, -21f), new Vector3(2f, 0.5f, -10f),    // path and beds
                    new Vector3(12f, 3f, -6f), new Vector3(17f, 0.6f, 4f),       // wheelbarrow, pots, hose
                    new Vector3(-15f, 3.5f, -11f), new Vector3(-22f, 1f, -18f),  // crates
                };
            case "pirate":
                return new[]
                {
                    new Vector3(-20f, 20f, -22f), new Vector3(2f, 3f, 6f),       // the whole cove
                    new Vector3(8f, 9f, -6f), new Vector3(-3f, 5f, 8f),          // the ship from the beach side
                    new Vector3(-9f, 9f, 16f), new Vector3(2f, 6f, 6f),          // over the stern
                    new Vector3(4f, 12f, 1f), new Vector3(-2f, 9f, 8f),          // up the rigging
                    new Vector3(-17f, 5f, -7f), new Vector3(-9f, 2f, 2f),        // the whale
                    new Vector3(15f, 5f, 7f), new Vector3(22f, 2f, 18f),         // Skull Rock
                    new Vector3(-13f, 6f, 9f), new Vector3(-22f, 1f, 18f),       // the palm island
                    new Vector3(2f, 7f, -10f), new Vector3(3f, 0f, -21f),        // the beach
                };
            case "circus":
                return new[]
                {
                    new Vector3(0f, 11f, -22f), new Vector3(0f, 4f, 4f),          // the whole tent
                    new Vector3(-6f, 13f, 6f), new Vector3(2f, 10f, 14f),         // the high wire
                    new Vector3(-9f, 5f, -4f), new Vector3(-16f, 3f, 2f),         // the elephant
                    new Vector3(6f, 6f, -8f), new Vector3(13f, 2f, -15f),         // the carousel
                    new Vector3(9f, 6f, -5f), new Vector3(17f, 4f, 3f),           // the trapeze
                    new Vector3(-3f, 5f, -13f), new Vector3(-9f, 4f, -19f),       // the high striker
                    new Vector3(0f, 6f, 9f), new Vector3(0f, 1.5f, 21f),          // the audience
                };
            case "hub":
                return new[]
                {
                    new Vector3(0f, 16f, -15f), new Vector3(0f, 1f, 3f),
                    new Vector3(-3f, 4f, 2f), new Vector3(12f, 2f, -7f),
                    new Vector3(2f, 5f, 3f), new Vector3(-7f, 1.5f, -10f),
                };
            default:
                return new[]
                {
                    new Vector3(0f, 14f, -16f), new Vector3(0f, 2f, 4f),      // from the front, high
                    new Vector3(-14f, 9f, 12f), new Vector3(4f, 2f, -2f),     // from the back left
                    new Vector3(14f, 7f, -10f), new Vector3(-4f, 2f, 6f),     // from the front right, lower
                };
        }
    }

    /// <summary>Pictures for the Screenshots folder: clear views from inside the walls, and one of the nest.</summary>
    static Vector3[] ScreenViews(string id, LevelWorld w)
    {
        var v = new List<Vector3>();
        Vector3 nest = w.nestCenter;
        if (id != "hub")
        {
            // The nest, seen from the open side of the level.
            Vector3 open = new Vector3(-nest.x, 0f, -nest.z);
            open = open.magnitude < 3f || id == "pirate" ? new Vector3(0.5f, 0f, -1f) : open;
            v.Add(nest + open.normalized * 7.5f + Vector3.up * 2.6f);
            v.Add(nest + Vector3.down * 0.4f);
        }
        void Room(float x, float z, float height)
        {
            foreach (var c in new[] { new Vector2(-1f, -1f), new Vector2(1f, -1f), new Vector2(1f, 1f), new Vector2(-1f, 1f) })
            {
                var at = new Vector3(c.x * (x - 1.2f), height, c.y * (z - 1.2f));
                // Too close to the nest: step along the wall.
                if (Vector2.Distance(new Vector2(at.x, at.z), new Vector2(nest.x, nest.z)) < 6f) at.z -= c.y * 9f;
                v.Add(at);
                v.Add(new Vector3(-c.x * x * 0.2f, 1.5f, -c.y * z * 0.2f));
            }
        }
        switch (id)
        {
            case "haunted": Room(20f, 20f, 10.5f); break;
            case "softplay": Room(18f, 18f, 9f); break;
            case "house": Room(18f, 15f, 11.5f); break;
            case "upstairs": Room(15f, 15f, 10.5f); break;
            case "pool": Room(20f, 15f, 10.5f); break;
            case "school": Room(18f, 15f, 11.5f); break;
            case "office": Room(18f, 15f, 10.5f); break;
            case "florist": Room(17f, 14f, 9.5f); break;
            case "kitchen": Room(18f, 15f, 10.5f); v[8] = new Vector3(-16.5f, 9f, 6f); break;
            case "kidsroom": Room(16f, 13f, 9.8f); break;
            case "christmas":
                v.AddRange(new[] { new Vector3(0f, 14f, -20f), new Vector3(0f, 3f, 4f), new Vector3(-17f, 9f, 18f), new Vector3(2f, 2f, 0f),
                    new Vector3(18f, 7f, -14f), new Vector3(-3f, 3f, 6f), new Vector3(16f, 8f, 19f), new Vector3(-2f, 2f, 2f) });
                break;
            case "woods":
                v.AddRange(new[] { new Vector3(0f, 14f, -20f), new Vector3(0f, 1f, 4f), new Vector3(-14f, 9f, 12f), new Vector3(4f, 1f, -4f),
                    new Vector3(6f, 6f, -14f), new Vector3(-8f, 2f, 8f), new Vector3(3f, 7f, 4f), new Vector3(12f, 6f, 16f) });
                break;
            case "moon":
                v.AddRange(new[] { new Vector3(0f, 14f, -18f), new Vector3(0f, 2f, 6f), new Vector3(-16f, 9f, 14f), new Vector3(4f, 1f, -4f),
                    new Vector3(14f, 7f, -10f), new Vector3(-2f, 3f, 10f), new Vector3(-10f, 6f, 6f), new Vector3(6f, 7f, 22f) });
                break;
            case "hub":
                v.AddRange(Views("hub"));
                v.AddRange(new[] { new Vector3(0f, 5f, -6f), new Vector3(0f, 1.5f, 10f), new Vector3(9f, 4f, 6f), new Vector3(-6f, 1.5f, 2f) });
                break;
            default: v.AddRange(Views(id)); break;
        }
        return v.ToArray();
    }

    string folder = "Logs/photos", prefix;
    int width = 1280, height = 720;

    void OnEnable() => Application.logMessageReceived += OnLog;
    void OnDisable()
    {
        Application.logMessageReceived -= OnLog;
        if (wasNew.HasValue) Look.New = wasNew.Value; // stopped early: put the player's own choice of look back
    }

    // ---------- "check" (or "check pirate moon"): one contact sheet per level, with close-ups. "speed": both looks timed ----------

    bool? wasNew;
    const int TileW = 800, TileH = 450, Columns = 3;
    readonly List<Color32[]> tiles = new List<Color32[]>();

    static List<LevelInfo> Asked(string[] words)
    {
        var list = new List<LevelInfo>();
        if (words.Length == 1 || System.Array.IndexOf(words, "hub") > 0) list.Add(Levels.Hub);
        foreach (var l in Levels.All) if (words.Length == 1 || System.Array.IndexOf(words, l.id) > 0) list.Add(l);
        return list;
    }

    static void Open(LevelInfo l)
    {
        if (l.isHub) RobinGame.Instance.GoToHub(); else RobinGame.Instance.StartLevel(l);
    }

    IEnumerator Check(string[] words)
    {
        Directory.CreateDirectory("Logs/check");
        Look.New = true;
        RobinGame.Instance.Begin(2); // so the polar bear is there too
        yield return Wait(0.3f);
        foreach (var level in Asked(words))
        {
            string name = level.isHub ? "hub" : level.id;
            log.Clear();
            Open(level);
            yield return Wait(1.2f);
            tiles.Clear();
            var world = RobinGame.Instance.World;
            var cam = world.camera;
            var v = ScreenViews(name, world);
            Tile(cam);
            for (int i = 0; i + 1 < v.Length; i += 2)
            {
                yield return null;
                cam.transform.position = v[i];
                cam.transform.LookAt(v[i + 1]);
                Tile(cam);
            }
            Save($"Logs/check/{name}.png");

            // Close-ups from the front: the players, then each enemy and one of each sort of sweet and toy.
            tiles.Clear();
            var seen = new HashSet<string>();
            var subjects = new List<Transform> { world.robin.transform };
            if (world.bear != null) subjects.Add(world.bear.transform);
            foreach (var t in world.root.GetComponentsInChildren<Transform>())
                if ((t.name == "Art" || t.name == "Balloon Art" || t.name == "Wand Ring" || t.name == "Cannon" || t.name == "Nest" || t.name == "Parrot" || t.name == "Butterfly" || t.name == "Spectator")
                    && t.GetComponent<Renderer>() == null && seen.Add(t.name == "Art" ? t.parent.name : t.name)) subjects.Add(t);
            foreach (var t in subjects)
            {
                yield return null;
                if (t == null) continue;
                Bounds b = default;
                bool any = false;
                foreach (var r in t.GetComponentsInChildren<Renderer>())
                    if (r.enabled) { if (any) b.Encapsulate(r.bounds); else { b = r.bounds; any = true; } }
                if (!any) continue;
                Vector3 ahead = Quaternion.Euler(0f, t.eulerAngles.y + (t.name == "Spectator" ? 180f : 0f) - 28f, 0f) * Vector3.forward;
                cam.transform.position = b.center + (ahead + Vector3.up * 0.25f).normalized * Mathf.Max(0.7f, b.extents.magnitude * 2.1f);
                cam.transform.LookAt(b.center);
                Tile(cam);
            }
            Save($"Logs/check/{name}_close.png");
            File.WriteAllLines($"Logs/check/{name}.txt", log.Count == 0 ? new[] { "No warnings or errors." } : log.ToArray());
        }
    }

    IEnumerator Speed()
    {
        Directory.CreateDirectory("Logs/check");
        int sync = QualitySettings.vSyncCount, cap = Application.targetFrameRate;
        QualitySettings.vSyncCount = 0;
        Application.targetFrameRate = -1;
        var lines = new List<string> { "level: Classic ms, triangles, draw calls | New ms, triangles, draw calls | New build seconds" };
        foreach (var level in Asked(new[] { "speed" }))
        {
            string line = (level.isHub ? "hub" : level.id) + ":";
            float took = 0f;
            foreach (bool look in new[] { false, true })
            {
                Look.New = look;
                float before = Time.realtimeSinceStartup;
                Open(level);
                took = Time.realtimeSinceStartup - before;
                yield return Wait(0.7f);
                var cam = RobinGame.Instance.World.camera;
                float total = 0f;
                const int Frames = 40;
                var rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.DefaultHDR) { antiAliasing = 4 };
                cam.targetTexture = rt;
                var one = new Texture2D(1, 1);
                for (int i = 0; i < Frames; i++)
                {
                    float start = Time.realtimeSinceStartup;
                    cam.Render();
                    RenderTexture.active = rt;
                    one.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); // waits until the graphics card has finished
                    RenderTexture.active = null;
                    total += Time.realtimeSinceStartup - start;
                    if (i % 10 == 9) yield return null;
                }
                line += $" {total / Frames * 1000f:0.0} ms, {UnityStats.triangles}, {UnityStats.drawCalls} |";
                cam.targetTexture = null;
                Destroy(one);
                rt.Release();
                Destroy(rt);
            }
            lines.Add(line + $" {took:0.0} s");
        }
        QualitySettings.vSyncCount = sync;
        Application.targetFrameRate = cap;
        File.WriteAllLines("Logs/check/speed.txt", lines);
    }

    void Tile(Camera cam)
    {
        var rt = new RenderTexture(TileW, TileH, 24, RenderTextureFormat.DefaultHDR) { antiAliasing = 4 };
        cam.targetTexture = rt;
        cam.Render();
        cam.targetTexture = null;
        var ldr = RenderTexture.GetTemporary(TileW, TileH, 0, RenderTextureFormat.ARGB32);
        Graphics.Blit(rt, ldr);
        RenderTexture.active = ldr;
        var tex = new Texture2D(TileW, TileH, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, TileW, TileH), 0, 0);
        RenderTexture.active = null;
        tiles.Add(tex.GetPixels32());
        RenderTexture.ReleaseTemporary(ldr);
        Destroy(tex);
        rt.Release();
        Destroy(rt);
    }

    void Save(string path)
    {
        int rows = (tiles.Count + Columns - 1) / Columns;
        var sheet = new Texture2D(TileW * Columns, TileH * Mathf.Max(1, rows), TextureFormat.RGB24, false);
        for (int i = 0; i < tiles.Count; i++) sheet.SetPixels32(i % Columns * TileW, (rows - 1 - i / Columns) * TileH, TileW, TileH, tiles[i]);
        File.WriteAllBytes(path, sheet.EncodeToPNG());
        Destroy(sheet);
    }
    void OnLog(string message, string stack, LogType type)
    {
        if (type != LogType.Log) log.Add($"{type}: {message.Split('\n')[0]}");
    }

    IEnumerator Start()
    {
        yield return null;
        Directory.CreateDirectory("Logs/photos");
        var playersSave = SaveGame.Take();
        var game = RobinGame.Instance;
        game.Begin(1);
        yield return Wait(0.3f);
        if (id == "dump")
        {
            Directory.CreateDirectory("Logs/dump");
            foreach (var l in Levels.All)
            {
                game.StartLevel(l);
                yield return Wait(0.5f);
                Dump(l.id, game.World.root);
            }
            game.GoToHub();
            yield return Wait(0.5f);
            Dump("hub", game.World.root);
            SaveGame.Restore(playersSave);
            EditorApplication.isPlaying = false;
            yield break;
        }
        if (id.StartsWith("check") || id.StartsWith("speed"))
        {
            wasNew = Look.New;
            yield return id.StartsWith("check") ? Check(id.Split(' ')) : Speed();
            Look.New = wasNew.Value;
            wasNew = null;
            File.WriteAllText("Logs/check/done.txt", System.DateTime.Now.ToString());
            SaveGame.Restore(playersSave);
            yield return Wait(0.3f);
            EditorApplication.isPlaying = false;
            yield break;
        }
        // "all" photographs the meadow and every level in one go; "screens" (or "screens garden pool") does it
        // bigger, from the clearest viewpoints, into a folder per level under Screenshots.
        var ids = new List<string>();
        bool screens = id.StartsWith("screens");
        if (screens)
        {
            width = 1920;
            height = 1080;
            var asked = new List<string>(id.Split(' '));
            if (asked.Count == 1 || asked.Contains("hub")) ids.Add("hub");
            foreach (var l in Levels.All) if (asked.Count == 1 || asked.Contains(l.id)) ids.Add(l.id);
        }
        else if (id == "all") { ids.Add("hub"); foreach (var l in Levels.All) ids.Add(l.id); }
        else ids.Add(id);
        foreach (var one in ids)
        {
            id = one;
            log.Clear();
            var level = one == "hub" ? Levels.Hub : System.Array.Find(Levels.All, l => l.id == one);
            if (level == null) log.Add("No level called " + one);
            else
            {
                if (level.isHub) game.GoToHub(); else game.StartLevel(level);
                yield return Wait(2f);
                if (screens)
                {
                    int number = System.Array.IndexOf(Levels.All, level) + 1;
                    folder = $"Screenshots/{number:00} {level.title}";
                    prefix = level.title + " ";
                    Directory.CreateDirectory(folder);
                }
                yield return Shot(0);                       // what the player sees at the start
                var v = screens ? ScreenViews(one, game.World) : Views(one);
                var cam = game.World.camera;
                for (int i = 0; i + 1 < v.Length; i += 2)
                {
                    yield return null;
                    cam.transform.position = v[i];
                    cam.transform.LookAt(v[i + 1]);
                    yield return Shot(i / 2 + 1);
                }
            }
            File.WriteAllLines($"Logs/photos/{one}.txt", log.Count == 0 ? new[] { "No warnings or errors." } : log.ToArray());
        }
        File.WriteAllText("Logs/photos/done.txt", System.DateTime.Now.ToString());
        SaveGame.Restore(playersSave);
        yield return Wait(0.5f);
        EditorApplication.isPlaying = false;
    }

    /// <summary>Every visible primitive shape, grouped by name: count, mesh, size and rotation of the first, where they are.</summary>
    static void Dump(string level, Transform root)
    {
        var groups = new Dictionary<string, List<MeshRenderer>>();
        var order = new List<string>();
        foreach (var r in root.GetComponentsInChildren<MeshRenderer>())
        {
            if (!r.enabled) continue;
            var mf = r.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) continue;
            string mesh = mf.sharedMesh.name;
            if (mesh != "Cube" && mesh != "Cylinder" && mesh != "Sphere" && mesh != "Capsule" && mesh != "Quad") continue;
            var parent = r.transform.parent;
            string key = (parent != null && parent != root ? parent.name + "/" : "") + r.name + " [" + mesh + "]";
            if (!groups.TryGetValue(key, out var list)) { groups[key] = list = new List<MeshRenderer>(); order.Add(key); }
            list.Add(r);
        }
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        string V(Vector3 v) => string.Format(inv, "({0:0.##},{1:0.##},{2:0.##})", v.x, v.y, v.z);
        var lines = new List<string>();
        foreach (var key in order)
        {
            var list = groups[key];
            var t = list[0].transform;
            var size = list[0].GetComponent<MeshFilter>().sharedMesh.bounds.size;
            size = Vector3.Scale(size, t.lossyScale);
            string rot = t.rotation == Quaternion.identity ? "" : " rot" + V(t.eulerAngles);
            string hasCol = list[0].GetComponent<Collider>() != null ? " solid" : "";
            string where = V(list[0].bounds.center) + (list.Count > 1 ? " .. " + V(list[list.Count - 1].bounds.center) : "");
            string moving = t.GetComponentInParent<MonoBehaviour>() != null ? " script:" + t.GetComponentInParent<MonoBehaviour>().GetType().Name : "";
            lines.Add($"{list.Count}x {key} size{V(size)}{rot}{hasCol}{moving} at {where}");
        }
        File.WriteAllLines($"Logs/dump/{level}.txt", lines);
    }

    IEnumerator Shot(int n)
    {
        var cam = RobinGame.Instance.World.camera;
        var rt = new RenderTexture(width, height, 24, RenderTextureFormat.DefaultHDR) { antiAliasing = 4 };
        var old = cam.targetTexture;
        cam.targetTexture = rt;
        cam.Render();
        cam.targetTexture = old;
        var ldr = RenderTexture.GetTemporary(width, height, 0, RenderTextureFormat.ARGB32);
        Graphics.Blit(rt, ldr);
        var prev = RenderTexture.active;
        RenderTexture.active = ldr;
        var tex = new Texture2D(width, height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, width, height), 0, 0);
        tex.Apply();
        RenderTexture.active = prev;
        File.WriteAllBytes(prefix == null ? $"{folder}/{id}_{n}.png" : $"{folder}/{prefix}{n + 1:00}.png", tex.EncodeToPNG());
        RenderTexture.ReleaseTemporary(ldr);
        Destroy(tex);
        rt.Release();
        Destroy(rt);
        yield return null;
    }

    static IEnumerator Wait(float seconds)
    {
        for (float t = 0; t < seconds; t += Time.deltaTime) yield return null;
    }
}
#endif
