package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

import java.util.List;

/** Effects that stay with an entity until their time is up. dread_1..3 have a memory and live in {@link Dread}. */
public final class Attachments {
    private Attachments() {}
    private static final double TAU = Math.PI * 2;
    public static final List<String> NAMES = List.of("lumos", "patronus_glow", "shield", "frozen", "bleeding", "shimmer", "levitate", "dance", "silence", "dark_carrier", "companion_heart", "boss_stagger", "ward", "birds", "seams", "pale", "breath", "late_mirror", "dread_1", "dread_2", "dread_3");
    private static final Colors WARM = new Colors(0xFFE9B0, 0xFFFFFF, 0xC99A3A), SILVER = new Colors(0xDDE8F5, 0xFFFFFF, 0x8FA9C8), BLUE = new Colors(0x9CCBFF, 0xFFFFFF, 0x2E5D9E), ICY = new Colors(0xA9D8F2, 0xF2FBFF, 0x4B6E86), GOLD = new Colors(0xFFC83C, 0xFFF8DC, 0x8A5A00);

    /** Once a tick. */
    public static void tick(Field f, String name, Body b, int age) {
        V3 a = b.at(1); double w = b.width(), h = b.height(), fl = a.y();
        switch (name) {
            case "bleeding" -> { if (age % 5 == 0) f.mote(SOFT, DROP, a.add(f.range(-w, w) * .4, h * f.range(.4, .8), f.range(-w, w) * .4)).grav(.022).floor(fl).streak(1).size(.05, .03).color(0xFF9A1424, 0xFF3A0008).life(30); }
            case "frozen" -> { if (age % 6 == 0) f.mote(GLOW, SNOW, a.add(f.range(-w, w) * .6, h * f.range(.2, 1), f.range(-w, w) * .6)).vel(0, -.01, 0).size(.06, .02).color(ICY.core, ICY.main).life(24); }
            case "levitate" -> { if (age % 2 == 0) f.mote(GLOW, SPARK, a.add(f.range(-w, w) * .6, -.1, f.range(-w, w) * .6)).vel(0, .03, 0).rot(0).size(.09, .01).color(0xFFFFFBE0, 0xFFF2C14E).twinkle().life(20); }
            case "dance" -> { if (age % 5 == 0) f.mote(Painter.SOLID, WHITE, a.add(f.range(-w, w), .2, f.range(-w, w))).vel(0, .05, 0).note().sway(.006).size(.16, .1).color(0xFFFFE070, 0xFFE05AC0).life(22); }
            case "dark_carrier" -> { if (age % 3 == 0) f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), a.add(f.range(-w, w) * .5, h * f.range(.1, .8), f.range(-w, w) * .5)).vel(0, .018, 0).swirl(a.x(), a.z(), .05).size(.13, .28).color(0xB0201626, 0x60201626).life(32); }
            case "boss_stagger" -> { if (age % 4 == 0) f.mote(GLOW, SPARK, a.add(0, h + .3, 0).add(f.dir().mul(.2))).vel(0, .03, 0).size(.12, .01).color(GOLD.core, GOLD.main).life(16); }
            case "patronus_glow" -> { if (age % 2 == 0) f.mote(GLOW, CLOUD, a.add(f.range(-w, w) * .6, h * f.range(.05, .9), f.range(-w, w) * .6)).vel(f.range(-.012, .012), .012, f.range(-.012, .012)).rot(0).in(.3).size(.22, .4).color(0x60DDE8F5, 0x308FA9C8).life(26); }
            case "breath" -> { if (age % 50 < 6 && !b.self()) { V3 l = b.look(1); f.mote(SOFT, MIST, a.add(0, h * .9, 0).add(l.mul(w * .6))).vel(l.mul(.025).add(0, .004, 0)).rot(0).in(.3).size(.06, .22).color(0x70FFFFFF).life(24); } }
            case "seams" -> { if (age % 12 == 0) f.mote(GLOW, DOT, a.add(f.range(-w, w) * .6, h * f.range(.1, 1), f.range(-w, w) * .6)).grav(.003).size(.03, .01).color(GOLD.core, GOLD.main).life(24); }
            case "lumos" -> { if (age % 7 == 0) { V3 q = (b.self() ? f.eye.add(b.look(1).mul(1.4)) : tip(b, 1)).add(f.dir().mul(f.range(.3, 2.2))); f.mote(GLOW, DOT, q).vel(f.range(-.004, .004), -.003, f.range(-.004, .004)).drag(1).sway(.0007).in(.35).size(.016, .012).color(0xB0FFF2D0, 0x60FFE9B0).life(50); } }
            default -> { }
        }
    }
    static V3 tip(Body b, float pt) { V3 l = b.look(pt), s = l.side(); return b.at(pt).add(0, b.height() * .72, 0).add(l.mul(b.width() * .95)).add(s.mul(b.width() * .55)); }
    /** The wand tip as the one who holds it sees it. */
    static V3 own(Painter p) { return new V3(p.cx + p.fx * .78 + p.rx * .33 - p.ux * .13, p.cy + p.fy * .78 + p.ry * .33 - p.uy * .13, p.cz + p.fz * .78 + p.rz * .33 - p.uz * .13); }

    public static void draw(Painter p, String name, Body b, float t, float pt, float o) { draw(p, name, b, t, pt, o, 999); }
    /** t = ticks since it began, o = 0..1 fades in and out, left = ticks until it ends. */
    public static void draw(Painter p, String name, Body b, float t, float pt, float o, float left) {
        V3 a = b.at(pt); double x = a.x(), y = a.y(), z = a.z(), w = b.width(), h = b.height(), r = w * .75; boolean self = b.self(); V3 none = new V3(0, 0, 0); if (self && !name.equals("lumos")) o *= .5f;
        switch (name) {
            case "lumos" -> { V3 q = self ? own(p) : tip(b, pt); double in = Math.min(1, t / 6), big = (self ? .045 : .115) * (in < 1 ? 1.25 * Math.sin(in * 2.2) + .0 : 1) * (1 + .05 * Math.sin(t * .15)) * (.35 + .65 * o); p.glow(q.x(), q.y(), q.z(), (float) big, WARM, o); p.sprite(GLOW, DOT, q.x(), q.y(), q.z(), (float) big * .62f, 0, Colors.alpha(0xFFFFFFFF, o)); p.sprite(GLOW, Sprites.GLOW, q.x(), q.y(), q.z(), (float) big * 6.5f, 0, Colors.alpha(WARM.main, .16f * o * p.halo));
                for (int i = 0; i < 7; i++) { double v = i * TAU / 7 + t * .012, len = big * (3.1 + 1.2 * Math.sin(t * .07 + i * 2)); p.line(GLOW, TAIL, q.x() + (p.rx * Math.cos(v) + p.ux * Math.sin(v)) * len, q.y() + (p.ry * Math.cos(v) + p.uy * Math.sin(v)) * len, q.z() + (p.rz * Math.cos(v) + p.uz * Math.sin(v)) * len, q.x(), q.y(), q.z(), .004f, (float) big * .34f, Colors.alpha(WARM.main, 0), Colors.alpha(WARM.main, .32f * o)); } }
            case "patronus_glow" -> { V3 m = b.middle(pt); float s = (float) Math.max(w, h * .6); p.sprite(GLOW, Sprites.GLOW, m.x(), m.y(), m.z(), s * 1.5f, 0, Colors.alpha(SILVER.main, .34f * o * p.halo)); p.ground(GLOW, Sprites.GLOW, x, y + .03, z, (float) r + .9f, 0, Colors.alpha(SILVER.main, o * .35f)); if (!self) { float q = o; Skin.of(p, b, pt).film(p, GLOW, .03, 1, none, (v, k, rim) -> Colors.alpha(SILVER.main, q * rim * .4f)); } }
            case "shield" -> { double d = Math.max(w, h * .5) + .28; Forms.dome(p, a, d, h * 1.2, 0, TAU, BLUE, o * .85f, t, null, 0, Math.min(1, t / 7)); if (left < 60) { float q = (1 - left / 60) * o; for (int i = 0; i < 3; i++) if (q > i * .28) Forms.cracks(p, a, d, h * 1.2, new V3(Math.cos(i * 2.2 + .7), .5, Math.sin(i * 2.2 + .7)).norm(), BLUE, q, .5 * q + .15, i * 17 + 3); } }
            case "ward" -> { V3 l = b.look(pt); double yaw = Math.atan2(l.z(), l.x()), d = Math.max(w, h * .5) + .55; if (yaw < 0) yaw += TAU; Forms.dome(p, a, d, h * 1.25, yaw - .8, yaw + .8, BLUE, o * 1.25f, t, l, (float) Math.max(0, 1 - t / 12), Math.min(1, t / 6)); }
            case "frozen" -> { double g = Math.min(1, t / 8); for (int i = 0; i < 11; i++) { double q = i * TAU / 11 + .3, d = r * (.95 + i % 2 * .25), hh = h * (.3 + (i * 37 % 10) * .045) * g; V3 e = Field.circle(q, 1); Solid.spike(p, CRYSTAL, a.add(e.mul(d * 1.25)).add(0, -.04, 0), a.add(e.mul(d * .8)).add(0, hh, 0), w * .16, q, Colors.alpha(Colors.mix(ICY.main, ICY.edge, .3f), .93f * o), Colors.alpha(ICY.core, .97f * o)); } p.ground(GLOW, FERN, x, y + .02, z, (float) (w * 1.9), 0, Colors.alpha(ICY.main, o * .7f)); if (!self) { float q = o; Skin.of(p, b, pt).film(p, GLOW, .02, 1, none, (v, k, rim) -> Colors.alpha(ICY.main, k < g * 1.05 ? q * (.14f + .55f * rim) : 0)); } }
            case "shimmer" -> { if (self) return; float q = o; Skin.of(p, b, pt).film(p, GLOW, .015, 1, none, (v, k, rim) -> { double u = Math.sin(k * 9 - t * .16 + v.x() * 2) * Math.sin(k * 5 + t * .07 + v.z() * 3); return Colors.alpha(0xFFDDF2EA, q * (float) (.34 * rim * (.4 + .6 * Math.max(0, u)))); }); }
            case "levitate" -> { for (int j = 0; j < 3; j++) { V3 l = null; for (int i = 0; i <= 8; i++) { double u = i / 8.0, v = u * 2.6 + t * .13 + j * TAU / 3, d = r * (.35 + .75 * u); V3 m = a.add(Math.cos(v) * d, -.75 + u * .8, Math.sin(v) * d); if (l != null) p.beam(l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .017f, GOLD2, o * (float) Math.sin(u * 3.1)); l = m; } } }
            case "silence" -> { if (!self) Forms.band(p, b, pt, 1, 0xFF8C929B, 0xFFE8EAEE, o); }
            case "dark_carrier" -> { V3 m = b.middle(pt); p.sprite(SOFT, SHADOW, m.x(), m.y(), m.z(), (float) (w * 1.2), (float) (h * .68), 0, Colors.alpha(0xFF000000, .3f * o)); if (!self) { float q = o; Skin k = Skin.of(p, b, pt); k.film(p, SOFT, .02, 1, none, (v, u, rim) -> Colors.alpha(0xFF100810, q * (.3f + .5f * rim))); k.film(p, GLOW, .03, 1, none, (v, u, rim) -> Colors.alpha(0xFF8E2A5A, q * rim * (.18f + .14f * (float) Math.sin(t * .1 + u * 6)))); } }
            case "companion_heart" -> { double beat = 1 + .16 * Math.max(0, Math.sin(t * .35)); V3 m = new V3(x, y + h + .42 + .03 * Math.sin(t * .1), z); p.sprite(GLOW, Sprites.GLOW, m.x(), m.y(), m.z(), .3f, 0, Colors.alpha(0xFFFF6FA0, o * .35f)); Solid.heart(p, Solid.Frame.up(m, .15 * beat * o * (self ? 0 : 1), Math.atan2(p.cz - z, p.cx - x) - Math.PI / 2 + .6 * Math.sin(t * .07)), 0xFFF2557F); }
            case "boss_stagger" -> { for (int i = 0; i < 6; i++) { double q = i * TAU / 6 + t * .13; V3 m = new V3(x + Math.cos(q) * (w * .55 + .15), y + h + .25 + .1 * Math.sin(t * .3 + i), z + Math.sin(q) * (w * .55 + .15)); Solid.Frame e = Solid.Frame.tumble(m, 1, t * .2 + i, i * .17); Solid.spike(p, WHITE, e.at(0, -.12, 0), e.at(.02, .18, 0), .055, i, Colors.scale(GOLD.main, .9f), GOLD.core); p.glow(m.x(), m.y(), m.z(), .1f, GOLD, o * .7f); } V3 m = b.middle(pt); p.glow(m.x(), m.y(), m.z(), (float) w * .3f, GOLD, o * (.6f + .4f * (float) Math.sin(t * .5))); }
            case "birds" -> { for (int i = 0; i < 6; i++) { double q = i * TAU / 6 + t * .15, d = w + .4 + .12 * Math.sin(t * .09 + i * 2); V3 m = new V3(x + Math.cos(q) * d, y + h * .85 + .2 * Math.sin(t * .13 + i * 2), z + Math.sin(q) * d), l = new V3(-Math.sin(q), .25 * Math.cos(t * .13 + i * 2), Math.cos(q)); int c = i % 2 == 0 ? 0xFFF7E9B8 : 0xFFE9C65A; Solid.bird(p, Solid.Frame.look(m, l, .27 * o, .5), t * 1.25 + i * 1.7, c, Colors.scale(c, .9f), 0xFFE88A2A); } }
            case "seams" -> { if (self) return; Skin k = Skin.of(p, b, pt); java.util.Random q = new java.util.Random(b.hashCode() * 31L + 5); float g = Math.min(1, t / 20); for (int i = 0; i < 9; i++) { Skin.Spot e = k.spot(q.nextDouble(), q.nextDouble(), q.nextDouble()); V3 v = e.at().add(e.out().mul(.025)), sd = e.out().side(), up = sd.cross(e.out()); for (int j = 0; j < 3; j++) { V3 m = v.add(sd.mul((q.nextDouble() - .5) * .22 * h / 1.8)).add(up.mul((q.nextDouble() - .5) * .3 * h / 1.8)); p.beam(v.x(), v.y(), v.z(), m.x(), m.y(), m.z(), .011f * (float) Math.max(1, h / 2.5), GOLD, o * g * (.6f + .3f * (float) Math.sin(t * .08 + i))); v = m; } } }
            case "pale" -> { if (self) return; float q = o; Skin.of(p, b, pt).film(p, SOFT, .012, 1, none, (v, k, rim) -> Colors.alpha(0xFFDDE4EA, q * (.26f + .2f * rim))); }
            default -> { }
        }
    }
    private static final Colors GOLD2 = new Colors(0xF2C14E, 0xFFFBE0, 0x8A6410);
}
