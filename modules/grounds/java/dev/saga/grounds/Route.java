package dev.saga.grounds;

/** A smooth line through points, measured in blocks along the line. No Minecraft classes, so it can be tested alone. */
public final class Route {
    private static final int STEPS = 24;
    private final double[][] pts; private final double[] at;
    public final double length;

    /** points are {x, y, z}; at least two. */
    public Route(double[][] points) {
        if (points.length < 2) throw new IllegalArgumentException("a route needs two points");
        int n = (points.length - 1) * STEPS + 1; pts = new double[n][]; at = new double[n];
        for (int i = 0; i < n; i++) {
            int s = Math.min(i / STEPS, points.length - 2); double t = (i - s * STEPS) / (double) STEPS;
            double[] a = points[Math.max(0, s - 1)], b = points[s], c = points[s + 1], d = points[Math.min(points.length - 1, s + 2)]; pts[i] = new double[3];
            for (int k = 0; k < 3; k++) pts[i][k] = .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t);
            if (i > 0) at[i] = at[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2]);
        }
        length = at[n - 1];
    }
    /** {x, y, z} at a distance from the start; clamped to the ends. */
    public double[] point(double dist) {
        double d = Math.max(0, Math.min(length, dist)); int i = java.util.Arrays.binarySearch(at, d); if (i < 0) i = -i - 1; i = Math.max(1, Math.min(at.length - 1, i));
        double span = at[i] - at[i - 1], t = span < 1e-9 ? 0 : (d - at[i - 1]) / span; double[] a = pts[i - 1], b = pts[i];
        return new double[]{a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t};
    }
    /** Minecraft yaw of someone going along the line; dir is 1 (to the end) or -1 (to the start). */
    public float yaw(double dist, int dir) {
        double d = Math.max(.8, Math.min(length - .8, dist)); double[] a = point(d - .8), b = point(d + .8);
        return (float) Math.toDegrees(Math.atan2(-(b[0] - a[0]) * dir, (b[2] - a[2]) * dir));
    }
}
