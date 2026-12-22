using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Creates the Garden scene and opens it when the project is first opened.</summary>
[InitializeOnLoad]
public static class RobinSetup
{
    const string ScenePath = "Assets/Scenes/Garden.unity";

    static RobinSetup()
    {
        EditorApplication.delayCall += EnsureGlowMaterial;
        if (!Application.isBatchMode && !SessionState.GetBool("RobinSetup.Opened", false))
            EditorApplication.update += OpenGardenIfUntitled;
    }

    static int waitFrames;

    // Wait until the editor has settled after start-up, then swap an empty Untitled scene for the garden.
    static void OpenGardenIfUntitled()
    {
        if (EditorApplication.isCompiling || EditorApplication.isUpdating || ++waitFrames < 30) return;
        EditorApplication.update -= OpenGardenIfUntitled;
        SessionState.SetBool("RobinSetup.Opened", true);
        if (EditorApplication.isPlayingOrWillChangePlaymode) return;
        var active = SceneManager.GetActiveScene();
        if (string.IsNullOrEmpty(active.path) && File.Exists(ScenePath))
            EditorSceneManager.OpenScene(ScenePath);
    }

    const string GlowPath = "Assets/Resources/CandyGlow.mat";

    /// <summary>A saved emissive material, so player builds keep the glowing version of the shader.</summary>
    static void EnsureGlowMaterial()
    {
        if (File.Exists(GlowPath)) return;
        var baseMat = AssetDatabase.GetBuiltinExtraResource<Material>("Default-Material.mat");
        if (baseMat == null) return;
        var m = new Material(baseMat);
        m.EnableKeyword("_EMISSION");
        m.SetColor("_EmissionColor", Color.white * 0.5f);
        m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
        Directory.CreateDirectory(Path.GetDirectoryName(GlowPath));
        AssetDatabase.CreateAsset(m, GlowPath);
        AssetDatabase.SaveAssets();
    }

    [MenuItem("Robin/Open Garden Scene", priority = 0)]
    public static void OpenScene()
    {
        if (!File.Exists(ScenePath)) CreateScene();
        else if (EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) EditorSceneManager.OpenScene(ScenePath);
    }

    [MenuItem("Robin/Recreate Garden Scene", priority = 20)]
    public static void CreateScene()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        new GameObject("Robin Game").AddComponent<RobinGame>();
        Directory.CreateDirectory(Path.GetDirectoryName(ScenePath));
        EditorSceneManager.SaveScene(scene, ScenePath);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
    }

    /// <summary>Command-line setup: -executeMethod RobinSetup.BatchSetup</summary>
    public static void BatchSetup()
    {
        EnsureGlowMaterial();
        CreateScene();
        PlayerSettings.productName = "Robyn Robin";
        PlayerSettings.companyName = "RobynRobin";
        AssetDatabase.SaveAssets();
    }

    /// <summary>Command-line preview: -executeMethod RobinSetup.CapturePreviews -previewOut &lt;folder&gt;</summary>
    public static void CapturePreviews()
    {
        string outDir = "Previews";
        var args = System.Environment.GetCommandLineArgs();
        for (int i = 0; i < args.Length - 1; i++)
            if (args[i] == "-previewOut") outDir = args[i + 1];
        Directory.CreateDirectory(outDir);

        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var holder = new GameObject("Preview");
        var world = Kit.Build(holder.transform, Levels.All[0], true);
        var cam = world.camera;

        Shot(cam, Path.Combine(outDir, "1_gameplay.png"), null, Vector3.zero);
        Shot(cam, Path.Combine(outDir, "2_overview.png"), new Vector3(0f, 42f, -48f), new Vector3(0f, 0f, 4f));
        Shot(cam, Path.Combine(outDir, "3_robin.png"), world.robinStart + new Vector3(1.2f, 0.9f, 1.8f), world.robinStart + Vector3.up * 0.5f);
        Vector3 bear = world.bearStart;
        Shot(cam, Path.Combine(outDir, "6_bear.png"), bear + new Vector3(-1.2f, 1.0f, -2.0f), bear + Vector3.up * 0.5f);
        Shot(cam, Path.Combine(outDir, "4_shed_oak.png"), new Vector3(2f, 9f, 4f), new Vector3(14f, 5f, 16f));
        Shot(cam, Path.Combine(outDir, "5_pond_hedge.png"), new Vector3(-4f, 6f, -8f), new Vector3(-13f, 1.5f, 8f));
        Object.DestroyImmediate(holder);

        // An overview of the hub and each of the other levels.
        var views = new System.Collections.Generic.List<(LevelInfo level, Vector3 from, Vector3 to)> { (Levels.Hub, new Vector3(0f, 20f, -24f), new Vector3(0f, 0f, 2f)) };
        for (int i = 1; i < Levels.All.Length; i++) views.Add((Levels.All[i], new Vector3(0f, 24f, -30f), new Vector3(0f, 3f, 2f)));
        foreach (var v in views)
        {
            holder = new GameObject("Preview");
            world = Kit.Build(holder.transform, v.level, true);
            Shot(world.camera, Path.Combine(outDir, $"7_{v.level.id}_overview.png"), v.from, v.to);
            Shot(world.camera, Path.Combine(outDir, $"8_{v.level.id}_start.png"), world.robinStart + Quaternion.Euler(0f, world.startYaw, 0f) * new Vector3(0f, 2.5f, -5f), world.robinStart + Vector3.up * 0.5f);
            Object.DestroyImmediate(holder);
        }
    }

    static void Shot(Camera cam, string file, Vector3? pos, Vector3 lookAt)
    {
        if (pos.HasValue) cam.transform.SetPositionAndRotation(pos.Value, Quaternion.LookRotation(lookAt - pos.Value));
        var rt = new RenderTexture(1280, 720, 24) { antiAliasing = 4 };
        cam.targetTexture = rt;
        cam.aspect = 16f / 9f;
        cam.Render();
        RenderTexture.active = rt;
        var tex = new Texture2D(1280, 720, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
        tex.Apply();
        File.WriteAllBytes(file, tex.EncodeToPNG());
        RenderTexture.active = null;
        cam.targetTexture = null;
        Object.DestroyImmediate(rt);
        Object.DestroyImmediate(tex);
    }
}
