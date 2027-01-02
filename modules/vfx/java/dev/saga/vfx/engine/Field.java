package dev.saga.vfx.engine;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** All running effects of one client. Ticked 20 times a second, drawn every frame. */
public final class Field {
    /** What effects ask the world. */
    public interface Env {
        /** Top of the ground within 6 blocks below, or NaN. */
        double floor(double x, double y, double z);
        /** 0 to 1. */
        float light(double x, double y, double z);
        /** The living body nearest to this place, within r blocks, or null. Asked once per burst. */
        default Body body(V3 at, double r) { return null; }
        /** Colour of the block at this place or just below it, for stones and dust that come out of it; 0 if there is none. */
        default int matter(double x, double y, double z) { return 0; }
        /** A light that shines on the surroundings for some ticks; level 1 to 15. */
        default void shine(V3 at, int level, int ticks) {}
        /** Free space to the left and right of this place as the eye sees it, at most r: a soft patch of light or dark that is wider would be cut off by the wall in a straight line. */
        default double room(V3 at, V3 eye, double r) { return r; }
        /** True if that block burns like a cobweb. */
        default boolean web(V3 at) { return false; }
        /** The way a door at this place faces, or null. */
        default V3 door(V3 at) { return null; }
        /** Lets what this body holds fly along the path (or a wand, if that is not known). False: the caller draws it. */
        default boolean disarm(Body b, V3 from, V3 to, int ticks) { return false; }
        /** Eyes of the players within r blocks, the nearest first, at most eight. */
        default List<V3> people(V3 at, double r) { return List.of(); }
    }
    public interface Drawer { void draw(Painter p, float t, float k); }
    /** Runs once a tick; false ends the effect early. */
    public interface Ticker { boolean tick(int age); }
    private static final class Show { int age, life, delay, rim; Drawer draw; Ticker tick; }

    public static final int MAX_MOTES = 2600, MAX_SHOWS = 400;
    public Env env = new Env() { public double floor(double x, double y, double z) { return Double.NaN; } public float light(double x, double y, double z) { return 1; } };
    public final Random rnd = new Random();
    /** Particle setting, 0.25 to 1. */
    public float amount = 1;
    /** Flash setting, 0 to 1: bright flashes over the whole view. */
    public float flash = 1;
    private Mote[] motes = new Mote[MAX_MOTES]; private int count;
    private final List<Show> shows = new ArrayList<>();
    private float light = 1;
    /** Where the camera was in the last frame. */
    public V3 eye = new V3(0, 0, 0);
    private final V3[] flewAt = new V3[16], flewTo = new V3[16]; private final int[] flewWhen = new int[16]; private int flew, clock = 1000;
    /** Trails report where spells are, so that an impact knows from which side it came. */
    public void fly(V3 at, V3 dir) { if (dir.len() < .02) return; flewAt[flew & 15] = at; flewTo[flew & 15] = dir.norm(); flewWhen[flew++ & 15] = clock; }
    /** Direction of the spell that arrived here within the last half second, or null. */
    V3 cameFrom(V3 at) { V3 r = null; double near = 2.6; for (int i = 0; i < 16; i++) if (flewAt[i] != null && clock - flewWhen[i] < 8) { double d = flewAt[i].sub(at).len(); if (d < near) { near = d; r = flewTo[i]; } } return r; }

    public int motes() { return count; }
    public int shows() { return shows.size(); }
    public boolean idle() { return count == 0 && shows.isEmpty(); }
    public void clear() { count = 0; shows.clear(); }

    /** Number of motes for a wish of n under the particle setting, less when many are alive already. At least 1. */
    public int n(double n) { return Math.max(1, (int) Math.round(n * amount * (count > MAX_MOTES * .6 ? .4 : 1))); }
    private final Mote spare = new Mote();
    public Mote mote(int layer, int sprite, double x, double y, double z) {
        if (count >= MAX_MOTES) return spare.reset(layer, sprite, x, y, z, 0);
        if (motes[count] == null) motes[count] = new Mote(); Mote m = motes[count++].reset(layer, sprite, x, y, z, rnd.nextFloat()); m.rim = rim; return m;
    }
    public Mote mote(int layer, int sprite, V3 p) { return mote(layer, sprite, p.x(), p.y(), p.z()); }
    /** Edge colour of the spell that is being started; its parts keep it, for the shade under light in bright places. */
    public int rim;
    public void show(int life, Drawer d) { show(0, life, null, d); }
    public void show(int delay, int life, Ticker t, Drawer d) { if (shows.size() >= MAX_SHOWS) return; Show s = new Show(); s.delay = delay; s.life = Math.max(1, life); s.tick = t; s.draw = d; s.rim = rim; shows.add(s); }

    public double range(double a, double b) { return a + rnd.nextDouble() * (b - a); }
    /** Random direction, evenly over the sphere. */
    public V3 dir() { double y = range(-1, 1), t = range(0, Math.PI * 2), r = Math.sqrt(1 - y * y); return new V3(Math.cos(t) * r, y, Math.sin(t) * r); }
    public static V3 circle(double t, double r) { return new V3(Math.cos(t) * r, 0, Math.sin(t) * r); }

    public void tick() {
        clock++;
        int w = 0;
        for (int i = 0; i < count; i++) { Mote m = motes[i]; if (m.tick()) { if (w != i) { motes[i] = motes[w]; motes[w] = m; } w++; } }
        count = w;
        for (int i = shows.size() - 1; i >= 0; i--) {
            Show s = shows.get(i); if (s.delay > 0) { s.delay--; continue; }
            if (++s.age >= s.life || s.tick != null && !s.tick.tick(s.age)) { shows.set(i, shows.get(shows.size() - 1)); shows.remove(shows.size() - 1); }
        }
    }
    public void draw(Painter p, float pt) {
        light = env.light(p.cx, p.cy, p.cz); p.light = light; eye = new V3(p.cx, p.cy, p.cz);
        for (int i = 0; i < count; i++) { p.rim = motes[i].rim; motes[i].draw(p, pt, light); }
        for (int i = 0; i < shows.size(); i++) { Show s = shows.get(i); if (s.delay == 0) { p.rim = s.rim; s.draw.draw(p, s.age + pt, Math.min(1, (s.age + pt) / s.life)); } } p.rim = 0;
    }

    /** Jagged line that jumps to a new shape every 2 ticks. */
    public static void bolt(Painter p, V3 a, V3 b, double rough, float w, Colors c, float alpha, float t, int seed) {
        int parts = 8; V3 d = b.sub(a), s = d.norm().side(), u = d.norm().cross(s); double l = d.len() * rough; Random r = new Random(seed * 7919L + (int) (t / 2)); V3 q = a;
        for (int i = 1; i <= parts; i++) {
            double f = i / (double) parts, m = i == parts ? 0 : l * Math.sin(f * Math.PI); V3 n = a.add(d.mul(f)).add(s.mul((r.nextDouble() - .5) * m)).add(u.mul((r.nextDouble() - .5) * m));
            float e0 = Math.min(1, (i - 1) / 3f), e1 = Math.min(1, i / 3f); p.beam(q.x(), q.y(), q.z(), n.x(), n.y(), n.z(), w * (.3f + .7f * e0), w * (.3f + .7f * e1), c, alpha * e0, alpha * e1); q = n;
        }
    }
}
