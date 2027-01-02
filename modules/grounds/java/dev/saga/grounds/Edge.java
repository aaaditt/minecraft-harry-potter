package dev.saga.grounds;

/** Where the map ends and how hard the wind blows there. No Minecraft classes, so it can be tested alone. */
public final class Edge {
    private Edge() {}
    /** The playable area; the hills begin at its border and are highest about 48 blocks further out. */
    public static final double WEST = -380, NORTH = -200, EAST = 380, SOUTH = 400;
    /** Blocks outside the area where the wind starts and where it blows at full strength. */
    public static final double START = 18, FULL = 42;
    /** Strongest push in blocks per tick: above the fastest boosted dive of a Firebolt (2.3), and above a sprinting jump. */
    public static final double RIDER = 2.6, WALKER = .5;

    /** Distance to the playable area, 0 inside. */
    public static double outside(double x, double z) { return Math.hypot(gap(x, WEST, EAST), gap(z, NORTH, SOUTH)); }
    /** 0 where it is calm, 1 at full strength. */
    public static double strength(double x, double z) { return Math.max(0, Math.min(1, (outside(x, z) - START) / (FULL - START))); }
    /** {x, z}: the push of this tick, always back towards the map. */
    public static double[] push(double x, double z, boolean riding) {
        double s = strength(x, z); if (s <= 0) return new double[]{0, 0};
        double d = outside(x, z), p = s * s * (riding ? RIDER : WALKER);
        return new double[]{-gap(x, WEST, EAST) / d * p, -gap(z, NORTH, SOUTH) / d * p};
    }
    private static double gap(double v, double lo, double hi) { return v < lo ? v - lo : v > hi ? v - hi : 0; }
}
