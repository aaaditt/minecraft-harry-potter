package dev.saga.vfx.engine;

/** A small vector, so that the drawing code compiles without the game. */
public record V3(double x, double y, double z) {
    public static final V3 X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
    public V3 add(V3 o) { return new V3(x + o.x, y + o.y, z + o.z); }
    public V3 add(double a, double b, double c) { return new V3(x + a, y + b, z + c); }
    public V3 sub(V3 o) { return new V3(x - o.x, y - o.y, z - o.z); }
    public V3 mul(double s) { return new V3(x * s, y * s, z * s); }
    public double dot(V3 o) { return x * o.x + y * o.y + z * o.z; }
    public V3 cross(V3 o) { return new V3(y * o.z - z * o.y, z * o.x - x * o.z, x * o.y - y * o.x); }
    public double len() { return Math.sqrt(x * x + y * y + z * z); }
    public V3 norm() { double l = len(); return l < 1e-9 ? Y : mul(1 / l); }
    public V3 lerp(V3 o, double t) { return new V3(x + (o.x - x) * t, y + (o.y - y) * t, z + (o.z - z) * t); }
    /** Some unit vector at a right angle to this one; level where possible. */
    public V3 side() { V3 s = cross(Y); return s.len() < 1e-4 ? X : s.norm(); }
}
