package dev.saga.bosses.fight;

/** Numbers of the design (section 9) that need no Minecraft, shared with the test. */
public final class Rules {
    private Rules() {}
    public static final double TWO = 1.6, CAP = 0.15; public static final float MELEE_PER_SECOND = 2;
    public static final int KNEEL = 400, RAISE = 60, RESTART = 100, BOTTLES = 3, PERFECT = 5, WARD = 12, STAGGER = 10, STAGGER_REST = 100;
    /** Two need 1.6 times as much as one, four 2.4, eight 3.8: more friends win sooner, but not at once. */
    public static float health(float one, int players) { return (float) (one * (1 + (TWO - 1) * Math.pow(Math.max(0, players - 1), .8))); }
    /** What is left of a blow. Props ignore the cap, everything that is neither spell nor prop has a budget. */
    public static float cap(float amount, float max, boolean prop) { return prop ? amount : Math.min(amount, (float) (max * CAP)); }
    /** Shortest warning allowed in a chapter. */
    public static int shortest(int chapter) { return chapter <= 3 ? 16 : chapter <= 5 ? 13 : 11; }
    /** Clock speed of a fight: 1.25 with "faster tells", slower for somebody trained to see them; never below the shortest warning. */
    public static double pace(boolean faster, double seer, int shortestTell, int chapter) { double p = (faster ? 1.25 : 1) / Math.max(1, seer); return Math.min(p, shortestTell / (double) shortest(chapter)); }
    /** Points a hit takes off the final shield: 8 break it. */
    public static int shield(String spell) { return switch (spell == null ? "" : spell) { case "reducto", "ward", "pair", "bombarda", "confringo" -> 8; case "diffindo", "depulso", "sectumsempra" -> 4; case "", "bolt" -> 1; default -> 2; }; }
    public static boolean inCone(double dx, double dz, double yaw, double length, double half) { double d = Math.hypot(dx, dz); if (d > length) return false; if (d < 0.6) return true; return Math.abs(wrap(Math.toDegrees(Math.atan2(dz, dx)) - 90 - yaw)) <= half; }
    public static boolean onLine(double dx, double dz, double yaw, double length, double width) { double a = Math.toRadians(yaw), fx = -Math.sin(a), fz = Math.cos(a), along = dx * fx + dz * fz, side = dx * fz - dz * fx; return along > -0.5 && along < length && Math.abs(side) <= width / 2; }
    public static double wrap(double a) { a %= 360; return a >= 180 ? a - 360 : a < -180 ? a + 360 : a; }
}
