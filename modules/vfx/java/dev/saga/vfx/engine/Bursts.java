package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

import java.util.List;
import java.util.Set;
import java.util.TreeSet;

/** One-shot effects. Every one has its own outline, so that it can be told apart without colour. s = scale; 1 is about a player's size. */
public final class Bursts {
    private Bursts() {}
    public static final List<String> NAMES = List.of("impact", "sparkle", "shockring", "explosion", "frost", "water", "petals", "bubbles", "smoke_apparate", "dust", "runes", "heal", "revelio_wave", "sun", "confetti", "web_burn", "feather_light",
            "rank_up", "points", "relic_scream", "mirror_crack", "cut_strokes", "hex_flash", "stone_creep", "shock_web", "mist_ring", "green_flash", "key_click", "dial", "note_sparks", "glass_ripple", "pulse", "bubble_pop", "rubble", "cube_turn", "hole_grid", "chevrons",
            "glyph_line", "rope_wrap", "firework", "clang", "tell_step", "tell_ward", "tell_open", "ward_return", "dark_arrival", "dark_step", "dark_surge", "dread_end", "none");
    private static final double TAU = Math.PI * 2;
    private static final int STONE = 0xFF9A958C, EARTH = 0xFF8C7A62, SMOKE = 0xFF55504E;
    /** Spells without a bolt whose whole form is their hit: it is shown where they are cast. */
    private static final Set<String> HITS = Set.of("duro", "geminio", "piertotum_locomotor", "vulnera_sanentur");
    private static final int[] PARTY = {0xFFFF6FB0, 0xFF2F8FD0, 0xFFF0C030, 0xFF8FE3A0, 0xFFFF7A3C, 0xFFB98BFF};

    /** Extra names: "hit.&lt;spell&gt;" is the spell's own impact with what stays; "cast.&lt;spell&gt;" the flash at the wand, and for spells without a bolt the spell itself. False if the name is unknown (a plain sparkle is drawn). */
    public static boolean spawn(Field f, String name, V3 at, int argb, float s) {
        Colors c = Looks.colors(argb); f.rim = (name.startsWith("hit.") || name.startsWith("cast.") ? Looks.of(name.substring(name.indexOf('.') + 1), argb).colors() : c).edge; try { return start(f, name, at, argb, c, s); } finally { f.rim = 0; }
    }
    private static boolean start(Field f, String name, V3 at, int argb, Colors c, float s) {
        if (name.startsWith("hit.")) { Looks.Look l = Looks.of(name.substring(4), argb); if (!Hits.spawn(f, l, at, s)) { play(f, l.impact(), at, l.colors(), s); } return true; }
        if (name.startsWith("cast.")) { Looks.Look l = Looks.of(name.substring(5), argb); cast(f, l, at, s); return true; }
        if (!NAMES.contains(name)) { play(f, "sparkle", at, c, s); return false; }
        Looks.Look l = Looks.byColor(argb); if (l != null && l.impact().equals(name) && Hits.spawn(f, l, at, s)) return true; // the spell's own colour: its own form
        play(f, name, at, c, s);
        return true;
    }

    private static void cast(Field f, Looks.Look l, V3 at, float s) {
        Colors c = l.colors(); f.show(6, (p, t, k) -> { float a = (1 - k) * (1 - k); p.glow(at.x(), at.y(), at.z(), .16f * s * (1 + k), c, a); p.sprite(GLOW, STAR, at.x(), at.y(), at.z(), .34f * s * (1 + k * .4f), .4f + k, Colors.alpha(c.core, a)); });
        sparks(f, at, c, 6, .07 * s, .05 * s, 9);
        f.env.shine(at, l.id().equals("lumos_solem") ? 15 : 7, 3); if (!l.bolt()) { if (HITS.contains(l.id())) { Hits.spawn(f, l, at.add(0, -.3 * s, 0), s); if (!l.id().equals("flagrate")) return; } V3 fl = ground(f, at); int life = Math.max(26, l.stays()); f.show(life, (p, t, k) -> Figures.area(p, l.id(), fl, c, s, t, k)); }
    }

    // ---- building blocks
    static V3 ground(Field f, V3 at) { double y = f.env.floor(at.x(), at.y(), at.z()); return Double.isNaN(y) ? at : new V3(at.x(), y + .04, at.z()); }
    static double ease(double k) { return 1 - (1 - k) * (1 - k) * (1 - k); }
    static float ease(float k) { return 1 - (1 - k) * (1 - k) * (1 - k); }
    static void sparks(Field f, V3 at, Colors c, double n, double speed, double size, int life) {
        for (int i = f.n(n); i > 0; i--) f.mote(GLOW, STREAK, at).vel(f.dir().mul(speed * f.range(.5, 1.3))).streak(2.2).size(size, size * .3).color(c.core, c.main).drag(.86).life((int) f.range(life * .6, life * 1.3));
    }
    static void smoke(Field f, V3 at, int color, double n, double spread, double size, double up, int life) {
        for (int i = f.n(n); i > 0; i--) f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), at.add(f.dir().mul(spread * f.rnd.nextDouble()))).vel(f.dir().mul(spread * .12).add(0, up * f.range(.6, 1.4), 0)).size(size * f.range(.6, 1), size * f.range(1.3, 1.9)).color(Colors.alpha(color, .8f), Colors.alpha(Colors.scale(color, .75f), .5f)).spin(f.range(-.05, .05)).drag(.9).lit().life((int) f.range(life * .7, life * 1.3));
    }
    static void flash(Field f, V3 at, Colors c, double size, int life) {
        float q = .35f + .65f * f.flash; f.show(life, (p, t, k) -> { float a = (1 - k) * (1 - k) * q; p.glow(at.x(), at.y(), at.z(), (float) size * (.6f + .6f * ease(k)), c, a); p.sprite(GLOW, STAR, at.x(), at.y(), at.z(), (float) size * 1.5f, k * .5f, Colors.alpha(c.core, a * .45f)); });
    }
    static void debris(Field f, V3 at, int sprite, int color, double n, double speed, double size, int life) {
        double fl = f.env.floor(at.x(), at.y(), at.z());
        for (int i = f.n(n); i > 0; i--) { V3 d = f.dir(); f.mote(SOFT, sprite, at).vel(d.x() * speed, Math.abs(d.y()) * speed + speed * .5, d.z() * speed).grav(.032).drag(.97).floor(fl).size(size * f.range(.6, 1.3), size * .5).color(Colors.scale(color, (float) f.range(.8, 1.15))).spin(f.range(-.4, .4)).lit().life((int) f.range(life * .7, life * 1.2)); }
    }

    static void play(Field f, String name, V3 a, Colors c, float s) { play(f, name, a, c, s, f.cameFrom(a), null); }
    /** came = direction of flight or null, b = the body that was hit or null. */
    static void play(Field f, String name, V3 a, Colors c, float s, V3 came, Body b) {
        final double x = a.x(), y = a.y(), z = a.z(); final V3 g = ground(f, a);
        switch (name) {
            case "none" -> { }
            case "dark_arrival" -> DarkBursts.arrival(f, a, s);
            case "dark_step" -> DarkBursts.step(f, a, s);
            case "dark_surge" -> DarkBursts.surge(f, a, s);
            case "dread_end" -> DarkBursts.end(f, a, s);
            case "impact" -> {
                Forms.core(f, a, c, .9 * s, 12); sparks(f, a, c, 18, .32 * s, .038 * s, 12); smoke(f, a, c.edge, 8, .35 * s, .28 * s, .015, 26);
                f.show(11, (p, t, k) -> { float o = (1 - k) * (1 - k); Forms.ball(p, a, (.3 + .95 * ease(k)) * s, (.3 + .95 * ease(k)) * s, c.main, o); }); Forms.embers(f, a, c.core, c.main, 8, .1 * s, .03, 32);
            }
            case "sparkle" -> Forms.sparkle(f, a, c, s);
            case "shockring" -> {
                Forms.core(f, a, c, .55 * s, 10); f.show(14, (p, t, k) -> { double r = 1.8 * s * ease(k) + .1; float q = 1 - k; int n = 26; for (int i = 0; i < n; i++) { V3 m = Field.circle(i * TAU / n, 1), v = Field.circle((i + 1) * TAU / n, 1); double h = .5 * s * q; int lo = Colors.alpha(c.main, q * .8f), hi = Colors.alpha(c.main, 0); V3 o = new V3(x, g.y(), z); p.part(GLOW, WHITE, .4f, .4f, .6f, .6f, o.add(m.mul(r)), o.add(v.mul(r)), o.add(v.mul(r * .93)).add(0, h, 0), o.add(m.mul(r * .93)).add(0, h, 0), lo, lo, hi, hi); } p.ring(GLOW, x, g.y() + .05, z, V3.X, V3.Z, r, .12f * s * q + .02f, Colors.alpha(c.core, q), 28, 0, TAU); p.ring(x, y, z, V3.X, V3.Z, r * .7, .1f * s * q + .015f, Colors.alpha(c.main, q)); });
                int own = Forms.stuff(f, g, EARTH); for (int i = f.n(16); i > 0; i--) { V3 d = Field.circle(f.range(0, TAU), 1); f.mote(SOFT, SMOKE0 + i % 4, g.add(d.mul(.3 * s)).add(0, .08, 0)).vel(d.mul(.17 * s)).drag(.84).size(.12 * s, .32 * s).color(Colors.alpha(own, .75f), Colors.alpha(own, .25f)).lit().life((int) f.range(14, 26)); } Forms.stones(f, g.add(0, .1, 0), null, own, 5, .14 * s, .04 * s, 20);
            }
            case "explosion" -> {
                flash(f, a, c, 1.5 * s, 9); sparks(f, a, c, 22, .52 * s, .05 * s, 16); smoke(f, a.add(0, .2, 0), SMOKE, 16, .8 * s, .42 * s, .05, 34); Forms.stones(f, a, null, Forms.stuff(f, a, STONE), 9, .34 * s, .1 * s, 34); f.env.shine(a, 15, 5);
                for (int i = f.n(16); i > 0; i--) f.mote(GLOW, SMOKE0 + i % 4, a.add(f.dir().mul(.5 * s))).vel(f.dir().mul(.13 * s).add(0, .03, 0)).size(.5 * s, .75 * s).color(c.main, Colors.alpha(c.edge, .4f)).drag(.82).spin(f.range(-.1, .1)).life((int) f.range(7, 15));
                f.show(11, (p, t, k) -> p.ring(x, g.y() + .1, z, V3.X, V3.Z, 3 * s * ease(k), .22f * s * (1 - k), Colors.alpha(c.main, 1 - k)));
            }
            case "frost" -> {
                f.show(30, (p, t, k) -> { float r = 1.5f * s * ease(Math.min(1, k * 3)); p.ground(GLOW, FERN, g.x(), g.y() + .01, g.z(), r * .7f, 1.3f, Colors.alpha(c.core, 1 - k)); p.ground(GLOW, Sprites.GLOW, g.x(), g.y(), g.z(), r, 0, Colors.alpha(c.main, .35f * (1 - k))); });
                for (int i = 0; i < 9; i++) { double t0 = i * TAU / 9 + f.range(-.2, .2), r = f.range(.35, .95) * s, h = f.range(.3, .75) * s; V3 low = g.add(Field.circle(t0, r)), tip = low.add(Field.circle(t0, h * .35)).add(0, h, 0); int d = i % 4;
                    f.show(d, 26 - d, null, (p, t, k) -> { float q = ease(Math.min(1, k * 5)), o = k < .7f ? 1 : (1 - k) / .3f; V3 e = low.lerp(tip, q); if (q > .02f) Solid.spike(p, CRYSTAL, low, low.lerp(e, o), .1 * s * (.5 + .5 * o), t0, Colors.alpha(Colors.mix(c.main, c.edge, .3f), .9f), Colors.alpha(c.core, .97f)); }); } Forms.mark(f, a, FERN, GLOW, Colors.alpha(c.main, .8f), 1.5 * s, 70);
                for (int i = f.n(16); i > 0; i--) f.mote(GLOW, SNOW, a.add(f.dir().mul(.8 * s))).vel(f.dir().mul(.04)).grav(.0015).sway(.003).size(.08 * s, .03).spin(.06).color(c.core, c.main).life((int) f.range(18, 34));
            }
            case "water" -> {
                f.env.shine(a, 6, 3); for (int i = f.n(34); i > 0; i--) { V3 d = Field.circle(f.range(0, TAU), f.range(.04, .18) * s); f.mote(SOFT, DROP, a).vel(d.x(), f.range(.1, .34) * s, d.z()).grav(.034).drag(.985).streak(1.1).floor(g.y()).size(.085 * s, .035).color(c.core, c.main).life((int) f.range(14, 26)); }
                f.show(11, (p, t, k) -> { int n = 14; double out = (.25 + .75 * ease(k)) * s, h = Math.sin(Math.min(1, k * 1.1) * 3.1) * .75 * s; float o = Math.min(1, (1 - k) * 2.5f); for (int i = 0; i < n; i++) { double w = i * TAU / n, v = (i + 1) * TAU / n, e = h * (i % 2 == 0 ? 1.25 : .7), e1 = h * (i % 2 == 0 ? .7 : 1.25); V3 m = g.add(Field.circle(w, out)), q = g.add(Field.circle(v, out)), m1 = g.add(Field.circle(w, out * 1.25)).add(0, e, 0), q1 = g.add(Field.circle(v, out * 1.25)).add(0, e1, 0); int lo = Colors.alpha(Colors.mix(c.main, c.edge, .25f), .8f * o), hi = Colors.alpha(c.core, .75f * o); p.part(SOFT, CRYSTAL, 0, 0, .3f, .3f, m, q, q1, m1, lo, lo, hi, hi); } });
                for (int i = 0; i < 3; i++) { int d = i * 5; f.show(d, 18, null, (p, t, k) -> p.ring(g.x(), g.y() + .02, g.z(), V3.X, V3.Z, 1.3 * s * ease(k), .06f * s * (1 - k) + .01f, Colors.alpha(c.main, (1 - k) * .8f))); } Forms.mark(f, a, SPLAT, SOFT, Colors.alpha(Colors.scale(c.edge, .8f), .5f), .95 * s, 70);
            }
            case "petals" -> {
                for (int i = f.n(26); i > 0; i--) { V3 d = f.dir(); f.mote(SOFT, i % 5 == 0 ? LEAF : PETAL, a).vel(d.x() * .13 * s, Math.abs(d.y()) * .16 * s + .03, d.z() * .13 * s).tumble().grav(.006).drag(.93).sway(.006).floor(g.y()).size(.1 * s, .07 * s).color(i % 5 == 0 ? 0xFF6FCF4F : i % 2 == 0 ? c.main : c.core, i % 5 == 0 ? 0xFF2C6B18 : c.main).life((int) f.range(26, 46)); }
                f.show(10, (p, t, k) -> p.glow(x, y, z, .3f * s, c, (1 - k) * .6f));
            }
            case "bubbles" -> {
                for (int i = f.n(20); i > 0; i--) f.mote(SOFT, BUBBLE, a.add(f.range(-.6, .6) * s, f.range(-.3, .3) * s, f.range(-.6, .6) * s)).vel(0, f.range(.015, .05), 0).drag(1).sway(.005).rot(0).size(f.range(.05, .17) * s, .1 * s).color(c.core, c.main).in(.2).life((int) f.range(18, 34));
                f.show(18, (p, t, k) -> { for (int i = 0; i < 14; i++) { V3 o = Field.circle(i * TAU / 14 + i % 3 * .1, 1.3 * s * ease(k)); p.ground(SOFT, BUBBLE, g.x() + o.x(), g.y() + .02, g.z() + o.z(), (.12f + i % 4 * .04f) * s, 0, Colors.alpha(c.core, 1 - k)); } });
            }
            case "smoke_apparate" -> Forms.apparate(f, a, c, s);
            case "dust" -> {
                for (int i = f.n(16); i > 0; i--) { V3 d = Field.circle(f.range(0, TAU), 1); f.mote(SOFT, SMOKE0 + i % 4, g.add(d.mul(f.range(.1, .6) * s)).add(0, .1, 0)).vel(d.x() * .05 * s, f.range(.005, .03), d.z() * .05 * s).drag(.9).size(.17 * s, .36 * s).color(Colors.alpha(EARTH, .75f), Colors.alpha(EARTH, .25f)).lit().spin(f.range(-.04, .04)).life((int) f.range(16, 30)); }
                debris(f, g.add(0, .1, 0), DOT, EARTH, 8, .1 * s, .03 * s, 18);
            }
            case "runes" -> { Forms.core(f, a, c, .55 * s, 9); f.show(28, (p, t, k) -> { // small signs that stand in the air, each turned its own way
                float q = k < .15f ? k / .15f : 1 - (k - .15f) / .85f; double r = (.5 + .6 * ease(k)) * s; for (int i = 0; i < 9; i++) { double w = i * TAU / 9 + t * .07, v = w + Math.PI / 2 + .5 * Math.sin(i * 2.3 + t * .1), h = (.35 * Math.sin(i * 1.9) + k * .3) * s, e = .105 * s; V3 o = a.add(Field.circle(w, r)).add(0, h, 0), d = Field.circle(v, e); p.plane(GLOW, RUNE0 + i % 4, o.x(), o.y(), o.z(), d.x(), 0, d.z(), 0, e, 0, Colors.alpha(i % 2 == 0 ? c.core : c.main, q)); V3 l = o; for (int j = 1; j < 4; j++) { V3 m = a.add(Field.circle(w - j * .13, r)).add(0, h - j * .02 * s, 0); p.beam(l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .012f * s, c, q * (.6f - j * .15f)); l = m; } } }); }
            case "heal" -> {
                f.env.shine(a, 9, 12); f.show(32, (p, t, k) -> { float q = Math.min(1, k * 6) * (1 - k); for (int j = 0; j < 2; j++) { V3 l = null; for (int i = 0; i < 18; i++) { double u = i / 17.0, w = u * 7 + t * .2 + j * Math.PI, h = u * 1.9 * s * ease(Math.min(1, k * 1.8f)), r = (.56 - .16 * u) * s; V3 m = g.add(Math.cos(w) * r, h, Math.sin(w) * r); float o = q * 1.5f * (float) Math.sin(Math.min(1, u * 1.15) * Math.PI); if (l != null) { if (p.shade > .1f) { int d = Colors.alpha(c.edge, Math.min(1, o) * .8f * p.shade); p.line(SOFT, STREAK, l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .085f * s, .085f * s, d, d); } p.line(GLOW, STREAK, l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .1f * s, .1f * s, Colors.alpha(c.main, o * .4f * (1 - p.shade * .7f)), Colors.alpha(c.main, o * .4f * (1 - p.shade * .7f))); p.line(GLOW, STREAK, l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .03f * s, .03f * s, Colors.alpha(c.core, o), Colors.alpha(c.core, o)); } l = m; } } p.ground(GLOW, Sprites.GLOW, g.x(), g.y() + .03, g.z(), 1.25f * s, 0, Colors.alpha(c.main, q * .6f * (1 - p.shade * .8f))); });
                for (int i = f.n(16); i > 0; i--) f.mote(GLOW, SPARK, g.add(f.range(-.5, .5) * s, f.range(0, .8) * s, f.range(-.5, .5) * s)).vel(0, f.range(.03, .07) * s, 0).drag(.98).rot(0).size(.12 * s, .02).color(c.core, c.main).delay(f.rnd.nextInt(12)).life((int) f.range(14, 28));
            }
            case "revelio_wave" -> {
                double far = 16 * s; f.show(22, (p, t, k) -> { double r = far * (1 - (1 - k) * (1 - k)); float q = (1 - k); int m = Colors.alpha(c.main, q * .8f);
                    p.ring(GLOW, x, g.y() + .1, z, V3.X, V3.Z, r, .18f, m, 48, 0, TAU); p.ring(GLOW, x, g.y() + .12, z, V3.X, V3.Z, r * .94, .05f, Colors.alpha(c.core, q), 48, 0, TAU);
                    for (int i = 0; i < 6; i++) p.ring(GLOW, x, g.y(), z, Field.circle(i * Math.PI / 6, 1), V3.Y, r, .05f, Colors.alpha(c.main, q * .4f), 24, 0, Math.PI); });
                f.show(12, (p, t, k) -> { Forms.ball(p, a, .9 * s * ease(k) + .1, .9 * s * ease(k) + .1, c.core, 1 - k); p.glow(x, y, z, .3f * s, c, 1 - k); }); f.env.shine(a, 9, 6);
            }
            case "sun" -> {
                flash(f, a, c, 1.3 * s, 14);
                f.show(24, (p, t, k) -> { float q = (1 - k) * Math.min(1, k * 8); for (int i = 0; i < 14; i++) { double w = i * TAU / 14 + t * .015, h = (i % 2 == 0 ? .25 : .75); V3 d = new V3(Math.cos(w) * Math.cos(h), Math.sin(h), Math.sin(w) * Math.cos(h)); double l = (i % 2 == 0 ? 3.2 : 2.3) * s * ease(Math.min(1, k * 3)); p.line(GLOW, TAIL, x + d.x() * l, y + d.y() * l, z + d.z() * l, x + d.x() * .2, y + d.y() * .2, z + d.z() * .2, .1f * s, .32f * s, Colors.alpha(c.main, 0), Colors.alpha(c.core, q)); }
                    p.ring(GLOW, x, g.y() + .06, z, V3.X, V3.Z, 6 * s * ease(k), .3f * s * (1 - k), Colors.alpha(c.main, q), 36, 0, TAU); });
                for (int i = f.n(18); i > 0; i--) f.mote(GLOW, Sprites.GLOW, a.add(f.dir().mul(2 * s * f.rnd.nextDouble()))).vel(0, .02, 0).size(.09 * s, .02).color(c.core, c.main).twinkle().life((int) f.range(20, 42));
            }
            case "confetti" -> { for (int i = f.n(46); i > 0; i--) { V3 d = f.dir(); int col = i % 7 == 0 ? c.main : PARTY[i % PARTY.length]; f.mote(SOFT, CONFETTI, a).vel(d.x() * .24 * s, Math.abs(d.y()) * .3 * s + .06, d.z() * .24 * s).tumble().grav(.009).drag(.9).sway(.008).floor(g.y()).size(.07 * s, .05 * s).color(col).life((int) f.range(34, 60)); }
                for (int i = 0; i < 5; i++) { V3 d = f.dir(), e = new V3(d.x(), Math.abs(d.y()) + .2, d.z()); int col = PARTY[i]; f.show(16, (p, t, k) -> { V3 q = a; for (int j = 1; j < 9; j++) { double u = j / 9.0 * ease(k) * 1.6 * s; V3 n = a.add(e.mul(u)).add(Math.sin(j * 1.4 + t * .4) * .1 * s, -k * k * j * .08 * s, Math.cos(j * 1.4 + t * .4) * .1 * s); p.line(SOFT, WHITE, q.x(), q.y(), q.z(), n.x(), n.y(), n.z(), .022f * s, .022f * s, Colors.alpha(col, 1 - k * k), Colors.alpha(col, 1 - k * k)); q = n; } }); } }
            case "web_burn" -> {
                Forms.core(f, a, c, .8 * s, 13); f.show(22, (p, t, k) -> { V3 q = Field.circle(.5, 1), h = q.side(); for (int i = 0; i < 2; i++) { V3 e = (i == 0 ? q.add(h.mul(.3)) : h.sub(q.mul(.3))).norm(); double r = .62 * s; V3 m = a.sub(e.mul(r)).add(0, -r, 0), n = a.add(e.mul(r)).add(0, -r, 0); float gone = k * 1.5f; int dark = Colors.alpha(Colors.mix(0xFFE8E4DC, 0xFF2A1810, gone), 1 - k), top = Colors.alpha(Colors.mix(0xFFE8E4DC, 0xFF2A1810, gone - .4f), 1 - k); p.part(SOFT, Sprites.WEB, 0, 0, 1, 1, m, n, n.add(0, 2 * r, 0), m.add(0, 2 * r, 0), dark, dark, top, top); int hot = Colors.alpha(c.main, (float) Math.sin(Math.min(1, k * 1.3) * 3.1)), hot2 = Colors.alpha(c.main, (float) Math.sin(Math.max(0, k * 1.3 - .3) * 3.1)); p.part(GLOW, Sprites.WEB, 0, 0, 1, 1, m, n, n.add(0, 2 * r, 0), m.add(0, 2 * r, 0), hot, hot, hot2, hot2); } Forms.tongues(p, a.add(0, -.5 * s + .6 * k * s, 0), 6, .45 * s, .6 * s, t, Math.min(1, (1 - k) * 2.5f), c, 3); });
                Forms.embers(f, a, c.core, c.main, 18, .1 * s, .035, 40); smoke(f, a.add(0, .3, 0), 0xFF3A3432, 6, .3 * s, .2 * s, .03, 30);
            }
            case "feather_light" -> Forms.lift(f, a, c, s);
            case "rank_up" -> {
                f.show(46, (p, t, k) -> { float q = Math.min(1, k * 8) * (1 - k * k); p.line(GLOW, STREAK, g.x(), g.y(), g.z(), g.x(), g.y() + 4.5 * s, g.z(), .75f * s, .35f * s, Colors.alpha(c.main, q * .5f), Colors.alpha(c.main, 0));
                    for (int i = 0; i < 3; i++) { float u = k * 1.5f - i * .22f; if (u > 0 && u < 1) p.ring(g.x(), g.y() + 2.7 * s * u, g.z(), V3.X, V3.Z, (.95 - .4 * u) * s, .07f * s, Colors.alpha(i == 1 ? c.core : c.main, 1 - u)); }
                    p.ground(GLOW, GROUND_GLYPH, g.x(), g.y() + .02, g.z(), 1.35f * s * ease(Math.min(1, k * 4)), t * .02f, Colors.alpha(c.main, q)); });
                for (int i = f.n(30); i > 0; i--) { double t = f.range(0, TAU); f.mote(GLOW, i % 3 == 0 ? STAR : SPARK, g.add(Field.circle(t, f.range(.3, .9) * s))).vel(0, f.range(.05, .13) * s, 0).swirl(g.x(), g.z(), .09).drag(.97).rot(0).size(.15 * s, .02).color(c.core, c.main).delay(f.rnd.nextInt(18)).life((int) f.range(18, 34)); }
            }
            case "points" -> Forms.points(f, a, c, s);
            case "relic_scream" -> {
                smoke(f, a, 0xFF14101A, 26, .7 * s, .5 * s, .05, 44); flash(f, a, c, .9 * s, 10);
                for (int i = 0; i < 9; i++) { V3 d = f.dir(); int seed = i, from = i % 4 * 3; f.show(from, 16, null, (p, t, k) -> { double l = 3 * s * ease(k); V3 e = a.add(d.mul(l)); V3 q = a.add(d.mul(l * k)); int dark = Colors.alpha(0xFF1A0F20, 1 - k); V3 m = q.lerp(e, .5).add(Math.sin(t + seed) * .3 * s, Math.cos(t * 1.3 + seed) * .3 * s, 0); p.line(SOFT, STREAK, q.x(), q.y(), q.z(), m.x(), m.y(), m.z(), .02f, .2f * s, dark, dark); p.line(SOFT, STREAK, m.x(), m.y(), m.z(), e.x(), e.y(), e.z(), .2f * s, .01f, dark, dark); }); }
                for (int i = 0; i < 4; i++) f.show(i * 5, 14, null, (p, t, k) -> { double r = 3.4 * s * ease(k); p.ring(GLOW, x, y, z, new V3(p.rx, p.ry, p.rz), new V3(p.ux, p.uy, p.uz), r, .1f * s * (1 - k), Colors.alpha(c.main, 1 - k), 28, 0, TAU); });
            }
            case "mirror_crack" -> {
                V3 d0 = came != null ? came : a.sub(f.eye).norm(), ex = d0.side(), ey = ex.cross(d0); java.util.Random r = new java.util.Random(f.rnd.nextLong()); int arms = 9; V3[][] q = new V3[arms][6];
                for (int i = 0; i < arms; i++) { double w = i * TAU / arms + r.nextDouble() * .4, far = (.7 + .6 * r.nextDouble()) * s; for (int j = 0; j < 6; j++) { double e = j / 5.0 * far, v = w + (r.nextDouble() - .5) * .5 * (j == 0 ? 0 : 1); q[i][j] = a.add(ex.mul(Math.cos(v) * e)).add(ey.mul(Math.sin(v) * e)).add(d0.mul(.12 * e * e)); } }
                f.show(24, (p, t, k) -> { float o = k < .6f ? 1 : (1 - k) / .4f; double far = Math.min(5, t * 1.6); for (int i = 0; i < arms; i++) for (int j = 0; j < 5; j++) { if (j > far) break; V3 m = q[i][j], e = m.lerp(q[i][j + 1], Math.min(1, far - j)); p.beam(m.x(), m.y(), m.z(), e.x(), e.y(), e.z(), (.022f - .003f * j) * s, c, o); if ((j == 2 || j == 4) && far > j) { V3 v = q[(i + 1) % arms][j]; p.line(GLOW, STREAK, m.x(), m.y(), m.z(), v.x(), v.y(), v.z(), .014f * s, .014f * s, Colors.alpha(c.core, .8f * o), Colors.alpha(c.core, .8f * o)); } } p.glow(x, y, z, .4f * s * (1 - Math.min(1, k * 4)), c, o); });
                for (int i = f.n(14); i > 0; i--) { V3 d = f.dir(); f.mote(Painter.SOLID, WHITE, a.add(d.mul(.3 * s))).vel(d.x() * .07 * s, d.y() * .05 * s + .03, d.z() * .07 * s).grav(.02).splinter().floor(g.y()).size(.07 * s, .05 * s).color(0xFFF4F8FF, c.main).delay(3 + f.rnd.nextInt(4)).life((int) f.range(22, 38)); }
            }
            case "cut_strokes" -> { V3 d = came != null ? came : a.sub(f.eye).norm(), r = d.side(), u = r.cross(d); double[] turn = {-.66, .56, -.1}; for (int i = 0; i < 3; i++) { double w = turn[i]; V3 side = r.mul(Math.cos(w)).add(u.mul(Math.sin(w))), up = side.cross(d), m = a.add(up.mul((i - 1) * .2 * s)), out = d.mul(.75).add(up.mul(i == 1 ? -.45 : .45)).norm(); f.show(i * 2, 14, null, (p, t, k) -> Solid.blade(p, m.add(d.mul((ease(Math.min(1, t / 4)) * .8 - .45) * s)), side, out, 1.1 * s, .35 + .75 * ease(Math.min(1, t / 4)), .26 * s, .045 * s, c, (float) Math.pow(1 - k, 1.3))); } sparks(f, a, c, 9, .18 * s, .028 * s, 10); f.env.shine(a, 9, 3); }
            case "hex_flash" -> Forms.glass(f, a, c, s, came);
            case "stone_creep" -> Forms.petrify(f, a, g, c, s, body(f, a, s, b));
            case "shock_web" -> { for (int i = 0; i < 8; i++) { V3 d = f.dir(); double l = f.range(.8, 1.5) * s; int seed = i + f.rnd.nextInt(1000); f.show(12, (p, t, k) -> Field.bolt(p, a, a.add(d.mul(l * ease(Math.min(1, k * 3)))), .35, .014f * s, c, 1 - k, t, seed)); } flash(f, a, c, .4 * s, 8); }
            case "mist_ring" -> f.show(32, (p, t, k) -> { float q = Math.min(1, k * 6) * (1 - k); for (int j = 0; j < 2; j++) for (int i = 0; i < 9; i++) { double w = i * TAU / 9 + t * (j == 0 ? .035 : -.03) + j * .4, r = (.3 + .8 * ease(k) + j * .12) * s; p.sprite(SOFT, CLOUD, x + Math.cos(w) * r, y + (Math.sin(i * 2.1 + t * .08) * .1 + j * .22) * s, z + Math.sin(w) * r, .4f * s, .27f * s, 0, Colors.alpha(i % 3 == 0 ? c.core : c.main, q * .75f)); } });
            case "green_flash" -> { Body m = body(f, a, s, b); Hits.avada(f, a, g, c, s, m); }
            case "key_click" -> Forms.key(f, a, c, s, came);
            case "dial" -> Forms.dial(f, g, c, s);
            case "note_sparks" -> { for (int i = f.n(13); i > 0; i--) { double t = f.range(0, TAU); f.mote(Painter.SOLID, WHITE, a.add(Field.circle(t, .3 * s))).vel(Math.cos(t) * .05 * s, f.range(.06, .12) * s, Math.sin(t) * .05 * s).drag(.94).swirl(x, z, .06).note().size(.16 * s, .12 * s).color(i % 3 == 0 ? c.core : c.main, c.main).delay(i % 6 * 2).life((int) f.range(18, 32)); }
                f.show(18, (p, t, k) -> { for (int i = 0; i < 3; i++) { float o = Math.clamp(k * 4 - i, 0, 1) * (1 - k); Forms.ball(p, a, (.3 + i * .25 + k * .6) * s, (.3 + i * .25 + k * .6) * s, c.main, o * .6f); } }); }
            case "glass_ripple" -> Forms.twin(f, a, g, c, s, body(f, a, s, b), 1.2, 1);
            case "pulse" -> { Forms.core(f, a, c, .5 * s, 10); for (int i = 0; i < 2; i++) f.show(i * 7, 15, null, (p, t, k) -> { float o = (1 - k) * (1 - k); Forms.ball(p, a, (.15 + 1.0 * ease(k)) * s, (.15 + 1.0 * ease(k)) * s, c.main, o); p.glow(x, y, z, .34f * s * (1 - .4f * k), c, o); }); }
            case "bubble_pop" -> Forms.twin(f, a, g, c, s, body(f, a, s, b), 0, 1.4);
            case "rubble" -> { int own = Forms.stuff(f, a, STONE); Forms.core(f, a, c, .7 * s, 11); Forms.stones(f, a, came == null ? null : came.mul(-.3), own, 26, .27 * s, .115 * s, 44); smoke(f, g.add(0, .3 * s, 0), own, 14, .9 * s, .46 * s, .018, 40); Forms.mark(f, a, CRACKS, SOFT, 0xFF26231F, 1.1 * s, 80); }
            case "cube_turn" -> Forms.turning(f, a, c, s);
            case "hole_grid" -> Forms.dissolve(f, a, g, c, s, body(f, a, s, b));
            case "chevrons" -> { V3 d = came != null ? came : a.sub(f.eye).norm(); Forms.core(f, a, c, .7 * s, 11); Forms.cone(f, a.sub(d.mul(.4)), d, c, 2.6 * s, .9 * s, 12, true); sparks(f, a, c, 14, .4 * s, .03 * s, 10); }
            case "glyph_line" -> Forms.script(f, g, c, s, b);
            case "rope_wrap" -> Forms.ropes(f, a, g, c, s, body(f, a, s, b));
            case "firework" -> { flash(f, a, c, .9 * s, 6); int[] col = {c.main, PARTY[f.rnd.nextInt(6)], c.core}; for (int j = 0; j < 3; j++) for (int i = f.n(18); i > 0; i--) f.mote(GLOW, STREAK, a).vel(f.dir().mul((.18 + .15 * j) * s)).streak(3).drag(.93).grav(.004).size(.045 * s, .015).color(col[j], Colors.scale(col[j], .5f)).delay(j * 4).life((int) f.range(20, 32));
                for (int i = f.n(18); i > 0; i--) f.mote(GLOW, SPARK, a.add(f.dir().mul(1.7 * s * f.rnd.nextDouble()))).vel(0, -.01, 0).rot(0).size(.13 * s, .01).twinkle().color(c.core).delay(12 + f.rnd.nextInt(12)).life(14); }
            case "clang" -> Forms.clang(f, a, c, s);
            // The three signs of danger, the same in lessons and fights. s = radius on the ground. DESIGN.md 7.1
            case "tell_step" -> { int n = 32; double[] h = new double[n + 1]; for (int i = 0; i <= n; i++) { V3 o = Field.circle(i * TAU / n, s); double v = f.env.floor(g.x() + o.x(), g.y() + .6, g.z() + o.z()); h[i] = Double.isNaN(v) || Math.abs(v - g.y()) > 1.2 ? g.y() : v + .05; }
                Colors b0 = new Colors(0xFF6A3C, 0xFFF2D8, 0x6A1408); f.show(22, (p, t, k) -> { float o = Math.min(1, t / 2), q = Math.min(1, t / 20); int parts = n; // the rim stands still, the danger fills it from outside and is full on the tick of the hit
                    for (int i = 0; i < parts; i++) { double w0 = i * TAU / parts, w1 = (i + 1) * TAU / parts; V3 m = g.add(Field.circle(w0, s)), v = g.add(Field.circle(w1, s)), mi = g.add(Field.circle(w0, s * (1 - q))), vi = g.add(Field.circle(w1, s * (1 - q))); m = new V3(m.x(), h[i], m.z()); v = new V3(v.x(), h[i + 1], v.z()); mi = new V3(mi.x(), h[i] * (1 - q) + (g.y() + .02) * q, mi.z()); vi = new V3(vi.x(), h[i + 1] * (1 - q) + (g.y() + .02) * q, vi.z());
                        int out = Colors.alpha(b0.edge, .22f * o), in = Colors.alpha(b0.edge, .3f * o), fo = Colors.alpha(b0.main, .1f * o), fi = Colors.alpha(b0.main, .36f * o); p.part(SOFT, WHITE, .4f, .4f, .6f, .6f, m, v, vi, mi, out, out, in, in); p.part(GLOW, WHITE, .4f, .4f, .6f, .6f, m, v, vi, mi, fo, fo, fi, fi); float rim = (.045f + .012f * s); p.line(SOFT, STREAK, m.x(), m.y(), m.z(), v.x(), v.y(), v.z(), rim * 2, rim * 2, Colors.alpha(0xFF2A0C08, .8f * o), Colors.alpha(0xFF2A0C08, .8f * o)); p.line(GLOW, STREAK, m.x(), m.y(), m.z(), v.x(), v.y(), v.z(), rim, rim, Colors.alpha(b0.core, o), Colors.alpha(b0.core, o)); p.line(GLOW, STREAK, mi.x(), mi.y() + .01, mi.z(), vi.x(), vi.y() + .01, vi.z(), rim * .8f, rim * .8f, Colors.alpha(b0.core, o), Colors.alpha(b0.core, o));
                        if (i % 4 == 0) { V3 e = Field.circle(w0, 1), d = e.side(); double z0 = .11 + .03 * s, r0 = s * .9; p.plane(GLOW, RUNE0 + i / 4 % 4, g.x() + e.x() * r0, h[i] + .02, g.z() + e.z() * r0, d.x() * z0, 0, d.z() * z0, -e.x() * z0, 0, -e.z() * z0, Colors.alpha(b0.core, .8f * o)); } } });
                int grit = Forms.stuff(f, g, EARTH); for (int i = f.n(9 + 5 * s); i > 0; i--) { V3 o = Field.circle(f.range(0, TAU), Math.sqrt(f.rnd.nextDouble()) * s * .95); f.mote(Painter.SOLID, Sprites.STONE, g.add(o)).vel(0, f.range(.035, .075), 0).grav(.016).drag(1).floor(g.y()).cube().size(f.range(.02, .05), .015).color(grit).delay(f.rnd.nextInt(14)).life(14); } }
            case "tell_ward" -> { Colors b0 = new Colors(0x4C8CFF, 0xE4EEFF, 0x123A8A); f.env.shine(a, 9, 20); f.show(22, (p, t, k) -> { float o = Math.min(1, t / 3) * Math.min(1, (22 - t) / 2), q = Math.min(1, t / 20); V3 d = new V3(p.cx - x, p.cy - .2 - y, p.cz - z).norm(), r = d.side(), u = r.cross(d); p.rim = b0.edge; // light gathers where the spell will leave, and a bow of light shows whom it is for
                    p.sprite(SOFT, Sprites.GLOW, x, y, z, (.5f + .25f * q) * s, 0, Colors.alpha(b0.edge, .75f * o)); p.glow(x, y, z, (.16f + .22f * q) * s, b0, o); for (int i = 0; i < 3; i++) { double w = i * TAU / 3 + t * .22, e = (.95 * (1 - q) + .16) * s; V3 m = a.add(r.mul(Math.cos(w) * e)).add(u.mul(Math.sin(w) * e)); p.line(GLOW, TAIL, m.x(), m.y(), m.z(), x, y, z, .02f, .06f * s, Colors.alpha(b0.main, 0), Colors.alpha(b0.main, o)); p.glow(m.x(), m.y(), m.z(), .06f * s, b0, o); }
                    double far = (.55 + .5 * q) * s; V3 l = null; for (int i = -8; i <= 8; i++) { double w = i / 8.0 * .95; V3 m = a.add(d.mul(Math.cos(w) * far)).add(r.mul(Math.sin(w) * far)).add(u.mul((w * w * .55 - .18) * s)); if (l != null) { float e = o * (1 - Math.abs(i) / 9f); p.line(SOFT, STREAK, l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .1f * s, .1f * s, Colors.alpha(b0.edge, e * .8f), Colors.alpha(b0.edge, e * .8f)); p.beam(l.x(), l.y(), l.z(), m.x(), m.y(), m.z(), .035f * s, b0, e); } l = m; } p.rim = 0; }); }
            case "tell_open" -> { Colors b0 = new Colors(0xFFC83C, 0xFFF8DC, 0x8A5A00); Body m = body(f, a, s, b); f.env.shine(a, 10, 20); f.show(26, (p, t, k) -> { float o = Math.min(1, t / 3) * Math.min(1, (26 - t) / 5); double beat = .75 + .25 * Math.sin(t * .8); p.rim = b0.edge; // the seam over the heart opens and lets gold out
                    V3 d = m == null ? new V3(p.cx - x, 0, p.cz - z).norm() : flat(m.look(1)), r = d.side(), at = m == null || !m.alive() ? a : m.at(t % 1).add(0, a.y() - m.at(1).y(), 0).add(d.mul(m.width() * .36)); java.util.Random e = new java.util.Random(5); V3[] v = new V3[7]; for (int i = 0; i < 7; i++) v[i] = at.add(0, (i / 6.0 - .5) * .95 * s, 0).add(r.mul((e.nextDouble() - .5) * .22 * s * (i == 0 || i == 6 ? 0 : 1)));
                    p.sprite(SOFT, Sprites.GLOW, at.x(), at.y(), at.z(), .75f * s, 0, Colors.alpha(b0.edge, .6f * o)); for (int i = 1; i < 7; i++) { float w = (float) ((.05 + .05 * Math.sin(i / 6.0 * 3.14)) * s * beat); p.beam(v[i - 1].x(), v[i - 1].y(), v[i - 1].z(), v[i].x(), v[i].y(), v[i].z(), w, b0, o); V3 q = v[i].add(r.mul((i % 2 * 2 - 1) * .28 * s)).add(0, .1 * s, 0); p.beam(v[i].x(), v[i].y(), v[i].z(), q.x(), q.y(), q.z(), w * .35f, b0, o * .8f); }
                    for (int i = 0; i < 5; i++) { double w = (i - 2) * .32; V3 q = at.add(d.mul(1.25 * s * Math.cos(w) * beat)).add(0, Math.sin(w) * 1.1 * s, 0); p.line(GLOW, TAIL, q.x(), q.y(), q.z(), at.x(), at.y(), at.z(), .16f * s, .05f * s, 0x00FFC83C, Colors.alpha(b0.main, o * .6f)); } if (m != null && !m.self() && m.alive()) Skin.of(p, m, t % 1).film(p, GLOW, .02, 1, V3.X.mul(0), (q, h, rim) -> Colors.alpha(b0.main, o * .7f * (float) (Math.exp(-q.sub(at).len() * 1.6 / s) * beat))); p.rim = 0; }); }
            case "ward_return" -> { V3 d = came != null ? came.mul(-1) : f.eye.sub(a).norm(); Forms.glass(f, a, c, s * .9f, came); f.show(12, (p, t, k) -> { V3 m = a.add(d.mul(4.6 * s * k)), e = a.add(d.mul(4.6 * s * Math.max(0, k - .3))); p.line(GLOW, TAIL, e.x(), e.y(), e.z(), m.x(), m.y(), m.z(), .05f * s, .22f * s, Colors.alpha(c.main, 0), Colors.alpha(c.main, 1 - k * k)); p.glow(m.x(), m.y(), m.z(), .2f * s, c, 1 - k * k); }); sparks(f, a, c, 14, .34 * s, .035 * s, 11); }
            default -> throw new IllegalArgumentException(name);
        }
    }
    static Body body(Field f, V3 a, float s, Body b) { return b != null ? b : f.env.body(a, 1.5 * Math.max(1, s)); }
    private static V3 flat(V3 v) { return new V3(v.x(), 0, v.z()).norm(); }
    /** Twisted rope round a circle. */
    static void rope(Painter p, V3 o, V3 a, V3 b, double r, float w, int col, double shift) {
        int n = 14; V3 q = null; for (int i = 0; i <= n; i++) { double t = i * TAU / n + shift; V3 m = o.add(a.mul(Math.cos(t) * r)).add(b.mul(Math.sin(t) * r)); if (q != null) p.line(SOFT, ROPE, q.x(), q.y(), q.z(), m.x(), m.y(), m.z(), w, w, col, col); q = m; }
    }
    public static Set<String> all() { return new TreeSet<>(NAMES); }
}
