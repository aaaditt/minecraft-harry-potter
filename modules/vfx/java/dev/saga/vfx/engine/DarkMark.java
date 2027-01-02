package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

/**
 * A skull of churning smoke with a serpent, high over the astronomy tower. Own shape: tall brow, hollow temples, deep empty sockets, long open jaw. The skull is a real relief: every puff has
 * its depth and is lit from the throat and from above, so it changes as it turns. It looks at the viewer and sways slowly. Behind it hangs torn smoke, above it a cloud lit from below.
 */
public final class DarkMark {
    private DarkMark() {}
    /** Middle of the skull (tower tip 168) and half its width. */
    public static final double X = 90, Y = 296, Z = 0, R = 60;
    private static final int SNAKE = 54;
    private static final int GREEN = 0xFF3FD06A, PALE = 0xFFC4FFD0, DEEP = 0xFF0E3A24, NIGHT = 0xFF05140C;
    /** x, y, depth, size, brightness, order of leaving. In units of R; depth grows towards the viewer. */
    private static final double[][] PUFF, TORN, DARK;
    private static double sq(double v) { return v * v; }
    private static double bump(double x, double y, double ox, double oy, double w, double h) { return Math.exp(-sq((x - ox) / w) - sq((y - oy) / h)); }
    /** Half the width of the head at a height; 0 outside. */
    private static double half(double y) {
        double[][] c = {{1.04, 0}, {1.0, .28}, {.88, .54}, {.68, .73}, {.42, .8}, {.2, .77}, {.04, .67}, {-.1, .68}, {-.24, .63}, {-.38, .47}, {-.52, .39}, {-.64, .35}}; if (y >= 1.04 || y < -.64) return 0;
        for (int i = 1; i < c.length; i++) if (y >= c[i][0]) { double u = (c[i - 1][0] - y) / (c[i - 1][0] - c[i][0]); return c[i - 1][1] * (1 - u) + c[i][1] * u; } return .35;
    }
    /** How dark the hollows are: 1 in the middle of a socket. */
    private static double hollow(double x, double y) { double a = Math.abs(x), s = Math.exp(-Math.pow(sq((a - .33 - (y - .1) * .12) / .25) + sq((y - .05 + (a - .33) * .4) / .235), 2.4)), n = Math.exp(-Math.pow(sq((a - .035) / (.06 + Math.max(0, -.12 - y) * .4)) + sq((y + .27) / .15), 2)), t = .55 * bump(a, y, .62, .2, .09, .2), c = .7 * bump(a, y, .42, -.42, .1, .12); return Math.min(1, Math.max(Math.max(s, n), Math.max(t, c))); }
    private static double depth(double x, double y) {
        double w = half(y); if (w <= 0) return 0; double d = .62 * Math.sqrt(Math.max(0, 1 - sq(x / w))) * (y > .1 ? Math.sqrt(Math.max(.05, 1 - sq((y - .1) / 1.0))) : 1), a = Math.abs(x);
        return d + .12 * bump(a, y, .34, .33, .26, .07) + .13 * bump(a, y, .5, -.16, .13, .08) + .08 * bump(a, y, 0, -.02, .06, .14) - .42 * hollow(x, y);
    }
    static {
        List<double[]> l = new ArrayList<>(); Random r = new Random(71); double g = .078;
        for (double y = 1.02; y > -.62; y -= g * .9) { double w = half(y); int n = (int) Math.max(1, Math.round(w * 2 / g)); for (int i = 0; i < n; i++) { double x = (i + .5 - n / 2.0) * w * 2 / n + (r.nextDouble() - .5) * .03, z = depth(x, y), e = .03, nx = depth(x - e, y) - depth(x + e, y), ny = depth(x, y - e) - depth(x, y + e), k = Math.sqrt(nx * nx + ny * ny + 4 * e * e); nx /= k; ny /= k; double nz = 2 * e / k, edge = Math.pow(Math.min(1, Math.abs(x) / Math.max(.05, w)), 6); double b = (.06 + .62 * Math.pow(Math.max(0, ny * .75 + nz * .5 - nx * .3), 1.7) + .16 * Math.max(0, -ny) + .22 * edge) * (1 - .98 * hollow(x, y)); l.add(new double[]{x, y, z, g * (1.25 + r.nextDouble() * .3), b, r.nextDouble()}); } }
        // long lower jaw, hanging open: a horseshoe of bone with a chin
        for (int row = 0; row < 3; row++) for (int i = 0; i <= 26; i++) { double u = Math.PI * i / 26, c = Math.cos(u), s = Math.sin(u), x = Math.signum(c) * Math.pow(Math.abs(c), .62) * (.45 - row * .045), y = -.66 - Math.pow(s, .7) * (.72 - row * .085), z = .12 + .42 * s; double b = (.14 + .26 * s + (row == 0 ? .2 : row == 2 ? -.06 : .05)) * (i < 2 || i > 24 ? .7 : 1); l.add(new double[]{x, y, z, g * 1.3, b, r.nextDouble()}); }
        for (int i = 0; i < 12; i++) l.add(new double[]{(r.nextDouble() - .5) * .3, -1.3 - r.nextDouble() * .1, .5, g * 1.4, .42, r.nextDouble()});
        l.sort(Comparator.comparingDouble(q -> q[2])); PUFF = l.toArray(double[][]::new); l.clear();
        // darkness that lies in the hollows, over whatever smoke drifts into them; densest in the middle
        for (double y = 1; y > -.6; y -= .05) for (double x = -.75; x < .76; x += .05) { double v = hollow(x, y); if (v > .5 && Math.abs(x) < half(y) - .06) l.add(new double[]{x + (r.nextDouble() - .5) * .02, y + (r.nextDouble() - .5) * .02, depth(x, y) + .34, .062 + r.nextDouble() * .02, v > .93 ? .8 : v * .5}); }
        DARK = l.toArray(double[][]::new); l.clear();
        // torn smoke behind and, thinner, in front
        for (int i = 0; i < 64; i++) { double a = r.nextDouble() * Math.PI * 2, d = .72 + r.nextDouble() * .62; l.add(new double[]{Math.cos(a) * d * .95, Math.sin(a) * d * 1.08 - .08, -.35 - r.nextDouble() * .5, .2 + r.nextDouble() * .24, .1 + r.nextDouble() * .22, a}); }
        TORN = l.toArray(double[][]::new);
    }
    /** r to the right, u up, f towards the viewer. */
    private record Face(V3 r, V3 u, V3 f) { V3 at(double x, double y, double z) { return new V3(X + (r.x() * x + u.x() * y + f.x() * z) * R, Y + (r.y() * x + u.y() * y + f.y() * z) * R, Z + (r.z() * x + u.z() * y + f.z() * z) * R); } }
    private static float s(double v) { return (float) (v * R); }

    /** age in ticks since it rose, pieces 0..1 = how much of it is left, alpha 0..1. The painter's pull is set by the caller. */
    public static void draw(Painter p, float age, float pieces, float alpha) {
        double dx = p.cx - X, dz = p.cz - Z, flat = Math.max(1, Math.hypot(dx, dz)), yaw = Math.atan2(dx, dz) + .42 * Math.sin(age * .0045), pitch = Math.clamp(Math.atan2(p.cy - Y, flat) * .8, -1.05, .5) + .05 * Math.sin(age * .0071);
        V3 h = new V3(Math.sin(yaw), 0, Math.cos(yaw)), right = new V3(Math.cos(yaw), 0, -Math.sin(yaw)), f = h.mul(Math.cos(pitch)).add(0, Math.sin(pitch), 0), up = f.cross(right); Face o = new Face(right, up, f);
        float rise = Bursts.ease(Math.min(1, age / 80)), life = alpha * rise; double bolt = bolt(age); float shade = p.shade; p.shade = 0;
        sky(p, age, life * (.35f + .65f * pieces), bolt); shaft(p, o, age, life * pieces);
        V3 m = o.at(0, 0, -.8); p.sprite(GLOW, Sprites.GLOW, m.x(), m.y(), m.z(), s(2.5), 0, Colors.alpha(GREEN, (.17f + .1f * (float) bolt) * life * pieces));
        for (int i = 0; i < TORN.length; i++) { double[] q = TORN[i]; if (i * 29 % TORN.length >= TORN.length * (.25 + .75 * pieces)) continue; double a = q[5] + age * .0012, d = Math.hypot(q[0], q[1]) * (1 + .09 * Math.sin(age * .011 + i)) * (1 + (1 - pieces) * .5); V3 v = o.at(Math.cos(a) * d, Math.sin(a) * d, q[2]); p.sprite(SOFT, SMOKE0 + i % 4, v.x(), v.y(), v.z(), s(q[3] * 1.5), age * .003f * (i % 2 * 2 - 1) + i, Colors.alpha(Colors.mix(NIGHT, GREEN, (float) (q[4] + .25 * bolt)), life * .62f)); }
        double k = .3 + .7 * rise; int n = PUFF.length;
        for (int i = 0; i < n; i++) {
            double[] q = PUFF[i]; double gone = Math.clamp((q[5] - pieces) * 5 + (pieces >= 1 ? -1 : 0), 0, 1); float a = alpha * Math.clamp(age / 45 - (float) q[5] * .8f, 0, 1) * (float) (1 - gone); if (a <= .01f) continue;
            double t = 1 - rise, drift = .012, x = q[0] * k + Math.sin(age * .023 + i * 1.9) * drift + gone * (q[0] * .5 + .2), y = q[1] * k - t * .9 + Math.cos(age * .019 + i * 2.7) * drift + gone * .3; V3 v = o.at(x, y, q[2]);
            double b = Math.clamp(q[4] * (.92 + .12 * Math.sin(age * .03 + q[0] * 5 + q[1] * 7)) + .18 * bolt * q[4], 0, 1); int c = b < .5 ? Colors.mix(NIGHT, GREEN, (float) b * 1.9f) : Colors.mix(GREEN, PALE, (float) (b - .5) * 1.5f);
            p.sprite(SOFT, SMOKE0 + i % 4, v.x(), v.y(), v.z(), s(q[3] * (1.02 + gone)), age * .004f * (i % 2 * 2 - 1) + i, Colors.alpha(c, a * .88f));
            if (b > .42 && i % 2 == 0) p.sprite(GLOW, SMOKE0 + (i + 1) % 4, v.x(), v.y(), v.z(), s(q[3] * 1.3), -age * .005f + i, Colors.alpha(GREEN, a * .13f * (float) b));
        }
        if (pieces > .2f) for (double[] q : DARK) { V3 v = o.at(q[0] * k + Math.sin(age * .02 + q[1] * 40) * .01, q[1] * k - (1 - rise) * .9, q[2]); p.sprite(SOFT, q[4] > .5 ? DOT : SMOKE0 + (int) (q[3] * 900) % 4, v.x(), v.y(), v.z(), s(q[3]), (float) (q[1] * 30 + age * .003), Colors.alpha(NIGHT, life * (float) (q[4] * Math.clamp((pieces - .2) * 3, 0, 1)))); }
        if (pieces > .3f) mouth(p, o, life * Math.clamp((pieces - .3f) * 2.5f, 0, 1));
        serpent(p, o, age, alpha * Math.clamp(pieces * 2, 0, 1), pieces); p.shade = shade;
    }
    /** Darkness in the throat and two rows of uneven teeth that have grown together. */
    private static void mouth(Painter p, Face o, float a) {
        for (int i = 0; i < 7; i++) { V3 v = o.at((i % 3 - 1) * .15, -.78 - i / 3 * .13, .2); p.sprite(SOFT, DOT, v.x(), v.y(), v.z(), s(.2), s(.16), 0, Colors.alpha(NIGHT, a * .8f)); }
        Random r = new Random(5); for (int row = 0; row < 2; row++) { int n = 11 - row; double x = -.29 + row * .02; for (int i = 0; i < n; i++) {
            double w = .038 + r.nextDouble() * .026, l = (row == 0 ? .1 : .07) * (.7 + r.nextDouble() * .75) * (i == 2 || i == n - 3 ? 1.4 : 1), cx = x + w / 2, bend = sq(cx) * .6, y = row == 0 ? -.57 + bend : -1.12 + bend * 2.6, z = .56 - sq(cx) * 1.9; x += w; if (r.nextInt(9) == 0 && i > 1) continue; double e = row == 0 ? -l : l; double lean = (r.nextDouble() - .5) * .018;
            V3 a0 = o.at(cx - w * .5, y, z), b0 = o.at(cx + w * .5, y, z), b1 = o.at(cx + w * .34 + lean, y + e, z + .03), a1 = o.at(cx - w * .34 + lean, y + e, z + .03), ridge0 = o.at(cx, y, z + .035), ridge1 = o.at(cx + lean, y + e * 1.06, z + .05); int base = Colors.alpha(Colors.mix(DEEP, GREEN, .75f), a), tip = Colors.alpha(Colors.mix(GREEN, PALE, .75f), a), dim = Colors.alpha(Colors.mix(DEEP, GREEN, .55f), a);
            put(p, a0, ridge0, ridge1, a1, base, base, tip, tip); put(p, ridge0, b0, b1, ridge1, base, dim, Colors.mix(tip, dim, .5f), tip); } }
    }
    private static void put(Painter p, V3 a, V3 b, V3 c, V3 d, int ca, int cb, int cc, int cd) { p.quad(SOFT, WHITE, (float) (a.x() - p.cx), (float) (a.y() - p.cy), (float) (a.z() - p.cz), (float) (b.x() - p.cx), (float) (b.y() - p.cy), (float) (b.z() - p.cz), (float) (c.x() - p.cx), (float) (c.y() - p.cy), (float) (c.z() - p.cz), (float) (d.x() - p.cx), (float) (d.y() - p.cy), (float) (d.z() - p.cz), ca, cb, cc, cd); }
    /** It leaves the throat two seconds after the skull, needs six seconds to uncoil, and lifts its head at the end. */
    private static void serpent(Painter p, Face o, float age, float alpha, float pieces) {
        float out = Bursts.ease(Math.clamp((age - 40) / 130, 0, 1)) * Math.clamp(pieces * 1.5f, 0, 1); int n = (int) (SNAKE * out); if (n < 4 || alpha < .05f) return; V3[] q = new V3[n + 1]; double[] w = new double[n + 1]; int[] c = new int[n + 1];
        for (int i = 0; i <= n; i++) {
            double u = i / (double) SNAKE, wave = u * 10.2 - age * .012, grow = Math.min(1, u * 3.2), x = Math.sin(wave) * (.03 + .43 * u) * grow, y = -.92 - 1.02 * Math.min(u, .8) * 1.1 + Math.max(0, u - .8) * 1.3, z = .3 + .5 * grow + Math.cos(wave) * .24 * grow; q[i] = o.at(x, y, z);
            double end = (n - i) / (double) SNAKE; w[i] = R * (.042 + .062 * Math.sin(Math.PI * Math.min(1, .12 + u * .88))) * (end < .1 ? .7 + end * 3 : 1); boolean ring = i % 6 < 2; c[i] = Colors.alpha(Colors.mix(DEEP, GREEN, (ring ? .5f : .95f)), alpha);
        }
        Solid.tube(p, SCALES, q, n + 1, w, c, 8, true); V3 dir = q[n].sub(q[n - 2]).norm().mul(.55).add(o.f.mul(.6)).add(0, -.12, 0).norm(); Solid.snakeHead(p, Solid.Frame.look(q[n].add(dir.mul(R * .05)), dir, R * .42, 0), Colors.alpha(GREEN, alpha), Colors.alpha(Colors.mix(GREEN, PALE, .5f), alpha), Colors.alpha(PALE, alpha), Math.sin(age * .07) > -.2);
        for (int i = 2; i < n; i += 3) p.sprite(GLOW, SMOKE0 + i % 4, q[i].x(), q[i].y(), q[i].z(), (float) w[i] * 2.3f, age * .01f + i, Colors.alpha(GREEN, alpha * .1f));
    }
    /** Lightning inside the cloud: 0..1, a double flicker every six to ten seconds. */
    static double bolt(float age) { double q = age % 173, k = age % 281; return Math.max(flick(q - 120), flick(k - 40)); }
    private static double flick(double t) { return t < 0 || t > 14 ? 0 : t < 3 ? 1 - t / 4 : t < 5 ? .2 : 1 - (t - 5) / 9; }
    /** The cloud the mark hangs from, lit green from below. */
    private static void sky(Painter p, float age, float a, double bolt) {
        for (int i = 0; i < 46; i++) { double u = i * 2.39996 + age * .0006 * (i % 3 + 1), d = Math.sqrt((i + .5) / 46) * 250, x = X + Math.cos(u) * d, z = Z + Math.sin(u) * d, y = Y + 84 + 16 * Math.sin(i * 1.7) + d * .05; float near = (float) Math.max(0, 1 - d / 230), size = 44 + i * 13 % 26; int c = Colors.mix(NIGHT, GREEN, near * near * .5f + .03f + (float) bolt * .35f * near);
            p.plane(SOFT, i % 2 == 0 ? CLOUD : SMOKE4 + i % 4, x, y, z, Math.cos(u * 2) * size, 0, Math.sin(u * 2) * size, -Math.sin(u * 2) * size, size * .12, Math.cos(u * 2) * size, Colors.alpha(c, a * .68f * (float) Math.clamp((262 - d) / 70, 0, 1))); }
        if (bolt > .05) { Random r = new Random((long) (age / 20)); double x = X + r.nextDouble() * 140 - 70, z = Z + r.nextDouble() * 140 - 70, y = Y + 80; p.sprite(GLOW, Sprites.GLOW, x, y, z, 90, 0, Colors.alpha(PALE, a * .3f * (float) bolt)); fork(p, r, new V3(x, y, z), new V3(x + r.nextDouble() * 110 - 55, y - 18, z + r.nextDouble() * 110 - 55), 1.1f, PALE, a * (float) bolt, 2); }
    }
    /** A jagged bolt with side arms. */
    static void fork(Painter p, Random r, V3 a, V3 b, float w, int c, float alpha, int arms) {
        int n = 9; V3 q = a, d = b.sub(a); double l = d.len(); for (int i = 1; i <= n; i++) { double j = i == n ? 0 : l * .055; V3 e = a.add(d.mul(i / (double) n)).add((r.nextDouble() - .5) * 2 * j, (r.nextDouble() - .5) * j, (r.nextDouble() - .5) * 2 * j); p.line(GLOW, STREAK, q.x(), q.y(), q.z(), e.x(), e.y(), e.z(), w * 4, w * 4, Colors.alpha(c, alpha * .28f), Colors.alpha(c, alpha * .28f)); p.line(GLOW, WHITE, q.x(), q.y(), q.z(), e.x(), e.y(), e.z(), w * .5f, w * .45f, Colors.alpha(c, alpha), Colors.alpha(c, alpha));
            if (arms > 0 && i > 1 && i < n && r.nextInt(3) == 0) fork(p, r, e, e.add(d.mul(.3)).add((r.nextDouble() - .5) * l * .4, 0, (r.nextDouble() - .5) * l * .4), w * .55f, c, alpha * .7f, arms - 1); q = e; }
    }
    /** Green light that falls from the throat on the tower and the roofs. */
    private static void shaft(Painter p, Face o, float age, float a) {
        V3 from = o.at(0, -.9, .2); for (int i = 0; i < 7; i++) { double u = i * Math.PI * 2 / 7 + age * .002, d = i == 0 ? 0 : 34 + i * 7 % 5 * 5; p.line(GLOW, RAY, from.x(), from.y(), from.z(), X + Math.cos(u) * d, 66, Z + Math.sin(u) * d, 9, 34, Colors.alpha(GREEN, a * .16f), Colors.alpha(GREEN, 0)); }
        p.ground(GLOW, Sprites.GLOW, X, 146, Z, 26, 0, Colors.alpha(GREEN, a * .2f));
    }
    /** The mark mirrored in the lake, in broken strokes. */
    public static void mirror(Painter p, float age, float pieces, float alpha, Impostor.Water water) {
        double up = p.cy - Impostor.LAKE; if (up < .3 || up > 80 || alpha * pieces < .05f) return; double dx = p.cx - X, dz = p.cz - Z, l = Math.max(1, Math.hypot(dx, dz)), rx = dz / l, rz = -dx / l, ux = -dx / l, uz = -dz / l;
        for (int i = 0; i < PUFF.length; i += 4) { double[] q = PUFF[i]; if (q[4] < .3 || q[5] > pieces) continue; double x = X + rx * q[0] * R, y = Y + q[1] * R, z = Z + rz * q[0] * R, k = up / (up + y - Impostor.LAKE), hx = p.cx + (x - p.cx) * k, hz = p.cz + (z - p.cz) * k; if (!water.at(hx, hz)) continue; double w = R * .085 * k * (1.3 + Math.sin(age * .11 + i)), len = w * 2.2 + up * .03, wob = Math.sin(age * .08 + i * 1.3) * w * .6;
            p.plane(GLOW, Sprites.GLOW, hx + rx * wob, Impostor.LAKE + .035, hz + rz * wob, rx * w, 0, rz * w, ux * len, 0, uz * len, Colors.alpha(GREEN, alpha * .3f * (float) q[4])); }
    }
}
