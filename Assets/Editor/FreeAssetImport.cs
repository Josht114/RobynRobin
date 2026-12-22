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
        t.maxTextureSize = 1024;
        t.wrapMode = TextureWrapMode.Repeat;
        t.anisoLevel = 4;
        if (assetPath.Contains("_Normal")) t.textureType = TextureImporterType.NormalMap;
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
