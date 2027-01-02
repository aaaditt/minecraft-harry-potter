package dev.saga.forest;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;

/**
 * Who is taken through the tunnel, without Minecraft classes, so that it can be tested. Only somebody who walks into an end is taken. Whoever is put there
 * (by our own hop, by the story, by logging in) first has to step away, or the two ends would throw them back and forth.
 */
public final class Ends {
    public enum Do { NOTHING, HOP_TO_B, HOP_TO_A, ARRIVED }
    private static final double TAKE = 1.4, AWAY = 3.5, JUMP = 6, BEFORE = 14;
    private final Map<UUID, double[]> last = new HashMap<>();
    private final Set<UUID> resting = new HashSet<>();

    /** Every few ticks, with the middle of both ends. ARRIVED: just came out of the other end, by whatever hop. */
    public Do step(UUID id, double[] p, double[] a, double[] b) {
        double[] from = last.put(id, p); boolean nearA = near(p, a, AWAY), nearB = near(p, b, AWAY), put = from == null || far(from, p) > JUMP;
        if (!nearA && !nearB) { resting.remove(id); return Do.NOTHING; }
        if (put) { resting.add(id); return from != null && far(from, nearA ? b : a) < BEFORE ? Do.ARRIVED : Do.NOTHING; }
        if (resting.contains(id)) return Do.NOTHING;
        boolean inA = near(p, a, TAKE); if (!inA && !near(p, b, TAKE)) return Do.NOTHING;
        resting.add(id); return inA ? Do.HOP_TO_B : Do.HOP_TO_A;
    }
    public void keep(Predicate<UUID> here) { last.keySet().removeIf(here.negate()); resting.removeIf(here.negate()); }
    private static double far(double[] p, double[] q) { return Math.sqrt((p[0] - q[0]) * (p[0] - q[0]) + (p[1] - q[1]) * (p[1] - q[1]) + (p[2] - q[2]) * (p[2] - q[2])); }
    private static boolean near(double[] p, double[] q, double r) { return Math.abs(p[1] - q[1]) < 2.5 && Math.hypot(p[0] - q[0], p[2] - q[2]) < r; }
}
