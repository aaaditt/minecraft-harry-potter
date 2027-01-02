package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** One round of play. The Machine creates it, ticks it and clears it away. */
abstract class Game {
    Machine m; Arena a; Def.Round r; List<Pupil> pupils; int t;
    /** Floor point, forward and right of the room. */
    V o, f, side;
    final List<Prop> props = new ArrayList<>();
    private final Map<Pupil, V> last = new HashMap<>(), before = new HashMap<>();

    final void start(Machine m, Def.Round r) {
        this.m = m; a = m.arena; this.r = r; pupils = m.pupils; o = m.floor; f = m.forward; side = f.right();
        if (!r.s("here", "").isEmpty()) o = a.path(r.s("here", "")).get(0);
        remember(); remember();
        begin();
    }
    abstract void begin();
    abstract void tick();
    /** True if the game used the input. */
    boolean input(Pupil p, Input in, boolean sneak) { return false; }
    void happened(Pupil p, String what) {}
    /** Is the class waiting for just this spell from him, as he stands and looks? */
    boolean wants(Pupil p, String spell) { return false; }
    /** A pupil joined between ticks or left; the game goes on for the others. */
    void left(Pupil p) {}
    /** 0 to 1 for the bar, negative if the round has none of its own. */
    double progress() { return -1; }

    final void step() { t++; for (Pupil p : pupils) before.put(p, last.getOrDefault(p, p.pos())); for (Pupil p : pupils) last.put(p, p.pos()); tick(); }
    final void remember() { for (Pupil p : pupils) { before.put(p, p.pos()); last.put(p, p.pos()); } }
    final V was(Pupil p) { return before.getOrDefault(p, p.pos()); }
    /** Horizontal blocks moved in this tick. */
    final double moved(Pupil p) { return was(p).flatDist(p.pos()); }
    final void warp(Pupil p, V to, double yaw) { p.warp(to, yaw); before.put(p, to); last.put(p, to); }
    private boolean dead;
    final void clear() { dead = true; props.forEach(Prop::remove); props.clear(); }

    final V at(double right, double up, double fwd) { return o.add(side.mul(right)).add(f.mul(fwd)).add(0, up, 0); }
    final Prop prop(String kind, V at) { Prop p = a.spawn(kind, at); if (dead) p.remove(); else props.add(p); return p; }
    final Prop prop(String kind, V at, int color) { Prop p = prop(kind, at); p.color(color); return p; }
    final void drop(Prop p) { if (p != null) { p.remove(); props.remove(p); } }
    final boolean aim(Pupil p, V at, double deg) { return V.angle(p.look(), at.sub(p.eye())) <= deg; }
    /** The best aimed target within reach, -1 if none. */
    final int aimed(Pupil p, List<V> at, double deg, double range) {
        int best = -1; double angle = deg;
        for (int i = 0; i < at.size(); i++) if (at.get(i) != null && p.eye().dist(at.get(i)) <= range) { double x = V.angle(p.look(), at.get(i).sub(p.eye())); if (x <= angle) { angle = x; best = i; } }
        return best;
    }
    /** Where the look meets the floor at height y, at most max away. */
    final V floorHit(Pupil p, double y, double max) {
        V e = p.eye(), d = p.look(); double k = d.y() < -0.02 ? (y - e.y()) / d.y() : 1e9;
        V flat = d.flat().norm(); if (k * d.flat().len() > max) return e.flat().add(flat.mul(max)).add(0, y, 0);
        V h = e.add(d.mul(k)); return new V(h.x(), y, h.z());
    }
    final double ease() { return m.ease(); }
    final int rnd(int n) { return a.rng().nextInt(n); }
    final Pupil owner(int i) { return pupils.get(Math.floorMod(i, pupils.size())); }
    final Pupil other(Pupil p) { for (Pupil q : pupils) if (q != p) return q; return p; }
    final boolean two() { return pupils.size() > 1; }
    final void say(String key, Object... args) { for (Pupil p : pupils) p.say(key, args); }
    final void good(V at, int color) { a.burst("sparkle", at, color, 0.7); a.sound("mastery.good", at, 0.7, 1 + a.rng().nextDouble() * 0.2); }
    /** One mistake, shown at a place and named in one line. In an exam with lives the last one ends it. */
    final void miss(V at, String why) { a.burst("mist_ring", at, 0xFF8A8A92, 0.7); a.sound("mastery.miss", at, 0.7, 0.9); m.mistake("miss." + why); }
    final void pass() { m.passRound(); }
    final void fail(String why) { m.failRound("fail." + why); }
    /** Seconds needed for a way at a speed in blocks per second, so that no map can make a time limit impossible. */
    final double wayTime(V from, List<V> way, double speed) { double d = 0; V c = from; for (V v : way) { d += c.dist(v); c = v; } return d / speed; }
    final int color() { return m.color; }
}
