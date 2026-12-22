using UnityEngine;

/// <summary>
/// Runs the game: the title screen (1 or 2 players), the hub meadow with its level doors and wardrobe,
/// counting candy, the trip back to the nest, best times, and the on-screen text.
/// Drop it on any empty GameObject (or just press Play: it adds itself if missing).
/// </summary>
public class RobinGame : MonoBehaviour
{
    public enum Phase { Title, Hub, Collecting, GoHome, Complete }

    public static RobinGame Instance { get; private set; }

    public Phase State { get; private set; }
    /// <summary>True while players can move (not on the title screen or in the wardrobe).</summary>
    public bool Playing => State != Phase.Title && !wardrobeOpen && !paused;
    public bool Paused => paused;
    public bool TwoPlayers { get; private set; }
    public int Collected { get; private set; }
    public int Total { get; private set; }
    public LevelWorld World => world;
    public bool WardrobeOpen => wardrobeOpen;

    LevelWorld world;
    LevelInfo pendingLevel, lastLevel;
    float startTime, finishTime, allFoundTime, levelShownTime;
    bool newBest, wardrobeOpen;
    float lastFindTime, nextHintSearch;
    HintTrail hint;
    const float HintAfter = 30f; // seconds without finding a sweet before the sparkle trail appears
    int wardrobeRow;
    // Saving, and the pause menu.
    readonly System.Collections.Generic.HashSet<int> taken = new System.Collections.Generic.HashSet<int>();
    bool paused, mouseWasCaptured, confirmWipe;
    int pauseRow;
    float nextAutosave, toastUntil;
    string toast;
    const float AutosaveEvery = 15f;
    GUIStyle bigStyle, smallStyle, bannerStyle, titleStyle, buttonStyle, tagStyle, rowStyle;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Bootstrap()
    {
        if (FindAnyObjectByType<RobinGame>() == null)
            new GameObject("Robin Game").AddComponent<RobinGame>();
    }

    void Awake()
    {
        Instance = this;
        // Every level brings its own camera and sun.
        foreach (var cam in FindObjectsByType<Camera>())
            if (cam.gameObject != gameObject) Destroy(cam.gameObject);
        foreach (var light in FindObjectsByType<Light>())
            if (light.gameObject != gameObject) Destroy(light.gameObject);
        ShowTitle();
    }

    void Load(LevelInfo level, bool twoPlayers, LevelInfo returningFrom = null)
    {
        if (world != null)
        {
            // Off at once: Destroy waits until the frame ends, and scenery would settle on the old level's floor.
            world.root.gameObject.SetActive(false);
            Destroy(world.root.gameObject);
            Physics.SyncTransforms();
        }
        RobinInput.TwoPlayer = twoPlayers;
        world = Kit.Build(transform, level, twoPlayers, returningFrom);
        Sfx.Init(world.camera.gameObject);
        Music.Play(gameObject, level.id);
        int id = 0;
        foreach (var c in world.root.GetComponentsInChildren<Candy>(true)) c.id = id++;
        taken.Clear();
        paused = false;
        Time.timeScale = 1f;
        Collected = 0;
        Total = world.candyCount;
        levelShownTime = Time.time;
        lastFindTime = Time.time;
        hint = level.isHub ? null : HintTrail.Create(world.root);
        pendingLevel = null;
        wardrobeOpen = false;
    }

    public void ShowTitle()
    {
        Load(Levels.Hub, false);
        State = Phase.Title;
        lastLevel = null;
        confirmWipe = false;
        FreeMouse();
    }

    /// <summary>Carry on from the saved game: back into the level you were in, with the sweets you had already found.</summary>
    public void Continue()
    {
        if (!SaveGame.Exists) return;
        TwoPlayers = SaveGame.Players == 2;
        var level = SaveGame.PlaceLevel;
        if (level == null)
        {
            GoToHub();
            return;
        }
        Load(level, TwoPlayers);
        lastLevel = level;
        State = Phase.Collecting;
        startTime = Time.time - SaveGame.LevelTime;
        var found = SaveGame.Taken;
        foreach (var c in world.root.GetComponentsInChildren<Candy>(true))
        {
            if (!found.Contains(c.id)) continue;
            taken.Add(c.id);
            Collected++;
            Destroy(c.gameObject);
        }
        var pos = SaveGame.Position;
        if (pos.HasValue)
        {
            world.robin.Teleport(pos.Value + Vector3.up * 0.1f);
            if (world.bear != null) world.bear.Teleport(pos.Value + world.robin.transform.right * 1.4f + Vector3.up * 0.6f);
        }
        if (Total > 0 && Collected >= Total)
        {
            State = Phase.GoHome;
            allFoundTime = Time.time;
            world.nestBeacon.SetActive(true);
        }
        Save(false);
    }

    /// <summary>Write where you are to the save. Happens on its own every few seconds and at every big moment.</summary>
    public void Save(bool announce)
    {
        if (State == Phase.Title || world == null) return;
        bool inLevel = State == Phase.Collecting || State == Phase.GoHome;
        Vector3? pos = inLevel && world.robin != null ? world.robin.LastSafePosition : (Vector3?)null;
        SaveGame.Write(TwoPlayers ? 2 : 1, inLevel ? world.level.id : "hub", inLevel ? taken : null, inLevel ? Time.time - startTime : 0f, pos);
        nextAutosave = Time.unscaledTime + AutosaveEvery;
        if (announce) Toast("Game saved");
    }

    void Toast(string text)
    {
        toast = text;
        toastUntil = Time.unscaledTime + 2f;
    }

    void OnApplicationQuit() => Save(false);

    void OnApplicationPause(bool pausing)
    {
        if (pausing) Save(false);
    }

    /// <summary>Save, then close the game (or stop playing, in the editor).</summary>
    public void QuitGame()
    {
        Save(false);
        Time.timeScale = 1f;
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
        Application.Quit();
#endif
    }

    // ---------- the pause menu ----------

    enum PauseItem { Resume, Save, Look, Music, Meadow, Title, Quit }

    PauseItem[] PauseItems => State == Phase.Hub
        ? new[] { PauseItem.Resume, PauseItem.Save, PauseItem.Look, PauseItem.Music, PauseItem.Title, PauseItem.Quit }
        : new[] { PauseItem.Resume, PauseItem.Save, PauseItem.Look, PauseItem.Music, PauseItem.Meadow, PauseItem.Title, PauseItem.Quit };

    static string PauseLabel(PauseItem item) => item switch
    {
        PauseItem.Resume => "Carry on",
        PauseItem.Look => global::Look.New ? "Look: New   (switch to Classic)" : "Look: Classic   (switch to New)",
        PauseItem.Music => global::Music.Muted ? "Music: Off   (turn on)" : "Music: On   (mute)",
        PauseItem.Save => "Save game",
        PauseItem.Meadow => "Back to the meadow",
        PauseItem.Title => "Save and go to the title screen",
        _ => "Save and quit the game",
    };

    public void OpenPause()
    {
        if (paused || State == Phase.Title || wardrobeOpen) return;
        paused = true;
        pauseRow = 0;
        Time.timeScale = 0f;
        FreeMouse();
        Sfx.Play(Sfx.Door, 0.3f);
    }

    public void ClosePause()
    {
        paused = false;
        Time.timeScale = 1f;
    }

    void ChoosePause(PauseItem item)
    {
        switch (item)
        {
            case PauseItem.Resume: ClosePause(); break;
            case PauseItem.Save: Save(true); Sfx.Play(Sfx.Collect, 0.4f); break;
            case PauseItem.Look: ClosePause(); SwitchLook(); break;
            case PauseItem.Music: ToggleMusic(); break;
            case PauseItem.Meadow: ClosePause(); GoToHub(); break;
            case PauseItem.Title: Save(false); ClosePause(); ShowTitle(); break;
            default: QuitGame(); break;
        }
    }

    void PauseKeys()
    {
        var items = PauseItems;
        if (RobinInput.PausePressed || RobinInput.ReleasePressed)
        {
            ClosePause();
            return;
        }
        int dy = RobinInput.MenuStep(true);
        if (dy != 0)
        {
            pauseRow = (pauseRow - dy + items.Length) % items.Length;
            Sfx.Play(Sfx.Blip, 0.2f);
        }
        if (RobinInput.ConfirmPressed) ChoosePause(items[Mathf.Clamp(pauseRow, 0, items.Length - 1)]);
    }

    /// <summary>
    /// Flip between the New look (free models, textures, sounds and music) and the Classic one, and rebuild
    /// where you are: the same sweets found, the robin in the same spot.
    /// </summary>
    /// <summary>Mute or unmute the music (N, or from the pause menu and title screen).</summary>
    public void ToggleMusic()
    {
        global::Music.Muted = !global::Music.Muted;
        Toast(global::Music.Label);
        Sfx.Play(Sfx.Blip, 0.3f);
    }

    public void SwitchLook()
    {
        global::Look.New = !global::Look.New;
        Toast(global::Look.Label);
        if (State == Phase.Title)
        {
            ShowTitle();
            return;
        }
        if (State == Phase.Hub)
        {
            Vector3 at = world.robin.transform.position;
            GoToHub();
            world.robin.Teleport(at + Vector3.up * 0.1f);
            if (world.bear != null) world.bear.Teleport(at + world.robin.transform.right * 1.4f + Vector3.up * 0.6f);
            return;
        }
        if (State == Phase.Collecting || State == Phase.GoHome)
        {
            Save(false);
            Continue();
        }
    }

    /// <summary>Start playing for 1 or 2 players: off to the hub.</summary>
    public void Begin(int players)
    {
        TwoPlayers = players == 2;
        GoToHub();
    }

    public void GoToHub()
    {
        var from = world != null && !world.level.isHub ? world.level : lastLevel;
        Load(Levels.Hub, TwoPlayers, from);
        State = Phase.Hub;
        Save(false);
    }

    /// <summary>Start (or restart) a level.</summary>
    public void StartLevel(LevelInfo level)
    {
        Load(level, TwoPlayers);
        lastLevel = level;
        State = Phase.Collecting;
        startTime = Time.time;
        Save(false);
    }

    /// <summary>A player walked into a level's doorway in the hub. The level loads next frame, outside the physics callback.</summary>
    public void EnterDoor(LevelInfo level)
    {
        if (State != Phase.Hub || wardrobeOpen || pendingLevel != null) return;
        pendingLevel = level;
        Sfx.Play(Sfx.Door, 0.6f);
    }

    public void OpenWardrobe()
    {
        if (State != Phase.Hub || wardrobeOpen) return;
        wardrobeOpen = true;
        wardrobeRow = 0;
        FreeMouse();
        Sfx.Play(Sfx.Door, 0.4f);
    }

    public void CloseWardrobe() => wardrobeOpen = false;

    static void FreeMouse()
    {
        Cursor.lockState = CursorLockMode.None;
        Cursor.visible = true;
    }

    void Update()
    {
        // Esc frees a captured mouse first; pressed again (mouse already free) it opens the pause menu.
        bool escForPause = RobinInput.ReleasePressed && !mouseWasCaptured;
        mouseWasCaptured = Cursor.lockState == CursorLockMode.Locked;

        if (pendingLevel != null)
        {
            StartLevel(pendingLevel);
            return;
        }

        if (State == Phase.Title)
        {
            int choice = RobinInput.MenuChoice;
            if (choice > 0) Begin(choice);
            else if (RobinInput.ContinuePressed && SaveGame.Exists) Continue();
            else if (RobinInput.LookPressed) SwitchLook();
            else if (RobinInput.MusicPressed) ToggleMusic();
            return;
        }

        if (RobinInput.MusicPressed) ToggleMusic();

        if (paused)
        {
            PauseKeys();
            return;
        }

        if (wardrobeOpen)
        {
            WardrobeKeys();
            return;
        }

        if (RobinInput.PausePressed || escForPause)
        {
            OpenPause();
            return;
        }

        if (Time.unscaledTime >= nextAutosave && (State == Phase.Collecting || State == Phase.GoHome || State == Phase.Hub)) Save(false);

        if (RobinInput.MenuPressed)
        {
            if (State == Phase.Hub) ShowTitle();
            else GoToHub();
            return;
        }

        switch (State)
        {
            case Phase.Hub:
                if (RobinInput.WardrobePressed) OpenWardrobe();
                break;
            case Phase.Collecting:
                UpdateHint();
                break;
            case Phase.GoHome:
                if (AtNest(world.robin) || AtNest(world.bear)) CompleteLevel();
                break;
            case Phase.Complete:
                if (RobinInput.ResetPressed(0)) StartLevel(world.level);
                else if (RobinInput.JumpPressed(0)) GoToHub();
                break;
        }
    }

    /// <summary>After a while with no sweets found, a sparkle trail leads the robin to the nearest one left.</summary>
    void UpdateHint()
    {
        if (hint == null) return;
        bool want = Time.time - lastFindTime > HintAfter;
        if (!want)
        {
            hint.target = null;
            return;
        }
        hint.from = world.robin.transform;
        if (hint.target == null || Time.time >= nextHintSearch)
        {
            nextHintSearch = Time.time + 1f;
            Transform nearest = null;
            float best = float.MaxValue;
            foreach (var c in world.root.GetComponentsInChildren<Candy>())
            {
                if (c.Taken) continue;
                float d = (c.transform.position - world.robin.transform.position).sqrMagnitude;
                if (d < best) { best = d; nearest = c.transform; }
            }
            hint.target = nearest;
        }
    }

    public bool HintShowing => hint != null && hint.Active;

    bool AtNest(PlayerController p)
    {
        if (p == null || !p.IsGrounded) return false;
        Vector3 d = p.transform.position - world.nestCenter;
        return new Vector2(d.x, d.z).magnitude < world.nestRadius + 0.2f && d.y > -0.3f && d.y < 1.5f;
    }

    public void CollectCandy(int id = -1)
    {
        if (State != Phase.Collecting) return;
        if (id >= 0) taken.Add(id);
        Collected++;
        lastFindTime = Time.time;
        if (hint != null) hint.target = null;
        if (Collected >= Total)
        {
            State = Phase.GoHome;
            if (hint != null) hint.target = null;
            allFoundTime = Time.time;
            world.nestBeacon.SetActive(true);
            Sfx.Play(Sfx.AllFound, 0.6f);
            Save(false);
        }
        else Sfx.Play(Sfx.Collect, 0.5f);
    }

    void CompleteLevel()
    {
        State = Phase.Complete;
        finishTime = Time.time - startTime;
        newBest = Levels.RecordTime(world.level, finishTime);
        SaveGame.Write(TwoPlayers ? 2 : 1, "hub", null, 0f, null); // finished: next time, carry on from the meadow
        Toast("Progress saved");
        world.nestBeacon.SetActive(false);
        Sfx.Play(Sfx.Win, 0.6f);
        var at = world.nestCenter + Vector3.up;
        CandyPop.Spawn(at, new Color(1f, 0.4f, 0.7f), 25, 7f, 0.16f);
        CandyPop.Spawn(at, new Color(1f, 0.85f, 0.2f), 25, 6f, 0.16f);
    }

    /// <summary>
    /// Fell off: back to the last place you stood safely.
    /// Asked for help (R / Right Shift): the robin goes back to the start, the bear pops up beside the robin.
    /// </summary>
    public void Rescue(PlayerController p, bool fell)
    {
        if (fell) p.Teleport(p.LastSafePosition + Vector3.up * 0.2f);
        else if (world != null && p == world.bear && world.robin != null) p.Teleport(world.robin.LastSafePosition + Vector3.up * 1.2f);
        else p.Respawn();
    }

    // ---------- the wardrobe ----------

    const int WardrobeRows = 6;

    string RowLabel(int row) => row switch
    {
        0 => "Robin's feathers",
        1 => "Robin's breast",
        2 => "Robin's hat",
        3 => "Bear's fur",
        4 => "Bear's hat",
        _ => "Bear's scarf",
    };

    string RowValue(int row) => row switch
    {
        0 => Customisation.RobinBodies[Customisation.RobinBody].name,
        1 => Customisation.RobinBreasts[Customisation.RobinBreast].name,
        2 => Hats.Names[Customisation.RobinHat],
        3 => Customisation.BearFurs[Customisation.BearFur].name,
        4 => Hats.Names[Customisation.BearHat],
        _ => Customisation.Scarves[Customisation.BearScarf].name,
    };

    Color? RowSwatch(int row) => row switch
    {
        0 => Customisation.RobinBodyColor,
        1 => Customisation.RobinBreastColor,
        3 => Customisation.BearFurColor,
        5 => Customisation.BearScarf > 0 ? Customisation.BearScarfColor : (Color?)null,
        _ => null,
    };

    void ChangeRow(int row, int step)
    {
        switch (row)
        {
            case 0: Customisation.RobinBody += step; break;
            case 1: Customisation.RobinBreast += step; break;
            case 2: Customisation.RobinHat += step; break;
            case 3: Customisation.BearFur += step; break;
            case 4: Customisation.BearHat += step; break;
            default: Customisation.BearScarf += step; break;
        }
        RefreshLooks();
        Sfx.Play(Sfx.Collect, 0.3f);
    }

    /// <summary>Re-dress the players and the statues in the hub after an outfit change.</summary>
    void RefreshLooks()
    {
        if (world == null) return;
        if (world.robin != null) Kit.Dress(world.robin);
        if (world.bear != null) Kit.Dress(world.bear);
        foreach (var d in world.displays) if (d != null) d.Refresh();
    }

    void WardrobeKeys()
    {
        if (RobinInput.ClosePressed)
        {
            CloseWardrobe();
            return;
        }
        int dy = RobinInput.MenuStep(true), dx = RobinInput.MenuStep(false);
        if (dy != 0) wardrobeRow = (wardrobeRow - dy + WardrobeRows) % WardrobeRows;
        if (dx != 0) ChangeRow(wardrobeRow, dx);
    }

    // ---------- on-screen text ----------

    void OnGUI()
    {
        float s = Screen.height / 1080f;
        MakeStyles(s);

        if (State == Phase.Title)
        {
            DrawTitle(s);
            return;
        }

        DrawGame(s);
        if (paused) DrawPause(s);
        if (Time.unscaledTime < toastUntil && !string.IsNullOrEmpty(toast))
        {
            var r = new Rect(Screen.width * 0.5f - 160 * s, Screen.height - 190 * s, 320 * s, 56 * s);
            var old = GUI.color;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01((toastUntil - Time.unscaledTime) * 2f));
            Backdrop(r, 0.6f);
            Shadowed(r, toast, new GUIStyle(tagStyle) { fontSize = Mathf.RoundToInt(30 * s) });
            GUI.color = old;
        }
    }

    void DrawPause(float s)
    {
        Backdrop(new Rect(0, 0, Screen.width, Screen.height), 0.45f);
        var items = PauseItems;
        float w = 640 * s, rowH = 84 * s;
        float h = 150 * s + items.Length * rowH + 70 * s;
        var panel = new Rect((Screen.width - w) * 0.5f, (Screen.height - h) * 0.5f, w, h);
        Backdrop(panel, 0.6f);
        Shadowed(new Rect(panel.x, panel.y + 20 * s, w, 80 * s), "Paused", new GUIStyle(bannerStyle) { fontSize = Mathf.RoundToInt(64 * s) });
        float y = panel.y + 120 * s;
        var style = new GUIStyle(buttonStyle) { fontSize = Mathf.RoundToInt(34 * s) };
        for (int i = 0; i < items.Length; i++)
        {
            var r = new Rect(panel.x + 40 * s, y, w - 80 * s, rowH - 14 * s);
            if (i == pauseRow) Highlight(new Rect(r.x - 8 * s, r.y - 6 * s, r.width + 16 * s, r.height + 12 * s));
            if (GUI.Button(r, PauseLabel(items[i]), style)) { pauseRow = i; ChoosePause(items[i]); }
            y += rowH;
        }
        Shadowed(new Rect(panel.x, y + 4 * s, w, 50 * s), "Up / Down and Space to choose.   P or Esc to carry on.",
            new GUIStyle(smallStyle) { alignment = TextAnchor.UpperCenter, fontSize = Mathf.RoundToInt(22 * s) });
    }

    void DrawGame(float s)
    {
        if (State == Phase.Hub)
        {
            DrawHub(s);
            if (wardrobeOpen) DrawWardrobe(s);
            if (TwoPlayers && !wardrobeOpen) DrawBearMarker(s);
            return;
        }

        float time = State == Phase.Complete ? finishTime : Time.time - startTime;
        DrawCandyCounter(s);
        bigStyle.alignment = TextAnchor.UpperRight;
        Shadowed(new Rect(Screen.width - 430 * s, 20 * s, 400 * s, 70 * s), FormatTime(time), bigStyle);
        bigStyle.alignment = TextAnchor.UpperLeft;
        float best = Levels.BestTime(world.level);
        if (best > 0f)
            Shadowed(new Rect(Screen.width - 430 * s, 80 * s, 400 * s, 40 * s), "Best  " + FormatTime(best), new GUIStyle(smallStyle) { alignment = TextAnchor.UpperRight });

        if (TwoPlayers) DrawBearMarker(s);

        // The level's name for a few seconds at the start.
        float shown = Time.time - levelShownTime;
        if (shown < 3.5f && State == Phase.Collecting)
        {
            var old = GUI.color;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(3.5f - shown));
            Shadowed(new Rect(0, Screen.height * 0.22f, Screen.width, 90 * s), world.level.title, bannerStyle);
            Shadowed(new Rect(0, Screen.height * 0.22f + 90 * s, Screen.width, 50 * s), world.level.blurb, new GUIStyle(smallStyle) { alignment = TextAnchor.UpperCenter, fontSize = Mathf.RoundToInt(30 * s) });
            GUI.color = old;
        }

        if (State == Phase.GoHome)
        {
            float pulse = 1f + Mathf.Sin((Time.time - allFoundTime) * 4f) * 0.06f;
            var homeStyle = new GUIStyle(bannerStyle) { fontSize = Mathf.RoundToInt(48 * s * pulse) };
            Shadowed(new Rect(0, 110 * s, Screen.width, 80 * s), "All the candy is found!  Fly back to the nest!", homeStyle);
        }

        bool showHelp = Time.time - startTime < 20f || Cursor.lockState != CursorLockMode.Locked;
        if (showHelp && State != Phase.Complete) DrawHelp(s, false);

        if (State == Phase.Complete)
        {
            var r = new Rect(0, Screen.height * 0.3f, Screen.width, 240 * s);
            string best2 = newBest ? "\nNew best time!" : $"\nBest: {FormatTime(Levels.BestTime(world.level))}";
            Shadowed(r, $"Level complete!\nHome with all the candy in {FormatTime(finishTime)}{best2}", bannerStyle);
            var hint = new GUIStyle(bannerStyle) { fontSize = Mathf.RoundToInt(30 * s), fontStyle = FontStyle.Normal };
            Shadowed(new Rect(0, r.yMax + 40 * s, Screen.width, 60 * s), "Space: back to the meadow     R: play again", hint);
        }
    }

    /// <summary>"12 out of 27 candy", with a bar that fills up as you find them.</summary>
    void DrawCandyCounter(float s)
    {
        int found = State == Phase.Collecting ? Collected : Total;
        var box = new Rect(20 * s, 18 * s, 480 * s, 112 * s);
        Backdrop(box, 0.35f);
        var countStyle = new GUIStyle(bigStyle) { richText = true, fontSize = Mathf.RoundToInt(44 * s) };
        Shadowed(new Rect(box.x + 18 * s, box.y + 6 * s, box.width, 60 * s),
            $"{found} <size={Mathf.RoundToInt(30 * s)}>out of</size> {Total} <size={Mathf.RoundToInt(30 * s)}>candy</size>", countStyle);

        var bar = new Rect(box.x + 20 * s, box.y + 74 * s, box.width - 40 * s, 22 * s);
        var old = GUI.color;
        GUI.color = new Color(0f, 0f, 0f, 0.5f);
        GUI.DrawTexture(bar, Texture2D.whiteTexture);
        float fill = Total > 0 ? (float)found / Total : 0f;
        GUI.color = found >= Total ? new Color(1f, 0.82f, 0.25f) : new Color(1f, 0.45f, 0.72f);
        GUI.DrawTexture(new Rect(bar.x + 3, bar.y + 3, (bar.width - 6) * fill, bar.height - 6), Texture2D.whiteTexture);
        GUI.color = old;

        if (HintShowing)
        {
            float pulse = 0.75f + 0.25f * Mathf.Sin(Time.time * 4f);
            var hintStyle = new GUIStyle(smallStyle) { fontStyle = FontStyle.Bold, fontSize = Mathf.RoundToInt(26 * s) };
            GUI.color = new Color(1f, 0.92f, 0.45f, pulse);
            GUI.Label(new Rect(box.x + 4 * s, box.yMax + 8 * s, 700 * s, 40 * s), "Follow the sparkles to the next sweet!", hintStyle);
            GUI.color = old;
        }
    }

    void DrawTitle(float s)
    {
        Backdrop(new Rect(0, 0, Screen.width, Screen.height), 0.35f);
        Shadowed(new Rect(0, Screen.height * 0.16f, Screen.width, 140 * s), "Robyn Robin", titleStyle);
        Shadowed(new Rect(0, Screen.height * 0.16f + 140 * s, Screen.width, 60 * s),
            "Hop through the doors, find every sweet, then fly home to the nest.", bannerStyle);

        float w = 380 * s, h = 110 * s, gap = 50 * s;
        float y = Screen.height * 0.5f;
        float x = Screen.width * 0.5f - w - gap * 0.5f;
        int small = Mathf.RoundToInt(22 * s);
        bool saved = SaveGame.Exists;
        if (saved)
        {
            // Carry on from the saved game, above the new-game buttons.
            var cont = new Rect(x, y - h - 26 * s, w * 2f + gap, h);
            if (GUI.Button(cont, $"Continue  (C)\n<size={small}>{SaveGame.Describe()}</size>", buttonStyle)) Continue();
        }
        string newGame = saved ? "New game, " : "";
        if (GUI.Button(new Rect(x, y, w, h), $"{newGame}1 Player\n<size={small}>Robin</size>", buttonStyle)) Begin(1);
        if (GUI.Button(new Rect(x + w + gap, y, w, h), $"{newGame}2 Players\n<size={small}>Robin + Polar Bear</size>", buttonStyle)) Begin(2);

        Shadowed(new Rect(0, y + h + 30 * s, Screen.width, 50 * s),
            saved ? "C: continue    1 or 2: new game   (gamepad: Y continue, A = 1 player, B = 2 players)" : "Press 1 or 2   (gamepad: A = 1 player, B = 2 players)", bannerStyle);
        Shadowed(new Rect(0, y + h + 90 * s, Screen.width, 120 * s),
            "Player 1 (robin): WASD + Space, or the first gamepad.  The camera follows the robin.\n" +
            "Player 2 (polar bear): arrow keys + Enter, or a gamepad.  The bear jumps higher but can't fly.",
            new GUIStyle(smallStyle) { alignment = TextAnchor.UpperCenter });

        // Progress, and a way to start over.
        int done = SaveGame.LevelsFinished;
        var footer = new GUIStyle(smallStyle) { alignment = TextAnchor.MiddleLeft };
        Shadowed(new Rect(30 * s, Screen.height - 70 * s, 700 * s, 50 * s), $"★ {done} of {Levels.All.Length} levels finished.   Your game saves itself as you play.", footer);
        var bw = new Rect(Screen.width - 520 * s, Screen.height - 78 * s, 240 * s, 58 * s);
        var tiny = new GUIStyle(buttonStyle) { fontSize = Mathf.RoundToInt(24 * s) };
        if (done > 0 || saved)
        {
            if (GUI.Button(bw, confirmWipe ? "Yes, wipe it" : "Start over", tiny))
            {
                if (confirmWipe)
                {
                    SaveGame.WipeAll();
                    confirmWipe = false;
                    ShowTitle();
                }
                else confirmWipe = true;
            }
            if (confirmWipe)
                Shadowed(new Rect(bw.x - 520 * s, bw.y, 500 * s, bw.height), "This forgets every star and best time. Sure?", new GUIStyle(footer) { alignment = TextAnchor.MiddleRight });
        }
        if (GUI.Button(new Rect(Screen.width - 260 * s, Screen.height - 78 * s, 230 * s, 58 * s), "Quit game", tiny)) QuitGame();
        if (GUI.Button(new Rect(Screen.width - 260 * s, Screen.height - 146 * s, 230 * s, 58 * s), global::Look.Label + "  (L)", tiny)) SwitchLook();
        if (GUI.Button(new Rect(Screen.width - 260 * s, Screen.height - 214 * s, 230 * s, 58 * s), global::Music.Label + "  (N)", tiny)) ToggleMusic();
    }

    void DrawHub(float s)
    {
        float shown = Time.time - levelShownTime;
        if (shown < 3f)
        {
            var old = GUI.color;
            GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(3f - shown));
            Shadowed(new Rect(0, Screen.height * 0.12f, Screen.width, 90 * s), Levels.Hub.title, bannerStyle);
            GUI.color = old;
        }

        // Each door's name and best time floats above it.
        foreach (var door in world.doors)
        {
            Vector3 sp = world.camera.WorldToScreenPoint(door.labelPoint);
            if (sp.z < 0.5f) continue;
            float scale = Mathf.Clamp(14f / sp.z, 0.55f, 1.3f);
            var style = new GUIStyle(tagStyle) { fontSize = Mathf.RoundToInt(30 * s * scale) };
            float best = Levels.BestTime(door.level);
            string text = best > 0f ? $"{door.level.title}\n<size={Mathf.RoundToInt(22 * s * scale)}>★ Best {FormatTime(best)}</size>" : door.level.title;
            var r = new Rect(sp.x - 180 * s, Screen.height - sp.y - 40 * s * scale, 360 * s, 90 * s * scale);
            Shadowed(r, text, style);
        }

        // Label over the wardrobe statues.
        if (world.displays.Count > 0)
        {
            Vector3 mid = (world.displays[0].transform.position + world.displays[world.displays.Count - 1].transform.position) * 0.5f + Vector3.up * 3.6f;
            Vector3 sp = world.camera.WorldToScreenPoint(mid);
            if (sp.z > 0.5f && !wardrobeOpen)
            {
                float scale = Mathf.Clamp(14f / sp.z, 0.55f, 1.3f);
                var style = new GUIStyle(tagStyle) { fontSize = Mathf.RoundToInt(28 * s * scale) };
                Shadowed(new Rect(sp.x - 180 * s, Screen.height - sp.y - 20 * s, 360 * s, 50 * s), "Wardrobe", style);
            }
        }

        if (!wardrobeOpen) DrawHelp(s, true);
    }

    void DrawWardrobe(float s)
    {
        float w = 720 * s, rowH = 74 * s;
        float h = 150 * s + WardrobeRows * rowH + 110 * s;
        var panel = new Rect(Screen.width - w - 40 * s, (Screen.height - h) * 0.5f, w, h);
        Backdrop(panel, 0.65f);
        Shadowed(new Rect(panel.x, panel.y + 20 * s, w, 70 * s), "Wardrobe", new GUIStyle(bannerStyle) { fontSize = Mathf.RoundToInt(54 * s) });
        Shadowed(new Rect(panel.x, panel.y + 88 * s, w, 40 * s), "Up / Down: choose     Left / Right: change", new GUIStyle(smallStyle) { alignment = TextAnchor.UpperCenter });

        float y = panel.y + 140 * s;
        float btn = 60 * s;
        for (int row = 0; row < WardrobeRows; row++)
        {
            var r = new Rect(panel.x + 20 * s, y, w - 40 * s, rowH - 8 * s);
            if (row == wardrobeRow) Highlight(r);
            Shadowed(new Rect(r.x + 16 * s, r.y, 280 * s, r.height), RowLabel(row), rowStyle);

            if (GUI.Button(new Rect(r.x + 300 * s, r.y + (r.height - btn) * 0.5f, btn, btn), "<", buttonStyle)) { wardrobeRow = row; ChangeRow(row, -1); }
            var swatch = RowSwatch(row);
            var valueRect = new Rect(r.x + 300 * s + btn, r.y, r.width - 300 * s - btn * 2f, r.height);
            if (swatch.HasValue)
            {
                var sw = new Rect(valueRect.x + 12 * s, r.y + (r.height - 34 * s) * 0.5f, 34 * s, 34 * s);
                var old = GUI.color;
                GUI.color = Color.black;
                GUI.DrawTexture(new Rect(sw.x - 2, sw.y - 2, sw.width + 4, sw.height + 4), Texture2D.whiteTexture);
                GUI.color = swatch.Value;
                GUI.DrawTexture(sw, Texture2D.whiteTexture);
                GUI.color = old;
            }
            Shadowed(valueRect, RowValue(row), new GUIStyle(rowStyle) { alignment = TextAnchor.MiddleCenter });
            if (GUI.Button(new Rect(r.xMax - btn, r.y + (r.height - btn) * 0.5f, btn, btn), ">", buttonStyle)) { wardrobeRow = row; ChangeRow(row, 1); }
            y += rowH;
        }

        if (GUI.Button(new Rect(panel.x + w * 0.5f - 130 * s, y + 20 * s, 260 * s, 70 * s), "Done", buttonStyle)) CloseWardrobe();
    }

    void DrawHelp(float s, bool hub)
    {
        string help;
        if (hub)
            help = "Walk into a glowing door to play that level.   Stand on the pink pad by the wardrobe (or press C) to dress up.\n" +
                   (TwoPlayers ? "Robin: WASD + Space     Bear: arrow keys + Enter     P: pause, save or quit" : "WASD / arrows: move     Space: jump, flap, glide     Mouse / Q / E: camera     P: pause, save or quit");
        else if (TwoPlayers)
            help = "Robin: WASD move, Space jump (again in the air to flap, hold to glide), R back to the start, mouse/Q/E camera\n" +
                   "Bear: arrow keys move, Enter / Right Ctrl jump, Right Shift: back beside the robin, , and . turn the bear's mini screen     M: meadow     P: pause";
        else
            help = "WASD / arrows / left stick: hop around     Space / A: jump, press again in the air to flap, hold to glide\n" +
                   "Mouse: look (click to capture, Esc to release)     Q / E: turn camera     Wheel: zoom     R: back to the start     M: meadow     P: pause, save or quit";
        var box = new Rect(16 * s, Screen.height - 104 * s, Screen.width - 32 * s, 88 * s);
        Backdrop(box, 0.45f);
        Shadowed(new Rect(box.x + 16 * s, box.y + 10 * s, box.width - 32 * s, box.height - 12 * s), help, smallStyle);
    }

    /// <summary>The camera stays on the robin, so show where the bear is: a tag over its head, or at the screen edge.</summary>
    void DrawBearMarker(float s)
    {
        if (world.bear == null || world.camera == null) return;
        if (world.bearView != null && world.bearView.Showing)
        {
            DrawBearView(s);
            return;
        }
        Vector3 sp = world.camera.WorldToScreenPoint(world.bear.transform.position + Vector3.up * 1.3f);
        bool behind = sp.z < 0f;
        if (behind) sp = -sp;
        float margin = 40 * s;
        bool onScreen = !behind && sp.x > margin && sp.x < Screen.width - margin && sp.y > margin && sp.y < Screen.height - margin;
        Vector2 p = new Vector2(Mathf.Clamp(sp.x, margin, Screen.width - margin), Mathf.Clamp(Screen.height - sp.y, margin + 90 * s, Screen.height - margin - 110 * s));
        string label = onScreen ? "P2" : "Bear";
        var r = new Rect(p.x - 50 * s, p.y - 22 * s, 100 * s, 44 * s);
        Backdrop(r, onScreen ? 0.3f : 0.55f);
        Shadowed(r, label, tagStyle);
    }

    /// <summary>A frame and label around the bear's mini screen in the corner.</summary>
    void DrawBearView(float s)
    {
        Rect a = BearViewCamera.ScreenArea;
        var r = new Rect(a.x * Screen.width, (1f - a.y - a.height) * Screen.height, a.width * Screen.width, a.height * Screen.height);
        float b = Mathf.Max(3f, 5f * s);
        var old = GUI.color;
        GUI.color = new Color(1f, 1f, 1f, 0.9f);
        GUI.DrawTexture(new Rect(r.x - b, r.y - b, r.width + b * 2f, b), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(r.x - b, r.yMax, r.width + b * 2f, b), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(r.x - b, r.y, b, r.height), Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(r.xMax, r.y, b, r.height), Texture2D.whiteTexture);
        GUI.color = old;
        var tag = new Rect(r.x, r.y - b - 40 * s, 150 * s, 38 * s);
        Backdrop(tag, 0.55f);
        Shadowed(tag, "P2  Bear", tagStyle);
        var keys = new Rect(tag.xMax + 8 * s, tag.y, r.width - tag.width - 8 * s, tag.height);
        Shadowed(keys, ",  .  turn camera", new GUIStyle(smallStyle) { alignment = TextAnchor.MiddleRight, fontSize = Mathf.RoundToInt(20 * s) });
    }

    void MakeStyles(float s)
    {
        if (bigStyle == null)
        {
            bigStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold };
            smallStyle = new GUIStyle(GUI.skin.label) { wordWrap = true };
            bannerStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, wordWrap = true };
            titleStyle = new GUIStyle(bannerStyle);
            tagStyle = new GUIStyle(bannerStyle) { richText = true };
            rowStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
            buttonStyle = new GUIStyle(GUI.skin.button) { fontStyle = FontStyle.Bold, richText = true };
        }
        bigStyle.fontSize = Mathf.RoundToInt(46 * s);
        smallStyle.fontSize = Mathf.RoundToInt(24 * s);
        bannerStyle.fontSize = Mathf.RoundToInt(State == Phase.Title ? 34 * s : 64 * s);
        titleStyle.fontSize = Mathf.RoundToInt(110 * s);
        tagStyle.fontSize = Mathf.RoundToInt(26 * s);
        rowStyle.fontSize = Mathf.RoundToInt(30 * s);
        buttonStyle.fontSize = Mathf.RoundToInt(40 * s);
    }

    static string FormatTime(float seconds)
    {
        int m = Mathf.FloorToInt(seconds / 60f);
        float sec = seconds - m * 60;
        return $"{m}:{sec:00.0}";
    }

    static void Highlight(Rect r)
    {
        var old = GUI.color;
        GUI.color = new Color(1f, 0.55f, 0.7f, 0.35f);
        GUI.DrawTexture(r, Texture2D.whiteTexture);
        GUI.color = old;
    }

    static void Backdrop(Rect r, float alpha)
    {
        var old = GUI.color;
        GUI.color = new Color(0f, 0f, 0f, alpha * old.a);
        GUI.DrawTexture(r, Texture2D.whiteTexture);
        GUI.color = old;
    }

    static void Shadowed(Rect r, string text, GUIStyle style)
    {
        var old = style.normal.textColor;
        style.normal.textColor = new Color(0f, 0f, 0f, 0.55f);
        GUI.Label(new Rect(r.x + 2, r.y + 3, r.width, r.height), text, style);
        style.normal.textColor = Color.white;
        GUI.Label(r, text, style);
        style.normal.textColor = old;
    }
}
