using UnityEngine;

/// <summary>
/// Balloons, bubble wands, cannons and butterflies dotted round the meadow and the levels, for extra fun.
/// Spots are picked to be in open space, clear of the climbs.
/// </summary>
public static class LevelExtras
{
    static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);

    public static void Add(LevelWorld w)
    {
        var g = Make.Group("Extras", w.root);
        switch (w.level.id)
        {
            case "hub":
                Toys.Balloons(g, V(3f, 2.2f, -4f), V(-3f, 2.4f, -4.5f), V(6f, 2.6f, 4f), V(-6f, 2.8f, 5f));
                BubbleWand.Create(g, V(4f, 2.8f, 0f));
                Cannon.Create(g, V(6f, 0f, -11f), V(0f, 2.05f, 2f), new Color(0.3f, 0.3f, 0.35f));
                Toys.Butterflies(g, V(-8f, 1.3f, -2f), V(9f, 1.3f, -5f), V(3f, 1.5f, 9f), V(-4f, 1.4f, 9f));
                break;
            case "garden":
                Toys.Balloons(g, V(20f, 2.6f, -16f), V(-22f, 2.6f, -18f), V(0f, 2.6f, -16f));
                Toys.Butterflies(g, V(0f, 1.2f, -12f), V(20f, 1.2f, -14f), V(-21f, 1.4f, -17f), V(-4f, 1.3f, -14f));
                break;
            case "haunted":
                Toys.Balloons(g, V(-10f, 2.6f, 0f), V(14f, 2.6f, -16f));
                break;
            case "softplay":
                Toys.Balloons(g, V(6f, 2.6f, 2f), V(-6f, 2.8f, 1f), V(15f, 2.6f, -14f), V(-15f, 2.6f, -15f));
                BubbleWand.Create(g, V(0f, 3f, 0f));
                break;
            case "house":
                Toys.Balloons(g, V(-3f, 2.6f, 5f), V(12f, 2.6f, 12f), V(-14f, 2.6f, -12f), V(3f, 2.6f, 10f));
                break;
            case "upstairs":
                Toys.Balloons(g, V(-10f, 2.6f, 0f), V(6f, 2.6f, -12f), V(12f, 2.6f, 2f));
                BubbleWand.Create(g, V(-3f, 3f, -7f));
                break;
            case "woods":
                Toys.Butterflies(g, V(0f, 1.2f, -6f), V(8f, 1.3f, -18f), V(2f, 1.2f, 20f), V(-10f, 1.4f, 22f), V(16f, 1.3f, -14f));
                break;
            case "pool":
                Toys.Balloons(g, V(-14f, 2.6f, 4f), V(16f, 2.6f, -12f), V(14f, 2.6f, 10f));
                BubbleWand.Create(g, V(1f, 3f, -1f));
                break;
            case "school":
                Toys.Balloons(g, V(0f, 2.6f, -10f), V(-12f, 2.6f, -12f), V(12f, 2.6f, 12f), V(-12f, 2.6f, 4f));
                break;
            case "office":
                Toys.Balloons(g, V(14f, 2.6f, 0f), V(-14f, 2.6f, 0f), V(12f, 2.6f, 10f));
                break;
            case "florist":
                Toys.Butterflies(g, V(0f, 1.3f, 0f), V(-12f, 1.3f, 6f), V(14f, 1.3f, 12f), V(0f, 1.5f, -8f), V(8f, 3.5f, -6f));
                BubbleWand.Create(g, V(6f, 3f, 11f));
                break;
            case "kitchen":
                Toys.Balloons(g, V(-10f, 2.6f, -6f), V(8f, 2.6f, 6f), V(-8f, 2.6f, 6f));
                BubbleWand.Create(g, V(0f, 6.8f, 12f)); // soap bubbles over the sink
                break;
            case "moon":
                Cannon.Create(g, V(-4f, 0f, -12f), V(-14f, 5.7f, 12f), new Color(0.85f, 0.85f, 0.9f));
                break;
            case "kidsroom":
                Toys.Balloons(g, V(-8f, 2.6f, 2f), V(9f, 2.6f, 3f), V(-14f, 2.6f, 0f));
                BubbleWand.Create(g, V(-2f, 3.2f, 10f));
                Cannon.Create(g, V(6f, 0f, 9f), V(-9f, 3.1f, 6.5f), Toys.Party[4], 1.3f);
                break;
            case "pirate":
                Toys.Balloons(g, V(6f, 2.6f, -22f), V(-15f, 2.6f, -14f), V(20f, 2.6f, -18f));
                BubbleWand.Create(g, V(4f, 2.8f, -10f));
                Cannon.Create(g, V(-20f, 0f, -15f), V(-22f, 0.35f, 19.5f), new Color(0.2f, 0.2f, 0.24f)); // over the sea to the palm island
                break;
            case "circus":
                Toys.Balloons(g, V(-20.5f, 2.6f, -5f), V(20.8f, 2.6f, 1f), V(-13.5f, 2.6f, 8.5f), V(14.5f, 2.6f, 19f));
                BubbleWand.Create(g, V(-10.5f, 2.8f, -6f));
                Cannon.Create(g, V(2f, 0f, -17f), V(-17f, 5.05f, -10f), new Color(0.85f, 0.16f, 0.20f)); // the human cannonball, on to the star podium
                break;
        }
    }
}
