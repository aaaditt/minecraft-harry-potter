package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

import java.util.Random;

/**
 * What hangs in the sky of a mood, beyond its colours: thick stars with a milky way and a haloed moon, driving storm clouds with forked lightning, the burning horizon of the battle, the
 * shafts of the dawn. Everything lies on a dome just inside the drawn world, so hills and walls stand before it.
 */
public final class Heaven {
    private Heaven() {}
    /** share 0..1 of the mood, t in ticks, day 0..1, view = blocks drawn, sun and moon = directions, flash 0..1 = lightning now, seed = which bolt. */
    public record Air(String mood, float share, float t, float day, double view, V3 sun, V3 moon, float flash, long seed) {}
    private static final int STARS = 900; private static final float[] STAR = new float[STARS * 5];
    /** Pole of the milky way. */
    private static final V3 POLE = new V3(.62, .38, -.69).norm(), EAST = POLE.side().norm(), NORTH = POLE.cross(EAST);
    static {
        Random r = new Random(1981); for (int i = 0; i < STARS; i++) { V3 d; if (i % 5 < 2) { double a = r.nextDouble() * Math.PI * 2; d = EAST.mul(Math.cos(a)).add(NORTH.mul(Math.sin(a))).add(POLE.mul(r.nextGaussian() * .11)).norm(); } else { double y = r.nextDouble() * .97 + .03, a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(1 - y * y); d = new V3(Math.cos(a) * k, y, Math.sin(a) * k); } if (d.y() < 0) d = d.mul(-1); double m = r.nextDouble(); STAR[i * 5] = (float) d.x(); STAR[i * 5 + 1] = (float) d.y(); STAR[i * 5 + 2] = (float) d.z(); STAR[i * 5 + 3] = (float) (.0016 + .0036 * m * m * m * m); STAR[i * 5 + 4] = r.nextFloat(); }
    }
    public static void draw(Painter p, Air a) {
        if (a.share <= .01f) return; float s = p.shade; p.shade = 0; double d = a.view * .88;
        switch (a.mood) { case "lamplight" -> night(p, a, d); case "storm" -> storm(p, a, d); case "battle" -> battle(p, a, d); case "dawn" -> dawn(p, a, d); case "grave", "damp", "cold" -> low(p, a, d, a.mood.equals("cold") ? 0xFFDCE6EE : a.mood.equals("damp") ? 0xFF97A59A : 0xFF50705A, .3f); default -> { } }
        p.shade = s;
    }
    private static void at(Painter p, int layer, int sprite, V3 v, double d, double w, double h, double rot, int c) { p.sprite(layer, sprite, p.cx + v.x() * d, p.cy + v.y() * d, p.cz + v.z() * d, (float) (w * d), (float) (h * d), (float) rot, c); }
    /** Lies flat against the dome, its width along the horizon. */
    private static void hang(Painter p, int layer, int sprite, V3 v, double d, double w, double h, int c) { double f = Math.max(1e-4, Math.hypot(v.x(), v.z())), x = -v.z() / f, z = v.x() / f, ux = -v.x() / f * v.y(), uz = -v.z() / f * v.y(); p.plane(layer, sprite, p.cx + v.x() * d, p.cy + v.y() * d, p.cz + v.z() * d, x * w * d, 0, z * w * d, ux * h * d, f * h * d, uz * h * d, c); }
    private static V3 dir(double yaw, double up) { double k = Math.sqrt(1 - up * up); return new V3(Math.cos(yaw) * k, up, Math.sin(yaw) * k); }
    private static float low(double y) { return (float) Math.clamp(y * 7, 0, 1); }

    private static void night(Painter p, Air a, double d) {
        float n = a.share * (1 - a.day); if (n > .02f) {
            for (int i = 0; i < 64; i++) { double u = i * Math.PI * 2 / 64; V3 v = EAST.mul(Math.cos(u)).add(NORTH.mul(Math.sin(u))).add(POLE.mul(.05 * Math.sin(i * 2.1))).norm(); if (v.y() < -.05) continue; boolean core = Math.cos(u - 1) > .2; at(p, GLOW, i % 3 == 0 ? CLOUD : SMOKE4 + i % 5, v, d, .2, .2, i * 1.3, Colors.alpha(core ? 0xFF9A94C8 : 0xFF6878B8, n * (core ? .12f : .08f) * low(v.y() + .1))); if (i % 2 == 0) at(p, GLOW, Sprites.GLOW, v, d, .26, .26, 0, Colors.alpha(0xFF7080C0, n * .06f * low(v.y() + .1))); }
            for (int i = 0; i < STARS; i++) { int q = i * 5; float y = STAR[q + 1]; float w = .72f + .28f * (float) Math.sin(a.t * (.05 + STAR[q + 4] * .09) + i); int c = STAR[q + 4] < .2f ? 0xFFFFD9B0 : STAR[q + 4] < .45f ? 0xFFB8CCFF : 0xFFFFFFFF; V3 v = new V3(STAR[q], y, STAR[q + 2]); double size = STAR[q + 3]; at(p, GLOW, size > .0042 ? STAR4() : DOT, v, d, size > .0042 ? size * 2.4 : size, size > .0042 ? size * 2.4 : size, 0, Colors.alpha(c, n * w * low(y))); }
            if (a.moon != null && a.moon.y() > -.05) { at(p, GLOW, Sprites.GLOW, a.moon, d, .3, .3, 0, Colors.alpha(0xFF8FA6E0, n * .2f)); at(p, GLOW, RING_WIDE, a.moon, d, .3, .3, 0, Colors.alpha(0xFFC8D4FF, n * .06f)); at(p, GLOW, RING_WIDE, a.moon, d, .315, .315, 0, Colors.alpha(0xFFFFC8A0, n * .03f)); } }
        low(p, a, d, 0xFF39466E, .32f);
    }
    private static int STAR4() { return Sprites.STAR; }
    /** Banks of mist along the horizon; they drift. */
    private static void low(Painter p, Air a, double d, int c, float k) { int b = Colors.scale(c, .3f + .7f * Math.max(a.day, .25f)); for (int i = 0; i < 26; i++) { double u = i * Math.PI * 2 / 26 + a.t * .00006 * (i % 2 * 2 - 1); hang(p, SOFT, MIST, dir(u, .012 + .02 * (i % 3)), d, .24, .045 + .02 * (i % 2), Colors.alpha(b, a.share * k)); } }

    private static void storm(Painter p, Air a, double d) {
        float l = .42f + .58f * a.day; for (int layer = 0; layer < 2; layer++) { int n = layer == 0 ? 80 : 46; double high = layer == 0 ? 190 : 120, far = layer == 0 ? 560 : 330, run = a.t * (layer == 0 ? .22 : .5);
            for (int i = 0; i < n; i++) { Random r = new Random(i * 77L + layer); double x = ((r.nextDouble() * 2 * far + run) % (2 * far)) - far, z = (r.nextDouble() * 2 - 1) * far, e = Math.hypot(x, z) / far; if (e > 1) continue; double size = (layer == 0 ? 120 : 74) * (.7 + r.nextDouble() * .7), y = high * (1 - e * .55) + r.nextDouble() * 20, k = Math.min(1, d / Math.sqrt(x * x + y * y + z * z)); float lit = a.flash * (float) Math.max(0, 1 - Math.hypot(x - cos(a.seed) * far * .6, z - sin(a.seed) * far * .6) / (far * .9)); int c = Colors.mix(Colors.scale(layer == 0 ? 0xFF8490A8 : 0xFF3A4254, l), 0xFFC8D4F4, lit * .6f); double yaw = r.nextDouble() * 6;
                p.plane(SOFT, r.nextBoolean() ? CLOUD : SMOKE4 + i % 6, p.cx + x * k, p.cy + y * k, p.cz + z * k, Math.cos(yaw) * size * k, size * .1 * k, Math.sin(yaw) * size * k, -Math.sin(yaw) * size * k, size * .1 * k, Math.cos(yaw) * size * k, Colors.alpha(c, a.share * (layer == 0 ? .62f : .7f) * (float) Math.clamp((1 - e) * 3.5, 0, 1))); } }
        low(p, a, d, 0xFF4A5468, .45f);
        if (a.flash > .02f) { Random r = new Random(a.seed); double yaw = a.seed; V3 top = dir(yaw, .42), foot = dir(yaw + r.nextDouble() * .16 - .08, .015); V3 e = new V3(p.cx, p.cy, p.cz); at(p, GLOW, Sprites.GLOW, top, d * .97, .5, .3, 0, Colors.alpha(0xFFB8C8FF, a.flash * .45f * a.share)); DarkMark.fork(p, r, e.add(top.mul(d * .97)), e.add(foot.mul(d * .97)), (float) (d * .0035), 0xFFDCE6FF, a.flash * a.share, 2); }
    }
    private static double cos(long s) { return Math.cos(s); }
    private static double sin(long s) { return Math.sin(s); }

    private static void battle(Painter p, Air a, double d) {
        int n = 36; for (int i = 0; i < n; i++) { double u = i * Math.PI * 2 / n, v = (i + 1) * Math.PI * 2 / n; float b0 = burn(u, a.t), b1 = burn(v, a.t); V3[] q = {dir(u, -.03), dir(v, -.03), dir(v, .05), dir(u, .05), dir(v, .3), dir(u, .3)}; int lo = 0xFFFF6A22, mid = 0xFFC22C12; strip(p, q[0], q[1], q[2], q[3], d, Colors.alpha(lo, b0 * .62f * a.share), Colors.alpha(lo, b1 * .62f * a.share), Colors.alpha(mid, b1 * .4f * a.share), Colors.alpha(mid, b0 * .4f * a.share)); strip(p, q[3], q[2], q[4], q[5], d, Colors.alpha(mid, b0 * .4f * a.share), Colors.alpha(mid, b1 * .4f * a.share), 0xC22C12, 0xC22C12); }
        for (int c = 0; c < 6; c++) { double yaw = .5 + c * 1.07 + (c % 2) * .2; for (int i = 0; i < 15; i++) { double u = ((i + a.t * .0035) % 15) / 15, up = .005 + u * .5, lean = u * u * .42; V3 v = dir(yaw + lean, Math.min(.9, up)); float f = (float) (Math.min(1, u * 9) * Math.min(1, (1 - u) * 2.2)); int col = Colors.mix(0xFF6A2A16, 0xFF1C1617, (float) Math.min(1, u * 3.2)); at(p, SOFT, SMOKE0 + (i + c) % 16, v, d * .985, .035 + u * .15, .035 + u * .15, i * 1.7 + a.t * .0015, Colors.alpha(col, a.share * .78f * f)); }
            at(p, GLOW, Sprites.GLOW, dir(yaw, .012), d * .97, .07, .05, 0, Colors.alpha(0xFFFF8A30, a.share * (.55f + .2f * (float) Math.sin(a.t * .13 + c * 2)))); }
        int[] spell = {0xFF40FF70, 0xFFFF3838, 0xFF58A8FF, 0xFFFFE070, 0xFFFF3838}; for (int k = 0; k < 4; k++) { long step = (long) ((a.t + k * 13) / 46); double q = (a.t + k * 13) % 46; Random r = new Random(step * 31 + k); float f = (float) Math.max(0, 1 - q / 9); if (f > 0 && r.nextInt(3) > 0) { double yaw = r.nextDouble() * 6.28; int c = spell[r.nextInt(5)]; V3 v = dir(yaw, .015 + r.nextDouble() * .05); at(p, GLOW, Sprites.GLOW, v, d * .96, .12, .09, 0, Colors.alpha(c, a.share * f * .6f)); at(p, GLOW, Sprites.GLOW, v, d * .96, .016, .016, 0, Colors.alpha(0xFFFFFFFF, a.share * f)); } }
    }
    private static float burn(double u, double t) { return (float) (.55 + .3 * Math.sin(u * 2 + .6) + .15 * Math.sin(u * 5 + t * .004)); }
    private static void strip(Painter p, V3 a, V3 b, V3 c, V3 e, double d, int ca, int cb, int cc, int ce) { p.quad(GLOW, WHITE, (float) (a.x() * d), (float) (a.y() * d), (float) (a.z() * d), (float) (b.x() * d), (float) (b.y() * d), (float) (b.z() * d), (float) (c.x() * d), (float) (c.y() * d), (float) (c.z() * d), (float) (e.x() * d), (float) (e.y() * d), (float) (e.z() * d), ca, cb, cc, ce); }

    private static void dawn(Painter p, Air a, double d) {
        if (a.sun != null && a.sun.y() > -.12) { V3 s = a.sun; float low = a.share * (float) Math.clamp(1.25 - s.y() * 1.6, .25, 1); at(p, GLOW, Sprites.GLOW, s, d, .75, .5, 0, Colors.alpha(0xFFFF9A50, low * .4f)); at(p, GLOW, Sprites.GLOW, s, d, .26, .26, 0, Colors.alpha(0xFFFFC880, low * .6f)); at(p, GLOW, DOT, s, d, .042, .042, 0, Colors.alpha(0xFFFFF4D8, low)); at(p, GLOW, DOT, s, d, .034, .034, 0, Colors.alpha(0xFFFFFFFF, low));
            V3 r = s.side().norm(), u = s.cross(r); if (u.y() < 0) u = u.mul(-1); for (int i = 0; i < 15; i++) { double w = i * Math.PI * 2 / 15 + Math.sin(i * 3.1) * .12 + a.t * .0003, len = .45 + .3 * Math.sin(i * 1.9 + a.t * .004), h = .03 + .02 * Math.sin(i * 2.3); V3 e = r.mul(Math.cos(w)).add(u.mul(Math.sin(w))), q = r.mul(-Math.sin(w)).add(u.mul(Math.cos(w))), m = s.add(e.mul(.05)), f = s.add(e.mul(len)); int c = Colors.alpha(0xFFFFCF90, low * .11f), o = 0xFFB070; strip(p, m.add(q.mul(h * .25)), m.sub(q.mul(h * .25)), f.sub(q.mul(h * 2)), f.add(q.mul(h * 2)), d * .99, c, c, o, o); } }
        V3 s = a.sun == null ? new V3(1, .1, 0) : a.sun; double sy = Math.atan2(s.z(), s.x()); float l = .35f + .65f * a.day; Random r = new Random(12);
        for (int i = 0; i < 20; i++) { double yaw = sy + (r.nextDouble() * 2 - 1) * (i < 12 ? 1.1 : 3.1) + a.t * .00002, up = .06 + r.nextDouble() * .3, w = .1 + r.nextDouble() * .14; V3 v = dir(yaw, up); float near = (float) Math.max(0, v.x() * s.x() + v.y() * s.y() + v.z() * s.z()); near *= near; hang(p, SOFT, CLOUD, v, d * .98, w, w * .22, Colors.alpha(Colors.scale(Colors.mix(0xFF9C7C96, 0xFFE89A72, near), l), a.share * .62f)); hang(p, GLOW, CLOUD, dir(yaw, up - w * .05), d * .975, w * .96, w * .13, Colors.alpha(0xFFFFB060, a.share * near * .5f)); }
        low(p, a, d, 0xFFF0C0A0, .3f);
    }
}
