#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

/// <summary>
/// Editor-only automatic play-test: drives the robin with scripted input through every route in the garden,
/// the way a player would (run, jump, flap, glide, ride platforms, bounce), and reports what worked.
/// Start it from the menu: Robin > Run Automatic Play-Test. Results go to the Console and Logs/autoplay.txt.
/// </summary>
public class AutoPlayTest : MonoBehaviour
{
    const string FlagKey = "RobinAutoPlayTest";

    [MenuItem("Robin/Run Automatic Play-Test", priority = 40)]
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
        new GameObject("Auto Play-Test").AddComponent<AutoPlayTest>();
    }

    PlayerController robin;
    readonly StringBuilder report = new StringBuilder();
    int passed, failed;

    IEnumerator Start()
    {
        yield return null;
        var playersSave = SaveGame.Take(); // put the player's own progress back afterwards
        RobinGame.Instance.Begin(1);
        RobinGame.Instance.StartLevel(Levels.All[0]); // the garden
        yield return null;
        yield return null;
        robin = RobinGame.Instance.World.robin;
        robin.cameraTransform = null; // input becomes world-space: x = east, y = north
        RobinInput.Scripted = true;
        Release();

        yield return JumpHeights();
        yield return Route("Bird bath", new Vector3(0f, 0.1f, -6.5f), Step(0f, -4f, 1.3f));
        yield return Route("Flower beds", new Vector3(6f, 0.1f, -13.5f), Step(6f, -16f, 0.5f));
        yield return Route("Low hedge", new Vector3(20f, 0.1f, -13.5f), Step(20f, -16f, 1.2f));
        yield return Route("Crates", new Vector3(-18.5f, 0.1f, -16.5f), Step(-20.6f, -17.4f, 1.2f), Step(-22f, -18f, 2.4f));
        yield return Route("Pond lily pads and rock", new Vector3(-8.5f, 0.1f, -3.5f),
            Step(-10f, -2f, 0.25f), Step(-12.5f, 0.5f, 0.25f), Step(-14f, 3f, 0.8f), Step(-17f, 1.5f, 0.25f));
        yield return Route("Flower pots up to the shed roof", new Vector3(4.2f, 0.1f, 5.2f),
            Step(6f, 4f, 0.8f), Step(7.6f, 3f, 1.6f), Step(9.3f, 3.6f, 2.5f), Step(11.6f, 6f, 3.3f), Step(14f, 7.8f, 3.3f), Step(16.6f, 10.3f, 3.3f));
        yield return PlankAndOak();
        yield return MushroomToHedge();
        yield return MushroomSkyCandy();
        yield return LiftToTrellis();
        yield return CollectEverythingLeft();

        RobinInput.Scripted = false;
        string text = $"Automatic play-test: {passed} passed, {failed} failed\n{report}";
        Debug.Log(text);
        Directory.CreateDirectory("Logs");
        File.WriteAllText("Logs/autoplay.txt", text);
        SaveGame.Restore(playersSave);
        yield return new WaitForSeconds(2f);
        EditorApplication.isPlaying = false;
    }

    // ---------- checks ----------

    void Check(string name, bool ok, string detail)
    {
        if (ok) passed++; else failed++;
        report.AppendLine($"{(ok ? "PASS" : "FAIL")}  {name}: {detail}");
    }

    IEnumerator JumpHeights()
    {
        robin.Teleport(new Vector3(0f, 0.1f, -22f));
        yield return Wait(0.5f);
        float ground = robin.transform.position.y;

        float top = ground;
        RobinInput.ScriptPressJump(0);
        for (float t = 0; t < 1.5f; t += Time.deltaTime) { top = Mathf.Max(top, robin.transform.position.y); yield return null; }
        Release();
        Check("Jump height", top - ground > 1.4f && top - ground < 2.0f, $"rose {top - ground:0.00} m (expect ~1.7)");
        yield return Wait(0.5f);

        top = ground;
        RobinInput.ScriptPressJump(0);
        yield return Wait(0.35f);
        RobinInput.ScriptPressJump(0);
        for (float t = 0; t < 1.5f; t += Time.deltaTime) { top = Mathf.Max(top, robin.transform.position.y); yield return null; }
        Check("Jump + flap height", top - ground > 2.6f, $"rose {top - ground:0.00} m (expect ~3)");

        // Gliding: hold jump while falling, compare fall time with a plain jump.
        yield return Wait(0.3f);
        Release();
        yield return Wait(0.6f);
        float t0 = Time.time;
        RobinInput.ScriptPressJump(0);
        yield return Wait(0.1f);
        yield return WaitGrounded(4f);
        float glideAir = Time.time - t0;
        Release();
        yield return Wait(0.4f);
        t0 = Time.time;
        RobinInput.ScriptPressJump(0);
        yield return Wait(0.05f);
        RobinInput.ScriptJumpHeld[0] = false;
        yield return Wait(0.1f);
        yield return WaitGrounded(4f);
        float plainAir = Time.time - t0;
        Check("Gliding slows the fall", glideAir > plainAir + 0.2f, $"air time holding jump {glideAir:0.00}s vs tapping {plainAir:0.00}s");
        Release();
    }

    struct StepTarget { public Vector2 xz; public float top; }
    static StepTarget Step(float x, float z, float top) => new StepTarget { xz = new Vector2(x, z), top = top };

    IEnumerator Route(string name, Vector3 start, params StepTarget[] steps)
    {
        robin.Teleport(start);
        Release();
        yield return Wait(0.4f);
        int before = Collected();
        for (int i = 0; i < steps.Length; i++)
        {
            yield return Hop(steps[i].xz, steps[i].top, true);
            if (!OnTarget(steps[i], out string where))
            {
                Check(name, false, $"missed step {i + 1} of {steps.Length}: {where}");
                yield break;
            }
        }
        Check(name, true, $"{steps.Length} jump(s) landed, candy picked up: {Collected() - before}");
    }

    bool OnTarget(StepTarget s, out string where)
    {
        Vector3 p = robin.transform.position;
        float dist = Vector2.Distance(new Vector2(p.x, p.z), s.xz);
        where = $"ended at ({p.x:0.0}, {p.y:0.00}, {p.z:0.0}), wanted top {s.top:0.00} at ({s.xz.x}, {s.xz.y})";
        return robin.IsGrounded && Mathf.Abs(p.y - s.top) < 0.2f && dist < 1.4f;
    }

    /// <summary>Jump (optionally) and steer towards a spot, flapping if the jump alone falls short, like a player would.</summary>
    IEnumerator Hop(Vector2 target, float top, bool jump, float timeout = 4f)
    {
        if (jump) RobinInput.ScriptPressJump(0);
        bool flapped = false, leftGround = !jump;
        float lastY = robin.transform.position.y;
        for (float t = 0; t < timeout; t += Time.deltaTime)
        {
            Vector3 p = robin.transform.position;
            Vector2 to = target - new Vector2(p.x, p.z);
            RobinInput.ScriptMove[0] = to.normalized * Mathf.Clamp01(to.magnitude / 1.2f);
            bool falling = p.y < lastY - 0.001f;
            lastY = p.y;
            if (!robin.IsGrounded) leftGround = true;
            if (!flapped && falling && p.y < top + 0.5f && (to.magnitude > 0.5f || p.y < top))
            {
                RobinInput.ScriptPressJump(0);
                flapped = true;
            }
            if (leftGround && robin.IsGrounded && t > 0.15f) break;
            yield return null;
        }
        // Settle on the spot.
        for (float t = 0; t < 0.4f && robin.IsGrounded; t += Time.deltaTime)
        {
            Vector3 p = robin.transform.position;
            Vector2 to = target - new Vector2(p.x, p.z);
            RobinInput.ScriptMove[0] = to.magnitude > 0.2f ? to.normalized * Mathf.Clamp01(to.magnitude / 1.2f) * 0.6f : Vector2.zero;
            yield return null;
        }
        Release();
    }

    IEnumerator PlankAndOak()
    {
        var plank = GameObject.Find("Moving Plank").GetComponent<MovingPlatform>();
        // Wait on the roof edge for the plank to come close, then step on.
        robin.Teleport(new Vector3(14f, 3.4f, 10.4f));
        yield return Wait(0.3f);
        for (float t = 0; t < 8f && plank.transform.position.z > 12.8f; t += Time.deltaTime) yield return null;
        yield return Hop(new Vector2(14f, plank.transform.position.z + 0.3f), 3.35f, true);
        bool onPlank = robin.IsGrounded && Mathf.Abs(robin.transform.position.y - 3.35f) < 0.2f;
        Check("Step from the roof onto the moving plank", onPlank, $"robin at {robin.transform.position}");
        if (!onPlank) yield break;

        // Ride it to the far end; the robin should be carried along.
        for (float t = 0; t < 8f && plank.transform.position.z < 18.3f; t += Time.deltaTime) yield return null;
        Vector3 rp = robin.transform.position, pp = plank.transform.position;
        Check("Moving plank carries the robin", Mathf.Abs(rp.z - pp.z) < 1.1f && Mathf.Abs(rp.y - 3.35f) < 0.2f,
            $"robin z {rp.z:0.0} vs plank z {pp.z:0.0}, robin y {rp.y:0.00}");

        yield return Route2("Oak branches up to the nest",
            Step(14f, 20.2f, 3.75f), Step(16f, 22f, 5.1f), Step(14f, 24f, 6.45f), Step(12f, 22f, 7.8f), Step(14f, 20f, 9.15f), Step(16.4f, 21f, 10.5f));
    }

    // Like Route, but carries on from where the robin already is.
    IEnumerator Route2(string name, params StepTarget[] steps)
    {
        int before = Collected();
        for (int i = 0; i < steps.Length; i++)
        {
            yield return Hop(steps[i].xz, steps[i].top, true);
            if (!OnTarget(steps[i], out string where))
            {
                Check(name, false, $"missed step {i + 1} of {steps.Length}: {where}");
                yield break;
            }
        }
        Check(name, true, $"{steps.Length} jump(s) landed, candy picked up: {Collected() - before}");
    }

    IEnumerator MushroomToHedge()
    {
        robin.Teleport(new Vector3(-13f, 0.1f, 12.6f));
        yield return Wait(0.4f);
        int before = Collected();
        float top = 0f;
        yield return Hop(new Vector2(-13f, 15f), 1.1f, true);
        // Bounced: steer onto the hedge.
        yield return Hop(new Vector2(-13f, 18f), 4f, false);
        top = robin.transform.position.y;
        bool ok = OnTarget(Step(-13f, 18f, 4f), out string where);
        if (ok)
        {
            yield return Hop(new Vector2(-18f, 18f), 4f, true);
            yield return Hop(new Vector2(-8f, 18f), 4f, true);
            yield return Hop(new Vector2(-8f, 18f), 4f, true);
        }
        Check("Mushroom bounce onto the tall hedge", ok, ok ? $"walked the hedge top, candy picked up: {Collected() - before}" : where);
    }

    IEnumerator MushroomSkyCandy()
    {
        robin.Teleport(new Vector3(6f, 0.1f, -12.6f));
        yield return Wait(0.4f);
        int before = Collected();
        float top = 0f;
        yield return Hop(new Vector2(6f, -10f), 1.1f, true, 0.8f);
        for (float t = 0; t < 3f; t += Time.deltaTime) { top = Mathf.Max(top, robin.transform.position.y); yield return null; }
        Check("Mushroom launches up to the sky candy", Collected() > before, $"peak height {top:0.0} m, candy picked up: {Collected() - before}");
    }

    IEnumerator LiftToTrellis()
    {
        var lift = GameObject.Find("Leaf Lift").GetComponent<MovingPlatform>();
        robin.Teleport(new Vector3(-4f, 0.1f, 21.8f));
        yield return Wait(0.3f);
        for (float t = 0; t < 8f && lift.transform.position.y > 0.3f; t += Time.deltaTime) yield return null;
        int before = Collected();
        yield return Hop(new Vector2(-4f, 24f), 0.18f, true);
        for (float t = 0; t < 8f && lift.transform.position.y < 5.0f; t += Time.deltaTime) yield return null;
        bool rode = robin.transform.position.y > 4.8f;
        Check("Leaf lift carries the robin up", rode, $"robin y {robin.transform.position.y:0.00} with lift at {lift.transform.position.y:0.00}");
        if (!rode) yield break;
        yield return Hop(new Vector2(-4f, 26.5f), 5.225f, true);
        bool ok = OnTarget(Step(-4f, 26.5f, 5.225f), out string where);
        if (ok)
        {
            yield return Hop(new Vector2(-5.6f, 26.5f), 5.225f, true);
            yield return Hop(new Vector2(-2.4f, 26.5f), 5.225f, true);
        }
        Check("Lift to the trellis", ok, ok ? $"candy picked up: {Collected() - before}" : where);
    }

    IEnumerator CollectEverythingLeft()
    {
        var left = new List<Candy>(FindObjectsByType<Candy>());
        report.AppendLine($"INFO  Candy collected by the routes: {Collected()} of {RobinGame.Instance.Total}; {left.Count} left (path/bird bath ones are picked up on the way, or skipped by teleporting)");
        foreach (var c in left)
        {
            if (c == null) continue;
            robin.Teleport(c.transform.position + Vector3.down * 0.4f);
            yield return Wait(0.2f);
        }
        yield return Wait(0.5f);
        Check("Collecting every candy sends you home", Collected() == RobinGame.Instance.Total && RobinGame.Instance.State == RobinGame.Phase.GoHome,
            $"{Collected()} / {RobinGame.Instance.Total}, phase {RobinGame.Instance.State}");

        // Fly back up to the nest from the top branch.
        robin.Teleport(new Vector3(14f, 9.3f, 20f));
        yield return Wait(0.3f);
        yield return Hop(new Vector2(RobinGame.Instance.World.nestCenter.x, RobinGame.Instance.World.nestCenter.z), RobinGame.Instance.World.nestCenter.y, true);
        yield return Wait(0.3f);
        Check("Getting back to the nest completes the level", RobinGame.Instance.State == RobinGame.Phase.Complete, $"phase {RobinGame.Instance.State}");
    }

    // ---------- helpers ----------

    static int Collected() => RobinGame.Instance != null ? RobinGame.Instance.Collected : 0;

    static void Release()
    {
        RobinInput.ScriptMove[0] = Vector2.zero;
        RobinInput.ScriptJumpHeld[0] = false;
    }

    static IEnumerator Wait(float seconds)
    {
        for (float t = 0; t < seconds; t += Time.deltaTime) yield return null;
    }

    IEnumerator WaitGrounded(float timeout)
    {
        for (float t = 0; t < timeout && !robin.IsGrounded; t += Time.deltaTime) yield return null;
    }
}
#endif
