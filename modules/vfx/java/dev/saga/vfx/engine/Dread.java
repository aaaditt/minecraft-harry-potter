package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Sprites.*;

import java.util.List;

/**
 * What hangs round Lord Voldemort. One object per body and client, because it remembers: the shadow follows late, the wisps choose somebody and reach for them.
 * level 1 calm, 2 torn open, 3 fury. Smoke stays low or behind him, so that his arms, his wand and every mark on the ground can be read.
 * Never more than about {@link #MOTES} motes of its own; the caller lets only the two nearest bodies have one.
 */
public final class Dread {
    /** Upper bound of living motes at level 3, near, with all particles. Checked by test/DreadScene.java. */
    public static final int MOTES = 420;
    private static final double TAU = Math.PI * 2;
    private static final int BLACK = 0xFF040406, INK = 0xFF0A0A10, ASHES = 0xFF1C1B20, COLD = 0xFFBFD4E2;
    private static final int PARTS = 9;
    /** One arm of smoke: from the hem along the floor, then up, towards one player. */
    private static final class Wisp { double a, x, y, z; int who; float grow, seed; }

    private final int level; private final Wisp[] wisps; private List<V3> near = List.of();
    private double sx, sz, yaw, ox, oy, oz, speed; private final double[] floors = new double[7]; private double free = 4, room = 4; private boolean born; private int age;
    public Dread(int level) { this.level = level; wisps = new Wisp[3 + 2 * level]; }
    public int level() { return level; }
    /** Blocks a tick, smoothed. */
    public double speed() { return speed; }

    /** Once a tick. far: 1 near the camera, less further away; it only makes less smoke. */
    public void tick(Field f, Body b, float far) {
        V3 p = b.at(1); double w = b.width(), h = b.height(), fl = f.env.floor(p.x(), p.y() + .4, p.z()); if (Double.isNaN(fl)) fl = p.y();
        if (!born || Math.hypot(p.x() - ox, p.z() - oz) > 4) { born = true; sx = p.x(); sz = p.z(); yaw = 0; ox = p.x(); oy = p.y(); oz = p.z(); for (int i = 0; i < wisps.length; i++) { Wisp q = wisps[i] = new Wisp(); q.a = i * TAU / wisps.length; q.seed = f.rnd.nextFloat(); q.who = i; V3 o = Field.circle(q.a, .6); q.x = p.x() + o.x(); q.y = fl + .1; q.z = p.z() + o.z(); q.grow = 0; } }
        double vx = p.x() - ox, vz = p.z() - oz; speed += (Math.hypot(vx, vz) - speed) * .35; ox = p.x(); oy = p.y(); oz = p.z(); age++;
        if (age % 5 == 1) { near = f.env.people(p, 16); free = f.env.room(p.add(0, h * .6, 0), f.eye, 4); } room += (free - room) * .15;
        // the shadow comes late, and turns towards whoever is nearest: no lamp explains it
        sx += (p.x() - sx) * .085; sz += (p.z() - sz) * .085; V3 to = near.isEmpty() ? b.look(1).mul(-1) : near.getFirst().sub(p); double want = Math.atan2(to.z(), to.x()) + .35 * Math.sin(age * .021), d = Math.IEEEremainder(want - yaw, TAU); yaw = age < 3 ? want : yaw + Math.clamp(d * .05, -.06, .06);
        if (age % 4 == 1) for (int i = 0; i < floors.length; i++) { double r = i * .8, q = f.env.floor(sx + Math.cos(yaw) * r, p.y() + .4, sz + Math.sin(yaw) * r); floors[i] = Double.isNaN(q) || Math.abs(q - fl) > 1.6 ? Double.NaN : q; }
        for (Wisp q : wisps) reach(f, q, p, fl);

        double k = far * f.amount;
        // smoke that crawls outwards over the floor; each puff is thinner when there are more, because the marks of his attacks lie under it
        for (int i = times(f, (.8 + .45 * level) * k); i > 0; i--) { double a = f.range(0, TAU), r = f.range(.2, .9); V3 o = Field.circle(a, 1); double s = f.range(.018, .042) * (1 + level * .15); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), p.x() + o.x() * r, fl + f.range(.08, .22), p.z() + o.z() * r).vel(o.x() * s - o.z() * s * .7, .001, o.z() * s + o.x() * s * .7).drag(.985).in(.22).spin(f.range(-.02, .02)).size(.26, .85).color((level == 1 ? 0x84 : level == 2 ? 0x50 : 0x40) << 24 | 0x0A0B10, 0x0014151C).life((int) f.range(44, 66)); }
        // the hem comes apart and rises behind him
        V3 back = b.look(1).mul(-1);
        for (int i = times(f, (.5 + .35 * level) * k); i > 0; i--) { V3 o = Field.circle(f.range(0, TAU), w * .55).add(back.mul(.18)); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), p.x() + o.x(), fl + f.range(.05, h * .34), p.z() + o.z()).vel(o.x() * .015 + back.x() * .012, f.range(.012, .035), o.z() * .015 + back.z() * .012).swirl(p.x(), p.z(), .02).sway(.0012).in(.25).size(.16, .5).color(0x9C08090D, 0x00141418).life((int) f.range(26, 44)); }
        // open: smoke pours from his back and is drawn up into wings
        if (level > 1) { V3 s = back.side(); for (int i = times(f, (.4 + .5 * (level - 1)) * k); i > 0; i--) { double q = f.rnd.nextBoolean() ? 1 : -1, r = f.range(.3, 1.9); f.mote(SOFT, SMOKE0 + f.rnd.nextInt(4), p.add(s.mul(q * r)).add(back.mul(.35 + r * .15)).add(0, h * .62 + r * .55, 0)).vel(s.x() * q * .02 + back.x() * .012, -.012, s.z() * q * .02 + back.z() * .012).in(.3).size(.22, .6).color(0xB8040406, 0x00101016).life((int) f.range(24, 40)); } }
        // ash that falls the wrong way
        for (int i = times(f, (.35 + .3 * level) * k); i > 0; i--) { V3 o = Field.circle(f.range(0, TAU), Math.sqrt(f.rnd.nextDouble()) * 5.5); boolean hot = level > 2 && f.rnd.nextInt(4) == 0; f.mote(hot ? GLOW : SOFT, DOT, p.x() + o.x(), fl + f.range(0, .5), p.z() + o.z()).vel(0, f.range(.012, .035), 0).drag(1).sway(.0014).in(.2).size(.028, .012).color(hot ? 0xE04BFF86 : ASHES, hot ? 0x0010602A : 0xFF2A292E).life((int) f.range(60, 100)); }
        // where he stands the ground freezes and dies
        if (age % 9 == 0) { V3 o = Field.circle(f.range(0, TAU), Math.sqrt(f.rnd.nextDouble()) * (1.6 + .5 * level)); double g = f.env.floor(p.x() + o.x(), p.y() + .4, p.z() + o.z()); if (!Double.isNaN(g)) { f.mote(SOFT, SHADOW, p.x() + o.x(), g + .012, p.z() + o.z()).flat().drag(1).in(.3).size(.5, .8).color(0x40100C06).life(110); f.mote(GLOW, FROST, p.x() + o.x(), g + .02, p.z() + o.z()).flat().drag(1).in(.35).size(.2, .5).color(0x34889EB0, 0x10405060).life(110); } }
        // when he is fast the eyes leave a line in the air
        if (speed > .09) { V3 e = b.look(1); for (int i = 0; i < 3; i++) f.mote(GLOW, DOT, p.x() + e.x() * .36 - vx * i / 3, p.y() + h * .9, p.z() + e.z() * .36 - vz * i / 3).size(.042f, .012f).color(0x90FF2010, 0x00600404).life(10); }
    }
    /** A wish of 1.4 is one, and with 40 percent chance two. */
    private static int times(Field f, double n) { int i = (int) n; return i + (f.rnd.nextDouble() < n - i ? 1 : 0); }

    private void reach(Field f, Wisp q, V3 p, double fl) {
        V3 goal; double t = age * .03 + q.seed * 40, r = 2.2 + .5 * level + Math.sin(t * .6) * .7;
        if (near.isEmpty() || q.who % 3 == 2) { double a = q.a + Math.sin(t * .4) * .5; goal = new V3(p.x() + Math.cos(a) * r, fl + .35 + .3 * Math.sin(t), p.z() + Math.sin(a) * r); }
        else { // it stops a hand before the face
            V3 e = near.get(q.who % near.size()), way = e.sub(p); double l = Math.hypot(way.x(), way.z()), can = Math.min(l - 1.15, 3.4 + 1.1 * level + Math.sin(t * .7) * .9), a = Math.atan2(way.z(), way.x()) + (q.who % 2 == 0 ? .3 : -.3) * Math.sin(t * .5 + 1); can = Math.max(.6, can); double close = Math.clamp(1.6 - (l - can) * .4, .15, 1); goal = new V3(p.x() + Math.cos(a) * can, fl + .2 + (e.y() - .35 - fl) * close * (.55 + .3 * Math.sin(t)), p.z() + Math.sin(a) * can);
        }
        q.x += (goal.x() - q.x) * .045; q.y += (goal.y() - q.y) * .05; q.z += (goal.z() - q.z) * .045; q.grow = Math.min(1, q.grow + .02f);
    }

    /** o: 0..1 fades in and out. */
    public void draw(Painter p, Body b, float pt, float o) {
        if (!born) return; V3 a = b.at(pt); double x = a.x(), y = a.y(), z = a.z(), h = b.height(), cam = Math.sqrt((x - p.cx) * (x - p.cx) + (z - p.cz) * (z - p.cz)); float t = age + pt;
        shadow(p, h, t, o);
        // darkness behind him: he is always seen against black
        double dx = x - p.cx, dz = z - p.cz, l = Math.max(.01, Math.hypot(dx, dz)); dx /= l; dz /= l; float pulse = 1 + .035f * (float) Math.sin(t * .07), all = (float) Math.max(.9, room), wide = Math.min(all, (float) (h * (.44 + .09 * level)) * pulse), dark = (.34f + .04f * level) * o;
        p.haze(SOFT, x + dx * .75, y + h * .56, z + dz * .75, wide, (float) h * .74f, y - .6, Colors.alpha(BLACK, dark)); p.haze(SOFT, x + dx * 1.3, y + h * .62, z + dz * 1.3, Math.min(all, wide * 1.9f), (float) h * 1.05f, y - .6, Colors.alpha(BLACK, dark * .55f));
        // a breath of cold light between him and the dark: without it a black robe would have no outline
        p.haze(SOFT, x + dx * .6, y + h * .66, z + dz * .6, Math.min(all, (float) h * (level > 1 ? .62f : .36f) * pulse), (float) h * (level > 1 ? .60f : .54f), y - .6, Colors.alpha(level > 2 ? 0xFF6A9482 : 0xFF7E90AA, (level > 1 ? .62f : .56f) * o)); p.haze(SOFT, x + dx * .55, y + h * .86, z + dz * .55, (float) h * .20f, (float) h * .24f, y - .6, Colors.alpha(level > 2 ? 0xFF7CA892 : 0xFF93A4BC, .50f * o));
        // from far away the smoke takes him in whole: there it gives way, and the cold light behind him grows, so that the tall black shape stays a shape
        float off = (float) Math.clamp((cam - 12) / 16, 0, 1); if (off > 0) p.haze(SOFT, x + dx * .5, y + h * .58, z + dz * .5, (float) h * .46f, (float) h * .74f, y - .6, Colors.alpha(level > 2 ? 0xFF86B49E : 0xFF9AACC6, .5f * off * o));
        // and a plume stands over him like smoke over a fire, so that he can be found across the whole court, by day as well
        if (off > 0) for (int i = 0; i < 16; i++) { double u = (i / 16.0 + t * .0035) % 1, q = i * 2.4 + t * .016; float w = (float) (h * (.16 + .30 * u)), c = (float) (Math.min(1, u * 6) * (1 - u) * (1 - u)); p.sprite(SOFT, SMOKE0 + i % 4, x + dx * .7 - dz * Math.sin(q) * h * .22 * u + h * .35 * u * u, y + h * (.7 + 2.5 * u), z + dz * .7 + dx * Math.sin(q) * h * .22 * u, w, (float) (q * .4), Colors.alpha(BLACK, .85f * c * off * o)); }
        int n = 9 + level * 3; for (int i = 0; i < n; i++) { double u = (i * .381966 + t * .0042) % 1, q = i * 2.4 + t * .011 * (i % 2 == 0 ? 1 : -1), side = Math.sin(q) * wide * (.62 - .34 * u) + .1 * Math.sin(t * .05 + i); float w = (float) (.30 + .30 * u); p.sprite(SOFT, SMOKE0 + i % 4, x + dx * .8 - dz * side, y + h * (.02 + 1.12 * u), z + dz * .8 + dx * side, w, w * 1.7f, (float) (.5 * Math.sin(t * .02 + i)), Colors.alpha(BLACK, .50f * (1 - .65f * off) * o * (float) Math.sin(u * Math.PI))); }
        for (int i = 0; i < wisps.length; i++) wisp(p, wisps[i], a, i, t, o, cam);
    }
    private void wisp(Painter p, Wisp q, V3 a, int n, float t, float o, double cam) {
        double fx = q.x - a.x(), fz = q.z - a.z(), l = Math.max(.1, Math.hypot(fx, fz)), nx = -fz / l, nz = fx / l, y0 = a.y() - .08; double px = 0, py = 0, pz = 0; float g = q.grow;
        for (int i = 0; i <= PARTS; i++) {
            double k = i / (double) PARTS * g, s = Math.sin(k * 5.2 - t * .06 + q.seed * 30) * .30 * k * (1.2 - k * .5), v = Math.sin(k * 7 - t * .075 + q.seed * 17) * .16 * k, rise = k * k * (3 - 2 * k); double x = a.x() + fx * (.06 + .94 * k) + nx * s, y = y0 + .12 + (q.y - y0) * rise * k + v, z = a.z() + fz * (.06 + .94 * k) + nz * s;
            if (i > 0) { double d = Math.sqrt((x - p.cx) * (x - p.cx) + (y - p.cy) * (y - p.cy) + (z - p.cz) * (z - p.cz)); float clear = (float) Math.clamp((d - .7) / 1.1, 0, 1), w0 = width(k - 1.0 / PARTS), w1 = width(k); int c = Colors.alpha(BLACK, .92f * o * clear);
                p.line(SOFT, STREAK, px, py, pz, x, y, z, w0, w1, c, i == PARTS ? Colors.alpha(BLACK, 0) : c); if (i % 2 == 0) p.sprite(SOFT, SMOKE0 + (i + n) % 4, x, y, z, w1 * 2.1f + .03f, t * .02f + i, Colors.alpha(INK, .6f * o * clear)); }
            px = x; py = y; pz = z;
        }
        // three thin fingers at the end of it
        if (near.isEmpty() || n % 3 == 2) return; double d = Math.sqrt((px - p.cx) * (px - p.cx) + (py - p.cy) * (py - p.cy) + (pz - p.cz) * (pz - p.cz)); float c0 = .85f * o * g * (float) Math.clamp((d - .7) / 1.1, 0, 1);
        for (int i = -1; i <= 1; i++) { double e = .34 + .05 * Math.sin(t * .11 + i * 2), up = .10 * i + .06 * Math.sin(t * .09 + i); p.line(SOFT, STREAK, px, py, pz, px + fx / l * e + nx * .11 * i, py + up, pz + fz / l * e + nz * .11 * i, .035f, .008f, Colors.alpha(BLACK, c0), Colors.alpha(BLACK, c0 * .6f)); }
    }
    private static float width(double k) { return (float) (.17 * (1 - k) * (1 - k * .4) + .025); }

    /** Too long, arms too long, and not quite where he is. */
    private void shadow(Painter p, double h, float t, float o) {
        double c = Math.cos(yaw), s = Math.sin(yaw), sway = Math.sin(t * .031) * .12; float a = (.62f + .08f * level) * o;
        blot(p, 0, 0, .75, .62, c, s, a); blot(p, 1.1, sway * .3, 1.1, .46, c, s, a); blot(p, 2.2, sway * .7, .9, .5, c, s, a); blot(p, 3.05, sway, .34, .2, c, s, a); blot(p, 3.55, sway * 1.15, .44, .33, c, s, a);
        for (int q = -1; q <= 1; q += 2) { double lift = .5 + .5 * Math.sin(t * .027 + q), x1 = 2.5, y1 = q * .42 + sway, x2 = 2.9 + lift * .5, y2 = q * (1.1 + .15 * lift) + sway, x3 = 3.7 + lift * .9, y3 = q * (1.25 - .25 * lift) + sway; stroke(p, x1, y1, x2, y2, .13f, .10f, c, s, a); stroke(p, x2, y2, x3, y3, .10f, .06f, c, s, a); for (int i = -1; i <= 2; i++) stroke(p, x3, y3, x3 + .62 - .06 * Math.abs(i), y3 + (i - .5) * .17 + .04 * Math.sin(t * .08 + i), .035f, .012f, c, s, a); }
    }
    private double floor(double r) { int i = Math.clamp(Math.round(r / .8), 0, floors.length - 1); return floors[i]; }
    private void blot(Painter p, double u, double v, double lu, double lv, double c, double s, float a) { double g = floor(u); if (Double.isNaN(g) || a <= 0) return; for (int i = 0; i < 2; i++) p.plane(SOFT, SHADOW, sx + c * u - s * v, g + .017 + .002 * i, sz + s * u + c * v, c * lu, 0, s * lu, -s * lv, 0, c * lv, Colors.alpha(0xFF000000, a)); }
    private void stroke(Painter p, double u0, double v0, double u1, double v1, float w0, float w1, double c, double s, float a) {
        double g = floor((u0 + u1) / 2), g1 = floor(u1); if (Double.isNaN(g) || Double.isNaN(g1)) return; double du = u1 - u0, dv = v1 - v0, l = Math.max(1e-3, Math.hypot(du, dv)), nu = -dv / l, nv = du / l; g += .021 - p.cy; float y = (float) g; int k = Colors.alpha(0xFF000000, a);
        double ax = sx + c * u0 - s * v0 - p.cx, az = sz + s * u0 + c * v0 - p.cz, bx = sx + c * u1 - s * v1 - p.cx, bz = sz + s * u1 + c * v1 - p.cz, nx = c * nu - s * nv, nz = s * nu + c * nv;
        p.quad(SOFT, STREAK, (float) (ax - nx * w0), y, (float) (az - nz * w0), (float) (bx - nx * w1), y, (float) (bz - nz * w1), (float) (bx + nx * w1), y, (float) (bz + nz * w1), (float) (ax + nx * w0), y, (float) (az + nz * w0), k, k, k, k);
    }

    /** The figure that is gone at the second look: tall, thin, not moving. o 0..1. */
    public static void figure(Painter p, V3 a, float o, float t) {
        double x = a.x(), y = a.y(), z = a.z(); int c = Colors.alpha(BLACK, o); p.sprite(SOFT, SHADOW, x, y + 1.35, z, .95f, 1.7f, 0, Colors.alpha(BLACK, .55f * o));
        for (int i = 0; i < 2; i++) { p.line(SOFT, STREAK, x, y + .02, z, x, y + 1.5, z, .42f, .27f, c, c); p.line(SOFT, STREAK, x, y + 1.2, z, x, y + 2.18, z, .30f, .24f, c, c); }
        double rx = p.rx, rz = p.rz; for (int q = -1; q <= 1; q += 2) { p.line(SOFT, STREAK, x + rx * .2 * q, y + 2.02, z + rz * .2 * q, x + rx * .36 * q, y + 1.25, z + rz * .36 * q, .10f, .08f, c, c); p.line(SOFT, STREAK, x + rx * .36 * q, y + 1.3, z + rz * .36 * q, x + rx * .33 * q, y + .62, z + rz * .33 * q, .08f, .03f, c, c); }
        p.sprite(SOFT, DOT, x, y + 2.42, z, .15f, .22f, 0, Colors.alpha(0xFF9A9290, o * .75f)); p.sprite(SOFT, SHADOW, x, y + 2.43, z, .13f, .08f, 0, Colors.alpha(BLACK, o)); for (int q = -1; q <= 1; q += 2) p.sprite(GLOW, DOT, x + rx * .055 * q, y + 2.44, z + rz * .055 * q, .022f, 0, Colors.alpha(0xFFFF2412, o * (.75f + .25f * (float) Math.sin(t * .2))));
    }
}
