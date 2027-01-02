package dev.saga.bosses.entity;

/** The body of a snake: points that are pulled along behind the head and sink to the floor. Plain numbers, so that server, client and test share it. */
public final class Chain {
    public final int n; public final double step;
    public final double[] x, y, z, ox, oy, oz;
    private boolean laid;
    public Chain(int links, double step) { n = links + 1; this.step = step; x = new double[n]; y = new double[n]; z = new double[n]; ox = new double[n]; oy = new double[n]; oz = new double[n]; }
    /** Lays the whole body straight out behind the head. dx, dy, dz: where the head looks. */
    public void lay(double hx, double hy, double hz, double dx, double dy, double dz) {
        double l = Math.max(1e-6, Math.sqrt(dx * dx + dy * dy + dz * dz));
        for (int i = 0; i < n; i++) { ox[i] = x[i] = hx - dx / l * step * i; oy[i] = y[i] = hy - dy / l * step * i; oz[i] = z[i] = hz - dz / l * step * i; }
        laid = true;
    }
    /** One tick. floor: height on which the body rests; thick: how high the middle of the body lies above it. A jump of the head lays the body anew. */
    public void follow(double hx, double hy, double hz, double dx, double dy, double dz, double floor) {
        if (!laid || Math.abs(hx - x[0]) + Math.abs(hy - y[0]) + Math.abs(hz - z[0]) > 6) { lay(hx, hy, hz, dx, dy, dz); return; }
        for (int i = 0; i < n; i++) { ox[i] = x[i]; oy[i] = y[i]; oz[i] = z[i]; }
        x[0] = hx; y[0] = hy; z[0] = hz;
        for (int i = 1; i < n; i++) {
            double low = y[i] > floor ? Math.max(floor, y[i] - 0.22) : y[i] < floor - 0.05 ? y[i] + 0.1 : y[i];      // sinks to the floor; rises out of a pipe
            double ax = x[i] - x[i - 1], ay = low - y[i - 1], az = z[i] - z[i - 1], d = Math.sqrt(ax * ax + ay * ay + az * az);
            if (d < 1e-6) { ax = -dx; ay = 0; az = -dz; d = Math.max(1e-6, Math.sqrt(ax * ax + az * az)); }
            // the first links keep a little of the line of the head, so that the neck is not broken
            if (i < 4) { double k = 0.35 / i, l = Math.max(1e-6, Math.sqrt(dx * dx + dy * dy + dz * dz)); ax = ax / d * (1 - k) - dx / l * k; ay = ay / d * (1 - k) - dy / l * k; az = az / d * (1 - k) - dz / l * k; d = Math.max(1e-6, Math.sqrt(ax * ax + ay * ay + az * az)); }
            x[i] = x[i - 1] + ax / d * step; y[i] = y[i - 1] + ay / d * step; z[i] = z[i - 1] + az / d * step;
        }
    }
    /** Place and direction (towards the tail) of the body at a distance behind the head, between two ticks. */
    public void sample(double s, double part, double[] out) {
        double k = Math.max(0, Math.min(s / step, n - 1.0001)); int i = (int) k; double f = k - i;
        for (int a = 0; a < 3; a++) { double[] v = a == 0 ? x : a == 1 ? y : z, o = a == 0 ? ox : a == 1 ? oy : oz; double p = o[i] + (v[i] - o[i]) * part, q = o[i + 1] + (v[i + 1] - o[i + 1]) * part; out[a] = p + (q - p) * f; out[a + 3] = q - p; }
    }
    /**
     * How a bone that lies along the model's +z has to be set so that it starts at (px, py, pz) from the entity and runs along (dx, dy, dz).
     * out: turn about x and y in radians, then the shift in pixels, all as GeckoLib's snapshots want them at entity yaw 0; pivot is the bone's place in the model. Proved by test/BossCheck.java.
     */
    public static void pose(double px, double py, double pz, double dx, double dy, double dz, double pivot, float[] out) {
        double l = Math.max(1e-9, Math.sqrt(dx * dx + dy * dy + dz * dz)); out[0] = (float) -Math.asin(Math.max(-1, Math.min(1, dy / l))); out[1] = (float) Math.atan2(-dx, -dz);
        out[2] = (float) (px * 16); out[3] = (float) (py * 16); out[4] = (float) (-pz * 16 - pivot);
    }
}
