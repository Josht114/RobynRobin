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
/// The trigger file can name just some parts to run: robin, bear, toys, bubbles, menus, shores, circus ("refresh" only imports changed scripts).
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
        if (Part("circus"))
        {
            RobinInput.Scripted = true;
            for (who = 0; who < 2; who++)
            {
                report.AppendLine(who == 0 ? "\n== The Circus: the robin ==" : "\n== The Circus: the bear ==");
                yield return Circus();
            }
            who = 0;
        }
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

    // ---------- the circus ----------

    /// <summary>Start a level and steer by the compass rather than by the camera.</summary>
    IEnumerator Enter(string id)
    {
        Release();
        Game.StartLevel(System.Array.Find(Levels.All, l => l.id == id));
        yield return Wait(1.5f);
        var compass = new GameObject("Compass").transform;
        Game.World.robin.cameraTransform = compass;
        Game.World.bearView.enabled = false;
        Game.World.bear.cameraTransform = compass;
    }

    IEnumerator Circus()
    {
        yield return Enter("circus");
        PathsAreClear();
        foreach (var b in FindObjectsByType<Patroller>()) b.gameObject.SetActive(false);
        if (who == 1) Game.World.robin.Teleport(new Vector3(-6f, 0.1f, -21.5f)); // out of the bear's way

        yield return Go("Up the mast to the high wire", new Vector3(-12f, 0.1f, 17.8f),
            S(-12f, 15.5f, 1.3f), S(-13.5f, 14f, 2.6f), S(-12f, 12.5f, 3.9f), S(-10.5f, 14f, 5.2f), S(-12f, 15.5f, 6.5f), S(-13.5f, 14f, 7.8f), S(-12f, 12.5f, 9.1f), S(-9.8f, 13.2f, 10.4f));
        yield return Walk("Along the high wire", new Vector3(-8.6f, 10.6f, 14f), new Vector2(7f, 14f), 10.4f);
        Vector3 nest = Game.World.nestCenter;
        P.Teleport(new Vector3(6.6f, 10.6f, 14f));
        yield return Wait(0.3f);
        yield return Hop(new Spot { xz = new Vector2(nest.x, nest.z), top = nest.y });
        Vector3 at = P.transform.position;
        Check("Off the wire into the nest", P.IsGrounded && Vector3.Distance(at, nest) < 1.4f, $"at {at}, nest at {nest}");

        // Fall off the wire on to the net, and jump on to it from the floor.
        float top = 0f;
        P.Teleport(new Vector3(3f, 10.4f, 15.2f));
        yield return Until(() => P.transform.position.y < 2.4f, 4f);
        yield return Steer(new Vector2(3f, 14f), 2f, v => top = v);
        Check("The safety net bounces you back up to its sweet", top > 5f && !CandyNear(new Vector3(3f, 5.4f, 14f)), $"bounced to {top:0.0} m, sweet still there {CandyNear(new Vector3(3f, 5.4f, 14f))}");
        P.Teleport(new Vector3(-3f, 0.1f, 9.6f));
        yield return Wait(0.4f);
        RobinInput.ScriptPressJump(who);
        yield return Steer(new Vector2(-3f, 13.6f), 2.5f, v => top = v);
        Check("On to the net from the floor", top > 5f, $"got up to {top:0.0} m");

        yield return Go("Up the ringmaster's podium", new Vector3(0f, 0.1f, 4.6f), S(0f, 2f, 1.2f), S(0f, 1.25f, 2.4f), S(0f, 0.2f, 3.6f));
        yield return Go("Up the audience stands", new Vector3(0f, 0.1f, 17.4f), S(0f, 19.1f, 0.8f), S(0f, 20.6f, 1.6f), S(0f, 22f, 2.4f));
        yield return Go("Crate to the popcorn cart's roof", new Vector3(4f, 0.1f, -20f), S(5.9f, -21.4f, 1.4f), S(8f, -21f, 2.9f));

        yield return Elephant();
        yield return CarouselRide();
        yield return TrapezeRide();

        // The human cannonball.
        var cannon = FindFirstObjectByType<Cannon>();
        P.Teleport(cannon.transform.position + Vector3.down * 0.5f);
        yield return Wait(cannon.flightTime + 1.6f);
        Vector3 star = new Vector3(-17f, 5.9f, -10f);
        Check("The cannon fires you to the star podium's golden sweet", P.IsGrounded && P.transform.position.y > 4.8f && !CandyNear(star), $"landed at {P.transform.position}, sweet still there {CandyNear(star)}");

        // The high striker.
        var puck = FindFirstObjectByType<HighStriker>();
        P.Teleport(new Vector3(-9f, 0.6f, -17.3f));
        float high = 0f;
        for (float t = 0; t < 1.5f; t += Time.deltaTime) { high = Mathf.Max(high, puck.transform.position.y); yield return null; }
        Check("The high striker rings its bell", high > 7.4f, $"puck went up to {high:0.0} m");
    }

    /// <summary>Touch the peanuts, then really run round, climb the elephant and ride the fountain before it stops.</summary>
    IEnumerator Elephant()
    {
        Vector3 low = new Vector3(-13.9f, 7.5f, 2f), golden = new Vector3(-13.9f, 11.4f, 2f);
        yield return Walk("Run into the peanuts", new Vector3(-10.5f, 0.1f, -2.4f), new Vector2(-12.6f, -2.6f), 0f, 2f);
        var jet = FindFirstObjectByType<WaterJet>();
        bool on = jet.On;
        float began = Time.time;
        for (float t = 0; t < 3f; t += Time.deltaTime)
        {
            Vector2 d = new Vector2(-19.2f, -4f) - new Vector2(P.transform.position.x, P.transform.position.z);
            if (d.magnitude < 0.3f) break;
            RobinInput.ScriptMove[who] = d.normalized;
            yield return null;
        }
        Release();
        bool climbed = true;
        string where = "";
        foreach (var s in new[] { S(-19.2f, -1.4f, 1.4f), S(-16.7f, -1.2f, 2.8f), S(-17f, 2f, 4.25f) })
        {
            yield return Hop(s);
            if (At(s, out where)) continue;
            climbed = false;
            break;
        }
        Check("Up the tubs on to the elephant", climbed, climbed ? "3 jumps landed" : where);
        RobinInput.ScriptPressJump(who);
        float top = 0f;
        yield return Steer(new Vector2(-13.9f, 2f), 4f, v => top = v);
        Check("The peanuts start the elephant's fountain", on, $"on {on}, still on {Time.time - began:0.0} s later: {jet.On}");
        Check("The fountain carries you to both its sweets", !CandyNear(low) && !CandyNear(golden), $"rose to {top:0.0} m; low one left {CandyNear(low)}, golden left {CandyNear(golden)}");
        yield return Until(() => !jet.On, 17f);
        yield return Wait(1.5f);
        yield return Go("Along the elephant's back to its head", new Vector3(-17f, 4.4f, 2f), S(-14.4f, 2f, 4.4f));
    }

    IEnumerator CarouselRide()
    {
        Vector3 centre = new Vector3(13f, 0f, -15f);
        Transform horse = null;
        foreach (var m in FindObjectsByType<MovingPlatform>()) if (m.orbitRadius > 0f) { horse = m.transform; break; }
        int before = FindObjectsByType<Candy>().Length;

        // From the edge of the base, up on to the horse as it comes by.
        Vector3 Out() { var o = horse.position - centre; o.y = 0f; return o.normalized; }
        P.Teleport(centre + Quaternion.Euler(0f, 12f, 0f) * Out() * 3.95f + Vector3.up * 0.5f);
        yield return Wait(0.3f);
        yield return HopTo(() => new Vector2(horse.position.x, horse.position.z), () => horse.position.y + 0.35f);
        bool On() => P.IsGrounded && Vector2.Distance(new Vector2(P.transform.position.x, P.transform.position.z), new Vector2(horse.position.x, horse.position.z)) < 0.9f && P.transform.position.y > 1.4f;
        bool mounted = On();
        Check("Hop on to a carousel horse", mounted, $"at {P.transform.position}, horse at {horse.position}");
        P.Teleport(horse.position + Vector3.up * 0.6f);
        yield return Wait(17f);
        int got = before - FindObjectsByType<Candy>().Length;
        Check("One lap on the horse collects the carousel's sweets", On() && got >= 3, $"still riding {On()}, {got} sweets, at {P.transform.position}, horse at {horse.position}");

        yield return BounceTo("Trampoline to the carousel roof", new Vector3(7f, 1f, -15.5f), () => new Vector2(10f, -15.2f), () => 5f);
        yield return Walk("Across the carousel roof to its golden sweet", new Vector3(10f, 5.2f, -15f), new Vector2(13f, -15f), 5f);
        Check("The roof's golden sweet is collected", !CandyNear(centre + Vector3.up * 5.9f), $"still there {CandyNear(centre + Vector3.up * 5.9f)}");
    }

    IEnumerator TrapezeRide()
    {
        var bar = GameObject.Find("Trapeze").transform;
        yield return Until(() => Mathf.Abs(bar.position.z + 5f) < 0.6f, 11f);
        yield return Until(() => bar.position.z > -4f, 6f);
        yield return BounceTo("Trampoline to the trapeze", new Vector3(14f, 1f, -2f), () => new Vector2(bar.position.x, bar.position.z), () => bar.position.y + 0.125f);
        Vector3 bounce = new Vector3(14f, 4.2f, -2f), middle = new Vector3(17f, 4.35f, -1f), golden = new Vector3(17f, 5.7f, 7.2f);
        P.Teleport(bar.position + Vector3.up * 0.4f);
        yield return Until(() => bar.position.z < -5.7f, 11f);
        yield return Until(() => bar.position.z > 3.6f, 11f);
        bool rode = P.IsGrounded && P.transform.position.y > 3.4f && Mathf.Abs(P.transform.position.z - bar.position.z) < 1f;
        yield return Hop(S(17f, 7f, 4.8f));
        bool landed = At(S(17f, 7f, 4.8f), out string where);
        Check("The trapeze swings you to the acrobats' stand", rode && landed, $"rode {rode}, landed {landed}: {where}");
        Check("Trampoline, trapeze and stand sweets are collected", !CandyNear(bounce) && !CandyNear(middle) && !CandyNear(golden), $"left: trampoline {CandyNear(bounce)}, trapeze {CandyNear(middle)}, golden {CandyNear(golden)}");
    }

    /// <summary>Baddies and rides shouldn't pass through anything solid (props are scattered round the tent).</summary>
    void PathsAreClear()
    {
        string Block(Collider[] hits, Transform self)
        {
            foreach (var h in hits)
                if (h.GetComponentInParent<PlayerController>() == null && !h.transform.IsChildOf(self)) return h.name;
            return null;
        }
        foreach (var b in FindObjectsByType<Patroller>())
        {
            var c = b.GetComponent<CapsuleCollider>();
            string hit = null;
            for (int i = 0; i <= 40 && hit == null; i++)
            {
                Vector3 p = Vector3.Lerp(b.pointA, b.pointB, i / 40f);
                hit = Block(Physics.OverlapCapsule(p + Vector3.up * (c.radius + 0.1f), p + Vector3.up * Mathf.Max(c.radius + 0.1f, c.height - c.radius), c.radius, ~0, QueryTriggerInteraction.Ignore), b.transform);
            }
            Check(b.name + " has a clear path", hit == null, hit == null ? "clear" : "goes through " + hit);
        }
        var bar = GameObject.Find("Trapeze").transform;
        string inWay = null;
        for (int i = 0; i <= 40 && inWay == null; i++)
            inWay = Block(Physics.OverlapBox(new Vector3(17f, 4.4f, Mathf.Lerp(-6f, 4f, i / 40f)), new Vector3(1f, 0.7f, 0.6f), Quaternion.identity, ~0, QueryTriggerInteraction.Ignore), bar);
        Check("The trapeze has a clear path", inWay == null, inWay == null ? "clear" : "goes through " + inWay);
    }

    /// <summary>Drift towards a spot for a while, noting the highest point.</summary>
    IEnumerator Steer(Vector2 xz, float seconds, System.Action<float> peak)
    {
        float top = -100f;
        for (float t = 0; t < seconds; t += Time.deltaTime)
        {
            Vector3 p = P.transform.position;
            top = Mathf.Max(top, p.y);
            Vector2 to = xz - new Vector2(p.x, p.z);
            RobinInput.ScriptMove[who] = to.normalized * Mathf.Clamp01(to.magnitude / 1.2f);
            yield return null;
        }
        Release();
        peak(top);
    }

    /// <summary>Drop on to a trampoline, and once higher than the target steer across and land on it.</summary>
    IEnumerator BounceTo(string name, Vector3 pad, System.Func<Vector2> xz, System.Func<float> top)
    {
        Release();
        P.Teleport(pad);
        float peak = 0f;
        bool over = false;
        for (float t = 0; t < 4f; t += Time.deltaTime)
        {
            Vector3 p = P.transform.position;
            peak = Mathf.Max(peak, p.y);
            if (p.y > top() + 0.1f) over = true;
            Vector2 to = xz() - new Vector2(p.x, p.z);
            RobinInput.ScriptMove[who] = over ? to.normalized * Mathf.Clamp01(to.magnitude / 1.2f) : Vector2.zero;
            if (over && P.IsGrounded) break;
            yield return null;
        }
        for (float t = 0; t < 0.4f; t += Time.deltaTime)
        {
            Vector2 to = xz() - new Vector2(P.transform.position.x, P.transform.position.z);
            RobinInput.ScriptMove[who] = to.magnitude > 0.2f ? to.normalized * 0.4f : Vector2.zero;
            yield return null;
        }
        Release();
        bool ok = At(new Spot { xz = xz(), top = top() }, out string where);
        Check(name, ok, $"bounced to {peak:0.0} m, {where}");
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
    IEnumerator Hop(Spot s, float timeout = 4f) => HopTo(() => s.xz, () => s.top, timeout);

    /// <summary>The same, on to something that may be moving.</summary>
    IEnumerator HopTo(System.Func<Vector2> xz, System.Func<float> height, float timeout = 4f)
    {
        RobinInput.ScriptPressJump(who);
        bool flapped = who == 1, left = false;
        float lastY = P.transform.position.y;
        for (float t = 0; t < timeout; t += Time.deltaTime)
        {
            Vector3 p = P.transform.position;
            float top = height();
            Vector2 to = xz() - new Vector2(p.x, p.z);
            RobinInput.ScriptMove[who] = to.normalized * Mathf.Clamp01(to.magnitude / 1.2f);
            bool falling = p.y < lastY - 0.001f;
            lastY = p.y;
            if (!P.IsGrounded) left = true;
            if (!flapped && falling && p.y < top + 0.5f && (to.magnitude > 0.5f || p.y < top))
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
            Vector2 to = xz() - new Vector2(P.transform.position.x, P.transform.position.z);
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
