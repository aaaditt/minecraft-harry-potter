package dev.saga.mastery.lesson;

/** A small vector, so that the games run without Minecraft in the simulator (test/java). y is up, north is -z. */
public record V(double x, double y, double z) {
    public static final V ZERO = new V(0, 0, 0), UP = new V(0, 1, 0);
    public V add(V o) { return new V(x + o.x, y + o.y, z + o.z); }
    public V add(double a, double b, double c) { return new V(x + a, y + b, z + c); }
    public V sub(V o) { return new V(x - o.x, y - o.y, z - o.z); }
    public V mul(double k) { return new V(x * k, y * k, z * k); }
    public double dot(V o) { return x * o.x + y * o.y + z * o.z; }
    public double len() { return Math.sqrt(dot(this)); }
    public double dist(V o) { return sub(o).len(); }
    public V flat() { return new V(x, 0, z); }
    public double flatDist(V o) { return sub(o).flat().len(); }
    public V norm() { double l = len(); return l < 1e-9 ? ZERO : mul(1 / l); }
    public V lerp(V o, double t) { return add(o.sub(this).mul(t)); }
    /** At most this far towards o. */
    public V towards(V o, double step) { double d = dist(o); return d <= step ? o : add(o.sub(this).mul(step / d)); }
    /** Horizontal right-hand side of a flat direction: facing north, right is east. */
    public V right() { return new V(-z, 0, x); }
    /** Minecraft yaw of this direction: 0 south, 90 west, 180 north. */
    public double yaw() { return Math.toDegrees(Math.atan2(-x, z)); }
    public static V ofYaw(double yaw) { double r = Math.toRadians(yaw); return new V(-Math.sin(r), 0, Math.cos(r)); }
    public static double angle(V a, V b) { double l = a.len() * b.len(); return l < 1e-9 ? 180 : Math.toDegrees(Math.acos(Math.clamp(a.dot(b) / l, -1, 1))); }
}
