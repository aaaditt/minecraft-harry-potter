package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;
import static dev.saga.vfx.engine.Bursts.ease;

/** The parts effects are made of: shapes in space, on a body or on the ground. Every hit of a fight has three beats: a bright core for two ticks, its own shape for about ten, and something that stays. */
final class Forms {
    private Forms() {}
    static final double TAU = Math.PI * 2; static final int STONE = 0xFF9A958C, WOOD = 0xFF8A5E34, IRONC = 0xFF6E727A, GOLD = 0xFFE2AE45;

    /** First beat. Also lights up the place for a moment. */
    static void core(Field f, V3 a, Colors c, double s, int light) {
        float q = .4f + .6f * f.flash; f.env.shine(a, light, 4);
        f.show(5, (p, t, k) -> { float o = t < 2 ? 1 : 1 - (t - 2) / 3; if (o <= 0) return; p.sprite(GLOW, Sprites.GLOW, a.x(), a.y(), a.z(), (float) (1.5 * s * (.7 + .1 * t)), 0, Colors.alpha(c.main, .75f * o * q)); p.sprite(GLOW, Sprites.GLOW, a.x(), a.y(), a.z(), (float) (.62 * s), 0, Colors.alpha(c.core, o * q)); });
    }
    /** What stays on the ground: a mark that fades at its end only. */
    static void mark(Field f, V3 a, int sprite, int layer, int color, double size, int life) {
        double y = f.env.floor(a.x(), a.y(), a.z()); if (Double.isNaN(y) || a.y() - y > 2.2) return; double turn = f.range(0, TAU); double high = .02 + f.rnd.nextDouble() * .012;
        f.show(life, (p, t, k) -> p.ground(layer, sprite, a.x(), y + high, a.z(), (float) (size * (.75 + .25 * ease(Math.min(1, t / 4)))), (float) turn, Colors.alpha(color, k < .6f ? 1 : (1 - k) / .4f)));
    }
    static int stuff(Field f, V3 a, int other) { int m = f.env.matter(a.x(), a.y(), a.z()); return m == 0 ? other : m | 0xFF000000; }
    /** Solid stones thrown out of the place, in the colour of the block they come from. dir may be null. */
    static void stones(Field f, V3 a, V3 dir, int color, double n, double speed, double size, int life) {
        double fl = f.env.floor(a.x(), a.y(), a.z());
        for (int i = f.n(n); i > 0; i--) { V3 d = f.dir(); if (dir != null) d = d.mul(.6).add(dir).norm(); f.mote(Painter.SOLID, Sprites.STONE, a.add(d.mul(size))).vel(d.x() * speed * f.range(.5, 1.2), Math.abs(d.y()) * speed * .8 + speed * f.range(.3, .8), d.z() * speed * f.range(.5, 1.2)).grav(.034).drag(.975).floor(fl).cube().size(size * f.range(.45, 1.1), size * .3).color(Colors.scale(color, (float) f.range(.78, 1.12))).life((int) f.range(life * .7, life * 1.3)); }
    }
    static void splinters(Field f, V3 a, V3 dir, int c0, int c1, double n, double speed, double size, int life) {
        double fl = f.env.floor(a.x(), a.y(), a.z());
        for (int i = f.n(n); i > 0; i--) { V3 d = f.dir(); if (dir != null) d = d.mul(.7).add(dir).norm(); f.mote(Painter.SOLID, WHITE, a.add(d.mul(.1))).vel(d.x() * speed, d.y() * speed * .7 + speed * .5, d.z() * speed).grav(.028).drag(.97).floor(fl).splinter().size(size * f.range(.5, 1.1), size * .3).color(i % 2 == 0 ? c0 : c1).life((int) f.range(life * .7, life * 1.3)); }
    }
    /** Sparks that fall and glow on the ground. */
    static void embers(Field f, V3 a, int c0, int c1, double n, double speed, double size, int life) { double fl = f.env.floor(a.x(), a.y(), a.z()); for (int i = f.n(n); i > 0; i--) { V3 d = f.dir(); f.mote(GLOW, DOT, a).vel(d.x() * speed, Math.abs(d.y()) * speed + .03, d.z() * speed).grav(.012).drag(.95).floor(fl).size(size, size * .3).color(c0, c1).twinkle().life((int) f.range(life * .6, life * 1.2)); } }

    /** A ball of light that is thin in the middle and bright at its outline. */
    static void ball(Painter p, V3 o, double rx, double ry, int color, float alpha) { Solid.shell(p, o, rx, ry, 0, TAU, -Math.PI / 2, Math.PI / 2, 14, 7, (d, rim) -> Colors.alpha(color, rim * alpha)); }

    /** Glass: a thin film, bright at the rim, slow waves in it, a strong ripple round the place that was hit, and cracks as its time runs out. lack 0..1. */
    static void dome(Painter p, V3 o, double rx, double ry, double w0, double w1, Colors c, float alpha, float t, V3 hit, float ripple, double grow) {
        // whoever stands inside must see out: there the glass is only a breath, and what hits it still shows
        double ix = (p.cx - o.x()) / rx, iy = (p.cy - o.y()) / ry, iz = (p.cz - o.z()) / rx; float out = (float) Math.clamp((Math.sqrt(ix * ix + iy * iy + iz * iz) - 1.1) * 3, .45, 1), ring = .45f + .55f * out;
        double top = -.12 + (Math.PI / 2 + .12) * grow; boolean whole = w1 - w0 > 6.2;
        Solid.shell(p, o, rx, ry, w0, w1, -.12, top, whole ? 26 : 12, 8, (d, rim) -> {
            double v = Math.sin(d.y() * 7 - t * .09 + d.x() * 2) * Math.sin(d.x() * 5 + d.z() * 6 + t * .05), e = rim * .62 + .05 + .05 * v, edge = whole ? 1 : Math.clamp(Math.min(1, 6 * Math.min(1 - Math.abs((Math.atan2(d.z(), d.x()) - (w0 + w1) / 2 + 9.4248) % TAU - Math.PI) / ((w1 - w0) / 2), 1)), 0, 1);
            if (grow < 1) e += .8 * Math.exp(-Math.pow((Math.asin(Math.clamp(d.y(), -1, 1)) - top) * 5, 2)); float hot = 0;
            if (hit != null && ripple > 0) { double a = Math.acos(Math.clamp(d.dot(hit), -1, 1)), r = (1 - ripple) * 2.2; hot = (float) (ripple * (Math.exp(-Math.pow((a - r) * 5.5, 2)) + .6 * Math.exp(-Math.pow((a - r * .55) * 7, 2)) + .7 * Math.exp(-a * a * 9))); }
            return Colors.alpha(Colors.mix(c.main, c.core, Math.min(1, hot * .9f + (rim > .7f ? (rim - .7f) * 1.5f : 0))), alpha * (float) ((e * out + hot * .9 * ring) * edge * clear(p, o.x() + d.x() * rx, o.y() + d.y() * ry, o.z() + d.z() * rx))); });
        if (whole && grow >= 1) p.ring(GLOW, o.x(), o.y() + .03, o.z(), V3.X, V3.Z, rx * .995, .045f, Colors.alpha(c.main, alpha * .55f), 36, 0, TAU);
    }
    /** Glass right before the eye is not seen; otherwise its edge would cut through the view. */
    private static double clear(Painter p, double x, double y, double z) { x -= p.cx; y -= p.cy; z -= p.cz; return Math.clamp((Math.sqrt(x * x + y * y + z * z) - .5) / 1.9, 0, 1); }
    /** Cracks in the glass round one place. */
    static void cracks(Painter p, V3 o, double rx, double ry, V3 hit, Colors c, float alpha, double reach, int seed) {
        java.util.Random r = new java.util.Random(seed); V3 s = hit.side(), u = s.cross(hit); for (int i = 0; i < 7; i++) { double w = i * TAU / 7 + r.nextDouble() * .5, len = reach * (.5 + r.nextDouble() * .6); V3 l = null; for (int j = 0; j <= 5; j++) { double q = len * j / 5; w += (r.nextDouble() - .5) * .5; V3 d = hit.mul(Math.cos(q)).add(s.mul(Math.cos(w) * Math.sin(q))).add(u.mul(Math.sin(w) * Math.sin(q))), m = o.add(d.x() * rx, d.y() * ry, d.z() * rx); if (l != null) p.line(GLOW, STREAK, l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .022f, .016f, Colors.alpha(c.core, alpha), Colors.alpha(c.core, alpha * (1 - j / 6f))); l = m; } }
    }

    /** Fire on the ground or a block: tongues that stand in space, each from two crossed sheets, hot at the foot. high = height of the tallest. */
    static void tongues(Painter p, V3 g, int n, double spread, double high, float t, float o, Colors c, int seed) {
        for (int i = 0; i < n; i++) { double w = i * 2.39996 + seed, r = spread * Math.sqrt((i + .3) / n), h = high * (1 - .45 * r / Math.max(.01, spread)) * (.75 + .3 * Math.sin(t * .6 + i * 2.1)) * o; tongue(p, g.add(Math.cos(w) * r, 0, Math.sin(w) * r), h, h * .42, w + t * .03, t + i * 3.7, c, o, r / Math.max(.01, spread)); }
    }
    static void tongue(Painter p, V3 g, double h, double w, double turn, double t, Colors c, float o, double cool) {
        if (h < .02) return; int sprite = FLAME + Math.floorMod((int) (t * .55), 6), low = Colors.alpha(Colors.mix(c.core, c.main, (float) cool * .7f), o), up = Colors.alpha(Colors.mix(c.main, c.edge, .15f + .5f * (float) cool), o * .9f); double lean = Math.sin(t * .23) * .14 * h;
        for (int j = 0; j < 2; j++) { double a = turn + j * Math.PI / 2, x = Math.cos(a) * w, z = Math.sin(a) * w; V3 q0 = g.add(-x, -.02, -z), q1 = g.add(x, -.02, z), q2 = q1.add(lean, h, lean * .5), q3 = q0.add(lean, h, lean * .5); p.part(GLOW, sprite, 0, 0, 1, 1, q0, q1, q2, q3, low, low, up, up); }
        p.sprite(GLOW, Sprites.GLOW, g.x(), g.y() + h * .3, g.z(), (float) (h * .55), 0, Colors.alpha(c.main, o * .22f * p.halo));
    }
    /** Fire that climbs a body from the feet and wraps it. */
    static void burning(Painter p, Skin k, float t, float o, float climb, Colors c, int seed) {
        java.util.Random r = new java.util.Random(seed); int n = (int) Math.clamp(k.h * 15, 14, 44);
        for (int i = 0; i < n; i++) { Skin.Spot s = k.spot((i + .5) / n, .2 + .6 * r.nextDouble(), r.nextDouble()); double y = (s.at().y() - k.foot.y()) / k.h; if (y > climb) continue; double h = k.h * (.46 - .16 * y) * (.75 + .5 * r.nextDouble()) * o; V3 m = s.at().add(s.out().mul(.06)).add(0, -h * .18, 0); tongue(p, m, h, h * .42, i, t + i * 5, c, o * .95f, .25 + y * .7); }
    }
    /** Lightning that crawls over a body, from place to place along its surface. */
    static void crawl(Painter p, Skin k, Colors c, float o, float t, int arcs, float w, int seed) {
        for (int i = 0; i < arcs; i++) { java.util.Random r = new java.util.Random(seed + i * 31L + (int) (t / 2.5f + i * .37f) * 977L); double u = r.nextDouble(); V3 l = null; Skin.Spot s = k.spot(u, r.nextDouble(), r.nextDouble()); V3 at = s.at().add(s.out().mul(.03));
            for (int j = 0; j < 5; j++) { Skin.Spot best = null; double near = 9; for (int q = 0; q < 5; q++) { Skin.Spot e = k.spot(r.nextDouble(), r.nextDouble(), r.nextDouble()); double d = Math.abs(e.at().sub(at).len() - k.h * .17); if (d < near) { near = d; best = e; } } V3 m = best.at().add(best.out().mul(.05)); V3 mid = at.lerp(m, .5).add((r.nextDouble() - .5) * .1, (r.nextDouble() - .5) * .1, (r.nextDouble() - .5) * .1).add(best.out().mul(.05)); float a = o * (1 - j * .14f), b = w * (1 - j * .15f); p.beam(at.x(), at.y(), at.z(), mid.x(), mid.y(), mid.z(), b, c, a); p.beam(mid.x(), mid.y(), mid.z(), m.x(), m.y(), m.z(), b, c, a); if (j == 2) { V3 e = m.add(best.out().mul(.3)).add((r.nextDouble() - .5) * .3, r.nextDouble() * .25, (r.nextDouble() - .5) * .3); p.beam(m.x(), m.y(), m.z(), e.x(), e.y(), e.z(), b * .6f, c, a); } at = m; } }
    }
    /** Rope of light or hemp from a to b with two strands that turn about each other. */
    static void cord(Painter p, V3 a, V3 b, double slack, double r, int c0, int c1, double turn) {
        int n = (int) Math.clamp(b.sub(a).len() * 5, 4, 26); V3[][] q = new V3[2][n + 1]; V3 d = b.sub(a).norm(), s = d.side(), u = s.cross(d); for (int i = 0; i <= n; i++) { double k = i / (double) n, w = k * b.sub(a).len() * 7 + turn; V3 m = a.lerp(b, k).add(0, -Math.sin(k * Math.PI) * slack, 0); for (int j = 0; j < 2; j++) q[j][i] = m.add(s.mul(Math.cos(w + j * Math.PI) * r * .7)).add(u.mul(Math.sin(w + j * Math.PI) * r * .7)); } Solid.tube(p, WHITE, q[0], n + 1, r, c0, 4); Solid.tube(p, WHITE, q[1], n + 1, r, c1, 4);
    }
    static void coil(Painter p, V3 o, double radius, double r, int c0, int c1, double tilt, double turn, double part) {
        V3 a = new V3(Math.cos(turn), 0, Math.sin(turn)), b = new V3(-Math.sin(turn), 0, Math.cos(turn)).mul(Math.cos(tilt)).add(0, Math.sin(tilt), 0); int n = 18; for (int j = 0; j < 2; j++) { V3[] q = new V3[n + 1]; for (int i = 0; i <= n; i++) { double w = i * TAU * part / n, v = w * 7 + j * Math.PI; q[i] = o.add(a.mul(Math.cos(w) * (radius + Math.cos(v) * r * .7))).add(b.mul(Math.sin(w) * (radius + Math.cos(v) * r * .7))).add(0, Math.sin(v) * r * .7, 0); } Solid.tube(p, WHITE, q, n + 1, r, j == 0 ? c0 : c1, 4); }
    }

    // ---- shared bursts with a new form
    /** Somebody is gone with a twist: smoke is drawn in, the body of air narrows with a crack, torn wisps roll outward. quiet = a small one. */
    static void apparate(Field f, V3 a, Colors c, float s) {
        double x = a.x(), y = a.y(), z = a.z(); boolean small = s < .75f; int dark = Colors.mix(c.edge, 0xFF0B0810, .45f);
        for (int i = f.n(small ? 9 : 20); i > 0; i--) { double t = f.range(0, TAU), r = f.range(.9, 1.5) * s, h = f.range(-1, 1) * s; f.mote(SOFT, SMOKE0 + i % 4, x + Math.cos(t) * r, y + h, z + Math.sin(t) * r).home(new V3(x, y + h * .3, z), .11).swirl(x, z, .42).drag(.8).in(.1).size(.32 * s, .12 * s).color(Colors.alpha(dark, .9f), Colors.alpha(dark, .8f)).spin(.2).life(7); }
        f.show(9, (p, t, k) -> { double tight = k < .45 ? 1 - k / .45 : 0, grow = k < .45 ? .55 : .55 * (1 - (k - .45) / .55); float o = (k < .6f ? 1 : (1 - k) / .4f) * Math.min(1, t / 4 + .15f); int n = 13; for (int j = 0; j < 4; j++) { V3[] q = new V3[n]; double[] r = new double[n]; int[] col = new int[n]; for (int i = 0; i < n; i++) { double u = i / (n - 1.0) * 2 - 1, w = u * 2.6 + t * 1.1 + j * TAU / 4, rad = (.05 + grow * (.25 + .75 * Math.abs(u)) * (.35 + .65 * tight)) * s; q[i] = new V3(x + Math.cos(w) * rad, y + u * s * (1.05 + .25 * (1 - tight)), z + Math.sin(w) * rad); r[i] = (.02 + .085 * (1 - u * u)) * s * (k < .5 ? 1 : 1.6 - 1.2 * k); col[i] = Colors.alpha(j == 0 ? Colors.mix(dark, c.main, .55f) : dark, .97f * o); } Solid.tube(p, WHITE, q, n, r, col, 5, true); } });
        f.show(4, 5, null, (p, t, k) -> { p.line(GLOW, STREAK, x, y - 1.5 * s * (1 - k), z, x, y + 1.5 * s * (1 - k), z, .05f * s, .05f * s, Colors.alpha(c.core, 1 - k), Colors.alpha(c.core, 1 - k)); p.glow(x, y, z, .34f * s * (1 - .5f * k), c, .9f * (1 - k)); });
        for (int i = f.n(small ? 7 : 18); i > 0; i--) { double t = i * TAU / 18 + f.range(-.2, .2), v = f.range(.11, .19) * s; f.mote(SOFT, SMOKE0 + i % 4, x + Math.cos(t) * .2 * s, y + f.range(-.8, .5) * s, z + Math.sin(t) * .2 * s).vel(Math.cos(t) * v, f.range(-.01, .025), Math.sin(t) * v).swirl(x, z, .05).drag(.9).delay(5).in(.1).spin(f.range(-.09, .09)).size(.24 * s, .52 * s).color(Colors.alpha(i % 4 == 0 ? Colors.mix(c.main, dark, .3f) : dark, .88f), Colors.alpha(dark, .35f)).lit().life((int) f.range(14, 24)); }
        V3 g = Bursts.ground(f, a); if (!small) for (int i = f.n(8); i > 0; i--) { V3 d = Field.circle(f.range(0, TAU), 1); f.mote(SOFT, SMOKE0 + i % 4, g.add(d.mul(.3 * s)).add(0, .08, 0)).vel(d.mul(.1 * s)).delay(5).drag(.87).size(.12 * s, .3 * s).color(Colors.alpha(stuff(f, g, 0xFF8C7A62), .6f), 0x308C7A62).lit().life(18); }
    }
    /** A clean little burst of magic with depth: a soft core, short rays into all directions, and sparks that hang. */
    static void sparkle(Field f, V3 a, Colors c, float s) {
        V3[] d = new V3[9]; for (int i = 0; i < d.length; i++) d[i] = f.dir(); f.show(9, (p, t, k) -> { float o = (1 - k) * (1 - k); p.rim = c.edge; p.glow(a.x(), a.y(), a.z(), .36f * s * (.7f + .5f * ease(k)), c, o); for (int i = 0; i < d.length; i++) { double e = (.25 + .75 * ease(k)) * (.55 + i % 3 * .22) * s, b = e * .35 + .5 * k * s * .6; V3 m = a.add(d[i].mul(b)), n = a.add(d[i].mul(e)); p.line(GLOW, TAIL, m.x(), m.y(), m.z(), n.x(), n.y(), n.z(), .01f, .05f * s, Colors.alpha(c.main, 0), Colors.alpha(i % 2 == 0 ? c.core : c.main, o * 1.3f)); } p.rim = 0; });
        for (int i = f.n(14); i > 0; i--) f.mote(GLOW, i % 4 == 0 ? STAR : SPARK, a.add(f.dir().mul(.2 * s))).vel(f.dir().mul(.075 * s)).size(.13 * s * f.range(.6, 1.2), .02).rot(0).color(c.core, c.main).twinkle().drag(.91).life((int) f.range(12, 26));
    }
    static void clang(Field f, V3 a, Colors c, float s) {
        core(f, a, new Colors(0xFFE2A0, 0xFFFFFF, 0x8A4A10), .5 * s, 9); double fl = f.env.floor(a.x(), a.y(), a.z());
        for (int i = f.n(18); i > 0; i--) { V3 d = f.dir(); f.mote(GLOW, STREAK, a).vel(d.x() * .24 * s, d.y() * .16 * s + .07, d.z() * .24 * s).grav(.026).drag(.96).streak(1.8).size(.032 * s, .012).color(0xFFFFF4D0, 0xFFFF7A1B).floor(fl).life((int) f.range(10, 20)); } stones(f, a, null, IRONC, 3, .12 * s, .035 * s, 20);
        f.show(8, (p, t, k) -> ball(p, a, .55 * s * ease(k), .55 * s * ease(k), c.main, (1 - k) * .55f));
    }
    /** House points: small cut gems jump out, turn and fall. */
    static void points(Field f, V3 a, Colors c, float s) {
        core(f, a, c, .45 * s, 8); double fl = f.env.floor(a.x(), a.y(), a.z()); for (int i = f.n(13); i > 0; i--) { V3 d = Field.circle(f.range(0, TAU), f.range(.03, .09) * s); f.mote(Painter.SOLID, WHITE, a).vel(d.x(), f.range(.14, .23) * s, d.z()).grav(.014).drag(.98).splinter().floor(fl).size(.07 * s, .05 * s).color(i % 3 == 0 ? c.core : c.main).delay(i / 4).life((int) f.range(28, 46)); }
        for (int i = f.n(10); i > 0; i--) f.mote(GLOW, SPARK, a.add(f.dir().mul(.25 * s))).vel(0, f.range(.04, .1) * s, 0).rot(0).size(.1 * s, .02).color(c.core, c.main).twinkle().life((int) f.range(14, 26));
    }
    /** Glass that was hit: part of a ball about the place, with a ripple running through it. */
    static void glass(Field f, V3 a, Colors c, float s, V3 from) {
        f.env.shine(a, 10, 4); f.show(16, (p, t, k) -> { V3 e = new V3(p.cx, p.cy, p.cz), d = from != null ? from.mul(-1) : e.sub(a).norm(); double r = 1.9 * s; V3 o = a.sub(d.mul(r)); V3 side = d.side(), up = side.cross(d); float q = 1 - k; int rows = 7, n = 16; V3[] old = new V3[n + 1]; int[] oc = new int[n + 1];
            for (int j = 0; j <= rows; j++) { double w = j * .125; V3 l = null; int lc = 0; for (int i = 0; i <= n; i++) { double u = i * TAU / n; V3 m = d.mul(Math.cos(w)).add(side.mul(Math.cos(u) * Math.sin(w))).add(up.mul(Math.sin(u) * Math.sin(w))), v = o.add(m.mul(r)); double wave = Math.exp(-Math.pow((w - k * 1.05) * 9, 2)) + .55 * Math.exp(-Math.pow((w - k * .62) * 11, 2)) + .8 * Math.exp(-w * w * 40) * q; float fade = (float) Math.clamp((.875 - w) * 4, 0, 1) * q; int col = Colors.alpha(Colors.mix(c.main, c.core, (float) Math.min(1, wave)), fade * (.14f + (float) wave * .95f)); if (j > 0 && i > 0) p.part(GLOW, WHITE, .4f, .4f, .6f, .6f, old[i - 1], old[i], v, l, oc[i - 1], oc[i], col, lc); if (i > 0) { old[i - 1] = l; oc[i - 1] = lc; } l = v; lc = col; } old[n] = l; oc[n] = lc; }
            if (k < .5f) for (int i = 0; i < 6; i++) { double u = i * TAU / 6 + .3, w = .2; V3 m = o.add(d.mul(Math.cos(w)).add(side.mul(Math.cos(u) * Math.sin(w))).add(up.mul(Math.sin(u) * Math.sin(w))).mul(r + .02)); V3 x = side.mul(.11 * s), y = up.mul(.11 * s); p.plane(GLOW, RUNE0 + i % 4, m.x(), m.y(), m.z(), x.x(), x.y(), x.z(), y.x(), y.y(), y.z(), Colors.alpha(c.core, 1 - k * 2)); } });
        for (int i = f.n(10); i > 0; i--) { V3 d = f.dir(); f.mote(GLOW, STREAK, a).vel(d.mul(.2 * s)).drag(.86).streak(1.6).size(.025 * s, .01).color(c.core, c.main).life(9); }
    }
    /** A key turns in the air where the lock is, and light comes out of the gap. */
    static void key(Field f, V3 a, Colors c, float s, V3 into) {
        V3 d = into; f.show(26, (p, t, k) -> { V3 n = d != null ? d : a.sub(new V3(p.cx, p.cy, p.cz)).norm(); double in = ease(Math.min(1, t / 6)), turn = (Math.PI / 2) * ease(Math.clamp((t - 8) / 5, 0, 1)), gone = Math.min(1, (26 - t) / 5); V3 side = n.side(), up = side.cross(n); double cs = Math.cos(turn), sn = Math.sin(turn); V3 tooth = up.mul(cs).add(side.mul(sn)), flat = tooth.cross(n).mul(-1); double z = .85 * s * gone; V3 o = a.sub(n.mul((.62 - .34 * in) * s));
            Solid.key(p, new Solid.Frame(o, tooth.mul(z), n.mul(-z), flat.mul(z)), GOLD, 0xFFB07A22); p.glow(a.x(), a.y(), a.z(), .16f * s, c, (float) Math.min(1, t / 8)); if (t > 12) { float q = Math.max(0, 1 - (t - 12) / 12); for (int i = 0; i < 4; i++) { double w = .5 + i * Math.PI / 2; p.line(GLOW, TAIL, a.x(), a.y(), a.z(), a.x() + (side.x() * Math.cos(w) + up.x() * Math.sin(w)) * s * 1.1 * (1 - q * .6), a.y() + (side.y() * Math.cos(w) + up.y() * Math.sin(w)) * s * 1.1 * (1 - q * .6), a.z() + (side.z() * Math.cos(w) + up.z() * Math.sin(w)) * s * 1.1 * (1 - q * .6), .015f, .1f * s, Colors.alpha(c.core, 0), Colors.alpha(c.main, q)); } p.ring(a.x(), a.y(), a.z(), side, up, .2 * s + (1 - q) * .9 * s, .05f * s * q, Colors.alpha(c.core, q)); } });
        for (int i = f.n(10); i > 0; i--) f.mote(GLOW, SPARK, a).vel(f.dir().mul(.09 * s)).drag(.88).rot(0).size(.1 * s, .01).color(c.core, c.main).delay(12).life(16);
    }
    /** Slowed time: a dial of thin arcs over the ground, its hands turn slower and slower. */
    static void dial(Field f, V3 g, Colors c, float s) {
        int n = 24; double[] lift = new double[n + 1]; double r = 1.75 * s; for (int i = 0; i <= n; i++) { V3 o = Field.circle(i * TAU / n, r); double y = f.env.floor(g.x() + o.x(), g.y() + .5, g.z() + o.z()); lift[i] = Double.isNaN(y) || Math.abs(y - g.y()) > 1.1 ? 0 : y + .05 - g.y(); } lift[n] = lift[0];
        f.show(46, (p, t, k) -> { float o = Math.min(1, k * 7) * Math.min(1, (1 - k) * 3); double e = ease(Math.min(1, k * 5)), slow = 6.5 * (1 - Math.pow(1 - k, 3.4)); V3 l = null; for (int i = 0; i <= n * e; i++) { double w = i * TAU / n; V3 m = g.add(Math.cos(w) * r, lift[i], Math.sin(w) * r); if (l != null && i % 6 != 0) p.line(GLOW, STREAK, l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .035f * s, .035f * s, Colors.alpha(c.main, o * .8f), Colors.alpha(c.main, o * .8f)); if (i % 2 == 0) { double q = i % 6 == 0 ? .72 : .86; V3 b = g.add(Math.cos(w) * r * q, lift[i], Math.sin(w) * r * q), d = g.add(Math.cos(w) * r * .95, lift[i], Math.sin(w) * r * .95); p.line(GLOW, STREAK, b.x(), b.y(), b.z(), d.x(), d.y(), d.z(), i % 6 == 0 ? .05f * s : .022f * s, i % 6 == 0 ? .05f * s : .022f * s, Colors.alpha(c.core, o * .8f), Colors.alpha(c.core, o * .8f)); } l = m; }
            for (int j = 0; j < 2; j++) { double w = j == 0 ? slow : slow / 12 + 1, q = (j == 0 ? .84 : .55) * r; V3 d = Field.circle(w, 1); p.line(GLOW, TAIL, g.x() - d.x() * .2 * s, g.y() + .07, g.z() - d.z() * .2 * s, g.x() + d.x() * q, g.y() + .07, g.z() + d.z() * q, .05f * s, .05f * s, Colors.alpha(c.main, o * .3f), Colors.alpha(c.core, o)); } });
        for (int i = f.n(22); i > 0; i--) f.mote(GLOW, DOT, g.add(f.range(-1.5, 1.5) * s, f.range(.2, 2.2) * s, f.range(-1.5, 1.5) * s)).vel(0, -.09, 0).drag(.9).size(.035 * s, .025 * s).color(c.core, c.main).life((int) f.range(30, 46));
    }
    /** Something becomes something else: eight blocks come apart, turn about each other and close to a new whole. */
    static void turning(Field f, V3 a, Colors c, float s) {
        core(f, a, c, .4 * s, 9); f.show(26, (p, t, k) -> { double out = Math.sin(Math.min(1, k * 1.15) * Math.PI), z = .15 * s * (k > .85 ? (1 - k) / .15 : Math.min(1, t / 3)); Solid.Frame w = Solid.Frame.tumble(a, 1, k * 5.5, .2); for (int i = 0; i < 8; i++) { double x = (i & 1) * 2 - 1, y = (i >> 1 & 1) * 2 - 1, q = (i >> 2) * 2 - 1, r = .155 * s + out * .34 * s; V3 m = w.at(x * r, y * r, q * r); Solid.Frame e = Solid.Frame.tumble(m, z, k * 5.5 + out * (1 + i * .7), .2); Solid.box(p, CRYSTAL, e, 1, 1, 1, (i + (int) (k * 6)) % 2 == 0 ? c.main : Colors.mix(c.main, c.core, .6f), true); } p.glow(a.x(), a.y(), a.z(), (float) (.26 * s * (.6 + out)), c, .8f * Math.min(1, (1 - k) * 3)); }); Bursts.sparks(f, a, c, 9, .13 * s, .03 * s, 14);
    }
    /** Feathers and a slow upward turn of light. */
    static void lift(Field f, V3 a, Colors c, float s) {
        V3 g = Bursts.ground(f, a); f.show(26, (p, t, k) -> { float o = Math.min(1, k * 6) * (1 - k); for (int j = 0; j < 3; j++) { V3 l = null; for (int i = 0; i <= 14; i++) { double u = i / 14.0, w = u * 3.4 + t * .16 + j * TAU / 3, r = (.62 - .2 * u) * s; V3 m = g.add(Math.cos(w) * r, (u * 1.5 + k * .8) * s, Math.sin(w) * r); float q = o * (float) Math.sin(u * Math.PI); if (l != null) p.beam(l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .02f * s, c, q); l = m; } } });
        for (int i = f.n(8); i > 0; i--) f.mote(SOFT, FEATHER, a.add(f.dir().mul(.5 * s)).add(0, .2 * s, 0)).vel(f.range(-.03, .03), f.range(.03, .07), f.range(-.03, .03)).grav(.0028).drag(.95).sway(.009).floor(g.y()).tumble().spin(.05).size(.2 * s, .14 * s).color(0xFFFFFFFF, c.core).life((int) f.range(34, 56));
    }
    /** Ropes fly in, go round and pull tight. */
    static void ropes(Field f, V3 a, V3 g, Colors c, float s, Body b) {
        int dark = Colors.scale(c.main, .68f); double h = b == null ? 1.8 * s : b.height(), w = b == null ? .42 * s : b.width() * .62 + .03; int n = (int) Math.clamp(Math.round(h * 2.2), 3, 7);
        f.show(34, (p, t, k) -> { V3 o = b == null || !b.alive() ? g : b.at(t % 1); double gone = Math.min(1, (34 - t) / 4); for (int i = 0; i < n; i++) { double q = ease(Math.clamp((t - i * 1.2) / 7, 0, 1)); if (q <= 0) continue; coil(p, o.add(0, h * (.16 + .62 * i / (n - 1)), 0), w + (1 - q) * 1.1, .034 * gone * Math.max(.7, s), c.main, dark, (i % 2 * 2 - 1) * .2, i * 1.9 + (1 - q) * 5, .35 + .65 * q); } if (t > 8) Solid.box(p, WHITE, Solid.Frame.up(o.add(0, h * .5, 0), .1 * gone, t * .01).move(0, 0, w * 10), .9, .8, .6, c.main, true); });
    }
    /** Stone climbs over the surface from the feet. */
    static void petrify(Field f, V3 a, V3 g, Colors c, float s, Body b) {
        int crust = Colors.mix(STONE, c.main, .35f); Body q = b != null ? b : nobody(g, s); f.show(30, (p, t, k) -> { if (q.self() || !q.alive()) return; Skin m = Skin.of(p, q, t % 1); double top = 1.05 * ease(Math.min(1, t / 14)); float o = k < .75f ? 1 : (1 - k) * 4; m.crust(p, Sprites.STONE, .025, top, crust, o); double y = m.foot.y() + top * m.h; if (top < 1) for (int i = 0; i < 2; i++) p.ring(GLOW, m.foot.x(), y, m.foot.z(), V3.X, V3.Z, m.w * .62 + i * .05, .06f, Colors.alpha(i == 0 ? c.core : c.main, .9f), 18, 0, TAU); });
        stones(f, a, null, crust, 9, .1 * s, .05 * s, 24); Bursts.smoke(f, g.add(0, .1, 0), 0xFFB9BEC2, 7, .6 * s, .2 * s, .012, 20);
    }
    /** A soft band of cloth over the mouth and round the head. shut 0..1. */
    static void band(Painter p, Body m, float pt, double shut, int color, int seam, float fade) {
        V3 o = m.at(pt).add(0, m.height() * .84, 0), look = m.look(pt); double r = Math.max(.27, m.width() * .47), rr = r + (1 - ease(shut)) * 1.1, yaw = Math.atan2(look.z(), look.x()); int n = 16;
        for (int i = 0; i < n; i++) { double w = yaw + i * TAU / n, v = w + TAU / n, h0 = .06 * (1 + .6 * Math.max(0, Math.cos(w - yaw))), h1 = .06 * (1 + .6 * Math.max(0, Math.cos(v - yaw))); V3 x = Field.circle(w, rr), y = Field.circle(v, rr), in = o.add(Field.circle(w + TAU / n / 2, rr - .2)); Solid.face(p, WHITE, o.add(x).add(0, -h0, 0), o.add(y).add(0, -h1, 0), o.add(y).add(0, h1, 0), o.add(x).add(0, h0, 0), in, Colors.alpha(i % 4 == 0 ? Colors.mix(color, seam, .4f) : color, fade), true); }
    }
    /** The spell met a wall or the ground: there is nobody to draw anything on. */
    static Body nobody(V3 g, float s) { Body b = still(g, s); return new Body() { public boolean alive() { return false; } public boolean self() { return true; } public V3 at(float t) { return b.at(t); } public double width() { return b.width(); } public double height() { return b.height(); } public V3 look(float t) { return V3.Z; } }; }
    static Body still(V3 g, float s) { V3 o = new V3(g.x(), g.y() - .04, g.z()); return new Body() { public boolean alive() { return true; } public V3 at(float t) { return o; } public double width() { return .6 * s; } public double height() { return 1.8 * s; } public V3 look(float t) { return V3.Z; } }; }
    /** Gone piece by piece: small cubes loosen from the surface, drift up and go out. */
    static void dissolve(Field f, V3 a, V3 g, Colors c, float s, Body b) {
        Body q = b != null ? b : nobody(g, s); if (!q.self()) { Skin k = new Skin(q, 1); for (int i = f.n(64); i > 0; i--) { Skin.Spot e = k.spot(f.rnd.nextDouble(), f.rnd.nextDouble(), f.rnd.nextDouble()); double y = (e.at().y() - k.foot.y()) / k.h; f.mote(Painter.SOLID, WHITE, e.at()).vel(e.out().mul(.012).add(0, .012 + .02 * f.rnd.nextDouble(), 0)).drag(.98).grav(-.0012).cube().spin(.04).in(.02).size(f.range(.045, .085) * Math.max(.6, k.h / 1.8), .006).color(i % 3 == 0 ? c.core : i % 3 == 1 ? c.main : c.edge).delay((int) ((1 - y) * 12 + f.range(0, 3))).life((int) f.range(14, 26)); } }
        f.show(18, (p, t, k) -> { if (q.self() || !q.alive()) return; Skin m = Skin.of(p, q, t % 1); double y = ease(Math.min(1, t / 14)); m.film(p, GLOW, .03, 1, V3.X.mul(0), (v, h, rim) -> Colors.alpha(c.core, (float) Math.exp(-Math.pow((h - y) * 9, 2)) * (1 - k))); }); f.env.shine(a, 7, 4);
    }
    /** The surface of the target once more, as light: moved aside (twin), larger or smaller (size change). */
    static void twin(Field f, V3 a, V3 g, Colors c, float s, Body b, double aside, double grow) {
        Body q = b != null ? b : nobody(g, s); f.env.shine(a, 9, 5); f.show(26, (p, t, k) -> { if (q.self() || !q.alive()) return; Skin m = Skin.of(p, q, t % 1); V3 r = q.look(1).side(); float o = Math.min(1, t / 3) * Math.min(1, (1 - k) * 2);
            if (aside != 0) { double d = aside * ease(Math.min(1, k * 1.6f)) * Math.max(.7, m.w); m.film(p, GLOW, .01, 1, r.mul(d), (v, h, rim) -> Colors.alpha(c.main, o * (.07f + .42f * rim * rim))); m.film(p, GLOW, .02, 1, V3.X.mul(0), (v, h, rim) -> Colors.alpha(c.main, o * .35f * rim * (1 - k))); }
            else for (int i = 0; i < 3; i++) { double e = Math.clamp(k * 1.5 - i * .2, 0, 1); if (e <= 0 || e >= 1) continue; double z = grow > 1 ? 1 + (grow - 1) * ease((float) e) : 1 + (1 / grow - 1) * (1 - ease((float) e)) * .8; float w = (float) Math.sin(e * Math.PI); m.film(p, GLOW, .01, z, V3.X.mul(0), (v, h, rim) -> Colors.alpha(c.main, w * (.05f + .5f * rim))); } });
        for (int i = f.n(16); i > 0; i--) { V3 d = f.dir(); if (grow < 1 && aside == 0) f.mote(GLOW, STREAK, a.add(d.mul(1.5 * s))).vel(d.mul(-.12 * s)).drag(.95).streak(2).size(.03 * s, .01).color(c.main, c.core).life(12); else f.mote(GLOW, STREAK, a.add(d.mul(.5 * s))).vel(d.mul(.09 * s)).drag(.9).streak(2).size(.03 * s, .01).color(c.core, c.main).life(13); }
    }
    /** A wall of writing, knee-high, slowly turning round the place. */
    static void script(Field f, V3 g, Colors c, float s, Body b) {
        double r = (b == null ? 1 : Math.max(1, b.width() * 1.1)) * s, h = .62 * s; int n = 14; f.show(44, (p, t, k) -> { V3 o = b == null || !b.alive() ? g : b.at(t % 1).add(0, .03, 0); float q = Math.min(1, t / 4) * Math.min(1, (1 - k) * 3); for (int j = 0; j < 2; j++) for (int i = 0; i < n; i++) { double w = i * TAU / n + (j == 0 ? t : -t) * .022, v = w + TAU / n, rr = r * (1 + j * .07); V3 x = o.add(Math.cos(w) * rr, j * h * .52, Math.sin(w) * rr), y = o.add(Math.cos(v) * rr, j * h * .52, Math.sin(v) * rr), up = new V3(0, h * .5, 0); int a = Colors.alpha(c.main, q * .2f), e = Colors.alpha(c.main, q * .05f); p.part(SOFT, WHITE, .4f, .4f, .6f, .6f, x, y, y.add(up), x.add(up), a, a, e, e); int ink = Colors.alpha((i + j) % 3 == 0 ? c.core : c.main, q); p.part(GLOW, (i + j) % 4 == 3 ? RUNE0 + i % 4 : SCRIPT, 0, 0, 1, 1, x, y, y.add(up), x.add(up), ink, ink, ink, ink); }
            p.ring(GLOW, o.x(), o.y() + .01, o.z(), V3.X, V3.Z, r, .05f * s, Colors.alpha(c.main, q), 28, 0, TAU); p.ring(GLOW, o.x(), o.y() + h * 1.04, o.z(), V3.X, V3.Z, r * 1.04, .022f * s, Colors.alpha(c.core, q * .8f), 28, 0, TAU); });
    }
    /** A cone of pressed air or force: from a along d, long and wide, with rings that run through it. */
    static void cone(Field f, V3 a, V3 d, Colors c, double len, double wide, int life, boolean hard) {
        V3 s = d.side(), u = s.cross(d); f.show(life, (p, t, k) -> { float o = (1 - k) * (1 - k); double e = ease(k); for (int j = 0; j < 3; j++) { double x0 = len * (e * (.5 + j * .25) - .25 * (1 - e)), x1 = x0 + len * (hard ? .42 : .3), r0 = .1 * wide + wide * Math.max(0, x0) / len, r1 = .1 * wide + wide * Math.max(0, x1) / len; if (hard) { double h = r0; r0 = r1 * .9; r1 = h * .12; } Solid.funnel(p, a.add(d.mul(x0)), a.add(d.mul(x1)), r0, r1, 16, t * .2 + j, Colors.alpha(hard ? c.main : c.main, o * (hard ? 1 : .9f)), Colors.alpha(c.core, o * (hard ? .9f : .15f))); V3 m = a.add(d.mul(hard ? x0 : x1)); p.ring(GLOW, m.x(), m.y(), m.z(), s, u, hard ? r0 : r1, (float) (.05 * wide * (1 - k) + .01), Colors.alpha(j == 0 ? c.core : c.main, o), 22, 0, TAU); } });
    }
}
