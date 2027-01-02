package dev.saga.bosses.entity;

/** The outline of a ground sign as a grid: u runs round it (or across), v from its start to its far edge. Shared with the test. */
public final class Patch {
    private Patch() {}
    public static int across(Mark.Shape s, double a, double b) { return switch (s) { case LINE -> 2; case CONE -> Math.max(4, (int) (b / 7)); default -> Math.max(20, Math.min(56, (int) (a * 9))); }; }
    public static int along(Mark.Shape s, double a, double b) { return Math.max(2, (int) Math.ceil(s == Mark.Shape.RING ? a - b : a)); }
    /** x and z of a point of the sign, relative to its middle; yaw as in the game (0 = +z). */
    public static void at(Mark.Shape s, double a, double b, double yaw, double u, double v, double[] out) {
        double y = Math.toRadians(yaw);
        switch (s) {
            case LINE -> { double fx = -Math.sin(y), fz = Math.cos(y), k = a * v, w = (u - 0.5) * b; out[0] = fx * k + fz * w; out[1] = fz * k - fx * w; }
            case CONE -> { double t = y + Math.toRadians((u * 2 - 1) * b), r = a * v; out[0] = -Math.sin(t) * r; out[1] = Math.cos(t) * r; }
            case RING -> { double t = u * Math.PI * 2, r = b + (a - b) * v; out[0] = Math.cos(t) * r; out[1] = Math.sin(t) * r; }
            default -> { double t = u * Math.PI * 2, r = a * v; out[0] = Math.cos(t) * r; out[1] = Math.sin(t) * r; }
        }
    }
}
