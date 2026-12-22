#if UNITY_EDITOR
using System.Collections;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
#endif

/// <summary>
/// Editor-only test that really runs and jumps round Pirate Cove, as the robin and as the bear, and tries its
/// toys; then checks muting the music and working the pause menu with a pretend gamepad's stick and d-pad.
/// Start it from Robin > Test Pirate Cove and Menus (or by creating Temp/robin_feature.trigger). Results: Logs/feature.txt.
/// The trigger file can name just some parts to run: robin, bear, toys, bubbles, menus, shores ("refresh" only imports changed scripts).
/// </summary>
[InitializeOnLoad]
public class FeatureTest : MonoBehaviour
{
    const string FlagKey = "RobinFeatureTest";
    const string FreshKey = "RobinFeatureTestFresh";
    const string PartsKey = "RobinFeatureTestParts";
    const string TriggerFile = "Temp/robin_feature.trigger";

    static FeatureTest()
    {
        EditorApplication.update += () =>
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || !File.Exists(TriggerFile)) return;
            if (!SessionState.GetBool(FreshKey, false))
            {
                // Bring in any changed scripts first, so the test never runs old code.
                SessionState.SetBool(FreshKey, true);
                AssetDatabase.Refresh();
                return;
            }
            SessionState.SetBool(FreshKey, false);
            string parts = File.ReadAllText(TriggerFile).Trim();
            File.Delete(TriggerFile);
            if (parts == "refresh") return;
            SessionState.SetString(PartsKey, parts);
            Launch();
        };
    }

    [MenuItem("Robin/Test Pirate Cove and Menus", priority = 42)]
    static void Launch()
    {
        SessionState.SetBool(FlagKey, true);
        EditorApplication.isPlaying = true;
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void MaybeStart()
    {
        if (!SessionState.GetBool(FlagKey, false)) return;
        SessionState.SetBool(FlagKey, false);
        Application.runInBackground = true;
        var go = new GameObject("Feature Test");
        DontDestroyOnLoad(go);
        go.AddComponent<FeatureTest>();
    }

    readonly StringBuilder report = new StringBuilder();
    int passed, failed, errors;
    int who; // 0 the robin, 1 the bear
    RobinGame Game => RobinGame.Instance;
    PlayerController P => who == 0 ? Game.World.robin : Game.World.bear;

    void OnEnable() => Application.logMessageReceived += OnLog;
    void OnDisable() => Application.logMessageReceived -= OnLog;
    void OnLog(string m, string stack, LogType type)
    {
        if (type != LogType.Error && type != LogType.Exception && type != LogType.Assert) return;
        errors++;
        report.AppendLine($"ERROR {m.Split('\n')[0]}  {(string.IsNullOrEmpty(stack) ? "" : stack.Split('\n')[0])}");
    }

    void Check(string name, bool ok, string detail)
    {
        if (ok) passed++; else failed++;
        report.AppendLine($"{(ok ? "PASS" : "FAIL")}  {name}: {detail}");
    }

    IEnumerator Start()
    {
        string parts = SessionState.GetString(PartsKey, "");
        SessionState.EraseString(PartsKey);
        bool Part(string name) => parts == "" || parts.Contains(name);
        yield return null;
        var playersSave = SaveGame.Take();
        bool muted = Music.Muted;
        Game.Begin(2);
        yield return Wait(0.3f);
        Game.StartLevel(System.Array.Find(Levels.All, l => l.id == "pirate"));
        yield return Wait(1.5f);

        // Steer by the compass rather than by the camera. The baddies are put away so they can't spoil a jump.
        var compass = new GameObject("Compass").transform;
        Game.World.robin.cameraTransform = compass;
        Game.World.bearView.enabled = false; // it would keep pointing the bear at its own camera
        Game.World.bear.cameraTransform = compass;
        foreach (var b in FindObjectsByType<Patroller>()) b.gameObject.SetActive(false);
        RobinInput.Scripted = true;

        for (who = 0; who < 2; who++)
        {
            if (parts.Contains("shores"))
            {
                if (who == 1) Game.World.robin.Teleport(new Vector3(-22f, 0.1f, -26f));
                report.AppendLine(who == 0 ? "\n== The robin, out of the sea six times ==" : "\n== The bear, out of the sea six times ==");
                for (int n = 0; n < 6; n++) yield return Shores();
            }
            if (!Part(who == 0 ? "robin" : "bear")) continue;
            if (who == 1) Game.World.robin.Teleport(new Vector3(-22f, 0.1f, -26f)); // out of the bear's way
            report.AppendLine(who == 0 ? "\n== Pirate Cove: the robin ==" : "\n== Pirate Cove: the bear ==");
            yield return Climbs();
        }
        who = 0;
        if (Part("toys"))
        {
            report.AppendLine("\n== Pirate Cove: toys ==");
            yield return ToysAndRides();
        }
        if (Part("bubbles"))
        {
            report.AppendLine("\n== Kids' Bedroom: bubbles ==");
            yield return Bubbles();
        }
        RobinInput.Scripted = false;

        if (Part("menus"))
        {
            report.AppendLine("\n== Music and menus ==");
            yield return Menus();
        }

        Music.Muted = muted;
        SaveGame.Restore(playersSave);
        Directory.CreateDirectory("Logs");
        File.WriteAllText("Logs/feature.txt", $"Feature test: {passed} passed, {failed} failed, {errors} error(s)\n{report}");
        yield return Wait(0.5f);
        EditorApplication.isPlaying = false;
    }

    // ---------- running and jumping ----------

    IEnumerator Climbs()
    {
        yield return Go("Beach to the jetty", new Vector3(0f, 0.1f, -12f), S(0f, -9.5f, 0.28f), S(0f, -7.5f, 0.55f));
        yield return Walk("Up the gangplank to the deck", new Vector3(0f, 0.7f, -1f), new Vector2(0f, 5.4f), 3.1f);
        yield return Go("Up the rigging to the nest", new Vector3(-2f, 3.2f, 5f),
            S(-2f, 6.5f, 4.4f), S(-0.5f, 8f, 5.7f), S(-2f, 9.5f, 7f), S(-3.5f, 8f, 8.3f), S(-2f, 5f, 9.6f), S(1f, 8f, 10.9f), S(-1.3f, 8f, 12.8f));
        yield return Go("Steps to the quarterdeck", new Vector3(-2.9f, 3.2f, 10.5f), S(-4.3f, 10.5f, 3.85f), S(-5.4f, 10.5f, 4.6f), S(-7.2f, 10.5f, 5.3f));
        yield return Go("Crate to the forecastle", new Vector3(5f, 3.2f, 10f), S(6.3f, 10f, 3.9f), S(8.2f, 10.2f, 4.7f));
        yield return Go("Onto the bowsprit", new Vector3(13f, 3.3f, 6.8f), S(14.6f, 8f, 3.8f));
        yield return Walk("Along the bowsprit", new Vector3(14.6f, 4f, 8f), new Vector2(20.2f, 8f), 3.8f);
        yield return Go("Up Skull Rock", new Vector3(16.6f, 0.4f, 16f), S(18.4f, 15.2f, 1.5f), S(18.4f, 17.5f, 2.7f), S(18.4f, 19.8f, 3.9f), S(21f, 19.5f, 5.3f));
        yield return Go("Up the stacked crates", new Vector3(-7.3f, 0.1f, -18.8f), S(-9f, -20f, 1.3f), S(-10.4f, -20f, 2.6f), S(-11.8f, -20f, 3.9f));
        yield return Go("Up the sandcastle", new Vector3(15f, 0.1f, -24f), S(15f, -22.2f, 1.2f), S(15f, -21.3f, 2.4f), S(15f, -20f, 3.6f));
        yield return Walk("Out of the sea up the shore", new Vector3(10f, -0.4f, 1f), new Vector2(10f, -9.5f), 0f, 8f);
        yield return Shores();
    }

    IEnumerator Shores()
    {
        // Beside the rowing boat's landing place, not under it.
        yield return Go("Out of the sea onto Skull Island", new Vector3(19.3f, -0.4f, 9.6f), S(19.8f, 13f, 0.3f));
        yield return Go("Out of the sea onto the palm island", new Vector3(-22f, -0.4f, 10f), S(-20f, 13.6f, 0.3f));
        yield return Go("Out of the sea onto the jetty", new Vector3(2.6f, -0.4f, -3f), S(0f, -3f, 0.55f));
    }

    struct Spot { public Vector2 xz; public float top; }
    static Spot S(float x, float z, float top) => new Spot { xz = new Vector2(x, z), top = top };

    IEnumerator Go(string name, Vector3 start, params Spot[] spots)
    {
        Release();
        P.Teleport(start);
        yield return Wait(0.5f);
        int again = 0;
        for (int i = 0; i < spots.Length; i++)
        {
            yield return Hop(spots[i]);
            bool there = At(spots[i], out string where);
            if (!there && P.InWater)
            {
                // Fell just short of the shore: jump again from there, as anybody would.
                again++;
                yield return Hop(spots[i]);
                there = At(spots[i], out where);
            }
            if (there) continue;
            Check(name, false, $"missed jump {i + 1} of {spots.Length}: {where}");
            yield break;
        }
        Check(name, true, $"{spots.Length} jump(s) landed{(again > 0 ? $", {again} of them at the second try from the water" : "")}");
    }

    IEnumerator Walk(string name, Vector3 start, Vector2 to, float top, float timeout = 5f)
    {
        Release();
        P.Teleport(start);
        yield return Wait(0.4f);
        for (float t = 0; t < timeout; t += Time.deltaTime)
        {
            Vector2 d = to - new Vector2(P.transform.position.x, P.transform.position.z);
            if (d.magnitude < 0.3f) break;
            RobinInput.ScriptMove[who] = d.normalized;
            yield return null;
        }
        Release();
        yield return Wait(0.3f);
        bool ok = At(new Spot { xz = to, top = top }, out string where);
        Check(name, ok, ok ? "walked there" : where);
    }

    bool At(Spot s, out string where)
    {
        Vector3 p = P.transform.position;
        where = $"ended at ({p.x:0.0}, {p.y:0.00}, {p.z:0.0}), wanted top {s.top:0.00} at ({s.xz.x}, {s.xz.y})";
        return P.IsGrounded && Mathf.Abs(p.y - s.top) < 0.2f && Vector2.Distance(new Vector2(p.x, p.z), s.xz) < 1.2f;
    }

    /// <summary>Jump and steer to a spot; the robin flaps too if the jump alone falls short.</summary>
    IEnumerator Hop(Spot s, float timeout = 4f)
    {
        RobinInput.ScriptPressJump(who);
        bool flapped = who == 1, left = false;
        float lastY = P.transform.position.y;
        for (float t = 0; t < timeout; t += Time.deltaTime)
        {
            Vector3 p = P.transform.position;
            Vector2 to = s.xz - new Vector2(p.x, p.z);
            RobinInput.ScriptMove[who] = to.normalized * Mathf.Clamp01(to.magnitude / 1.2f);
            bool falling = p.y < lastY - 0.001f;
            lastY = p.y;
            if (!P.IsGrounded) left = true;
            if (!flapped && falling && p.y < s.top + 0.5f && (to.magnitude > 0.5f || p.y < s.top))
            {
                RobinInput.ScriptPressJump(who);
                flapped = true;
            }
            if (left && P.IsGrounded && t > 0.15f) break;
            yield return null;
        }
        // Settle: walk to the middle, and give a landing that's still sliding or bouncing time to finish.
        for (float t = 0; t < 0.5f; t += Time.deltaTime)
        {
            Vector2 to = s.xz - new Vector2(P.transform.position.x, P.transform.position.z);
            RobinInput.ScriptMove[who] = to.magnitude > 0.2f ? to.normalized * Mathf.Clamp01(to.magnitude / 1.2f) * 0.6f : Vector2.zero;
            yield return null;
        }
        Release();
        yield return Wait(0.1f);
        yield return Until(() => P.IsGrounded, 1f);
    }

    // ---------- toys ----------

    IEnumerator Peak(System.Action<float> done, float seconds)
    {
        float top = -100f;
        for (float t = 0; t < seconds; t += Time.deltaTime) { top = Mathf.Max(top, P.transform.position.y); yield return null; }
        done(top);
    }

    static bool CandyNear(Vector3 at)
    {
        foreach (var c in FindObjectsByType<Candy>()) if (Vector3.Distance(c.transform.position, at) < 1f) return true;
        return false;
    }

    IEnumerator ToysAndRides()
    {
        float top = 0f;
        foreach (var (name, drum, candy) in new[] { ("Palm island drum reaches its golden sweet", new Vector3(-22f, 2.2f, 15.4f), new Vector3(-22f, 6.7f, 15.4f)), ("Beach drum reaches its sweet", new Vector3(8f, 1.9f, -15f), new Vector3(8f, 4.6f, -15f)) })
        {
            bool there = CandyNear(candy);
            P.Teleport(drum);
            yield return Peak(v => top = v, 2f);
            Check(name, there && !CandyNear(candy), $"bounced to {top:0.0} m, sweet was there {there}, still there {CandyNear(candy)}");
        }

        // Turn the wheel, then stand on the whale.
        P.Teleport(new Vector3(-7.4f, 5.4f, 8f));
        yield return Wait(0.6f);
        bool jetOn = FindFirstObjectByType<WaterJet>().On;
        Vector3 spout = new Vector3(-9f, 8.7f, -1f);
        bool golden = CandyNear(spout);
        P.Teleport(new Vector3(-9f, 1.1f, -1f));
        yield return Peak(v => top = v, 2.5f);
        Check("The wheel makes the whale blow", jetOn, $"jet on {jetOn}");
        Check("The spout carries you to the golden sweet", golden && !CandyNear(spout), $"rose to {top:0.0} m, sweet was there {golden}, still there {CandyNear(spout)}");
        yield return Wait(15f);
        P.Teleport(new Vector3(-9f, 1.1f, -1f));
        yield return Wait(1f);
        Check("You can stand on the whale", P.IsGrounded && P.transform.position.y > 0.5f, $"at {P.transform.position}, grounded {P.IsGrounded}");

        // Cargo lift.
        var lift = GameObject.Find("Cargo Lift");
        yield return Until(() => lift.transform.position.y < 3.5f, 9f);
        P.Teleport(lift.transform.position + Vector3.up * 0.3f);
        yield return Until(() => lift.transform.position.y > 8.3f, 9f);
        Check("The cargo lift carries you up", P.transform.position.y > 8.2f, $"robin at {P.transform.position.y:0.0} m, lift at {lift.transform.position.y:0.0} m");

        // Rowing boat to Skull Island.
        var boat = GameObject.Find("Rowing Boat");
        yield return Until(() => boat.transform.position.z < -4.3f, 15f);
        P.Teleport(new Vector3(22f, 0.1f, -8.6f));
        yield return Wait(0.2f);
        yield return Hop(new Spot { xz = new Vector2(22f, boat.transform.position.z), top = 0.15f });
        bool aboard = P.IsGrounded && Mathf.Abs(P.transform.position.y - 0.15f) < 0.15f;
        yield return Until(() => boat.transform.position.z > 9.4f, 15f);
        bool rode = P.transform.position.z > 8.2f && P.transform.position.y > 0f;
        yield return Hop(S(22f, 13f, 0.3f));
        bool ashore = At(S(22f, 13f, 0.3f), out string where);
        Check("The rowing boat takes you to Skull Island", aboard && rode && ashore, $"aboard {aboard}, rode across {rode}, stepped ashore {ashore}, {where}");

        // Both chests open; the buried one comes up first.
        foreach (var chest in FindObjectsByType<TreasureChest>())
        {
            Vector3 spot = chest.transform.position + chest.transform.forward * (chest.transform.position.z < 0f ? 1.9f : 1f);
            P.Teleport(spot + Vector3.up * 0.2f);
            yield return Wait(2.5f);
            var lid = chest.transform.Find("Chest/Lid");
            float angle = Quaternion.Angle(Quaternion.identity, lid.localRotation);
            float y = chest.transform.Find("Chest").localPosition.y;
            Check("Treasure chest opens", angle > 90f && Mathf.Abs(y) < 0.05f, $"chest at {chest.transform.position}: lid {angle:0} degrees, height {y:0.00}");
        }
    }

    /// <summary>Drops the robin on a dozen bubbles, noting what was around any that didn't bounce it.</summary>
    IEnumerator Bubbles()
    {
        Release();
        Game.StartLevel(System.Array.Find(Levels.All, l => l.id == "kidsroom"));
        yield return Wait(4f);
        foreach (var b in FindObjectsByType<Patroller>()) b.gameObject.SetActive(false);
        int tries = 0, bounced = 0;
        for (; tries < 12; tries++)
        {
            Bubble bubble = null;
            yield return Until(() => (bubble = System.Array.Find(FindObjectsByType<Bubble>(), b => b.TimeLeft > 1f)) != null, 5f);
            if (bubble == null) break;
            Vector3 centre = bubble.transform.position, at = centre + Vector3.up * 0.4f;
            float size = bubble.transform.localScale.y, left = bubble.TimeLeft;
            var near = new StringBuilder();
            foreach (var c in Physics.OverlapSphere(at + Vector3.up * 0.4f, 0.8f, ~0, QueryTriggerInteraction.Ignore))
                if (c.GetComponent<PlayerController>() == null) near.Append(c.name).Append(", ");
            P.Teleport(at);
            float top = at.y;
            for (float t = 0; t < 0.6f; t += Time.deltaTime) { top = Mathf.Max(top, P.transform.position.y); yield return null; }
            if (top > at.y + 0.8f) bounced++;
            else report.AppendLine($"  bubble at {centre}, {size:0.00} m across, {left:0.0} s left: rose {top - at.y:0.0} m, popped {bubble == null}, robin now at {P.transform.position}, solid things close by: {near}");
        }
        Check("Bubbles bounce you", tries == 12 && bounced == tries, $"{bounced} of {tries} bounced");
    }

    // ---------- music and menus ----------

    IEnumerator Menus()
    {
        var source = Game.GetComponent<AudioSource>();
        AudioSource music = null;
        foreach (var a in Game.GetComponents<AudioSource>()) if (a.loop) music = a;
        Music.Muted = false;
        Game.ToggleMusic();
        yield return null;
        Check("Muting silences the music", Music.Muted && (music == null || music.mute), $"muted {Music.Muted}, music source {(music == null ? "not playing" : music.mute ? "muted" : "still audible")}");
        Game.ToggleMusic();
        yield return null;
        Check("Unmuting brings it back", !Music.Muted && (music == null || !music.mute), $"muted {Music.Muted}");

#if ENABLE_INPUT_SYSTEM
        var settings = InputSystem.settings;
        var oldBackground = settings.backgroundBehavior;
        var oldEditor = settings.editorInputBehaviorInPlayMode;
        settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
        settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
        var pad = InputSystem.AddDevice<Gamepad>("Test Pad");
        yield return null;

        Game.OpenPause();
        yield return null;
        var row = typeof(RobinGame).GetField("pauseRow", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
        if (row == null) Check("Pause menu row", false, "couldn't find the menu's selected row");
        else
        {
            int Row() => (int)row.GetValue(Game);
            foreach (var (name, state) in new[] { ("Left stick down", new GamepadState { leftStick = Vector2.down }), ("D-pad down", new GamepadState().WithButton(GamepadButton.DpadDown)) })
            {
                int before = Row();
                InputSystem.QueueStateEvent(pad, state);
                yield return Real(0.2f);
                int after = Row();
                InputSystem.QueueStateEvent(pad, new GamepadState());
                yield return Real(0.2f);
                Check(name + " moves one row", after == before + 1 && Row() == after, $"row {before} to {after}, {Row()} after letting go");
            }
            int start = Row();
            InputSystem.QueueStateEvent(pad, new GamepadState { leftStick = Vector2.up });
            yield return Real(0.2f);
            int up = Row();
            InputSystem.QueueStateEvent(pad, new GamepadState());
            yield return Real(0.2f);
            Check("Left stick up moves back", up == start - 1, $"row {start} to {up}");
            int held = Row();
            InputSystem.QueueStateEvent(pad, new GamepadState { leftStick = Vector2.down });
            yield return Real(0.75f);
            int far = Row();
            InputSystem.QueueStateEvent(pad, new GamepadState());
            yield return Real(0.1f);
            Check("Holding the stick keeps moving", far >= held + 2 || far < held, $"row {held} to {far} in 0.75 s");
        }
        Game.ClosePause();
        InputSystem.RemoveDevice(pad);
        settings.backgroundBehavior = oldBackground;
        settings.editorInputBehaviorInPlayMode = oldEditor;
#endif
        yield return null;
    }

    // ---------- helpers ----------

    void Release()
    {
        for (int i = 0; i < 2; i++) { RobinInput.ScriptMove[i] = Vector2.zero; RobinInput.ScriptJumpHeld[i] = false; }
    }

    static IEnumerator Wait(float seconds) { for (float t = 0; t < seconds; t += Time.deltaTime) yield return null; }
    static IEnumerator Real(float seconds) { for (float t = 0; t < seconds; t += Time.unscaledDeltaTime) yield return null; }
    static IEnumerator Until(System.Func<bool> done, float timeout) { for (float t = 0; t < timeout && !done(); t += Time.deltaTime) yield return null; }
}
#endif
