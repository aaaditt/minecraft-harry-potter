package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

/** The spell in flight: its figure, a fading ribbon behind it, a thin second thread in the colour of its subject from rank 1 on, and falling motes. */
public final class Trails {
    private Trails() {}
    private static final int KEEP = 7;
    /** Ends by itself when the body is gone. own = the colour given by the caller, 0 for the spell's own. */
    public static void start(Field f, Body b, String spell, int rank, int own) {
        Looks.Look l = Looks.of(spell); Colors c = l == Looks.of("bolt") && (own >>> 24) != 0 ? Looks.colors(own) : l.colors(); float z = 1 + rank * .12f;
        V3[] past = new V3[KEEP]; past[0] = b.at(1); int[] n = {1}, gone = {0};
        f.show(0, 400, age -> {
            if (!b.alive()) return ++gone[0] < 5;
            System.arraycopy(past, 0, past, 1, KEEP - 1); past[0] = b.at(1); if (n[0] < KEEP) n[0]++; V3 v = n[0] > 1 ? past[0].sub(past[1]) : b.look(1).mul(.1); f.fly(past[0], v); shed(f, l.id(), past[0], n[0] > 1 ? v : V3.X, c, z, age); return true;
        }, (p, t, k) -> {
            float pt = t - (int) t; boolean on = b.alive(); V3 head = on ? b.at(pt) : past[0]; float fade = on ? 1 : Math.max(0, 1 - (gone[0] + pt) / 5);
            V3 dir = b.look(pt); if (n[0] > 1) { V3 d = past[0].sub(past[1]); if (d.len() > .01) dir = d; }
            V3 q = head; int thread = l.thread(); p.rim = c.edge;
            for (int i = 1; i < n[0]; i++) { V3 m = on ? past[i].lerp(past[i - 1], pt) : past[i]; if (i == 1 && on && n[0] == 2) m = past[1]; float a = fade * (1 - (i - 1f) / KEEP), e = fade * (1 - (float) i / KEEP); float w = (.095f - .007f * i) * z * near(p, m);
                p.line(GLOW, STREAK, m.x(), m.y(), m.z(), q.x(), q.y(), q.z(), w * 2.6f * e, w * 2.6f * a, Colors.alpha(c.main, e * .2f * p.halo), Colors.alpha(c.main, a * .2f * p.halo)); p.line(GLOW, STREAK, m.x(), m.y(), m.z(), q.x(), q.y(), q.z(), w * e, w * a, Colors.alpha(c.main, e * .75f), Colors.alpha(c.main, a * .75f)); p.line(GLOW, STREAK, m.x(), m.y(), m.z(), q.x(), q.y(), q.z(), w * .4f * e, w * .4f * a, Colors.alpha(c.core, e * .7f), Colors.alpha(c.core, a * .7f)); q = m; }
            if (rank > 0 && n[0] > 1) { V3 fw = dir.norm(), s = fw.side(), u = s.cross(fw); V3 o = null; int parts = (n[0] - 1) * 3; for (int i = 0; i <= parts; i++) { double at = i / 3.0; int j = (int) at; V3 a = j == 0 ? head : past[Math.min(j, n[0] - 1)], m = a.lerp(past[Math.min(j + 1, n[0] - 1)], at - j); double w = i * .9 - t * .6, r = (.055 + rank * .008) * z; m = m.add(s.mul(Math.cos(w) * r)).add(u.mul(Math.sin(w) * r)); if (o != null) { int tc = Colors.alpha(thread, fade * .7f * Math.clamp((float) at - 1, 0, 1) * near(p, m) * (1 - (float) i / (parts + 1))); p.line(GLOW, STREAK, o.x(), o.y(), o.z(), m.x(), m.y(), m.z(), .02f * z, .02f * z, tc, tc); } o = m; } }
            if (on) Figures.bolt(p, l.id(), head, dir, c, z * (.35f + .65f * near(p, head)), t); p.rim = 0;
        });
    }
    /** Thin where it leaves the wand, so that the caster sees what he aims at: 0.25 at the eye, full from 3 blocks on. */
    private static float near(Painter p, V3 m) { double x = m.x() - p.cx, y = m.y() - p.cy, z = m.z() - p.cz; return (float) Math.clamp(.25 + (Math.sqrt(x * x + y * y + z * z) - .8) * .34, .25, 1); }
    private static void shed(Field f, String id, V3 a, V3 v, Colors c, float z, int age) {
        int sprite = SPARK, layer = GLOW, c0 = c.core, c1 = c.main; double size = .08, grav = .002; int life = 14; boolean tumble = false, lit = false;
        switch (id) {
            case "incendio" -> { sprite = Sprites.FLAME; size = .12; grav = -.003; life = 10; } case "aguamenti" -> { sprite = DROP; layer = SOFT; grav = .025; size = .06; }
            case "glacius" -> { sprite = SNOW; size = .07; life = 20; } case "orchideous", "herbivicus" -> { sprite = id.equals("orchideous") ? PETAL : LEAF; layer = SOFT; tumble = true; life = 26; grav = .005; size = .07; }
            case "scourgify" -> { sprite = BUBBLE; layer = SOFT; grav = -.001; size = .06; } case "bombarda", "confringo", "serpensortia", "imperio" -> { sprite = SMOKE0 + f.rnd.nextInt(4); layer = SOFT; size = .13; c0 = Colors.alpha(c.edge, .7f); c1 = Colors.alpha(c.edge, .4f); grav = -.001; lit = true; }
            case "tarantallegra" -> { sprite = WHITE; size = .13; life = 20; } case "riddikulus" -> { sprite = CONFETTI; layer = SOFT; tumble = true; life = 24; grav = .006; size = .05; c0 = c1 = age % 2 == 0 ? c.main : 0xFFF0C030; }
            case "patronus" -> { sprite = CLOUD; size = .2; life = 26; grav = -.001; c0 = Colors.alpha(c.main, .4f); c1 = Colors.alpha(c.edge, .2f); } case "desmaius" -> { sprite = SMOKE0 + f.rnd.nextInt(4); layer = SOFT; size = .13; life = 16; grav = 0; c0 = Colors.alpha(Colors.mix(c.main, c.edge, .4f), .6f); c1 = Colors.alpha(c.edge, .3f); } case "petrificus_totalus" -> { sprite = DOT; size = .035; grav = .01; }
            case "avis", "wingardium_leviosa" -> { sprite = FEATHER; layer = SOFT; tumble = true; life = 26; grav = .003; size = .08; if (age % 3 != 0) return; } case "crucio", "relashio" -> { sprite = STREAK; size = .02; life = 8; }
            case "avada_kedavra" -> { size = .14; } case "silencio", "evanesco" -> { sprite = DOT; size = .035; } default -> { }
        }
        if (a.sub(f.eye).len() < 2.2) return; for (int i = f.amount < .5f ? (age & 1) : f.amount < .8 ? 1 : 2; i > 0; i--) {
            Mote m = f.mote(layer, sprite, a.add(v.mul(-f.rnd.nextDouble())).add(f.dir().mul(.07 * z))).vel(f.dir().mul(.02).add(v.mul(.04))).size(size * z, .01).color(c0, c1).grav(grav).life((int) f.range(life * .6, life * 1.3)); m.rim = c.edge; if (id.equals("tarantallegra")) m.note();
            if (tumble) m.tumble(); if (lit) m.lit(); if (sprite == SPARK) m.rot(0).twinkle(); if (sprite == STREAK) m.streak(2);
        }
    }
}
