package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Painter.SOLID;
import static dev.saga.vfx.engine.Sprites.*;

/**
 * Shapes with a front, a back and sides. Matter goes to the SOLID layer, is lit by the place and hides what is behind it; where it is half
 * transparent it goes to SOFT without its back faces. Films and shells of light go to GLOW, brighter where the eye looks along them.
 */
public final class Solid {
    private Solid() {}
    private static final double TAU = Math.PI * 2;
    /** An axis system: o the origin, a b c the directions of x y z, each as long as one unit there. */
    public record Frame(V3 o, V3 a, V3 b, V3 c) {
        /** c looks along dir, b is up as far as possible. roll turns it about dir. */
        public static Frame look(V3 o, V3 dir, double size, double roll) { V3 c = dir.norm(), a = c.side().mul(-1), b = c.cross(a); double s = Math.sin(roll), k = Math.cos(roll); return new Frame(o, a.mul(k * size).add(b.mul(s * size)), b.mul(k * size).add(a.mul(-s * size)), c.mul(size)); }
        /** Turned freely in the air by the angle w; seed gives every piece its own axis. */
        public static Frame tumble(V3 o, double size, double w, double seed) {
            double x = w + seed * 3.1, y = w * .63 + seed * 5.7, sx = Math.sin(x), cx = Math.cos(x), sy = Math.sin(y), cy = Math.cos(y);
            return new Frame(o, new V3(cy, sx * sy, -cx * sy).mul(size), new V3(0, cx, sx).mul(size), new V3(sy, -sx * cy, cx * cy).mul(size));
        }
        public static Frame up(V3 o, double size, double yaw) { double s = Math.sin(yaw) * size, k = Math.cos(yaw) * size; return new Frame(o, new V3(k, 0, s), new V3(0, size, 0), new V3(-s, 0, k)); }
        public V3 at(double x, double y, double z) { return new V3(o.x() + a.x() * x + b.x() * y + c.x() * z, o.y() + a.y() * x + b.y() * y + c.y() * z, o.z() + a.z() * x + b.z() * y + c.z() * z); }
        public Frame move(double x, double y, double z) { return new Frame(at(x, y, z), a, b, c); }
        /** Turned about its own axis b (yaw) or a (pitch). */
        public Frame yaw(double w) { double s = Math.sin(w), k = Math.cos(w); return new Frame(o, a.mul(k).add(c.mul(-s)), b, c.mul(k).add(a.mul(s))); }
        public Frame pitch(double w) { double s = Math.sin(w), k = Math.cos(w); return new Frame(o, a, b.mul(k).add(c.mul(s)), c.mul(k).add(b.mul(-s))); }
        public Frame roll(double w) { double s = Math.sin(w), k = Math.cos(w); return new Frame(o, a.mul(k).add(b.mul(s)), b.mul(k).add(a.mul(-s)), c); }
    }

    /** One face. in = a point inside the body, which decides what is its front. */
    public static void face(Painter p, int sprite, V3 a, V3 b, V3 c, V3 d, V3 in, int argb, boolean lit) {
        double ux = c.x() - a.x(), uy = c.y() - a.y(), uz = c.z() - a.z(), wx = d.x() - b.x(), wy = d.y() - b.y(), wz = d.z() - b.z(), nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, l = Math.sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-9) return; nx /= l; ny /= l; nz /= l;
        double mx = (a.x() + b.x() + c.x() + d.x()) / 4, my = (a.y() + b.y() + c.y() + d.y()) / 4, mz = (a.z() + b.z() + c.z() + d.z()) / 4; if ((mx - in.x()) * nx + (my - in.y()) * ny + (mz - in.z()) * nz < 0) { nx = -nx; ny = -ny; nz = -nz; }
        if ((p.cx - mx) * nx + (p.cy - my) * ny + (p.cz - mz) * nz <= 0) return; int col = lit ? shade(p, argb, nx, ny, nz) : argb;
        double eu = b.sub(a).len(), ev = d.sub(a).len(); float su = (float) Math.min(1, Math.max(.06, eu * .5)), sv = (float) Math.min(1, Math.max(.06, ev * .5)), ou = (float) (Math.abs(eu * 7.3 + ny) % 1) * (1 - su), ov = (float) (Math.abs(ev * 5.1 + nx) % 1) * (1 - sv);
        ou = Math.round(ou * 16) / 16f; ov = Math.round(ov * 16) / 16f; p.part(argb >>> 24 >= 250 && p.fade >= 1 ? SOLID : SOFT, sprite, ou, ov, ou + su, ov + sv, a, b, c, d, col, col, col, col);
    }
    /** The game's own light on blocks: top bright, one pair of sides darker than the other. */
    static int shade(Painter p, int c, double nx, double ny, double nz) { double s = nx * nx * .64 + nz * nz * .8 + ny * ny * (ny > 0 ? 1 : .5); return Colors.scale(c, (float) s * p.light); }

    /** A box of half sizes x y z in the units of the frame. */
    public static void box(Painter p, int sprite, Frame f, double x, double y, double z, int argb, boolean lit) {
        V3 a = f.at(-x, -y, -z), b = f.at(x, -y, -z), c = f.at(x, y, -z), d = f.at(-x, y, -z), e = f.at(-x, -y, z), g = f.at(x, -y, z), h = f.at(x, y, z), i = f.at(-x, y, z);
        face(p, sprite, a, b, c, d, f.o, argb, lit); face(p, sprite, g, e, i, h, f.o, argb, lit); face(p, sprite, e, a, d, i, f.o, argb, lit); face(p, sprite, b, g, h, c, f.o, argb, lit); face(p, sprite, d, c, h, i, f.o, argb, lit); face(p, sprite, e, g, b, a, f.o, argb, lit);
    }
    /** A splinter or spike: four shaded sides from the foot to the tip, and a short blunt end below. w = half width, r = its turn. */
    public static void spike(Painter p, int sprite, V3 foot, V3 tip, double w, double r, int low, int high) {
        V3 d = tip.sub(foot), n = d.norm(), s = n.side(), u = s.cross(n); V3[] q = new V3[4]; for (int i = 0; i < 4; i++) { double t = r + i * Math.PI / 2; q[i] = foot.add(d.mul(.16)).add(s.mul(Math.cos(t) * w)).add(u.mul(Math.sin(t) * w)); } V3 in = foot.add(d.mul(.3)), low2 = foot.sub(d.mul(.02));
        for (int i = 0; i < 4; i++) { V3 a = q[i], b = q[(i + 1) & 3]; slope(p, sprite, a, b, tip, in, low, high); slope(p, sprite, b, a, low2, in, low, low); }
    }
    private static void slope(Painter p, int sprite, V3 a, V3 b, V3 tip, V3 in, int low, int high) {
        V3 n = b.sub(a).cross(tip.sub(a)).norm(); if (a.sub(in).dot(n) < 0) n = n.mul(-1); if ((p.cx - a.x()) * n.x() + (p.cy - a.y()) * n.y() + (p.cz - a.z()) * n.z() <= 0) return;
        int c0 = shade(p, low, n.x(), n.y(), n.z()), c1 = shade(p, high, n.x(), n.y(), n.z()); p.part(low >>> 24 >= 250 && high >>> 24 >= 250 && p.fade >= 1 ? SOLID : SOFT, sprite, 0, 0, .3f, .5f, a, b, tip, tip, c0, c0, c1, c1);
    }
    /** A round rope, root or snake through the points; r and color per point. */
    public static void tube(Painter p, int sprite, V3[] q, int n, double[] r, int[] color, int sides, boolean lit) {
        if (n < 2) return; V3[] old = null, now = new V3[sides]; V3 s = q[1].sub(q[0]).norm().side();
        for (int i = 0; i < n; i++) {
            V3 d = (i == 0 ? q[1].sub(q[0]) : i == n - 1 ? q[i].sub(q[i - 1]) : q[i + 1].sub(q[i - 1])).norm(); s = s.sub(d.mul(s.dot(d))); s = s.len() < 1e-5 ? d.side() : s.norm(); V3 u = d.cross(s); now = new V3[sides];
            for (int k = 0; k < sides; k++) { double w = k * TAU / sides; now[k] = q[i].add(s.mul(Math.cos(w) * r[i])).add(u.mul(Math.sin(w) * r[i])); }
            if (old != null) { V3 in = q[i - 1].lerp(q[i], .5); int col = color[i]; for (int k = 0; k < sides; k++) { int m = (k + 1) % sides; face(p, sprite, old[k], old[m], now[m], now[k], in, col, lit); } }
            old = now;
        }
    }
    public static void tube(Painter p, int sprite, V3[] q, int n, double r, int color, int sides) { double[] w = new double[n]; int[] c = new int[n]; java.util.Arrays.fill(w, r); java.util.Arrays.fill(c, color); tube(p, sprite, q, n, w, c, sides, true); }
    /** A closed ring of rope, or a part of it. */
    public static void hoop(Painter p, int sprite, V3 o, V3 a, V3 b, double radius, double r, int color, int parts, int sides, double from, double to) { V3[] q = new V3[parts + 1]; for (int i = 0; i <= parts; i++) { double t = from + (to - from) * i / parts; q[i] = o.add(a.mul(Math.cos(t) * radius)).add(b.mul(Math.sin(t) * radius)); } tube(p, sprite, q, parts + 1, r, color, sides); }

    /** A curved blade that stands in space: an arc from -span to span about its middle, thick in the middle and sharp at both ends. side = along the blade, out = the way it bulges. */
    public static void blade(Painter p, V3 o, V3 side, V3 out, double radius, double span, double w, double thick, Colors c, float o1) {
        V3 n = side.cross(out).norm(), s = side.norm(), f = out.norm(); int parts = 10; V3[] l = null;
        for (int i = 0; i <= parts; i++) {
            double t = (i * 2.0 / parts - 1) * span, k = Math.cos(t / span * Math.PI / 2), r0 = radius - w * k; V3 d = s.mul(Math.sin(t)).add(f.mul(Math.cos(t))), m = o.sub(f.mul(radius * .6)); V3[] q = {m.add(d.mul(radius)), m.add(d.mul(r0)).add(n.mul(thick * k)), m.add(d.mul(r0 - w * .25 * k)), m.add(d.mul(r0)).sub(n.mul(thick * k))};
            if (l != null) { int hot = Colors.alpha(c.core, o1), body = Colors.alpha(c.main, o1 * .9f), back = Colors.alpha(c.edge, o1 * .35f); for (int j = 0; j < 4; j++) { int m2 = (j + 1) & 3, ca = j == 0 ? hot : j == 2 ? back : body, cb = m2 == 0 ? hot : m2 == 2 ? back : body; p.part(GLOW, WHITE, .4f, .4f, .6f, .6f, l[j], l[m2], q[m2], q[j], ca, cb, cb, ca); } }
            l = q;
        }
        // the sharp side gets a soft line, which keeps it visible when it is seen edge on
        V3 x = null; for (int i = 0; i <= parts; i++) { double t = (i * 2.0 / parts - 1) * span; V3 m = o.sub(f.mul(radius * .6)).add(s.mul(Math.sin(t) * radius)).add(f.mul(Math.cos(t) * radius)); float a = o1 * (float) Math.cos(t / span * Math.PI / 2); if (x != null) { p.line(GLOW, STREAK, x.x(), x.y(), x.z(), m.x(), m.y(), m.z(), (float) w * .5f, (float) w * .5f, Colors.alpha(c.main, a * .5f), Colors.alpha(c.main, a * .5f)); p.line(GLOW, STREAK, x.x(), x.y(), x.z(), m.x(), m.y(), m.z(), (float) w * .13f, (float) w * .13f, Colors.alpha(c.core, a), Colors.alpha(c.core, a)); } x = m; }
    }
    /** Light on a cone or pipe about the line from a to b: radius ra and rb, colour per end. Brighter at its outline, as a skin of air or light is. */
    public static void funnel(Painter p, V3 a, V3 b, double ra, double rb, int sides, double turn, int ca, int cb) {
        V3 d = b.sub(a).norm(), s = d.side(), u = s.cross(d); V3 oa = null, ob = null; int ka = 0, kb = 0;
        for (int i = 0; i <= sides; i++) { double w = i * TAU / sides + turn; V3 n = s.mul(Math.cos(w)).add(u.mul(Math.sin(w))), qa = a.add(n.mul(ra)), qb = b.add(n.mul(rb)); int la = Colors.alpha(ca, rim(p, qa, n)), lb = Colors.alpha(cb, rim(p, qb, n)); if (oa != null) p.part(GLOW, WHITE, .4f, .4f, .6f, .6f, oa, qa, qb, ob, ka, la, lb, kb); oa = qa; ob = qb; ka = la; kb = lb; }
    }
    /** 1 where the surface is seen from the side, less where the eye looks straight at it. */
    static float rim(Painter p, V3 q, V3 n) { double x = p.cx - q.x(), y = p.cy - q.y(), z = p.cz - q.z(), l = Math.sqrt(x * x + y * y + z * z); double k = l < 1e-6 ? 0 : Math.abs((x * n.x() + y * n.y() + z * n.z()) / l); double v = 1 - k; return (float) (.16 + .84 * v * v); }

    /** What the surface of a dome shows at a point: dir = unit direction from its middle. */
    public interface Film { int at(V3 dir, float rim); }
    /** Part of a ball of glass: from height h0 to h1 (angles over the ground), from angle w0 to w1 round it. */
    public static void shell(Painter p, V3 o, double rx, double ry, double w0, double w1, double h0, double h1, int across, int rows, Film film) {
        V3[] old = new V3[across + 1]; int[] oc = new int[across + 1];
        for (int j = 0; j <= rows; j++) { double h = h0 + (h1 - h0) * j / rows, k = Math.cos(h), y = Math.sin(h); V3 l = null; int lc = 0;
            for (int i = 0; i <= across; i++) { double w = w0 + (w1 - w0) * i / across; V3 d = new V3(Math.cos(w) * k, y, Math.sin(w) * k), q = o.add(d.x() * rx, d.y() * ry, d.z() * rx); int c = film.at(d, rim(p, q, d)); if (j > 0 && i > 0) p.part(GLOW, WHITE, .4f, .4f, .6f, .6f, old[i - 1], old[i], q, l, oc[i - 1], oc[i], c, lc); if (i > 0) { old[i - 1] = l; oc[i - 1] = lc; } l = q; lc = c; }
            old[across] = l; oc[across] = lc; }
    }

    // ---- things
    /** A small bird. f looks the way it flies; flap = the phase of its wings; f's unit is its length. */
    public static void bird(Painter p, Frame f, double flap, int body, int wing, int beak) {
        V3 tail = f.at(0, .06, -.62), in = f.o; V3[] r = {f.at(0, .17, .05), f.at(.15, 0, .05), f.at(0, -.17, .05), f.at(-.15, 0, .05)}; V3 neck = f.at(0, .12, .42);
        for (int i = 0; i < 4; i++) { V3 a = r[i], b = r[(i + 1) & 3]; slope(p, PLUMAGE, a, b, tail, in, body, body); slope(p, PLUMAGE, b, a, neck, in, body, body); }
        Frame h = f.move(0, .15, .4); box(p, PLUMAGE, h, .09, .09, .1, body, true); spike(p, WHITE, h.at(0, -.01, .08), h.at(0, -.02, .27), .04 * f.c.len(), .785, beak, beak);
        for (int s = -1; s <= 1; s += 2) { double w = Math.sin(flap) * .95 + .15, v = Math.sin(flap - .9) * .8; V3 a = f.at(s * .1, .08, .22), b = f.at(s * .1, .08, -.2), m = f.at(s * (.1 + .36 * Math.cos(w)), .08 + .36 * Math.sin(w), .2), n = f.at(s * (.1 + .36 * Math.cos(w)), .08 + .36 * Math.sin(w), -.16), e = f.at(s * (.1 + .36 * Math.cos(w) + .36 * Math.cos(w * .4 + v)), .08 + .36 * Math.sin(w) + .36 * Math.sin(w * .4 + v), .02), g = f.at(s * (.1 + .36 * Math.cos(w) + .34 * Math.cos(w * .4 + v)), .08 + .36 * Math.sin(w) + .34 * Math.sin(w * .4 + v), -.16);
            both(p, PLUMAGE, a, b, n, m, wing); both(p, PLUMAGE, m, n, g, e, Colors.scale(wing, .8f)); }
        both(p, PLUMAGE, f.at(-.05, .06, -.5), f.at(.05, .06, -.5), f.at(.14, .1, -.86), f.at(-.14, .1, -.86), wing);
    }
    /** A thin sheet that is seen from both sides. */
    public static void both(Painter p, int sprite, V3 a, V3 b, V3 c, V3 d, int argb) { V3 n = c.sub(a).cross(d.sub(b)).norm(); if (n.y() < 0) n = n.mul(-1); int col = shade(p, argb, n.x(), n.y(), n.z()); p.part(argb >>> 24 >= 250 && p.fade >= 1 ? SOLID : SOFT, sprite, 0, 0, .4f, .4f, a, b, c, d, col, col, col, col); }
    /** A key as long as the unit of f.b, the bow at the top: a real ring, a round shaft and two teeth. */
    public static void key(Painter p, Frame f, int gold, int dark) {
        double u = f.b.len(); hoop(p, IRON, f.at(0, .34, 0), f.a.norm(), f.b.norm(), .15 * u, .042 * u, gold, 10, 4, 0, TAU); V3[] q = {f.at(0, .2, 0), f.at(0, -.48, 0)}; tube(p, IRON, q, 2, .045 * u, gold, 5); box(p, IRON, f.move(0, .14, 0), .085, .03, .085, dark, true); box(p, IRON, f.move(0, .04, 0), .065, .018, .065, dark, true);
        box(p, IRON, f.move(.11, -.42, 0), .09, .04, .028, gold, true); box(p, IRON, f.move(.09, -.29, 0), .065, .03, .028, gold, true); box(p, IRON, f.move(.17, -.38, 0), .025, .05, .028, dark, true);
    }
    /** The head of a snake, mouth a little open, tongue out. Unit = its length. */
    public static void snakeHead(Painter p, Frame f, int skin, int belly, int eye, boolean tongue) {
        V3[][] r = {{f.at(-.16, .1, -.35), f.at(.16, .1, -.35), f.at(.16, -.08, -.35), f.at(-.16, -.08, -.35)}, {f.at(-.3, .14, .05), f.at(.3, .14, .05), f.at(.28, -.02, .05), f.at(-.28, -.02, .05)}, {f.at(-.13, .05, .6), f.at(.13, .05, .6), f.at(.12, -.02, .6), f.at(-.12, -.02, .6)}};
        for (int i = 1; i < 3; i++) { V3 in = r[i - 1][0].lerp(r[i - 1][2], .5).lerp(r[i][0].lerp(r[i][2], .5), .5); for (int k = 0; k < 4; k++) face(p, SCALES, r[i - 1][k], r[i - 1][(k + 1) & 3], r[i][(k + 1) & 3], r[i][k], in, k == 2 ? belly : skin, true); } face(p, SCALES, r[2][0], r[2][1], r[2][2], r[2][3], f.o, skin, true);
        Frame j = f.move(0, -.08, .05).pitch(-.28); box(p, SCALES, j.move(0, 0, .2), .13, .035, .32, belly, true);
        for (int s = -1; s <= 1; s += 2) { box(p, WHITE, f.move(s * .22, .13, .2), .05, .05, .07, eye, false); spike(p, WHITE, f.at(s * .09, .01, .52), f.at(s * .09, -.13, .55), .025 * f.c.len(), 0, 0xFFF6F0DC, 0xFFFFFFFF); }
        if (tongue) for (int s = -1; s <= 1; s += 2) { V3 a = f.at(0, -.03, .55), b = f.at(0, -.05, .82), c = f.at(s * .08, -.02, .98); p.line(SOFT, WHITE, a.x(), a.y(), a.z(), b.x(), b.y(), b.z(), (float) f.c.len() * .016f, (float) f.c.len() * .014f, 0xFFB3202C, 0xFFB3202C); p.line(SOFT, WHITE, b.x(), b.y(), b.z(), c.x(), c.y(), c.z(), (float) f.c.len() * .014f, (float) f.c.len() * .008f, 0xFFB3202C, 0xFFB3202C); }
    }
    /** A note: head, stem and flag; unit = its height from the middle. */
    public static void note(Painter p, Frame f, int color, boolean pair) {
        int dark = Colors.scale(color, .72f);
        for (int i = 0; i < (pair ? 2 : 1); i++) { double x = pair ? i * .95 - .45 : 0; Frame h = f.move(x - .18, -.72, 0).roll(.35); box(p, WHITE, h, .3, .17, .17, color, false); box(p, WHITE, h, .2, .23, .13, color, false); box(p, WHITE, f.move(x + .07, .06, 0), .045, .76, .045, dark, false); }
        if (pair) box(p, WHITE, f.move(.1, .76, 0).roll(.08), .52, .1, .05, dark, false); else { box(p, WHITE, f.move(.24, .58, 0).roll(-.85), .25, .07, .04, dark, false); box(p, WHITE, f.move(.42, .25, 0), .04, .2, .04, dark, false); }
    }
    private static final double[][] HEART = {{0, -1.05}, {.5, -.5}, {.95, .05}, {1.0, .5}, {.68, .86}, {.3, .82}, {0, .5}};
    /** A plump heart; unit = half its width. */
    public static void heart(Painter p, Frame f, int color) {
        for (int s = -1; s <= 1; s += 2) for (int z = -1; z <= 1; z += 2) { V3 mid = f.at(s * .42, .18, z * .46), low = f.at(0, .1, z * .38); for (int i = 1; i < HEART.length; i++) { V3 a = f.at(s * HEART[i - 1][0], HEART[i - 1][1], 0), b = f.at(s * HEART[i][0], HEART[i][1], 0); slope(p, WHITE, a, b, mid, f.o, Colors.scale(color, .8f), color); } slope(p, WHITE, f.at(0, -1.05, 0), low, mid, f.o, Colors.scale(color, .8f), color); slope(p, WHITE, low, f.at(0, .5, 0), mid, f.o, color, color); }
    }
    /** A wand or any other stick: handle and tapering shaft along c. */
    public static void wand(Painter p, Frame f, int wood, int grip) { box(p, WOOD, f.move(0, 0, -.33), .05, .05, .17, grip, true); box(p, WOOD, f.move(0, 0, -.14), .062, .062, .03, Colors.scale(grip, 1.25f), true); V3[] q = {f.at(0, 0, -.14), f.at(0, 0, .5)}; double u = f.c.len(); tube(p, WOOD, q, 2, new double[]{.036 * u, .014 * u}, new int[]{wood, wood}, 5, true); }
    /** A flower with a bent stem, two leaves and five petals round a heart that looks up and out. open 0..1, unit = height. */
    public static void flower(Painter p, Frame f, double open, int petal, int heart, int green) {
        V3 a = f.o, b = f.at(.03, .45 * open, .02), c = f.at(.1, .9 * open, .05); double u = f.b.len(); tube(p, WHITE, new V3[]{a, b, c}, 3, .028 * u, green, 4); for (int s = 0; s < 2; s++) { Frame l = f.move(.02, .22 * open, .01).yaw(s * 2.6 + .4); both(p, LEAF_FACE, l.at(0, 0, 0), l.at(.07, .05, .12 * open), l.at(0, .14 * open, .32 * open), l.at(-.07, .05, .12 * open), green); }
        double o = Math.clamp(open * 1.8 - .8, 0, 1); if (o <= 0) { spike(p, WHITE, c, f.at(.12, .9 * open + .16, .06), .045 * u, 0, green, petal); return; } Frame h = new Frame(c, f.a, f.b, f.c).pitch(.35);
        for (int i = 0; i < 5; i++) { Frame q = h.yaw(i * TAU / 5); double lift = .24 - .12 * o; both(p, PETAL_FACE, q.at(0, 0, 0), q.at(.1, lift * .6, .1 * o + .03), q.at(0, lift, .26 * o + .03), q.at(-.1, lift * .6, .1 * o + .03), i % 2 == 0 ? petal : Colors.scale(petal, .9f)); } box(p, WHITE, h.move(0, .05, 0), .045, .04, .045, heart, true);
    }
    private static final int LEAF_FACE = WHITE, PETAL_FACE = WHITE;
    /** A board with an iron band near each end; along a, half sizes in units. */
    public static void bar(Painter p, Frame f, double half, double h, double d, int wood, int iron) { box(p, WOOD, f, half, h, d, wood, true); for (int s = -1; s <= 1; s += 2) { box(p, IRON, f.move(s * half * .72, 0, 0), h * .5, h * 1.16, d * 1.25, iron, true); box(p, WHITE, f.move(s * half * .72, 0, d * 1.3), h * .2, h * .2, d * .35, Colors.scale(iron, 1.5f), true); } }
}
