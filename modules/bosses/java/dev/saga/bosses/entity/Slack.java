package dev.saga.bosses.entity;

/** A line of a given length between two places: it hangs, and what would hang below the ground lies on it in bends. Plain numbers, shared with the test. */
public final class Slack {
    private Slack() {}
    /** out: n + 1 points, x y z. The ground is y = 0.12 (half a link). Returns how tight it is, 1 = straight. */
    public static double lay(double ax, double ay, double az, double bx, double by, double bz, double length, int n, double[] out) {
        double dx = bx - ax, dy = by - ay, dz = bz - az, d = Math.sqrt(dx * dx + dy * dy + dz * dz), flat = Math.max(1e-6, Math.hypot(dx, dz)), over = Math.max(0, length - d), sag = Math.sqrt(0.375 * Math.max(0.01, d) * over), px = -dz / flat, pz = dx / flat;
        for (int i = 0; i <= n; i++) {
            double u = i / (double) n, y = ay + dy * u - 4 * sag * u * (1 - u), bend = 0;
            if (y < 0.12) { double low = 0.12 - y; y = 0.12 + (i % 2) * 0.03; bend = Math.min(low, 2.2) * 0.62 * Math.sin(u * Math.PI * (over > 6 ? 5 : 3)); }
            out[i * 3] = ax + dx * u + px * bend; out[i * 3 + 1] = y; out[i * 3 + 2] = az + dz * u + pz * bend;
        }
        return Math.min(1, d / Math.max(0.1, length));
    }
}
