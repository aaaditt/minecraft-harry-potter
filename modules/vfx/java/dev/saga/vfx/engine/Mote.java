package dev.saga.vfx.engine;

/** One small moving sprite. Reused, never kept by callers after the tick in which it was made. It shrinks and fades, it never pops. */
public final class Mote {
    static final int FACE = 0, STREAK = 1, FLAT = 2, TUMBLE = 3, CUBE = 4, SPLINTER = 5, NOTE = 6;
    double x, y, z, px, py, pz, vx, vy, vz, hx, hy, hz, ox, oz, floor;
    int rim, layer, sprite, age, life, delay, mode, c0, c1;
    float s0, s1, rot, spin, grav, drag, home, swirl, sway, stretch, in, seed; boolean lit, hasFloor, twinkle;

    Mote reset(int layer, int sprite, double x, double y, double z, float seed) {
        this.layer = layer; this.sprite = sprite; this.x = px = ox = x; this.y = py = y; this.z = pz = oz = z; vx = vy = vz = 0; age = delay = 0; life = 20; mode = FACE; c0 = c1 = -1; s0 = .1f; s1 = 0; rot = seed * 6.28f; spin = grav = home = swirl = sway = 0; drag = .94f; stretch = 2; in = .08f; this.seed = seed;
        lit = hasFloor = twinkle = false; return this;
    }
    public Mote vel(double a, double b, double c) { vx = a; vy = b; vz = c; return this; }
    public Mote vel(V3 v) { return vel(v.x(), v.y(), v.z()); }
    public Mote life(int t) { life = Math.max(1, t); return this; }
    /** Ticks to wait, unseen. */
    public Mote delay(int t) { delay = t; return this; }
    /** Half width at the start and at the end. */
    public Mote size(double a, double b) { s0 = (float) a; s1 = (float) b; return this; }
    public Mote color(int a, int b) { c0 = a; c1 = b; return this; }
    public Mote color(int a) { return color(a, a); }
    public Mote rot(double r) { rot = (float) r; return this; }
    public Mote spin(double s) { spin = (float) s; return this; }
    public Mote grav(double g) { grav = (float) g; return this; }
    public Mote drag(double d) { drag = (float) d; return this; }
    /** Drawn as a line along its flight; f = length in ticks of travel. */
    public Mote streak(double f) { mode = STREAK; stretch = (float) f; return this; }
    /** Lies on the ground. */
    public Mote flat() { mode = FLAT; return this; }
    /** Turns over in the air, for petals, paper and splinters. */
    public Mote tumble() { mode = TUMBLE; if (spin == 0) spin = .12f + seed * .16f; return this; }
    /** A solid stone that turns in the air, shaded on its sides. It does not pale, it shrinks. */
    public Mote cube() { mode = CUBE; if (spin == 0) spin = .1f + seed * .25f; return this; }
    /** A solid splinter of ice, glass or stone. */
    public Mote splinter() { mode = SPLINTER; if (spin == 0) spin = .1f + seed * .25f; return this; }
    /** A solid note of music. */
    public Mote note() { mode = NOTE; layer = Painter.SOLID; rot *= .1f; return this; }
    /** Pulled to a point. */
    public Mote home(V3 p, double k) { hx = p.x(); hy = p.y(); hz = p.z(); home = (float) k; return this; }
    /** Circles the axis through (x, z), radians per tick. */
    public Mote swirl(double x, double z, double w) { ox = x; oz = z; swirl = (float) w; return this; }
    public Mote sway(double s) { sway = (float) s; return this; }
    /** Rests on this height. */
    public Mote floor(double y) { if (!Double.isNaN(y)) { floor = y; hasFloor = true; } return this; }
    /** Darker where the world is dark; for smoke, dust and stone. */
    public Mote lit() { lit = true; return this; }
    public Mote twinkle() { twinkle = true; return this; }
    public Mote in(double f) { in = (float) f; return this; }

    boolean tick() {
        if (delay > 0) { delay--; return true; }
        if (++age >= life) return false;
        px = x; py = y; pz = z;
        if (home != 0) { vx += (hx - x) * home; vy += (hy - y) * home; vz += (hz - z) * home; }
        vy -= grav; vx *= drag; vy *= drag; vz *= drag;
        if (sway != 0) { vx += Math.sin(age * .22 + seed * 20) * sway; vz += Math.cos(age * .19 + seed * 13) * sway; }
        x += vx; y += vy; z += vz;
        if (swirl != 0) { double s = Math.sin(swirl), c = Math.cos(swirl), a = x - ox, b = z - oz; x = ox + a * c - b * s; z = oz + a * s + b * c; }
        if (hasFloor && y < floor + .03) { y = floor + .03; vx *= .5; vz *= .5; vy = vy < -.12 ? -vy * .35 : 0; if (vy == 0) spin = 0; }
        rot += spin; return true;
    }
    void draw(Painter p, float pt, float light) {
        if (delay > 0) return;
        float k = Math.min(1, (age + pt) / life), a = k < in ? k / in : k < .45f ? 1 : 1 - (k - .45f) / .55f, e = 1 - (1 - k) * (1 - k), s = s0 + (s1 - s0) * e; if (s <= 0 || a <= 0) return;
        if (twinkle) a *= .55f + .45f * (float) Math.sin((age + pt) * 1.1 + seed * 40);
        int c = Colors.alpha(Colors.mix(c0, c1, k), a); if (lit && light < 1 && mode < CUBE) c = Colors.scale(c, light);
        double X = px + (x - px) * pt, Y = py + (y - py) * pt, Z = pz + (z - pz) * pt; float r = rot + spin * pt;
        int sprite = this.sprite; if (sprite >= Sprites.SMOKE0 && sprite < Sprites.SMOKE0 + 4) sprite += 4 * Math.min(3, (int) (k * 3.6f)); else if (sprite == Sprites.FLAME) sprite += (int) ((age + pt) * .5f + seed * 6) % 6; // smoke is eaten away, flames move
        switch (mode) {
            case STREAK -> { double l = Math.sqrt(vx * vx + vy * vy + vz * vz); if (l < .004) p.sprite(layer, sprite, X, Y, Z, s, 0, c); else { double q = Math.max(stretch, s / l); p.line(layer, sprite, X - vx * q, Y - vy * q, Z - vz * q, X, Y, Z, s, s, sprite == Sprites.STREAK ? c & 0xFFFFFF : c, c); } }
            case CUBE -> Solid.box(p, sprite, Solid.Frame.tumble(new V3(X, Y, Z), s * Math.min(1, a * 3), r * 1.3, seed * 9), 1, .8 + seed * .35, 1, c | 0xFF000000, lit);
            case SPLINTER -> { Solid.Frame f = Solid.Frame.tumble(new V3(X, Y, Z), s * Math.min(1, a * 3), r * 1.3, seed * 9); Solid.spike(p, sprite, f.at(0, -1.3, 0), f.at(.2, 1.5, 0), s * .6 * Math.min(1, a * 3), seed, c | 0xFF000000, c | 0xFF000000); }
            case NOTE -> Solid.note(p, Solid.Frame.up(new V3(X, Y, Z), s * Math.min(1, a * 3), r + Math.sin((age + pt) * .2 + seed * 9) * .5), c | 0xFF000000, seed > .5f);
            case FLAT -> p.ground(layer, sprite, X, Y, Z, s, r, c);
            case TUMBLE -> { double q = r * 1.7 + seed * 9, o = Math.cos(q), i = Math.sin(q), m = Math.cos(r), n = Math.sin(r); p.plane(layer, sprite, X, Y, Z, m * s, 0, n * s, -n * i * s, o * s, m * i * s, c); }
            default -> p.sprite(layer, sprite, X, Y, Z, s, r, c);
        }
    }
}
