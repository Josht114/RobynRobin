using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

/// <summary>
/// Saved progress, kept in PlayerPrefs so it survives quitting: where you were (the meadow or a level), which
/// sweets you had already found there, the level clock, where the robin was standing, and 1 or 2 players.
/// Best times (which give the doors their stars) and outfits are saved separately, as soon as they change.
/// </summary>
public static class SaveGame
{
    const string ExistsKey = "save_exists", PlayersKey = "save_players", PlaceKey = "save_place", TakenKey = "save_taken",
        TimeKey = "save_time", PosKey = "save_pos";

    public static bool Exists => PlayerPrefs.GetInt(ExistsKey, 0) == 1;
    public static int Players => PlayerPrefs.GetInt(PlayersKey, 1);
    public static string Place => PlayerPrefs.GetString(PlaceKey, "hub");
    public static float LevelTime => PlayerPrefs.GetFloat(TimeKey, 0f);

    /// <summary>The level you were in, or null for the meadow.</summary>
    public static LevelInfo PlaceLevel
    {
        get
        {
            foreach (var l in Levels.All) if (l.id == Place) return l;
            return null;
        }
    }

    public static HashSet<int> Taken
    {
        get
        {
            var set = new HashSet<int>();
            foreach (var part in PlayerPrefs.GetString(TakenKey, "").Split(','))
                if (int.TryParse(part, out int i)) set.Add(i);
            return set;
        }
    }

    public static Vector3? Position
    {
        get
        {
            var parts = PlayerPrefs.GetString(PosKey, "").Split(',');
            if (parts.Length != 3) return null;
            var c = CultureInfo.InvariantCulture;
            if (float.TryParse(parts[0], NumberStyles.Float, c, out float x) && float.TryParse(parts[1], NumberStyles.Float, c, out float y) && float.TryParse(parts[2], NumberStyles.Float, c, out float z))
                return new Vector3(x, y, z);
            return null;
        }
    }

    public static void Write(int players, string place, IEnumerable<int> taken, float levelTime, Vector3? position)
    {
        PlayerPrefs.SetInt(ExistsKey, 1);
        PlayerPrefs.SetInt(PlayersKey, players);
        PlayerPrefs.SetString(PlaceKey, place);
        PlayerPrefs.SetString(TakenKey, taken != null ? string.Join(",", taken) : "");
        PlayerPrefs.SetFloat(TimeKey, levelTime);
        var c = CultureInfo.InvariantCulture;
        PlayerPrefs.SetString(PosKey, position.HasValue ? string.Format(c, "{0},{1},{2}", position.Value.x, position.Value.y, position.Value.z) : "");
        PlayerPrefs.Save();
    }

    /// <summary>A short line for the Continue button: "The Kitchen, 12 sweets found, 2 players".</summary>
    public static string Describe()
    {
        var level = PlaceLevel;
        string where = level != null ? $"{level.title}, {Taken.Count} sweet{(Taken.Count == 1 ? "" : "s")} found" : Levels.Hub.title;
        return $"{where}, {(Players == 2 ? "2 players" : "1 player")}";
    }

    public static int LevelsFinished
    {
        get
        {
            int n = 0;
            foreach (var l in Levels.All) if (Levels.Completed(l)) n++;
            return n;
        }
    }

    /// <summary>Start over: forget where you were and every best time (outfits are kept).</summary>
    public static void WipeAll()
    {
        foreach (var k in new[] { ExistsKey, PlayersKey, PlaceKey, TakenKey, TimeKey, PosKey }) PlayerPrefs.DeleteKey(k);
        foreach (var l in Levels.All) PlayerPrefs.DeleteKey("best_" + l.id);
        PlayerPrefs.Save();
    }

    // ---------- for the automatic tests, so they don't overwrite the player's own progress ----------

    public class Snapshot
    {
        public readonly Dictionary<string, string> strings = new Dictionary<string, string>();
        public readonly Dictionary<string, float> floats = new Dictionary<string, float>();
        public readonly Dictionary<string, int> ints = new Dictionary<string, int>();
    }

    public static Snapshot Take()
    {
        var s = new Snapshot();
        foreach (var k in new[] { ExistsKey, PlayersKey }) if (PlayerPrefs.HasKey(k)) s.ints[k] = PlayerPrefs.GetInt(k);
        foreach (var k in new[] { PlaceKey, TakenKey, PosKey }) if (PlayerPrefs.HasKey(k)) s.strings[k] = PlayerPrefs.GetString(k);
        if (PlayerPrefs.HasKey(TimeKey)) s.floats[TimeKey] = PlayerPrefs.GetFloat(TimeKey);
        foreach (var l in Levels.All) if (PlayerPrefs.HasKey("best_" + l.id)) s.floats["best_" + l.id] = PlayerPrefs.GetFloat("best_" + l.id);
        return s;
    }

    public static void Restore(Snapshot s)
    {
        foreach (var k in new[] { ExistsKey, PlayersKey, PlaceKey, TakenKey, TimeKey, PosKey }) PlayerPrefs.DeleteKey(k);
        foreach (var l in Levels.All) PlayerPrefs.DeleteKey("best_" + l.id);
        foreach (var kv in s.ints) PlayerPrefs.SetInt(kv.Key, kv.Value);
        foreach (var kv in s.strings) PlayerPrefs.SetString(kv.Key, kv.Value);
        foreach (var kv in s.floats) PlayerPrefs.SetFloat(kv.Key, kv.Value);
        PlayerPrefs.Save();
    }
}
