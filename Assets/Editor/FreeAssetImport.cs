using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>
/// Import settings for the free CC0 packs in Resources/FreeAssets (Kenney models and sounds, ambientCG textures,
/// OpenGameArt music), plus one ready-made material per texture so builds keep the normal-mapped shader.
/// </summary>
public class FreeAssetImport : AssetPostprocessor
{
    const string Root = "Assets/Resources/FreeAssets/";
    public const string MaterialFolder = Root + "Materials";

    void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith(Root + "Textures/")) return;
        var t = (TextureImporter)assetImporter;
        t.maxTextureSize = assetPath == PictureSheet ? 2048 : 1024;
        t.wrapMode = TextureWrapMode.Repeat;
        t.anisoLevel = 4;
        if (assetPath.Contains("_Normal")) t.textureType = TextureImporterType.NormalMap;
        if (IsLeafPicture(assetPath)) SetUpLeaves(t);
    }

    // ---------- The Garden's own textures and materials ----------

    const string GardenTextures = Root + "Textures/Garden/", GardenMaterials = MaterialFolder + "/Garden";
    const string GardenTable = GardenMaterials + "/materials.txt";
    const string PictureSheet = GardenTextures + "Pictures_Color.jpg"; // posters, screens and labels share one big sheet

    static bool IsLeafPicture(string path) => path.StartsWith(GardenTextures) && path.EndsWith(".png");

    /// <summary>Cut-out leaves: see-through edges, no wrapping, and leaves that don't thin out in the distance.</summary>
    static bool SetUpLeaves(TextureImporter t)
    {
        bool changed = !t.alphaIsTransparency || !t.mipMapsPreserveCoverage || t.wrapMode != TextureWrapMode.Clamp;
        t.alphaIsTransparency = true;
        t.mipMapsPreserveCoverage = true;
        t.alphaTestReferenceValue = 0.4f;
        t.wrapMode = TextureWrapMode.Clamp;
        return changed;
    }

    [InitializeOnLoadMethod]
    static void CheckGardenMaterials() => EditorApplication.delayCall += () =>
    {
        if (!File.Exists(GardenTable) || EditorApplication.isPlayingOrWillChangePlaymode) return;
        foreach (var line in File.ReadAllLines(GardenTable))
            if (line.Contains("|") && !File.Exists(GardenMaterials + "/" + line.Split('|')[0] + ".mat")) { MakeGardenMaterials(); return; }
    };

    /// <summary>Make (or bring up to date) every material listed in materials.txt, which garden_textures.py writes.</summary>
    [MenuItem("Robin/Make Garden Materials", priority = 62)]
    public static void MakeGardenMaterials()
    {
        if (!File.Exists(GardenTable)) return;
        Shader solid = Shader.Find("Robin/GardenSolid"), foliage = Shader.Find("Robin/Foliage");
        if (solid == null || foliage == null) { Debug.LogError("Garden materials: the garden shaders are missing."); return; }
        foreach (var file in Directory.GetFiles(GardenTextures, "*.png"))
        {
            var t = (TextureImporter)AssetImporter.GetAtPath(file.Replace('\\', '/'));
            if (t != null && SetUpLeaves(t)) t.SaveAndReimport();
        }
        var sheet = AssetImporter.GetAtPath(PictureSheet) as TextureImporter;
        if (sheet != null && sheet.maxTextureSize != 2048) { sheet.maxTextureSize = 2048; sheet.SaveAndReimport(); }
        float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        int made = 0, missing = 0;
        foreach (var line in File.ReadAllLines(GardenTable))
        {
            var p = line.Trim().Split('|');
            if (p.Length != 9 && p.Length != 10) continue; // a tenth column is the texture's size in metres, for PlainDress
            string path = GardenMaterials + "/" + p[0] + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            bool isNew = m == null;
            var shader = p[1] == "foliage" ? foliage : solid;
            if (isNew) m = new Material(shader) { name = p[0] };
            m.shader = shader;
            var tint = p[3].Split(' ');
            m.SetColor("_Color", new Color(F(tint[0]), F(tint[1]), F(tint[2]), 1f));
            m.SetFloat("_Glossiness", F(p[4]));
            if (p[2] != "-")
            {
                string start = p[2].StartsWith("/") ? Root + "Textures" + p[2] : GardenTextures + p[2];
                var colour = AssetDatabase.LoadAssetAtPath<Texture2D>(start + "_Color.jpg") ?? AssetDatabase.LoadAssetAtPath<Texture2D>(start + "_Color.png");
                if (colour == null) { Debug.LogWarning("Garden materials: no texture for " + p[0]); missing++; }
                m.SetTexture("_MainTex", colour);
                if (p[1] == "solid") m.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>(start + "_Normal.jpg"));
            }
            if (p[1] == "solid")
            {
                m.SetFloat("_Metallic", F(p[5]));
                m.SetFloat("_BumpScale", F(p[6]));
                m.SetFloat("_Glow", p.Length == 10 ? F(p[7]) : 0f);
            }
            else { m.SetFloat("_Wind", F(p[7])); m.SetFloat("_Cutoff", F(p[8])); }
            m.enableInstancing = true;
            if (isNew) AssetDatabase.CreateAsset(m, path); else EditorUtility.SetDirty(m);
            made++;
        }
        AssetDatabase.SaveAssets();
        Debug.Log("Garden materials: " + made + " ready, " + missing + " missing a texture.");
    }

    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith(Root + "Models/")) return;
        var m = (ModelImporter)assetImporter;
        m.importAnimation = false;
        m.importCameras = false;
        m.importLights = false;
        m.animationType = ModelImporterAnimationType.None;
    }

    void OnPreprocessAudio()
    {
        if (!assetPath.StartsWith(Root + "Audio/")) return;
        var a = (AudioImporter)assetImporter;
        var s = a.defaultSampleSettings;
        bool music = assetPath.Contains("/Music/");
        s.loadType = music ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
        s.compressionFormat = AudioCompressionFormat.Vorbis;
        s.quality = music ? 0.6f : 0.8f;
        a.defaultSampleSettings = s;
        a.forceToMono = !music;
    }

    static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
    {
        if (System.Array.IndexOf(imported, GardenTable) >= 0)
        {
            EditorApplication.delayCall -= MakeGardenMaterials;
            EditorApplication.delayCall += MakeGardenMaterials;
        }
        foreach (var p in imported)
            if (p.StartsWith(Root + "Textures/") && p.EndsWith("_Color.jpg"))
            {
                EditorApplication.delayCall -= MakeMaterials;
                EditorApplication.delayCall += MakeMaterials;
                return;
            }
    }

    /// <summary>One Standard material per texture set (colour + normal map), saved so builds include it.</summary>
    [MenuItem("Robin/Make Free Asset Materials", priority = 61)]
    public static void MakeMaterials()
    {
        if (!AssetDatabase.IsValidFolder(MaterialFolder)) AssetDatabase.CreateFolder(Root.TrimEnd('/'), "Materials");
        foreach (var path in Directory.GetFiles(Root + "Textures", "*_Color.jpg"))
        {
            string name = Path.GetFileNameWithoutExtension(path).Replace("_Color", "");
            string matPath = MaterialFolder + "/" + name + ".mat";
            if (AssetDatabase.LoadAssetAtPath<Material>(matPath) != null) continue;
            var color = AssetDatabase.LoadAssetAtPath<Texture2D>(path.Replace('\\', '/'));
            var normal = AssetDatabase.LoadAssetAtPath<Texture2D>(path.Replace('\\', '/').Replace("_Color", "_Normal"));
            if (color == null) continue;
            var m = new Material(Shader.Find("Standard")) { name = name };
            m.SetTexture("_MainTex", color);
            if (normal != null)
            {
                m.SetTexture("_BumpMap", normal);
                m.SetFloat("_BumpScale", 0.8f);
                m.EnableKeyword("_NORMALMAP");
            }
            m.SetFloat("_Glossiness", 0.12f);
            m.enableInstancing = true;
            AssetDatabase.CreateAsset(m, matPath);
        }
        AssetDatabase.SaveAssets();
    }
}
