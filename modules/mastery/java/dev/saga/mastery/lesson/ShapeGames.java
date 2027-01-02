package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Transfiguration: look, remember, turn. attack = next form, sneak and attack = form before, use = look again. */
final class ShapeGames {
    private ShapeGames() {}
    static final String[] FORM = {"goblet", "bird", "stone", "flame"};

    /** A stand of cells w x h. */
    static class Stand {
        final Game g; final int w, h; final int[] now, want; final List<V> at = new ArrayList<>(); final List<Prop> cells = new ArrayList<>(); final boolean[] sealed;
        Stand(Game g, V centre, V right, int w, int h, double gap) { this.g = g; this.w = w; this.h = h; now = new int[w * h]; want = new int[w * h]; sealed = new boolean[w * h]; for (int i = 0; i < w * h; i++) { at.add(centre.add(right.mul((i % w - (w - 1) / 2.0) * gap)).add(0, ((h - 1) / 2.0 - i / w) * gap, 0)); cells.add(g.prop("item:" + FORM[0], at.get(i))); } }
        /** want differs from now in n cells. */
        void shuffle(int n) { List<Integer> l = new ArrayList<>(); for (int i = 0; i < now.length; i++) l.add(i); Collections.shuffle(l, g.a.rng()); int base = g.rnd(4); Arrays.fill(now, base); Arrays.fill(want, base); for (int i = 0; i < Math.min(n, now.length); i++) want[l.get(i)] = (base + 1 + g.rnd(3)) % 4; }
        void show(int[] what) { for (int i = 0; i < what.length; i++) cells.get(i).look("item:" + FORM[what[i]]); }
        void turn(double yaw) { for (Prop p : cells) p.yaw(yaw); }
        boolean same() { return Arrays.equals(now, want); }
    }

    static final class Pattern extends Game implements Machine.RealSpells {
        /** Ticks from the fall of the cloth until it is pulled away; behind it the niches change unseen. */
        static final int CLOTH = 14; Prop drape;
        Stand s; int lookUntil, until, wait, drift; boolean mirror; final Map<Pupil, int[]> seal = new HashMap<>(); int knock = -1, knocks; int[] goal;
        void begin() {
            V mid = at(0, 1.88, 5); Prop rack = prop("item:rack", mid.add(f.mul(0.12))); rack.scale(1.25); rack.yaw(f.yaw() + 180); drape = prop("item:drape", mid.add(f.mul(0.12))); drape.scale(1.25); drape.yaw(f.yaw() + 180); s = new Stand(this, mid, side, 3, 3, 1.15); for (Prop p : s.cells) p.scale(0.75); s.turn(f.yaw() + 180); mirror = r.b("mirror"); s.shuffle(r.i("cells", 4)); goal = s.want.clone();
            if (mirror) for (int i = 0; i < 9; i++) s.want[i] = goal[i / 3 * 3 + 2 - i % 3];
            // A mirrored picture may by chance need no work.
            if (Arrays.equals(s.want, s.now)) s.now[4] = (s.now[4] + 1) % 4;
            knocks = r.i("knocks", 0); reveal(false);
        }
        private void reveal(boolean again) { lookUntil = t + (int) (r.i("look", 6) * 20 * ease()); if (drape.state() == 1) drape.state(2); s.show(goal); if (two()) for (int i = 0; i < 9; i++) { int k = i % 3; s.cells.get(i).state(2); } if (again) a.sound("mastery.cloth", at(0, 2, 5), 0.8, 1); }
        private boolean mine(Pupil p, int i) { return !two() || (i % 3 == 1 ? true : (i % 3 == 0) == (p == owner(0))); }
        void tick() {
            if (wait > 0) wait--;
            if (t < lookUntil) return;
            if (t == lookUntil) { drape.state(1); a.sound("mastery.cloth", at(0, 2, 5), 0.8, 1); }
            if (t == lookUntil + 7) { for (Prop p : s.cells) p.state(3); s.show(s.now); }
            if (t == lookUntil + CLOTH) { drape.state(2); for (int i = 0; i < 9; i++) s.cells.get(i).state(s.sealed[i] ? 1 : 0); until = t + (int) (r.i("seconds", 40) * 20 * ease()); drift = t + 120; say(mirror ? "pattern.mirror" : "pattern.go"); }
            if (t <= lookUntil + CLOTH) return;
            quiet(); if (m.game() != this) return;
            if (r.b("clay")) clay();
            if (s.same()) { a.burst("cube_turn", at(0, 2, 5), color(), 1.5); pass(); return; }
            if (t > until) { miss(at(0, 2.2, 5), "slow"); if (m.game() == this) reveal(true); }
        }
        private void clay() {
            for (Pupil p : pupils) { int i = aimed(p, s.at, 6, 12); int[] k = seal.computeIfAbsent(p, x -> new int[]{-1, 0}); if (i >= 0 && i == k[0] && !s.sealed[i] && s.now[i] == s.want[i]) { if (++k[1] >= 20) { s.sealed[i] = true; s.cells.get(i).state(1); good(s.at.get(i), color()); k[1] = 0; } } else { k[0] = i; k[1] = 0; } }
            if (t >= drift) { drift = t + (int) (120 * ease()); List<Integer> l = new ArrayList<>(); for (int i = 0; i < 9; i++) if (!s.sealed[i]) l.add(i); if (!l.isEmpty()) { int i = l.get(rnd(l.size())); s.now[i] = (s.now[i] + 1) % 4; s.show(s.now); a.burst("cube_turn", s.at.get(i), 0xFF9A9A92, 0.6); a.sound("mastery.turn", s.at.get(i), 0.6, 0.7); } }
        }
        /** Umbridge at the door: no wand until she has gone. */
        private void quiet() {
            if (knocks > 0 && knock < 0 && (t - lookUntil) % 240 == 100) { knock = 110; knocks--; a.sound("mastery.knock", at(0, 1.5, -6), 1.2, 1); say("pattern.knock"); drape.state(1); }
            if (knock > 0) { knock--; until++; drift++; if (knock == 0) { knock = -1; drape.state(2); say("pattern.gone"); } }
        }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (knock > 0) { if (knock < 95) { knock = Math.max(knock, 60); miss(at(0, 2, 5), "knock"); } return true; }
            if (t <= lookUntil + CLOTH || wait > 0) return true;
            if (in == Input.SPELL) { miss(at(0, 2.2, 5), "peek"); if (m.game() == this) reveal(true); return true; }
            int i = aimed(p, s.at, 8, 12); if (i < 0 || in == Input.WARD) return true;
            if (!mine(p, i)) { p.say("pattern.half"); return true; }
            if (s.sealed[i]) return true;
            s.now[i] = Math.floorMod(s.now[i] + (sneak ? -1 : 1), 4); s.cells.get(i).look("item:" + FORM[s.now[i]]); wait = 2; a.beam(p.eye().add(0, -0.3, 0), s.at.get(i), color(), 4); a.sound("mastery.turn", s.at.get(i), 0.7, 0.9 + s.now[i] * 0.1); return true;
        }
        double progress() { int n = 0; for (int i = 0; i < 9; i++) if (s.now[i] == s.want[i]) n++; return n / 9.0; }
    }

    /** Mend the Gallery: five broken things, each with a small portrait that remembers. */
    static final class Gallery extends Game implements Machine.Timed {
        final List<Stand> stands = new ArrayList<>(); final List<V> at = new ArrayList<>(); final Set<Integer> done = new HashSet<>(); double seconds; int wait;
        void begin() {
            List<V> path = a.path(r.s("path", "exam.gallery")); seconds = Math.max(r.d("limit", 120), wayTime(pupils.get(0).pos(), path, 2.6) + 12 * path.size());
            for (int i = 0; i < path.size(); i++) {
                V v = path.get(i), d = path.get(Math.min(i + 1, path.size() - 1)).sub(path.get(Math.max(0, i - 1))).flat().norm(); if (d.len() < .5) d = side; at.add(v);
                double yaw = d.right().yaw() + 180; Prop shelf = prop("item:plinth", v.add(0, 0.1, 0)); shelf.yaw(yaw); Prop frame = prop("item:frame", v.add(0, 2.4, 0).add(d.right().mul(0.2))); frame.yaw(yaw); Stand s = new Stand(this, v.add(0, 1.1, 0), d, 3, 1, 0.9); s.turn(yaw); s.shuffle(3); s.show(s.now); Stand p = new Stand(this, v.add(0, 2.4, 0), d, 3, 1, 0.6); p.turn(yaw); p.show(s.want); for (Prop c : p.cells) { c.scale(0.55); c.state(2); } stands.add(s);
            }
        }
        public double seconds() { return seconds; }
        void tick() { if (wait > 0) wait--; for (int i = 0; i < stands.size(); i++) if (!done.contains(i)) { if (stands.get(i).same()) { done.add(i); good(at.get(i).add(0, 1.2, 0), color()); for (Prop c : stands.get(i).cells) c.state(1); } else if (t % 40 == 0) a.burst("dust", at.get(i).add(0, 1, 0), 0xFF9A9A92, 0.5); } if (done.size() == stands.size()) pass(); }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (wait > 0 || in != Input.BOLT) return true;
            for (int k = 0; k < stands.size(); k++) if (!done.contains(k)) { Stand s = stands.get(k); int i = aimed(p, s.at, 9, 8); if (i >= 0) { s.now[i] = Math.floorMod(s.now[i] + (sneak ? -1 : 1), 4); s.cells.get(i).look("item:" + FORM[s.now[i]]); wait = 2; a.beam(p.eye().add(0, -0.3, 0), s.at.get(i), color(), 4); a.sound("mastery.turn", s.at.get(i), 0.7, 1); break; } }
            return true;
        }
        double progress() { return done.size() / (double) stands.size(); }
    }
}
