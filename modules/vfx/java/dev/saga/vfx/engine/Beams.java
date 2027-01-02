package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

import java.util.List;
import java.util.function.DoubleUnaryOperator;

/** Lines between two points, and the struggle of two spells. */
public final class Beams {
    private Beams() {}
    public static final List<String> NAMES = List.of("spell", "struggle", "rope", "thread", "lightning", "patronus_link", "look_trace");

    public static void start(Field f, String name, V3 a, V3 b, int argb, int ticks) {
        Colors c = Looks.colors(argb); int n = Math.max(1, ticks), seed = f.rnd.nextInt(1 << 20);
        f.show(n, (p, t, k) -> { float o = Math.min(1, Math.min(t / 3 + .4f, (n - t) / 4)); draw(p, name, a, b, c, o, t, seed); });
        if (name.equals("spell") || name.equals("lightning")) Bursts.sparks(f, b, c, 8, .14, .025, 10);
        if (name.equals("lightning")) Bursts.flash(f, b, c, .8, 6);
    }
    public static void draw(Painter p, String name, V3 a, V3 b, Colors c, float o, float t, int seed) {
        if (o <= 0) return; V3 d = b.sub(a); double len = d.len(); if (len < .01) return; V3 s = d.norm().side(), u = s.cross(d.norm()); int parts = (int) Math.clamp(len * 2, 6, 40);
        switch (name) {
            case "rope" -> Forms.cord(p, a, b, len * .05, .045, Colors.alpha(c.main, o), Colors.alpha(Colors.scale(c.main, .68f), o), 0);
            case "thread" -> curve(p, a, b, parts, (m, n, i) -> p.beam(m.x(), m.y(), m.z(), n.x(), n.y(), n.z(), .012f, c, o * (.6f + .4f * (float) Math.sin(i * .9 - t * .5))), k -> Math.sin(k * Math.PI) * Math.sin(t * .12 + k * 5) * .08, k -> 0, s, u);
            case "lightning" -> { Field.bolt(p, a, b, .16, .035f, c, o, t, seed); Field.bolt(p, a.lerp(b, .35), b.add(s.mul(len * .22)), .2, .016f, c, o * .7f, t, seed + 1); Field.bolt(p, a.lerp(b, .55), b.add(s.mul(-len * .18)).add(u.mul(len * .1)), .2, .013f, c, o * .7f, t, seed + 2); }
            case "patronus_link" -> { for (int j = 0; j < 2; j++) { int q = j; curve(p, a, b, parts, (m, n, i) -> p.beam(m.x(), m.y(), m.z(), n.x(), n.y(), n.z(), .022f, c, o * .8f), k -> Math.sin(k * 9 - t * .3 + q * Math.PI) * .13 * Math.sin(k * Math.PI), k -> Math.cos(k * 9 - t * .3 + q * Math.PI) * .13 * Math.sin(k * Math.PI), s, u); } for (int i = 0; i < 5; i++) { V3 m = a.lerp(b, (i / 5.0 + t * .02) % 1); p.sprite(GLOW, SPARK, m.x(), m.y(), m.z(), .17f, 0, Colors.alpha(c.core, o)); } }
            case "look_trace" -> { int n = (int) Math.clamp(len * 2, 3, 60); for (int i = 0; i < n; i++) { double k = (i + (t * .06) % 1) / n; V3 m = a.lerp(b, k); p.sprite(GLOW, DOT, m.x(), m.y(), m.z(), .035f, 0, Colors.alpha(c.main, o * (float) Math.sin(k * Math.PI))); } for (int i = 0; i < 2; i++) { float e = (t * .05f + i * .5f) % 1; p.ring(GLOW, b.x(), b.y(), b.z(), s, u, .05 + .24 * (1 - e), .018f, Colors.alpha(c.core, o * e), 16, 0, Math.PI * 2); } }
            default -> { curve(p, a, b, parts, (m, n, i) -> p.beam(m.x(), m.y(), m.z(), n.x(), n.y(), n.z(), .05f, c, o), k -> Math.sin(k * 14 - t * 1.1) * .035, k -> Math.cos(k * 11 - t * 1.3) * .035, s, u); p.glow(a.x(), a.y(), a.z(), .14f, c, o); p.glow(b.x(), b.y(), b.z(), .22f, c, o); }
        }
    }
    private interface Part { void draw(V3 a, V3 b, int i); }
    private static void curve(Painter p, V3 a, V3 b, int parts, Part f, DoubleUnaryOperator x, DoubleUnaryOperator y, V3 s, V3 u) {
        V3 q = a; for (int i = 1; i <= parts; i++) { double k = i / (double) parts; V3 m = a.lerp(b, k).add(s.mul(x.applyAsDouble(k))).add(u.mul(y.applyAsDouble(k))); f.draw(q, m, i); q = m; }
    }
    /** Two spells pressing against each other. balance 0..1: 1 = the first side wins, the knot sits near b. flash 0..1: the balance has just jumped. */
    public static void struggle(Painter p, V3 a, V3 b, Colors ca, Colors cb, float balance, float o, float t, float flash) {
        double k = .08 + .84 * Math.clamp(balance, 0, 1); V3 m = a.lerp(b, k).add(Math.sin(t * 1.7) * .05, Math.sin(t * 2.3) * .06, Math.cos(t * 1.9) * .05); V3 axis = b.sub(a).norm(), s = axis.side(), u = s.cross(axis); double tense = Math.abs(balance - .5) * 2;
        for (int j = 0; j < 2; j++) { V3 e = j == 0 ? a : b; Colors c = j == 0 ? ca : cb; double push = j == 0 ? balance : 1 - balance, len = m.sub(e).len(); int parts = (int) Math.clamp(len * 2.2, 6, 30); float wide = (float) (.1 + .11 * push) * (1 + .18f * (float) Math.sin(t * 1.3 + j * 2) + .5f * flash); boolean near = new V3(p.cx, p.cy, p.cz).sub(e).len() < 2.2;
            V3 q = e; float last = 0, before = 0; for (int i = 1; i <= parts; i++) { double v = i / (double) parts; V3 n = e.lerp(m, v).add(s.mul(Math.sin(v * 15 - t * 1.4) * .05)).add(u.mul(Math.cos(v * 12 - t * 1.6) * .05)); float d = o * (near ? (float) Math.clamp(.3 + v * len * .28, .3, 1) : 1), w = wide * (near ? (float) Math.clamp(.12 + v * len * .2, .12, 1) : 1) * (1 + .22f * (float) Math.sin(v * 20 - t * 2.1)); float in = Math.min(1, (float) (v * len * 1.6)); p.beam(q.x(), q.y(), q.z(), n.x(), n.y(), n.z(), i == 1 ? w * .4f : last, w, c, i == 1 ? 0 : d * before, d * in); last = w; before = in; q = n; }
            for (int z = 0; z < 3; z++) { V3 l = null; int n = parts + 6; for (int i = 0; i <= n; i++) { double v = i / (double) n, w = v * len * 2.4 - t * .8 + z * 2.094, r = (.17 + .1 * push) * Math.min(1, v * 4) * (1 + .3 * Math.sin(t * .3 + z)); V3 x = e.lerp(m, v).add(s.mul(Math.cos(w) * r)).add(u.mul(Math.sin(w) * r)); float d = o * .8f * (near ? (float) Math.clamp(v * len * .3, 0, 1) : 1); if (l != null) p.beam(l.x(), l.y(), l.z(), x.x(), x.y(), x.z(), .022f, c, d); l = x; } }
            for (int i = 0; i < 2; i++) { int hop = (int) (t / 3) + i * 7; double v = ((hop * 37 + j * 13) % 100) / 100.0 * .8 + .1; V3 x = e.lerp(m, v), y = e.lerp(m, Math.min(1, v + .16)); double w = hop * 2.4; V3 h = s.mul(Math.cos(w) * .42).add(u.mul(Math.sin(w) * .42)); if (near && v * len < 2) continue; Field.bolt(p, x, x.lerp(y, .5).add(h), .3, .013f, c, o, t, hop); Field.bolt(p, x.lerp(y, .5).add(h), y, .3, .013f, c, o, t, hop + 1); }
            V3 back = axis.mul(j == 0 ? -1 : 1); for (int i = 0; i < 5; i++) { double w = i * 1.257 + t * .31 * (j * 2 - 1); Field.bolt(p, m, m.add(s.mul(Math.cos(w) * 1.05)).add(u.mul(Math.sin(w) * 1.05)).add(back.mul(.45 + .25 * Math.sin(t + i))), .34, .018f, c, o, t, i + j * 9); }
            // the half of the knot that belongs to this side: a cap of pressed light
            double yaw = Math.atan2(back.z(), back.x()); float e0 = o * (.85f + .5f * flash); double rr = .62 + .1 * Math.sin(t * .9 + j) + .25 * flash; Solid.shell(p, m, rr, rr, yaw - 1.5, yaw + 1.5, -1.45, 1.45, 16, 10, (d, rim) -> { double v = Math.sin(d.y() * 9 + t * .7) * Math.sin(Math.atan2(d.z(), d.x()) * 7 - t * .5); return Colors.alpha(Colors.mix(c.main, c.core, (float) Math.max(0, v) * .35f), e0 * (float) (.13 + .6 * rim + .15 * v) * (float) Math.clamp(d.dot(back) * 3, 0, 1)); });
        }
        Colors mid = new Colors(Colors.mix(ca.main, cb.main, .5f), 0xFFFFFFFF, ca.edge); float w = .36f + .05f * (float) Math.sin(t * 2.7) + .2f * flash + .1f * (float) tense; p.glow(m.x(), m.y(), m.z(), w * .8f, mid, o * .6f); p.sprite(GLOW, Sprites.GLOW, m.x(), m.y(), m.z(), 2.3f, 0, Colors.alpha(mid.main, o * .2f * p.halo));
        for (int i = 0; i < 2; i++) { float e = (t * .07f + i * .5f) % 1; p.ring(GLOW, m.x(), m.y(), m.z(), s, u, .5 + 1.1 * e, .06f * (1 - e) + .01f, Colors.alpha(i == 0 ? ca.main : cb.main, o * (1 - e)), 40, 0, Math.PI * 2); }
    }
    /** What falls out of the knot, once a tick: sparks, and dust where its light meets the ground. */
    public static void shed(Field f, V3 m, Colors ca, Colors cb, float flash) {
        double y = f.env.floor(m.x(), m.y(), m.z()); for (int i = f.n(3 + 5 * flash); i > 0; i--) { Colors c = f.rnd.nextBoolean() ? ca : cb; f.mote(GLOW, STREAK, m).vel(f.dir().mul(f.range(.1, .24))).grav(.016).drag(.95).streak(1.8).floor(y).size(.035, .012).color(c.core, c.main).life((int) f.range(12, 26)); }
        if (!Double.isNaN(y) && m.y() - y < 3) { V3 d = Field.circle(f.range(0, 6.28), 1); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), new V3(m.x(), y + .1, m.z()).add(d.mul(.3))).vel(d.mul(.1)).drag(.9).size(.12, .38).color(0x908C8478, 0x308C8478).lit().life(18); }
    }
}
