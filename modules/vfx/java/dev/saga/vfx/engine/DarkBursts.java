package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

/** How he comes, changes and goes. at = the middle of the body, one block and a bit over the ground. */
final class DarkBursts {
    private DarkBursts() {}
    private static final double TAU = Math.PI * 2; private static final int BLACK = 0xFF040406;
    /** Smoke that is a column and, for four tenths of a second, a face. */
    static void arrival(Field f, V3 a, float s) {
        double g = f.env.floor(a.x(), a.y() + .2, a.z()); if (Double.isNaN(g)) g = a.y() - 1; V3 b = new V3(a.x(), g, a.z());
        for (int i = f.n(46); i > 0; i--) { double t = f.range(0, TAU), r = f.range(1.2, 3.2) * s; V3 o = Field.circle(t, r); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), b.add(o).add(0, .12, 0)).vel(-o.x() * .05, .004, -o.z() * .05).swirl(b.x(), b.z(), .05).drag(.97).in(.2).delay((int) f.range(0, 12)).size(.35 * s, .2 * s).color(0xE0040406, 0x60040406).life((int) f.range(20, 32)); } // it is drawn in
        for (int i = f.n(60); i > 0; i--) { double t = f.range(0, TAU), r = f.range(.1, .5) * s; V3 o = Field.circle(t, r); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), b.add(o).add(0, f.range(0, .6), 0)).vel(0, f.range(.03, .15) * s, 0).swirl(b.x(), b.z(), f.range(.08, .16)).drag(.965).in(.12).delay((int) f.range(6, 30)).size(.3 * s, .75 * s).color(0xF0040406, 0x00141418).life((int) f.range(26, 46)); } // and stands up
        for (int i = f.n(26); i > 0; i--) { V3 o = Field.circle(f.range(0, TAU), f.range(.3, 2.4) * s); f.mote(SOFT, DOT, b.add(o)).vel(0, f.range(.03, .09), 0).drag(.99).sway(.002).in(.2).delay((int) f.range(0, 26)).size(.035, .012).color(0xFF1C1B20).life(60); }
        f.show(16, 16, null, (p, t, k) -> face(p, b.add(0, 2.05 * s, 0), s * (1 + .5f * k), (float) Math.sin(k * Math.PI)));
    }
    /** Between two places he is this: a column that is there at once, a face in it for a moment, and it falls apart. */
    static void step(Field f, V3 a, float s) {
        double g = f.env.floor(a.x(), a.y() + .2, a.z()); if (Double.isNaN(g)) g = a.y() - 1; V3 b = new V3(a.x(), g, a.z());
        for (int i = f.n(34); i > 0; i--) { double h = f.range(0, 2.7) * s; V3 o = Field.circle(f.range(0, TAU), f.range(.05, .45) * s); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), b.add(o).add(0, h, 0)).vel(o.x() * .06, f.range(-.02, .04), o.z() * .06).swirl(b.x(), b.z(), f.range(.06, .16)).drag(.95).in(.04).size(.42 * s, .8 * s).color(0xF4040406, 0x00141418).life((int) f.range(14, 30)); }
        for (int i = f.n(12); i > 0; i--) { double t = f.range(0, TAU); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), b.add(0, .15, 0)).vel(Math.cos(t) * .13, .004, Math.sin(t) * .13).drag(.92).in(.08).size(.3 * s, .8 * s).color(0xD0040406, 0x00101014).life(28); }
        f.show(1, 9, null, (p, t, k) -> face(p, b.add(0, 2.05 * s, 0), s, (float) Math.sin(k * Math.PI)));
    }
    /** Hollow eyes and an open mouth in the smoke. */
    static void face(Painter p, V3 a, float s, float o) {
        double x = a.x() - p.fx * .5, y = a.y(), z = a.z() - p.fz * .5; V3 r = new V3(p.rx, p.ry, p.rz); p.sprite(SOFT, SMOKE1, x, y, z, .85f * s, 1.3f * s, 0, Colors.alpha(BLACK, .95f * o)); x -= p.fx * .1; z -= p.fz * .1; float open = .05f + .10f * o;
        // his own skull, before he has one: high and narrow, hollow temples, no nose, a chin that comes to a point
        bone(p, x, y + .42 * s, z, .27f * s, .34f * s, 0, o * .6f); bone(p, x, y + .08 * s, z, .15f * s, .24f * s, 0, o * .5f); for (int q = -1; q <= 1; q += 2) bone(p, x + r.x() * .19 * q * s, y - .02 * s, z + r.z() * .19 * q * s, .09f * s, .15f * s, -.5f * q, o * .55f); bone(p, x, y - .27 * s, z, .15f * s, .13f * s, 0, o * .5f); bone(p, x, y - (.40 + open) * s, z, .10f * s, .13f * s, 0, o * .5f); x -= p.fx * .05; z -= p.fz * .05;
        for (int q = -1; q <= 1; q += 2) { V3 e = r.mul(.135 * q * s); for (int i = 0; i < 2; i++) p.sprite(SOFT, SHADOW, x + e.x(), y + .15 * s + e.y(), z + e.z(), (.17f - .03f * i) * s, (.10f - .02f * i) * s, .5f * q, Colors.alpha(BLACK, o)); p.sprite(GLOW, DOT, x + e.x() - p.fx * .02, y + .14 * s + e.y(), z + e.z() - p.fz * .02, .045f * s, .022f * s, .5f * q, Colors.alpha(0xFFFF2412, o)); V3 n = r.mul(.034 * q * s); p.sprite(SOFT, SHADOW, x + n.x(), y - .10 * s + n.y(), z + n.z(), .02f * s, .07f * s, .25f * q, Colors.alpha(BLACK, o)); V3 c = r.mul(.2 * q * s); p.sprite(SOFT, SHADOW, x + c.x(), y - .24 * s + c.y(), z + c.z(), .08f * s, .16f * s, -.3f * q, Colors.alpha(BLACK, .9f * o)); }
        for (int i = 0; i < 2; i++) p.sprite(SOFT, SHADOW, x, y - (.30 + open * .4) * s, z, .17f * s, (.02f + open * .55f) * s, 0, Colors.alpha(BLACK, o));
    }
    private static void bone(Painter p, double x, double y, double z, float w, float h, float turn, float o) { p.sprite(SOFT, SMOKE2, x, y, z, w * 1.25f, h * 1.25f, turn, Colors.alpha(0xFF6E6A70, o)); p.sprite(SOFT, MIST, x, y, z, w, h, turn, Colors.alpha(0xFF8C878C, o)); }
    /** A new phase: it bursts out of his back and falls down all round him. */
    static void surge(Field f, V3 a, float s) {
        double g = f.env.floor(a.x(), a.y() + .2, a.z()); if (Double.isNaN(g)) g = a.y() - 1; V3 b = new V3(a.x(), g, a.z());
        for (int i = f.n(54); i > 0; i--) { double t = f.range(0, TAU), v = f.range(.16, .34) * s; f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), b.add(0, f.range(.1, .35), 0)).vel(Math.cos(t) * v, f.range(0, .02), Math.sin(t) * v).drag(.93).in(.06).size(.4 * s, 1.2 * s).color(0xF0040406, 0x00101014).life((int) f.range(30, 54)); }
        for (int i = f.n(40); i > 0; i--) { V3 d = f.dir(); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), a.add(0, .8, 0)).vel(d.x() * .17 * s, Math.abs(d.y()) * .2 * s + .02, d.z() * .17 * s).drag(.92).grav(.0025).in(.05).size(.35 * s, 1.0 * s).color(0xF0040406, 0x00141418).life((int) f.range(26, 48)); }
        f.show(18, (p, t, k) -> { float e = 1 - (1 - k) * (1 - k); for (int i = 0; i < 10; i++) { double q = i * TAU / 10 + .2 * Math.sin(i * 7), r = (.4 + 5.2 * e) * s, r0 = Math.max(.2, r - 2.4 * s), w = Math.sin(i * 3 + t * .3) * .3; p.line(SOFT, STREAK, b.x() + Math.cos(q) * r0, b.y() + .25, b.z() + Math.sin(q) * r0, b.x() + Math.cos(q + .1 * w) * r, b.y() + .15 + .9 * e * (1 - e) * s, b.z() + Math.sin(q + .1 * w) * r, .22f * s, .03f, Colors.alpha(BLACK, (1 - k) * .95f), Colors.alpha(BLACK, (1 - k) * .4f)); } });
    }
    /** It lets go of him. Everything dark goes up, and nothing comes after it. */
    static void end(Field f, V3 a, float s) {
        double g = f.env.floor(a.x(), a.y() + .2, a.z()); if (Double.isNaN(g)) g = a.y() - 1; V3 b = new V3(a.x(), g, a.z());
        for (int i = f.n(80); i > 0; i--) { V3 o = Field.circle(f.range(0, TAU), Math.sqrt(f.rnd.nextDouble()) * 2.6 * s); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), b.add(o).add(0, f.range(0, 1.8), 0)).vel(o.x() * .004, f.range(.05, .15), o.z() * .004).drag(1).sway(.0015).in(.15).delay((int) f.range(0, 20)).size(.5 * s, .2 * s).color(0xE0040406, 0x00303034).life((int) f.range(40, 80)); }
        for (int i = f.n(30); i > 0; i--) { V3 o = Field.circle(f.range(0, TAU), f.range(0, 3.5) * s); f.mote(SOFT, DOT, b.add(o)).vel(0, f.range(.04, .1), 0).drag(1).sway(.002).in(.2).delay((int) f.range(0, 30)).size(.03, .01).color(0xFF55535A).life(90); }
    }
}
