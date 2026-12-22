using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Everything about one built level that the game needs at run time.</summary>
public class LevelWorld
{
    public LevelInfo level;
    public Transform root;
    public PlayerController robin, bear;
    public Camera camera;
    public BearViewCamera bearView; // the bear's mini screen (2 players only)
    public Color sky = new Color(0.58f, 0.80f, 0.96f);

    public int candyCount;
    public Vector3 robinStart, bearStart;
    public float startYaw;

    // Home: the robin starts in the nest and must come back once all the candy is found.
    public Vector3 nestCenter;
    public float nestRadius = 1.3f;
    public GameObject nestBeacon;

    // Hub only.
    public readonly List<HubDoor> doors = new List<HubDoor>();
    public readonly List<DisplayModel> displays = new List<DisplayModel>();
}

/// <summary>A playable level (or the hub): its name and how to build it.</summary>
public class LevelInfo
{
    public string id, title, blurb;
    public Color doorColor;
    public bool isHub;
    public bool lowGravity; // the Moon: floaty, high jumps
    public Action<LevelWorld> build;
}

/// <summary>The list of levels, in the order their doors appear in the hub.</summary>
public static class Levels
{
    public static readonly LevelInfo Hub = new LevelInfo
    {
        id = "hub", title = "Robin's Meadow", isHub = true, build = HubLevel.Build,
    };

    public static readonly LevelInfo[] All =
    {
        new LevelInfo { id = "garden", title = "The Garden", blurb = "Flower pots, a pond and the old oak.", doorColor = new Color(0.35f, 0.75f, 0.35f), build = GardenLevel.Build },
        new LevelInfo { id = "haunted", title = "Haunted House", blurb = "Mind the ghosts and the broken floor!", doorColor = new Color(0.45f, 0.30f, 0.65f), build = HauntedHouseLevel.Build },
        new LevelInfo { id = "softplay", title = "Soft Play", blurb = "Ball pit, trampolines and towers.", doorColor = new Color(1f, 0.55f, 0.20f), build = SoftPlayLevel.Build },
        new LevelInfo { id = "house", title = "The House", blurb = "You're tiny! Climb the sofa and the kitchen.", doorColor = new Color(0.30f, 0.60f, 0.90f), build = HouseLevel.Build },
        new LevelInfo { id = "upstairs", title = "Upstairs", blurb = "Bounce on the bed and climb to the top of the wardrobe.", doorColor = new Color(0.95f, 0.60f, 0.75f), build = UpstairsLevel.Build },
        new LevelInfo { id = "christmas", title = "Snowy Village", blurb = "Climb the Christmas tree. Watch out for the green yeti!", doorColor = new Color(0.85f, 0.15f, 0.20f), build = ChristmasLevel.Build },
        new LevelInfo { id = "woods", title = "The Woods", blurb = "Cross the river and climb to the treehouse.", doorColor = new Color(0.20f, 0.45f, 0.22f), build = WoodsLevel.Build },
        new LevelInfo { id = "pool", title = "Swimming Pool", blurb = "Splash, dive and slide. Mind the snappy crab!", doorColor = new Color(0.20f, 0.75f, 0.85f), build = PoolLevel.Build },
        new LevelInfo { id = "school", title = "School", blurb = "Desks, pencils and a paper aeroplane. Beware the stapler!", doorColor = new Color(0.95f, 0.80f, 0.20f), build = SchoolLevel.Build },
        new LevelInfo { id = "office", title = "The Office", blurb = "Spinny chairs and a photocopier. Dodge the robot vacuum!", doorColor = new Color(0.45f, 0.50f, 0.62f), build = OfficeLevel.Build },
        new LevelInfo { id = "florist", title = "The Florist", blurb = "Climb the giant sunflowers. Mind the busy bees!", doorColor = new Color(1f, 0.45f, 0.65f), build = FloristLevel.Build },
        new LevelInfo { id = "kitchen", title = "The Kitchen", blurb = "Ride the kettle steam. Look out for the wind-up toaster!", doorColor = new Color(0.40f, 0.70f, 0.62f), build = KitchenLevel.Build },
        new LevelInfo { id = "moon", title = "The Moon", blurb = "Low gravity! Float up the gantry to the rocket.", doorColor = new Color(0.55f, 0.55f, 0.75f), build = MoonLevel.Build, lowGravity = true },
        new LevelInfo { id = "kidsroom", title = "Kids' Bedroom", blurb = "Bunk beds, a toy train and a castle. Beware the clockwork robot!", doorColor = new Color(0.70f, 0.45f, 0.95f), build = KidsBedroomLevel.Build },
        new LevelInfo { id = "pirate", title = "Pirate Cove", blurb = "Climb the rigging and find the treasure. Beware the skeleton pirate!", doorColor = new Color(0.72f, 0.45f, 0.15f), build = PirateLevel.Build },
        new LevelInfo { id = "circus", title = "The Circus", blurb = "Walk the high wire and ride the carousel. Mind the cheeky lion!", doorColor = new Color(0.90f, 0.20f, 0.55f), build = CircusLevel.Build },
    };

    public static float BestTime(LevelInfo l) => PlayerPrefs.GetFloat("best_" + l.id, 0f);
    public static bool Completed(LevelInfo l) => BestTime(l) > 0f;

    /// <summary>Records a finish time; returns true if it is a new best.</summary>
    public static bool RecordTime(LevelInfo l, float seconds)
    {
        float best = BestTime(l);
        if (best > 0f && best <= seconds) return false;
        PlayerPrefs.SetFloat("best_" + l.id, seconds);
        PlayerPrefs.Save();
        return true;
    }
}

/// <summary>Shared building blocks for every level: lighting, players, camera, nest, candy, bouncy things.</summary>
public static class Kit
{
    public static readonly Color Gold = new Color(1f, 0.80f, 0.20f);
    public static readonly Color[] CandyColors =
    {
        new Color(1f, 0.42f, 0.70f), new Color(0.66f, 0.42f, 1f), new Color(0.30f, 0.85f, 1f),
        new Color(1f, 0.86f, 0.22f), new Color(0.55f, 0.95f, 0.30f), new Color(1f, 0.55f, 0.16f),
    };
    static readonly Color NestWood = new Color(0.66f, 0.48f, 0.30f);
    static readonly Color NestTwigs = new Color(0.46f, 0.32f, 0.20f);

    /// <param name="returningFrom">When building the hub after a level, the players start in front of that level's door.</param>
    public static LevelWorld Build(Transform parent, LevelInfo level, bool twoPlayers, LevelInfo returningFrom = null)
    {
        var world = new LevelWorld { level = level, root = Make.Group(level.title, parent) };
        Sfx.EnsureClips();
        level.build(world);
        LevelExtras.Add(world);
        Look.Apply(world);
        if (!level.isHub) world.nestBeacon = Beacon(world.root, world.nestCenter);
        else if (returningFrom != null)
        {
            foreach (var door in world.doors)
            {
                if (door.level != returningFrom) continue;
                Vector3 doorPos = door.transform.parent.position;
                Vector3 inward = new Vector3(-doorPos.x, 0f, -doorPos.z).normalized;
                Vector3 side = Vector3.Cross(Vector3.up, inward);
                world.robinStart = doorPos + inward * 3.2f + Vector3.up * 0.1f;
                world.bearStart = world.robinStart + side * 1.4f - inward * 0.4f;
                world.startYaw = Quaternion.LookRotation(inward).eulerAngles.y;
            }
        }

        world.robin = Robin(world.root, world.robinStart, world.startYaw);
        if (level.lowGravity) LowGravity(world.robin);
        world.camera = Camera(world.root, world.robin, world.sky);
        // Drifting specks in the air (not where it's already snowing, or in space).
        if (level.id != "christmas" && level.id != "moon")
            Motes.Create(world.root, world.camera.transform, level.isHub || level.id == "garden" || level.id == "woods" || level.id == "florist"
                ? new Color(1f, 0.95f, 0.7f) : new Color(0.95f, 0.95f, 1f), 45);
        if (twoPlayers)
        {
            world.bear = Bear(world.root, world.bearStart, world.startYaw);
            if (level.lowGravity) LowGravity(world.bear);
            world.bear.cameraTransform = world.camera.transform;
            world.bearView = BearViewCamera.Create(world.root, world.bear, world.camera, world.sky);
        }
        return world;
    }

    /// <summary>Moon gravity: jumps go much higher and everyone floats down slowly.</summary>
    static void LowGravity(PlayerController p)
    {
        p.gravity *= 0.4f;
        p.jumpHeight *= 1.8f;
        p.flapHeight *= 1.8f;
        p.glideFallSpeed *= 0.6f;
    }

    // ---------- lighting ----------

    public static void Lighting(LevelWorld w, Vector3 sunEuler, Color sunColor, float sunIntensity,
        Color ambientSky, Color ambientEquator, Color ambientGround, Color sky, float fogStart, float fogEnd, float shadowStrength = 0.65f)
    {
        var sun = new GameObject("Sun").AddComponent<Light>();
        sun.transform.SetParent(w.root, false);
        sun.type = LightType.Directional;
        sun.transform.rotation = Quaternion.Euler(sunEuler);
        sun.color = sunColor;
        sun.intensity = sunIntensity;
        sun.shadows = LightShadows.Soft;
        sun.shadowStrength = shadowStrength;
        sun.shadowBias = 0.04f;
        sun.shadowNormalBias = 0.35f;
        RenderSettings.sun = sun;
        RenderSettings.skybox = SkyMaterial(sky, -sun.transform.forward, sunColor);

        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = ambientSky;
        RenderSettings.ambientEquatorColor = ambientEquator;
        RenderSettings.ambientGroundColor = ambientGround;
        RenderSettings.fog = true;
        RenderSettings.fogMode = FogMode.Linear;
        RenderSettings.fogColor = sky;
        RenderSettings.fogStartDistance = fogStart;
        RenderSettings.fogEndDistance = fogEnd;
        QualitySettings.shadowDistance = 70f;
        QualitySettings.shadows = ShadowQuality.All;
        QualitySettings.shadowResolution = ShadowResolution.VeryHigh;
        QualitySettings.shadowCascades = 4;
        QualitySettings.antiAliasing = 4; // smooth edges
        QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable;
        QualitySettings.pixelLightCount = 8; // so glowing candy and candles light up what's around them
        w.sky = sky;
    }

    static Material skyMaterial;

    /// <summary>A gradient sky: a deeper shade overhead fading to the fog colour at the horizon, with a soft sun.</summary>
    static Material SkyMaterial(Color horizon, Vector3 sunDir, Color sunColor)
    {
        if (skyMaterial == null)
        {
            var shader = Shader.Find("Robin/GradientSky");
            if (shader == null || !shader.isSupported) return null;
            skyMaterial = new Material(shader) { name = "Gradient Sky", hideFlags = HideFlags.DontSave };
        }
        Color.RGBToHSV(horizon, out float h, out float s, out float v);
        Color top = Color.HSVToRGB(h, Mathf.Clamp01(s * 1.6f + 0.12f), v * 0.78f);
        skyMaterial.SetColor("_Top", top);
        skyMaterial.SetColor("_Horizon", horizon);
        skyMaterial.SetColor("_Bottom", horizon * 0.75f);
        skyMaterial.SetColor("_SunColor", sunColor * Mathf.Clamp01(v * 1.2f));
        skyMaterial.SetVector("_SunDir", sunDir);
        return skyMaterial;
    }

    /// <summary>A small flickering light, e.g. a candle flame or lamp.</summary>
    public static Light PointLight(Transform parent, Vector3 pos, Color color, float range, float intensity, bool flicker)
    {
        var go = new GameObject("Light");
        go.transform.SetParent(parent, false);
        go.transform.localPosition = pos;
        var l = go.AddComponent<Light>();
        l.type = LightType.Point;
        l.color = color;
        l.range = range;
        l.intensity = intensity;
        l.shadows = LightShadows.None;
        if (flicker) go.AddComponent<Flicker>();
        return l;
    }

    // ---------- players and camera ----------

    public static PlayerController Robin(Transform root, Vector3 at, float yaw)
    {
        var go = new GameObject("Robin");
        go.transform.SetParent(root, false);
        go.transform.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f));
        AddCharacterController(go, 0.9f, 0.3f);

        var robin = go.AddComponent<PlayerController>();
        robin.player = 0;
        robin.SpawnPoint = at;
        robin.jumpSound = Sfx.Jump;
        robin.flapSound = Sfx.Flap;
        Dress(robin);
        return robin;
    }

    /// <summary>Player 2: a little polar bear. It jumps a bit higher than the robin but cannot flap or glide.</summary>
    public static PlayerController Bear(Transform root, Vector3 at, float yaw)
    {
        var go = new GameObject("Polar Bear");
        go.transform.SetParent(root, false);
        go.transform.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f));
        AddCharacterController(go, 1.0f, 0.38f);

        var bear = go.AddComponent<PlayerController>();
        bear.player = 1;
        bear.SpawnPoint = at;
        bear.moveSpeed = 6f;
        bear.jumpHeight = 2.1f;
        bear.airFlaps = 0;
        bear.canGlide = false;
        bear.jumpSound = Sfx.BearJump;
        Dress(bear);
        return bear;
    }

    /// <summary>(Re)builds a player's body using the current outfit choices.</summary>
    public static void Dress(PlayerController p)
    {
        if (p.Model != null) UnityEngine.Object.Destroy(p.Model.gameObject);
        CharacterModel model = p.player == 0 ? (CharacterModel)RobinModel.Build(p.transform) : BearModel.Build(p.transform);
        model.transform.localPosition = new Vector3(0f, -0.04f, 0f);
        p.Model = model;
    }

    static void AddCharacterController(GameObject go, float height, float radius)
    {
        var cc = go.AddComponent<CharacterController>();
        cc.height = height;
        cc.radius = radius;
        cc.center = new Vector3(0f, height * 0.5f, 0f);
        cc.stepOffset = 0.3f;
        cc.slopeLimit = 50f;
        cc.skinWidth = 0.04f;
        cc.minMoveDistance = 0f;
    }

    static Camera Camera(Transform root, PlayerController robin, Color sky)
    {
        var go = new GameObject("Main Camera") { tag = "MainCamera" };
        go.transform.SetParent(root, false);
        var cam = go.AddComponent<Camera>();
        cam.clearFlags = RenderSettings.skybox != null ? CameraClearFlags.Skybox : CameraClearFlags.SolidColor;
        cam.backgroundColor = sky;
        cam.fieldOfView = 60f;
        cam.nearClipPlane = 0.1f;
        cam.farClipPlane = 400f;
        cam.allowHDR = true;
        cam.allowMSAA = true;
        go.AddComponent<AudioListener>();
        go.AddComponent<PrettyCamera>();

        var follow = go.AddComponent<ThirdPersonCamera>();
        follow.target = robin.transform;
        follow.Snap();
        robin.cameraTransform = go.transform;
        return cam;
    }

    // ---------- the nest ----------

    /// <summary>Builds the nest with its top at <paramref name="top"/>, and makes it the level's start and finish.</summary>
    public static void Nest(LevelWorld w, Vector3 top, float startYaw)
    {
        var g = Make.Group("Nest", w.root);
        Make.Cyl("Nest", top + Vector3.down * 0.6f, 1.3f, 0.6f, NestWood, g);
        for (int i = 0; i < 10; i++)
        {
            float a = i / 10f * Mathf.PI * 2f;
            Make.Ball("Twigs", top + new Vector3(Mathf.Cos(a) * 1.2f, 0.05f, Mathf.Sin(a) * 1.2f), new Vector3(0.6f, 0.3f, 0.6f), NestTwigs, g);
        }
        Color egg = new Color(0.55f, 0.82f, 0.88f);
        Make.Ball("Egg", top + new Vector3(0.6f, 0.1f, 0.5f), new Vector3(0.22f, 0.28f, 0.22f), egg, g, 0.5f);
        Make.Ball("Egg", top + new Vector3(0.3f, 0.1f, 0.8f), new Vector3(0.22f, 0.28f, 0.22f), egg, g, 0.5f);

        w.nestCenter = top;
        w.robinStart = top + Vector3.up * 0.1f;
        w.startYaw = startYaw;
    }

    /// <summary>A golden column of light over the nest, shown once all the candy is found.</summary>
    static GameObject Beacon(Transform root, Vector3 nest)
    {
        var beacon = Make.Group("Nest Beacon", root);
        beacon.position = nest;
        var column = Make.Prim(PrimitiveType.Cylinder, "Light Column", new Vector3(0f, 15f, 0f), new Vector3(0.25f, 15f, 0.25f), Gold, beacon, false);
        column.GetComponent<Renderer>().sharedMaterial = Make.Glow(Gold, 1.2f);
        column.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var ring = Make.Group("Sparkles", beacon);
        ring.localPosition = new Vector3(0f, 1.2f, 0f);
        for (int i = 0; i < 6; i++)
        {
            float a = i / 6f * Mathf.PI * 2f;
            var star = Make.Prim(PrimitiveType.Cube, "Sparkle", new Vector3(Mathf.Cos(a) * 1.5f, (i % 2) * 0.4f, Mathf.Sin(a) * 1.5f), Vector3.one * 0.22f, Gold, ring, false, new Vector3(45f, 0f, 45f));
            star.GetComponent<Renderer>().sharedMaterial = Make.Glow(Gold, 1.2f);
            star.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        ring.gameObject.AddComponent<Spin>().degreesPerSecond = 90f;
        PointLight(beacon, new Vector3(0f, 1.5f, 0f), Gold, 6f, 2f, false);
        if (Look.New) CustomDress.Shared(beacon); // the beacon is built after the level is dressed
        beacon.gameObject.SetActive(false);
        return beacon.gameObject;
    }

    // ---------- candy ----------

    /// <summary>Ordinary sweets, in cycling colours and styles.</summary>
    public static void Sweets(LevelWorld w, params Vector3[] spots)
    {
        var g = CandyGroup(w);
        foreach (var p in spots)
        {
            int i = w.candyCount;
            Candy.Create(p, i % 3 == 2 ? Candy.Style.Lollipop : Candy.Style.Wrapped, CandyColors[i % CandyColors.Length], g);
            w.candyCount++;
        }
    }

    /// <summary>Big golden sweets, usually in the hardest spots.</summary>
    public static void Golden(LevelWorld w, params Vector3[] spots)
    {
        var g = CandyGroup(w);
        foreach (var p in spots)
        {
            Candy.Create(p, Candy.Style.Golden, Gold, g);
            w.candyCount++;
        }
    }

    static Transform CandyGroup(LevelWorld w)
    {
        var existing = w.root.Find("Candy");
        return existing != null ? existing : Make.Group("Candy", w.root);
    }

    // ---------- bouncy, moving and slow things ----------

    /// <summary>A springy pad. <paramref name="visual"/> is what wobbles when bounced on.</summary>
    public static BouncePad Bouncer(Transform parent, Vector3 bottom, float radius, float height, float launchSpeed, Transform visual)
    {
        var pad = Make.Cyl("Bounce Pad", bottom, radius, height, Color.white, parent);
        pad.GetComponent<Renderer>().enabled = false;
        var bounce = pad.AddComponent<BouncePad>();
        bounce.launchSpeed = launchSpeed;
        bounce.visual = visual;
        return bounce;
    }

    public static MovingPlatform Mover(GameObject go, Vector3 a, Vector3 b, float period)
    {
        go.transform.position = a;
        var mp = go.AddComponent<MovingPlatform>();
        mp.pointA = a;
        mp.pointB = b;
        mp.period = period;
        return mp;
    }

    /// <summary>An area that slows players down (pond water, ball pit).</summary>
    public static void SlowZone(Transform parent, Vector3 center, Vector3 size, Color splash)
    {
        var go = new GameObject("Slow Zone");
        go.transform.SetParent(parent, false);
        go.transform.localPosition = center;
        var box = go.AddComponent<BoxCollider>();
        box.size = size;
        box.isTrigger = true;
        go.AddComponent<Rigidbody>().isKinematic = true;
        go.AddComponent<Water>().splashColor = splash;
    }

    /// <summary>Four walls around a rectangle, plus tall invisible walls so nobody can leave.</summary>
    public static void Room(Transform parent, Vector2 min, Vector2 max, float height, float thickness, Color color)
    {
        var g = Make.Group("Walls", parent);
        float cx = (min.x + max.x) * 0.5f, cz = (min.y + max.y) * 0.5f;
        float w = max.x - min.x + thickness * 2f, d = max.y - min.y + thickness * 2f;
        Make.Box("Wall N", new Vector3(cx, height * 0.5f, max.y + thickness * 0.5f), new Vector3(w, height, thickness), color, g);
        Make.Box("Wall S", new Vector3(cx, height * 0.5f, min.y - thickness * 0.5f), new Vector3(w, height, thickness), color, g);
        Make.Box("Wall E", new Vector3(max.x + thickness * 0.5f, height * 0.5f, cz), new Vector3(thickness, height, d), color, g);
        Make.Box("Wall W", new Vector3(min.x - thickness * 0.5f, height * 0.5f, cz), new Vector3(thickness, height, d), color, g);
        float top = height + 20f;
        Make.Wall("Invisible N", new Vector3(cx, top, max.y + thickness * 0.5f), new Vector3(w, 40f, thickness), g);
        Make.Wall("Invisible S", new Vector3(cx, top, min.y - thickness * 0.5f), new Vector3(w, 40f, thickness), g);
        Make.Wall("Invisible E", new Vector3(max.x + thickness * 0.5f, top, cz), new Vector3(thickness, 40f, d), g);
        Make.Wall("Invisible W", new Vector3(min.x - thickness * 0.5f, top, cz), new Vector3(thickness, 40f, d), g);
    }
}
