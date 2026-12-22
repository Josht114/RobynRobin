using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Extra Kenney models dotted round each level in the New look: giant fruit in the kitchen, teddies in the
/// bedrooms, mushrooms and stumps in the woods, snowmen in the village, satellite dishes on the Moon.
/// Every spot is checked first: floor underneath, nothing already there (including sweets, switches, water and
/// the nest), and well away from where the players start, so the levels play exactly as before.
/// </summary>
public static class Scenery
{
    struct Deco
    {
        public string path;
        public float height;
        public int count;
        public bool solid;   // gets a collider (small flowers and grass don't)
        public float edge;   // how far in from the edge it may go
        public bool anyYaw;  // turn to any angle (nature) rather than square to the walls (furniture)
    }

    static Deco D(string path, float height, int count = 1, bool solid = true, float edge = 4.5f, bool anyYaw = false)
        => new Deco { path = path, height = height, count = count, solid = solid, edge = edge, anyYaw = anyYaw };
    static Deco N(string path, float height, int count = 1, bool solid = true, float edge = 30f)
        => D(path, height, count, solid, edge, true);

    struct Area
    {
        public Vector2 min, max;
        public float circle; // > 0: a round level of this radius instead
        public float hole;   // round levels: keep out of the middle
    }

    static Area Rect(float x0, float z0, float x1, float z1) => new Area { min = new Vector2(x0, z0), max = new Vector2(x1, z1) };
    static Area Round(float r, float hole) => new Area { min = new Vector2(-r, -r), max = new Vector2(r, r), circle = r, hole = hole };

    static bool Lookup(string id, out Area area, out Deco[] decos)
    {
        switch (id)
        {
            case "hub":
                area = Round(12.5f, 5f);
                decos = new[] { N("Nature/flower_purpleA", 0.9f, 4, false), N("Nature/flower_yellowA", 0.9f, 4, false), N("Nature/mushroom_redGroup", 0.6f, 3, false), N("Nature/grass_large", 0.6f, 6, false) };
                return true;
            case "garden":
                area = Rect(-29f, -29f, 29f, 29f);
                decos = new[]
                {
                    N("Custom/Garden/tree_a", 9f, 2, true, 6f), N("Custom/Garden/tree_b", 8f, 2, true, 6f), N("Custom/Garden/bush_a", 2f, 3),
                    N("Custom/Garden/bush_b", 1.6f, 4), N("Custom/Garden/toadstools", 0.7f, 6, false), N("Custom/Garden/rocks", 0.9f, 3),
                    N("Custom/Garden/stump", 0.9f, 2), N("Custom/Garden/log", 0.9f, 2), N("Custom/Garden/signpost", 1.7f, 1), N("Custom/Garden/clump_red", 0.85f, 6, false),
                    N("Custom/Garden/clump_yellow", 0.75f, 6, false), N("Custom/Garden/grass_tuft", 0.7f, 16, false),
                };
                return true;
            case "woods":
                area = Rect(-29f, -29f, 29f, 29f);
                decos = new[]
                {
                    N("Nature/tree_pineTallA_detailed", 10f, 3, true, 6f), N("Nature/tree_detailed", 9f, 3, true, 6f), N("Nature/tree_fat", 8f, 2, true, 6f),
                    N("Nature/plant_bushDetailed", 2f, 4), N("Nature/mushroom_redGroup", 0.7f, 6, false), N("Nature/mushroom_redTall", 1f, 3, false),
                    N("Nature/rock_largeA", 2f, 3), N("Nature/stone_tallC", 3f, 2), N("Nature/stump_old", 1.2f, 3), N("Nature/log_stack", 1.6f, 2),
                    N("Nature/tent_smallOpen", 3f, 1), N("Nature/campfire_stones", 1f, 1), N("Nature/grass_large", 0.8f, 8, false),
                };
                return true;
            case "christmas":
                area = Rect(-24f, -24f, 24f, 24f);
                decos = new[]
                {
                    N("Holiday/snowman", 3f, 2), N("Holiday/reindeer", 3.2f, 2), N("Holiday/sled", 1.3f), N("Holiday/candy-cane-red", 2.6f, 2),
                    N("Holiday/candy-cane-green", 2.6f), N("Holiday/gingerbread-man", 2.6f), N("Holiday/gingerbread-woman", 2.6f),
                    N("Holiday/nutcracker", 3.6f), N("Holiday/present-a-round", 1.4f, 2), N("Holiday/present-b-rectangle", 1.2f, 2),
                    N("Holiday/snow-pile", 1f, 3, false), N("Holiday/rocks-medium", 1.2f, 2), N("Holiday/tree-snow-a", 6f, 2, true, 5f),
                    N("Holiday/tree-snow-b", 5f, 2, true, 5f), N("Holiday/bench", 1.6f), N("Holiday/lantern", 1.6f, 2),
                };
                return true;
            case "moon":
                area = Round(26f, 0f);
                decos = new[]
                {
                    N("Space/rocks", 1.5f, 3), N("Space/rocksTall", 4f, 2), N("Space/rocksOre", 1.5f, 2), N("Space/meteorFull", 2f, 2),
                    N("Space/satelliteDishLarge", 6f, 1, true, 8f), N("Space/satelliteDish", 4f, 1, true, 8f), N("Space/alien", 2f, 2),
                    N("Space/astronaut", 2.2f), N("Space/spaceCraft2", 4f, 1, true, 8f), N("Space/barrel", 1.2f, 2), N("Space/robot", 2.5f),
                };
                return true;
            case "house":
                area = Rect(-18f, -15f, 18f, 15f);
                decos = new[]
                {
                    D("Furniture/pottedPlant", 4.5f, 2), D("Furniture/lampRoundFloor", 8f), D("Furniture/bear", 2.4f), D("Furniture/books", 0.9f, 2),
                    D("Furniture/cardboardBoxOpen", 2f), D("Furniture/radio", 1.3f), D("Furniture/speaker", 3.2f), D("Furniture/trashcan", 2.6f),
                    N("Food/apple", 0.6f, 2, true, 6f),
                };
                return true;
            case "upstairs":
                area = Rect(-15f, -15f, 15f, 15f);
                decos = new[]
                {
                    D("Furniture/bear", 2.5f), D("Furniture/pillow", 0.7f), D("Furniture/lampSquareFloor", 8f), D("Furniture/pottedPlant", 4.5f),
                    D("Furniture/cardboardBoxClosed", 2f), D("Furniture/coatRackStanding", 8f), D("Furniture/books", 0.9f, 2), D("Furniture/plantSmall1", 1.6f),
                };
                return true;
            case "haunted":
                area = Rect(-20f, -20f, 20f, 20f);
                decos = new[]
                {
                    N("Food/pumpkin", 1.4f, 4, true, 5f), D("Holiday/lantern", 1.6f, 3), D("Furniture/chairRounded", 4.5f), D("Furniture/bookcaseOpenLow", 5f),
                    D("Nature/statue_head", 2.2f), N("Nature/mushroom_tanGroup", 0.6f, 2, false, 5f), D("Furniture/coatRackStanding", 8f),
                };
                return true;
            case "softplay":
                area = Rect(-18f, -18f, 18f, 18f);
                decos = new[]
                {
                    D("Furniture/bear", 3f, 2), N("Food/donut-sprinkles", 1.2f, 2, true, 5f), D("Food/lollypop", 3f, 2), D("Food/cupcake", 2f, 2),
                    D("Holiday/present-a-round", 1.6f, 2), D("Food/ice-cream-cne", 2.4f),
                };
                return true;
            case "kitchen":
                area = Rect(-18f, -15f, 18f, 15f);
                decos = new[]
                {
                    N("Food/watermelon", 1.6f, 1, true, 6f), D("Food/pineapple", 2.4f), D("Food/bread", 1f), D("Food/cake-birthday", 2f),
                    D("Food/pot", 1.5f), D("Food/carton", 2.2f), N("Food/apple", 0.6f, 2, true, 6f), N("Food/banana", 0.5f, 1, true, 6f),
                    D("Furniture/trashcan", 2.8f), N("Food/frying-pan", 0.6f, 1, true, 6f), D("Food/cheese", 0.8f), D("Food/croissant", 0.6f),
                };
                return true;
            case "office":
                area = Rect(-18f, -15f, 18f, 15f);
                decos = new[]
                {
                    D("Furniture/pottedPlant", 4.5f, 2), D("Furniture/plantSmall2", 2f), D("Furniture/trashcan", 2.6f, 2), D("Furniture/cardboardBoxClosed", 2.2f, 2),
                    D("Furniture/coatRackStanding", 8f), D("Food/mug", 1.2f), D("Furniture/speaker", 3f), D("Furniture/lampSquareFloor", 8f),
                    D("Furniture/books", 0.9f, 2), D("Food/cup-coffee", 1f),
                };
                return true;
            case "school":
                area = Rect(-18f, -15f, 18f, 15f);
                decos = new[]
                {
                    D("Furniture/books", 1f, 3), N("Food/apple", 0.7f, 2, true, 6f), D("Furniture/bookcaseOpenLow", 5f), D("Furniture/trashcan", 2.6f),
                    D("Furniture/pottedPlant", 4.5f), D("Furniture/cardboardBoxOpen", 2f), D("Food/carton", 1.6f, 2), D("Furniture/coatRackStanding", 8f),
                };
                return true;
            case "florist":
                area = Rect(-17f, -14f, 17f, 14f);
                decos = new[]
                {
                    N("Nature/flower_purpleA", 1.4f, 2, false, 6f), N("Nature/flower_redA", 1.4f, 2, false, 6f), N("Nature/flower_yellowA", 1.4f, 2, false, 6f),
                    N("Nature/flower_purpleC", 1.2f, 2, false, 6f), N("Nature/flower_redC", 1.2f, 2, false, 6f), N("Nature/flower_yellowC", 1.2f, 2, false, 6f),
                    N("Nature/plant_bush", 2f, 1, true, 6f), N("Nature/plant_bushDetailed", 2.2f, 1, true, 6f), D("Furniture/pottedPlant", 4.5f, 2),
                    D("Furniture/plantSmall1", 2f), D("Furniture/plantSmall2", 2f), D("Furniture/plantSmall3", 2f), D("Nature/pot_large", 2.5f),
                    N("Nature/grass_large", 1f, 3, false, 6f),
                };
                return true;
            case "kidsroom":
                area = Rect(-16f, -13f, 16f, 13f);
                decos = new[]
                {
                    D("Furniture/bear", 3f), D("Holiday/train-locomotive", 2.2f), D("Holiday/train-wagon", 1.8f), D("Holiday/nutcracker", 3.6f),
                    D("Holiday/present-b-round", 1.5f), D("Space/robot", 3f), D("Space/spaceCraft1", 2.2f), D("Food/lollypop", 2.6f),
                    D("Furniture/books", 0.9f), D("Space/astronaut", 2.4f), D("Furniture/pillow", 0.7f), D("Holiday/gingerbread-man", 2.4f),
                };
                return true;
            case "pool":
                area = Rect(-20f, -15f, 20f, 15f);
                decos = new[]
                {
                    D("Nature/tree_palmTall", 9f, 2), D("Furniture/pottedPlant", 4.5f, 2), D("Food/ice-cream-cne", 2.4f), D("Food/soda-can", 1.2f),
                    N("Food/watermelon", 1.4f, 1, true, 5f), D("Furniture/plantSmall3", 2f),
                };
                return true;
            case "pirate":
                area = Rect(-29f, -29f, 29f, -9.5f); // just the beach
                decos = new[]
                {
                    N("Pirate/palm-detailed-straight", 8f, 2), N("Nature/tree_palmTall", 7f, 2), N("Pirate/rocks-sand-a", 1.6f, 3),
                    N("Pirate/boat-row-small", 1.4f), N("Pirate/crate-bottles", 1.3f, 2), N("Pirate/barrel", 1.3f, 3),
                    N("Pirate/flag-pirate", 4f), N("Survival/bucket", 0.9f), N("Survival/tool-shovel", 1.2f), N("Nature/plant_flatTall", 1f, 4, false),
                };
                return true;
            case "circus":
                area = Round(24f, 9.5f);
                // all close to the wall, clear of the lion, the ball and the trapeze
                decos = new[]
                {
                    N("Pets/animal-giraffe", 3.6f, 1, true, 4f), N("Pets/animal-monkey", 1.3f, 2, true, 6.5f), N("Pets/animal-dog", 1.1f, 2, true, 6.5f),
                    N("Food/ice-cream-cne", 2f, 1, true, 5f), N("Food/lollypop", 2.2f, 2, true, 5f), N("Food/donut-sprinkles", 1f, 1, true, 6.5f),
                    N("ToyCars/vehicle-vintage-racer", 1.4f, 1, true, 6.5f), N("Holiday/present-a-cube", 1.2f, 2, true, 6f), N("Holiday/present-b-round", 1.1f, 1, true, 6f),
                };
                return true;
        }
        area = default;
        decos = null;
        return false;
    }

    public static void Add(LevelWorld w)
    {
        if (!Lookup(w.level.id, out var area, out var decos)) return;
        decos = System.Linq.Enumerable.ToArray(System.Linq.Enumerable.Concat(decos, More(w.level.id)));
        var g = Make.Group("Scenery", w.root);
        var rng = new System.Random(w.level.id.GetHashCode() * 31 + 7);

        // Places that must stay clear: where everyone starts, the nest, every sweet, and the hub's doors.
        var keepClear = new List<(Vector3 at, float radius)>
        {
            (w.robinStart, 4f), (w.bearStart, 4f), (w.nestCenter, 4.5f),
        };
        foreach (var c in w.root.GetComponentsInChildren<Candy>(true)) keepClear.Add((c.transform.position, 2.5f));
        foreach (var d in w.doors) keepClear.Add((d.transform.position, 5f));

        Backdrop(w, g);
        foreach (var deco in decos)
            for (int n = 0; n < deco.count; n++)
            {
                var prop = Props.Spawn(deco.path, g);
                if (prop == null) break;
                if (!Place(prop, deco, area, rng, keepClear)) Object.Destroy(prop);
            }
    }

    /// <summary>The second batch of Kenney packs: graveyard, pets, toy cars, survival, pirate, boats, platformer, arena.</summary>
    static Deco[] More(string id)
    {
        switch (id)
        {
            case "hub": return new[] { N("Pets/animal-bunny", 0.9f, 2, true, 8f), N("Pets/animal-chick", 0.6f, 2, true, 8f) };
            case "garden": return new[] { N("Custom/Garden/garden_gnome", 1.4f, 3), N("Custom/Garden/bird_house", 3.2f, 2, true, 6f), N("Custom/Garden/bunny", 0.9f, 2), N("Custom/Garden/cat", 1f), N("Custom/Garden/dog", 1.1f), N("Custom/Garden/planter", 1.2f, 2) };
            case "woods": return new[]
            {
                N("Survival/tent", 3f, 1, true, 8f), N("Survival/campfire-pit", 1f, 1, true, 8f), N("Survival/tool-axe", 1.2f), N("Survival/bucket", 0.9f),
                N("Survival/barrel", 1.3f), N("Survival/tree-autumn", 8f, 2, true, 6f), N("Survival/tree-log", 1f, 2), N("Survival/resource-wood", 1f, 2),
                N("Survival/signpost", 2f), N("Survival/workbench", 1.6f), N("Pets/animal-bunny", 0.9f, 2), N("Pets/animal-monkey", 1.2f),
            };
            case "haunted": return new[]
            {
                N("Graveyard/gravestone-round", 1.6f, 2, true, 5f), N("Graveyard/gravestone-cross", 2f, 2, true, 5f), N("Graveyard/gravestone-decorative", 1.8f, 1, true, 5f),
                N("Graveyard/gravestone-broken", 1.2f, 1, true, 5f), D("Graveyard/candle-multiple", 1.4f, 3), D("Graveyard/candle", 1f, 2),
                N("Graveyard/pumpkin-carved", 1.3f, 3, true, 5f), N("Graveyard/pumpkin-tall-carved", 1.6f, 1, true, 5f), D("Graveyard/urn-round", 1.6f, 2),
                D("Graveyard/coffin-old", 1.2f), D("Graveyard/character-ghost", 2.4f), D("Graveyard/character-skeleton", 2.4f), D("Graveyard/lantern-candle", 1.4f, 2),
                D("Graveyard/fire-basket", 2f), D("Graveyard/bench-damaged", 1.6f), N("Graveyard/cross-wood", 2f, 1, true, 5f),
            };
            case "softplay": return new[]
            {
                N("ToyCars/vehicle-racer", 1.4f, 1, true, 6f), N("ToyCars/vehicle-monster-truck", 2f, 1, true, 6f), N("ToyCars/vehicle-truck", 1.8f, 1, true, 6f),
                N("Pets/animal-elephant", 2.4f, 1, true, 6f), N("Pets/animal-giraffe", 3.4f, 1, true, 6f), N("Pets/animal-lion", 2f, 1, true, 6f), D("Arena/trophy", 2f),
            };
            case "house": return new[] { N("Pets/animal-cat", 1.6f, 1, true, 6f), N("Pets/animal-dog", 1.8f, 1, true, 6f) };
            case "upstairs": return new[] { N("Pets/animal-cat", 1.6f, 1, true, 6f), N("ToyCars/vehicle-vintage-racer", 1.4f, 1, true, 6f), D("Survival/box-open", 2f) };
            case "kitchen": return new[] { N("Pets/animal-cat", 1.6f, 1, true, 6f), D("Survival/bucket", 1.8f), D("Pirate/crate-bottles", 2.2f) };
            case "office": return new[] { D("Survival/box-large", 2.4f), D("Survival/box-open", 2f), N("Pets/animal-parrot", 1.4f, 1, true, 6f) };
            case "school": return new[] { D("Arena/trophy", 2.2f), D("Arena/statue", 4f), N("Pets/animal-chick", 1f, 1, true, 6f), N("Pets/animal-bunny", 1.2f, 1, true, 6f), D("Platformer/sign", 2f) };
            case "florist": return new[] { D("Suburban/planter", 2f, 2), N("Pets/animal-caterpillar", 1f, 1, true, 6f), D("Survival/bucket", 1.6f, 2) };
            case "kidsroom": return new[]
            {
                N("ToyCars/vehicle-racer", 1.2f, 1, true, 6f), N("ToyCars/vehicle-monster-truck", 1.8f, 1, true, 6f), N("ToyCars/vehicle-suv", 1.4f, 1, true, 6f),
                N("ToyCars/vehicle-speedster", 1.2f, 1, true, 6f), N("Pets/animal-pig", 1.4f, 1, true, 6f), N("Pets/animal-elephant", 2f, 1, true, 6f),
                D("Pirate/chest", 1.8f), D("Pirate/flag-pirate", 4f),
            };
            case "pool": return new[]
            {
                D("Watercraft/buoy", 1.4f, 2), D("Watercraft/buoy-flag", 2.4f), D("Watercraft/boat-row-small", 1.4f), D("Pirate/palm-detailed-straight", 9f, 1),
                N("Pets/animal-fish", 1f, 1, true, 5f), D("Pirate/barrel", 1.6f),
            };
            case "christmas": return new[] { N("Platformer/treeSnow", 5f, 2, true, 5f), N("Pets/animal-bunny", 0.9f, 2), D("Pirate/barrel", 1.3f) };
            case "moon": return new[] { N("Pirate/cannon", 1.6f), N("Platformer/crate", 1.2f, 2) };
            case "pirate": return new[] { N("Pets/animal-monkey", 1.1f, 2), N("Pets/animal-parrot", 0.9f), N("Survival/signpost", 2f), N("Survival/campfire-pit", 0.9f) };
            case "circus": return new[] { N("Arena/trophy", 1.8f, 1, true, 5f), N("Survival/barrel", 1.3f, 2, true, 5f), N("Survival/box-open", 1.2f, 1, true, 5f), N("Pets/animal-bunny", 0.9f, 2, true, 6.5f) };
        }
        return new Deco[0];
    }

    /// <summary>Things far outside the play area, just to look at: houses beyond the Garden fence.</summary>
    static void Backdrop(LevelWorld w, Transform g)
    {
        if (w.level.id != "garden") return;
        string[] houses = { "Custom/Garden/house_a", "Custom/Garden/house_b" };
        for (int i = 0; i < 9; i++)
        {
            float ang = (i / 9f) * Mathf.PI * 2f + 0.3f;
            var at = new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang)) * 46f;
            var prop = Props.Spawn(houses[i % houses.Length], g);
            if (prop == null) return;
            float yaw = Quaternion.LookRotation(-at).eulerAngles.y;
            Props.FitStanding(prop, at + Vector3.down * 0.5f, yaw, 11f);
            var tree = Props.Spawn(i % 2 == 0 ? "Custom/Garden/tree_a" : "Custom/Garden/tree_b", g);
            if (tree != null) Props.FitStanding(tree, at * 0.87f + Quaternion.Euler(0f, 90f, 0f) * at.normalized * 6f + Vector3.down * 0.5f, yaw, 9f);
        }
    }

    static bool Place(GameObject prop, Deco deco, Area area, System.Random rng, List<(Vector3 at, float radius)> keepClear)
    {
        for (int attempt = 0; attempt < 60; attempt++)
        {
            Vector2 p = RandomSpot(area, deco.edge, rng);
            float yaw = deco.anyYaw ? (float)rng.NextDouble() * 360f : FaceIn(area, p) + (float)(rng.NextDouble() * 30.0 - 15.0);
            float height = deco.height * (0.9f + (float)rng.NextDouble() * 0.25f);
            Vector2 foot = Props.FitStanding(prop, new Vector3(p.x, 0f, p.y), yaw, height);
            float half = Mathf.Max(foot.x, foot.y) * 0.5f;

            if (!Inside(area, p, half + 0.6f)) continue;
            bool clear = true;
            foreach (var k in keepClear)
                if (new Vector2(k.at.x - p.x, k.at.z - p.y).magnitude < k.radius + half) { clear = false; break; }
            if (!clear) continue;
            if (!OnFloor(p, half)) continue;

            // Nothing solid or trigger-shaped (sweets, switches, water, cannons) in the space it would fill,
            // with room to walk round it.
            var centre = new Vector3(p.x, 0.15f + height * 0.5f, p.y);
            var extents = new Vector3(half + 0.7f, height * 0.5f, half + 0.7f);
            if (Physics.CheckBox(centre, extents, Quaternion.identity, ~0, QueryTriggerInteraction.Collide)) continue;

            if (Props.HasMiddleTrunk(prop))
            {
                float tall = height / prop.transform.lossyScale.y; // the tree's height at its own size
                Props.AddTrunk(prop, tall * 0.05f, tall * 0.45f);
            }
            else if (deco.solid) Props.AddCollider(prop);
            Physics.SyncTransforms();
            return true;
        }
        return false;
    }

    static Vector2 RandomSpot(Area a, float edge, System.Random rng)
    {
        if (a.circle > 0f)
        {
            float inner = Mathf.Max(a.hole, a.circle - edge);
            float r = inner + (float)rng.NextDouble() * (a.circle - inner);
            float ang = (float)rng.NextDouble() * Mathf.PI * 2f;
            return new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * r;
        }
        // Pick a side, then a spot up to `edge` in from it.
        float d = (float)rng.NextDouble() * edge;
        float t = (float)rng.NextDouble();
        switch (rng.Next(4))
        {
            case 0: return new Vector2(Mathf.Lerp(a.min.x, a.max.x, t), a.min.y + d);
            case 1: return new Vector2(Mathf.Lerp(a.min.x, a.max.x, t), a.max.y - d);
            case 2: return new Vector2(a.min.x + d, Mathf.Lerp(a.min.y, a.max.y, t));
            default: return new Vector2(a.max.x - d, Mathf.Lerp(a.min.y, a.max.y, t));
        }
    }

    static bool Inside(Area a, Vector2 p, float margin)
    {
        if (a.circle > 0f) return p.magnitude < a.circle - margin && p.magnitude > a.hole;
        return p.x > a.min.x + margin && p.x < a.max.x - margin && p.y > a.min.y + margin && p.y < a.max.y - margin;
    }

    /// <summary>Turned to face into the room from the nearest wall.</summary>
    static float FaceIn(Area a, Vector2 p)
    {
        float left = p.x - a.min.x, right = a.max.x - p.x, back = p.y - a.min.y, front = a.max.y - p.y;
        float m = Mathf.Min(Mathf.Min(left, right), Mathf.Min(back, front));
        if (m == back) return 0f;
        if (m == front) return 180f;
        if (m == left) return 90f;
        return 270f;
    }

    /// <summary>Plain floor at ground level under the middle and all four corners (not a pond, river or ledge).</summary>
    static bool OnFloor(Vector2 p, float half)
    {
        for (int i = 0; i < 5; i++)
        {
            Vector2 q = i == 0 ? p : p + new Vector2(i % 2 == 0 ? half : -half, i < 3 ? half : -half);
            if (!Physics.Raycast(new Vector3(q.x, 40f, q.y), Vector3.down, out var hit, 60f, ~0, QueryTriggerInteraction.Ignore)) return false;
            if (hit.point.y < -0.25f || hit.point.y > 0.3f) return false;
        }
        return true;
    }
}
