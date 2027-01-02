package dev.saga.forest;

/** Pure numbers of the willow, without Minecraft classes, so that they can be tested. Offsets are from the middle of the trunk; angles in degrees, 0 = east, 90 = south. The same angles are in gen/willow.py. */
public final class Reach {
    private Reach() {}
    public static final int BRANCHES = 9;
    public static final double LONG = 13.4, NEAR = 2.6;
    /** Ticks of warning. The animations strike at the same moment. */
    public static final int SLAM = 20, SWEEP = 18, TREMBLE = 24, SWAT = 10, SWEEP_TIME = 8, SLAM_DOWN = 40;

    public static double angle(double dx, double dz) { return Math.toDegrees(Math.atan2(dz, dx)); }
    public static double wrap(double a) { a = (a + 180) % 360; return a < 0 ? a + 180 : a - 180; }
    public static double rest(int branch) { return 40 * branch + 10; }
    /** The free branch that is nearest to an angle, or -1 if all are at work. */
    public static int nearest(double angle, java.util.function.IntPredicate free) {
        int best = -1; double d = 999;
        for (int i = 0; i < BRANCHES; i++) { double e = Math.abs(wrap(angle - rest(i))); if (e < d && free.test(i)) { d = e; best = i; } }
        return best;
    }
    /** How far the branch has to turn at its shoulder; the six bits per branch sent to clients allow 31. */
    public static int turn(int branch, double angle) { return (int) Math.round(Math.max(-31, Math.min(31, wrap(angle - rest(branch))))); }

    /** dy: feet above the grass. */
    public static boolean slam(double at, double dx, double dz, double dy) {
        double c = Math.cos(Math.toRadians(at)), s = Math.sin(Math.toRadians(at)), along = dx * c + dz * s, side = Math.abs(dz * c - dx * s);
        return along > NEAR && along < LONG && side < 1.5 && dy > -1.6 && dy < 2.2;
    }
    /** t: ticks since the strike, 0 to SWEEP_TIME. top: head above the grass; somebody crouching in a furrow is below the branch. A jump over it works at its highest point only. */
    public static boolean sweep(double at, int t, double dx, double dz, double dy, double top) {
        double r = Math.hypot(dx, dz), a = wrap(angle(dx, dz) - at), step = 160. / SWEEP_TIME, from = -80 + step * t;
        return r > NEAR && r < LONG && a >= from - 2 && a < from + step + 2 && top > 0.7 && dy < 1.1;
    }
    public static boolean tremble(double dx, double dz, boolean onGround) { return onGround && Math.hypot(dx, dz) < 7; }
    /** The stair between the roots and everything below the ground is out of reach. */
    public static boolean sheltered(double dx, double dz, double dy) { return dy < -1.3 || Math.abs(dx) < 2 && dz > 0 && dz < 9.6 && dy < -0.4; }

    public static long pack(int[] turns) { long v = 0; for (int i = 0; i < BRANCHES; i++) v |= (long) (turns[i] + 32 & 63) << 6 * i; return v; }
    public static int unpack(long v, int branch) { return (int) (v >> 6 * branch & 63) - 32; }
    public static final long STILL = pack(new int[BRANCHES]);
}
