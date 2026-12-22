#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

/// <summary>
/// Editor-only sweep through the meadow and every level, with two players. For each one it checks that the players
/// land safely, that no candy is buried inside anything, that every switch, balloon and cannon works without errors,
/// and that collecting everything then flying home finishes the level. It also saves a screenshot of each.
/// Start it from Robin > Test Every Level (or by creating Temp/robin_sweep.trigger).
/// Results go to Logs/levelsweep.txt and Logs/shots/. Write a level id into the trigger file to test just that level
/// (results in Logs/levelsweep_&lt;id&gt;.txt).
/// </summary>
[InitializeOnLoad]
public class LevelSweepTest : MonoBehaviour
{
    const string FlagKey = "RobinLevelSweep";
    const string TriggerFile = "Temp/robin_sweep.trigger";
    const string OnlyKey = "RobinLevelSweepOnly";

    static LevelSweepTest()
    {
        EditorApplication.update += () =>
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || !File.Exists(TriggerFile)) return;
            SessionState.SetString(OnlyKey, File.ReadAllText(TriggerFile).Trim());
            File.Delete(TriggerFile);
            Launch();
        };
    }

    [MenuItem("Robin/Switch Look (New or Classic)", priority = 59)]
    static void SwitchLook()
    {
        Look.New = !Look.New;
        Debug.Log("The game now uses the " + Look.Label);
    }

    [MenuItem("Robin/Clear Best Times", priority = 60)]
    static void ClearBestTimes()
    {
        foreach (var l in Levels.All) PlayerPrefs.DeleteKey("best_" + l.id);
        PlayerPrefs.Save();
        Debug.Log("Cleared the best times for every level.");
    }

    [MenuItem("Robin/Test Every Level", priority = 41)]
    static void Launch()
    {
        SessionState.SetBool(FlagKey, true);
        EditorApplication.isPlaying = true;
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void MaybeStart()
    {
        Progress($"MaybeStart flag={SessionState.GetBool(FlagKey, false)}");
        if (!SessionState.GetBool(FlagKey, false)) return;
        SessionState.SetBool(FlagKey, false);
        Application.runInBackground = true; // keep going while the editor window isn't in front
        var go = new GameObject("Level Sweep");
        DontDestroyOnLoad(go);
        go.AddComponent<LevelSweepTest>();
    }

    readonly StringBuilder report = new StringBuilder();
    readonly List<string> errors = new List<string>();
    int passed, failed, warnings;
    string current = "start";

    RobinGame Game => RobinGame.Instance;
    PlayerController Robin => Game.World.robin;
    PlayerController Bear => Game.World.bear;

    void OnEnable() => Application.logMessageReceived += OnLog;
    void OnDisable()
    {
        Application.logMessageReceived -= OnLog;
        Progress("disabled");
    }

    void OnLog(string message, string stack, LogType type)
    {
        if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert)
            errors.Add($"[{current}] {message.Split('\n')[0]}  {FirstLine(stack)}");
    }

    static void Progress(string what)
    {
        Directory.CreateDirectory("Logs");
        File.AppendAllText("Logs/sweep_progress.txt", $"{System.DateTime.Now:HH:mm:ss} {what}\n");
    }

    static string FirstLine(string s) => string.IsNullOrEmpty(s) ? "" : s.Split('\n')[0];

    IEnumerator Start()
    {
        Progress("start");
        string only = SessionState.GetString(OnlyKey, "");
        SessionState.EraseString(OnlyKey);
        yield return null;
        Progress("after first frame");
        var playersSave = SaveGame.Take(); // put the player's own progress back afterwards
        Directory.CreateDirectory("Logs/shots");
        report.AppendLine($"Shaders: post effects {(Shader.Find("Hidden/RobinPost") != null && Shader.Find("Hidden/RobinPost").isSupported ? "OK" : "MISSING")}, sky {(Shader.Find("Robin/GradientSky") != null && Shader.Find("Robin/GradientSky").isSupported ? "OK" : "MISSING")}");

        Game.Begin(2);
        yield return Wait(0.3f);
        Game.GoToHub();
        yield return Wait(1.5f);
        current = "hub";
        report.AppendLine("\n== Robin's Meadow ==");
        Check("Meadow has a door for every level", Game.World.doors.Count == Levels.All.Length, $"{Game.World.doors.Count} doors for {Levels.All.Length} levels");
        Progress("hub loaded");
        yield return Landing();
        Progress("hub landing done");
        yield return Shot("hub");
        Progress("hub shot done");
        if (only == "") yield return Toys();

        foreach (var level in Levels.All)
        {
            if (only != "" && level.id != only) continue;
            current = level.id;
            Progress("level " + level.id);
            report.AppendLine($"\n== {level.title} ==");
            int errorsBefore = errors.Count;
            Game.StartLevel(level);
            yield return Wait(1.5f);
            yield return Landing();
            yield return Shot(level.id);
            CandySpots(level);
            yield return Toys();
            yield return Switches();
            yield return CollectAndGoHome();
            Check("No errors in the level", errors.Count == errorsBefore, errors.Count == errorsBefore ? "none" : $"{errors.Count - errorsBefore} error(s), see below");
        }

        if (only == "")
        {
            current = "saving";
            report.AppendLine("\n== Saving, continuing and pausing ==");
            yield return SaveAndContinue();
        }
        current = "end";
        Game.GoToHub();
        yield return Wait(0.5f);

        var text = new StringBuilder();
        text.AppendLine($"Level sweep: {passed} passed, {failed} failed, {warnings} to look at");
        text.Append(report);
        text.AppendLine($"\n== Errors logged: {errors.Count} ==");
        var seen = new HashSet<string>();
        foreach (var e in errors) if (seen.Add(e)) text.AppendLine(e);
        Debug.Log(text.ToString().Split('\n')[0]);
        File.WriteAllText(only == "" ? "Logs/levelsweep.txt" : $"Logs/levelsweep_{only}.txt", text.ToString());
        SaveGame.Restore(playersSave);
        yield return Wait(1f);
        EditorApplication.isPlaying = false;
    }

    // ---------- checks ----------

    void Check(string name, bool ok, string detail)
    {
        if (ok) passed++; else failed++;
        report.AppendLine($"{(ok ? "PASS" : "FAIL")}  {name}: {detail}");
    }

    void Note(string name, string detail)
    {
        warnings++;
        report.AppendLine($"LOOK  {name}: {detail}");
    }

    IEnumerator Landing()
    {
        Vector3 r = Robin.transform.position, b = Bear != null ? Bear.transform.position : Vector3.zero;
        yield return Wait(0.5f);
        Check("Robin starts safely", Robin.IsGrounded && Vector3.Distance(r, Robin.transform.position) < 0.5f,
            $"at {Robin.transform.position}, grounded {Robin.IsGrounded}");
        if (Bear != null)
            Check("Bear starts safely", Bear.IsGrounded && Vector3.Distance(b, Bear.transform.position) < 0.5f && Bear.transform.position.y > -1f,
                $"at {Bear.transform.position}, grounded {Bear.IsGrounded}");

        // Frame time over a second.
        int frames = 0;
        float t0 = Time.realtimeSinceStartup;
        while (Time.realtimeSinceStartup - t0 < 1f) { frames++; yield return null; }
        report.AppendLine($"INFO  About {frames} frames per second in the editor");
    }

    IEnumerator Shot(string id)
    {
        yield return null;
        var cam = Game.World.camera;
        var rt = new RenderTexture(1280, 720, 24, RenderTextureFormat.DefaultHDR) { antiAliasing = 4 };
        var old = cam.targetTexture;
        cam.targetTexture = rt;
        cam.Render();
        cam.targetTexture = old;
        var ldr = RenderTexture.GetTemporary(1280, 720, 0, RenderTextureFormat.ARGB32);
        Graphics.Blit(rt, ldr);
        var prev = RenderTexture.active;
        RenderTexture.active = ldr;
        var tex = new Texture2D(1280, 720, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
        tex.Apply();
        RenderTexture.active = prev;
        File.WriteAllBytes($"Logs/shots/{id}.png", tex.EncodeToPNG());
        RenderTexture.ReleaseTemporary(ldr);
        Destroy(tex);
        rt.Release();
        Destroy(rt);
    }

    /// <summary>Candy must not be inside anything solid, and should be within a jump and a flap of the surface below it.</summary>
    void CandySpots(LevelInfo level)
    {
        float reach = Robin.jumpHeight + Robin.flapHeight + 0.6f;
        int buried = 0, high = 0, total = 0;
        foreach (var c in FindObjectsByType<Candy>())
        {
            total++;
            Vector3 p = c.transform.position;
            foreach (var hit in Physics.OverlapSphere(p, 0.2f, ~0, QueryTriggerInteraction.Ignore))
            {
                if (hit.GetComponentInParent<PlayerController>() != null) continue;
                buried++;
                Check("Candy is not buried", false, $"candy at {p} is inside '{hit.name}'");
                break;
            }
            if (Physics.Raycast(p, Vector3.down, out var below, 60f, ~0, QueryTriggerInteraction.Ignore))
            {
                if (below.distance > reach && below.collider.GetComponentInParent<BouncePad>() == null)
                {
                    high++;
                    Note("High candy", $"{p} is {below.distance:0.0} m above '{below.collider.name}' (a jump and flap reaches {reach - 0.6f:0.0} m): needs a bounce, jet, cannon or glide");
                }
            }
            else
            {
                high++;
                Note("Candy over nothing", $"{p} has no ground under it");
            }
        }
        if (buried == 0) Check("No candy buried", true, $"{total} candy checked, {high} high up (listed above if any)");
    }

    /// <summary>Every balloon throws the robin up; every cannon lands it on its target.</summary>
    IEnumerator Toys()
    {
        var balloons = FindObjectsByType<Balloon>();
        int good = 0;
        foreach (var b in balloons)
        {
            Vector3 at = b.transform.position + Vector3.up * 0.3f;
            Robin.Teleport(at);
            float top = at.y;
            for (float t = 0; t < 0.8f; t += Time.deltaTime) { top = Mathf.Max(top, Robin.transform.position.y); yield return null; }
            if (top > at.y + 2f) good++;
            else Check("Balloon pops and lifts", false, $"balloon at {b.transform.position}: robin only rose {top - at.y:0.0} m");
        }
        if (balloons.Length > 0 && good == balloons.Length) Check("Balloons pop and lift you", true, $"{good} balloon(s)");

        foreach (var cannon in FindObjectsByType<Cannon>())
        {
            Robin.Teleport(cannon.transform.position + Vector3.down * 0.5f);
            yield return Wait(0.6f + cannon.flightTime + 0.8f);
            Vector3 p = Robin.transform.position;
            float off = Vector2.Distance(new Vector2(p.x, p.z), new Vector2(cannon.target.x, cannon.target.z));
            Check("Cannon lands you on the target", off < 1.6f && Mathf.Abs(p.y - cannon.target.y) < 0.8f && Robin.IsGrounded,
                $"aimed at {cannon.target}, landed at {p} ({off:0.0} m off), grounded {Robin.IsGrounded}");
        }

        var wands = FindObjectsByType<BubbleWand>();
        if (wands.Length > 0)
        {
            yield return Wait(1.5f);
            var bubbles = FindObjectsByType<Bubble>();
            Check("Bubble wands blow bubbles", bubbles.Length > 0, $"{wands.Length} wand(s), {bubbles.Length} bubble(s) in the air");
            if (bubbles.Length > 0)
            {
                var bubble = System.Array.Find(bubbles, b => b.TimeLeft > 1f) ?? bubbles[0];
                Vector3 at = bubble.transform.position + Vector3.up * 0.4f;
                Robin.Teleport(at);
                float top = at.y;
                for (float t = 0; t < 0.6f; t += Time.deltaTime) { top = Mathf.Max(top, Robin.transform.position.y); yield return null; }
                Check("Landing on a bubble bounces you", top > at.y + 0.8f, $"rose {top - at.y:0.0} m");
            }
        }
        Robin.Respawn();
        yield return Wait(0.3f);
    }

    /// <summary>Walk into every switch in the level; nothing should throw an error.</summary>
    IEnumerator Switches()
    {
        var switches = FindObjectsByType<TouchSwitch>();
        if (switches.Length == 0) yield break;
        var doors = FindObjectsByType<SwingDoor>();
        var startAngles = new float[doors.Length];
        for (int i = 0; i < doors.Length; i++) startAngles[i] = doors[i].transform.localEulerAngles.y;

        int errorsBefore = errors.Count;
        foreach (var s in switches)
        {
            if (s == null) continue;
            Robin.Teleport(s.transform.position + Vector3.down * 0.3f);
            yield return Wait(0.12f);
        }
        yield return Wait(1.5f);
        Check("Every switch works", errors.Count == errorsBefore, $"{switches.Length} switch(es) pressed, {errors.Count - errorsBefore} error(s)");
        for (int i = 0; i < doors.Length; i++)
            Check("Door swings open", Mathf.Abs(Mathf.DeltaAngle(startAngles[i], doors[i].transform.localEulerAngles.y)) > 60f,
                $"'{doors[i].name}' turned {Mathf.DeltaAngle(startAngles[i], doors[i].transform.localEulerAngles.y):0} degrees");
        Robin.Respawn();
        yield return Wait(0.3f);
    }

    IEnumerator CollectAndGoHome()
    {
        foreach (var c in FindObjectsByType<Candy>())
        {
            if (c == null) continue;
            Robin.Teleport(c.transform.position + Vector3.down * 0.4f);
            yield return Wait(0.12f);
        }
        yield return Wait(0.5f);
        Check("Collecting every candy sends you home", Game.Collected == Game.Total && Game.State == RobinGame.Phase.GoHome,
            $"{Game.Collected} / {Game.Total}, phase {Game.State}");
        Robin.Teleport(Game.World.nestCenter + Vector3.up * 0.3f);
        yield return Wait(1f);
        Check("Getting back to the nest finishes the level", Game.State == RobinGame.Phase.Complete, $"phase {Game.State}");
    }

    IEnumerator SaveAndContinue()
    {
        var level = Levels.All[System.Array.FindIndex(Levels.All, l => l.id == "kitchen")];
        Game.StartLevel(level);
        yield return Wait(1f);
        var ids = new List<int>();
        foreach (var c in FindObjectsByType<Candy>())
        {
            if (ids.Count == 3) break;
            ids.Add(c.id);
            Robin.Teleport(c.transform.position + Vector3.down * 0.4f);
            yield return Wait(0.2f);
        }
        Robin.Teleport(new Vector3(-2.5f, 3f, -5.4f)); // a kitchen chair
        yield return Wait(1f);
        Vector3 standing = Robin.transform.position;
        int found = Game.Collected; // the chair has a sweet on it too
        Game.Save(true);
        Check("Saving remembers the level and the sweets found", SaveGame.Place == "kitchen" && SaveGame.Taken.Count == found && found >= 3 && SaveGame.Players == 2,
            $"place {SaveGame.Place}, {SaveGame.Taken.Count} sweets, {SaveGame.Players} players");

        Game.ShowTitle();
        yield return Wait(0.5f);
        Game.Continue();
        yield return Wait(0.6f);
        bool gone = true;
        foreach (var c in FindObjectsByType<Candy>()) if (ids.Contains(c.id)) gone = false;
        Check("Continue puts you back in the level", Game.World.level.id == "kitchen" && Game.State == RobinGame.Phase.Collecting && Game.TwoPlayers,
            $"level {Game.World.level.id}, phase {Game.State}, two players {Game.TwoPlayers}");
        Check("Continue keeps the sweets you found", Game.Collected == found && gone, $"{Game.Collected} counted, found ones gone: {gone}");
        Check("Continue puts the robin where it was", Vector3.Distance(Robin.transform.position, standing) < 1f,
            $"saved at {standing}, back at {Robin.transform.position}");

        Game.OpenPause();
        yield return null;
        Vector3 before = Robin.transform.position;
        RobinInput.Scripted = true;
        RobinInput.ScriptMove[0] = Vector2.up;
        for (int i = 0; i < 20; i++) yield return null;
        RobinInput.ScriptMove[0] = Vector2.zero;
        RobinInput.Scripted = false;
        Check("Pausing freezes the game", Game.Paused && Time.timeScale == 0f && Vector3.Distance(before, Robin.transform.position) < 0.01f,
            $"paused {Game.Paused}, time scale {Time.timeScale}");
        Game.ClosePause();
        yield return null;
        Check("Carrying on unfreezes it", !Game.Paused && Time.timeScale == 1f, $"time scale {Time.timeScale}");
    }

    static IEnumerator Wait(float seconds)
    {
        for (float t = 0; t < seconds; t += Time.deltaTime) yield return null;
    }
}
#endif
