package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Flying uses the game's own brooms and animals; these classes only place rings and watch. */
final class FlyGames {
    private FlyGames() {}
    static final double SLOW = 9;     // blocks per second of the lent broom

    abstract static class Flight extends Game {
        private final Map<Pupil, Integer> walk = new HashMap<>();
        /** Whoever falls off is seated again after two seconds. */
        void saddle() { for (Pupil p : pupils) if (p.mounted()) walk.put(p, 0); else if (walk.merge(p, 1, Integer::sum) >= (t < 5 ? 1 : 40)) { p.mount(r.s("mount", "broom"), null); walk.put(p, 0); } }
        boolean input(Pupil p, Input in, boolean sneak) { return true; }
        /** Did p fly through the ring at g facing n? */
        boolean through(Pupil p, V g, V n, double radius) {
            V c = p.pos().add(0, 0.6, 0), b = was(p).add(0, 0.6, 0); if (c.dist(g) < 1.6) return true;
            double x = b.sub(g).dot(n), y = c.sub(g).dot(n); if (x * y > 0 || Math.abs(x - y) < 1e-6 || b.dist(c) > 20) return false;
            return b.lerp(c, x / (x - y)).dist(g) <= radius;
        }
    }

    /** Hover in a cube, then land on the carpet. */
    static final class Hover extends Flight {
        V cube, carpet; final Map<Pupil, Integer> n = new HashMap<>(); final Set<Pupil> hovered = new HashSet<>(), down = new HashSet<>(); Prop box;
        void begin() { cube = at(0, 5, 6); carpet = at(0, 0, 14); box = prop("ring", cube, color()); box.yaw(f.yaw()); box.state(1); Prop c = prop("mark", carpet.add(0, 0.05, 0), color()); c.scale(2.4); }
        void tick() {
            for (Pupil p : pupils) if (!hovered.contains(p)) {
                if (!p.mounted() && t % 40 == 2) p.mount("broom", null);
                int k = p.pos().dist(cube) < 3.2 * ease() ? n.merge(p, 1, Integer::sum) : 0; if (k == 0) n.put(p, 0); if (k > 0 && k % 20 == 0) a.sound("mastery.note", cube, 0.8, 0.8 + k * 0.004);
                if (k >= 100) { hovered.add(p); good(cube, color()); p.say("hover.land"); box.state(2); }
            } else if (p.landed() && p.pos().flatDist(carpet) < 3.5 && down.add(p)) good(carpet.add(0, 1, 0), color());
            if (down.size() >= pupils.size()) pass();
        }
        boolean input(Pupil p, Input in, boolean sneak) { return true; }
        double progress() { int k = 0; for (Pupil p : pupils) k += n.getOrDefault(p, 0); return k / (100.0 * pupils.size()); }
    }

    /** Rings or gates along a path: laps, time, bludgers, a ghost to beat, or somebody to lead. */
    static final class Course extends Flight implements Machine.Timed {
        List<V> gates = new ArrayList<>(), dirs = new ArrayList<>(); final Map<Pupil, Integer> at = new HashMap<>(); final Map<Pupil, List<Prop>> rings = new HashMap<>(); double seconds, par; 
        final List<Prop> balls = new ArrayList<>(); final List<Integer> calm = new ArrayList<>(); Prop ghost, friend; V start; double ghostWay, ghostSpeed; int friendAt, lost;
        void begin() {
            List<V> path = a.path(r.s("path", "path.flying.rings")); int n = Math.min(r.i("gates", path.size()), path.size());
            for (int lap = 0; lap < r.i("laps", 1); lap++) for (int i = 0; i < n; i++) gates.add(path.get(i));
            V from = start = pupils.get(0).pos(); for (int i = 0; i < gates.size(); i++) { V p = i == 0 ? from : gates.get(i - 1), q = i + 1 < gates.size() ? gates.get(i + 1) : gates.get(i); V d = q.sub(p).norm(); dirs.add(d.len() < .5 ? f : d); }
            par = wayTime(from, gates, SLOW); double limit = r.d("limit", 0); seconds = limit <= 0 ? 0 : Math.max(limit, par * r.d("slack", 1.6) + 10);
            for (Pupil p : pupils) { List<Prop> l = new ArrayList<>(); for (int k = 0; k < 3; k++) { Prop x = prop("ring", gates.get(Math.min(k, gates.size() - 1)), color()); if (two()) x.only(p); x.scale(3); l.add(x); } rings.put(p, l); at.put(p, 0); mark(p); }
            for (int i = 0; i < r.i("bludgers", 0); i++) { balls.add(prop("item:bludger", gates.get(Math.min(3 + i * 3, gates.size() - 1)).add(0, 4, 0))); balls.get(i).scale(1.2); calm.add(60); }
            if (r.d("ghost", 0) > 0) { ghost = prop("rider:hooch", from, 0xFFBFD8FF); double len = par * SLOW; ghostSpeed = len / (Math.max(par * r.d("ghost", 1) + 4, 10) * 20); ghostSpeed /= ease(); }
            if (r.b("friend")) friend = prop("rider:ottilie", from.add(2, 1, 0));
        }
        public double seconds() { return seconds; }
        private void mark(Pupil p) { int i = at.get(p); for (int k = 0; k < 3; k++) { Prop x = rings.get(p).get(k); int g = i + k; if (g >= gates.size()) { x.scale(0.01); x.state(3); continue; } x.pos(gates.get(g)); x.yaw(dirs.get(g).yaw()); x.state(k == 0 ? 1 : 0); x.scale(k == 0 ? 3 : 2.4); } }
        void tick() {
            saddle(); boolean all = true;
            for (Pupil p : pupils) {
                int i = at.getOrDefault(p, 0);
                if (i < gates.size() && through(p, gates.get(i), dirs.get(i), 3.3 * ease())) { a.burst("shockring", gates.get(i), color(), 1.2); a.sound("mastery.ring", p.pos(), 0.9, 0.9 + (i % 8) * 0.06); at.put(p, ++i); mark(p); }
                if (i < gates.size()) all = false;
            }
            bludgers(); if (m.game() != this) return;
            if (friend != null) { lead(); all &= friendAt >= gates.size(); }
            if (ghost != null) { ghostWay += ghostSpeed; V g = along(ghostWay); if (g == null) { if (!all) { fail("ghost"); return; } } else { ghost.yaw(g.sub(ghost.pos()).yaw()); ghost.pos(g); } }
            if (all) { if (r.b("medals")) { double used = t / 20.0 / Math.max(1, par * r.i("medal", 1) + 5); m.grade(used < 1.35 ? 0 : used < 1.9 ? 2 : 5); } pass(); }
        }
        private V along(double way) { V p = null; double w = way; V from = start; for (V g : gates) { double d = from.dist(g); if (w <= d) { p = from.lerp(g, d < .01 ? 1 : w / d); break; } w -= d; from = g; } return p; }
        private void bludgers() {
            for (int i = 0; i < balls.size(); i++) {
                Prop b = balls.get(i); Pupil p = owner(i); V to = p.pos().add(0, 0.8, 0); double speed = moved(p) * 20;
                if (calm.get(i) > 0) { calm.set(i, calm.get(i) - 1); b.state(0); b.pos(b.pos().add(Math.sin(t * 0.2) * 0.1, 0.06 * Math.cos(t * 0.1), Math.cos(t * 0.17) * 0.1)); if (calm.get(i) == 1) a.sound("mastery.whoosh", b.pos(), 1, 0.6); continue; }
                b.state(1); if (speed > SLOW * 1.25) { calm.set(i, 60); a.burst("mist_ring", b.pos(), 0xFF8A8A92, 0.8); continue; }
                // It aims at where you were: a turn or a change of height leaves it behind.
                b.pos(b.pos().towards(to.sub(p.pos().sub(was(p)).mul(6)), 0.42));
                if (b.pos().dist(to) < 1.1) { calm.set(i, 140); a.burst("impact", b.pos(), 0xFF606068, 1); a.sound("mastery.bludger", b.pos(), 1, 1); b.pos(b.pos().add(0, 6, 0)); miss(to, "bludger"); if (m.game() != this) return; }
            }
        }
        private void lead() {
            Pupil p = owner(0); if (friendAt >= gates.size()) return; double d = friend.pos().dist(p.pos());
            if (d > 26 + friend.pos().dist(gates.get(friendAt))) { if (lost++ == 60) { miss(friend.pos(), "wait"); if (m.game() != this) return; } if (lost > 200) lost = 0; friend.state(1); return; }
            lost = 0; friend.state(0); if (friendAt < at.getOrDefault(p, 0)) { V g = gates.get(friendAt), n = friend.pos().towards(g, 0.4); friend.yaw(n.sub(friend.pos()).yaw()); friend.pos(n); if (n.dist(g) < 0.5) friendAt++; }
            else if (d > 7) { V n = friend.pos().towards(p.pos().add(0, 0.5, 0), 0.36); friend.yaw(n.sub(friend.pos()).yaw()); friend.pos(n); }
        }
        double progress() { double b = 0; for (Pupil p : pupils) b = Math.max(b, at.getOrDefault(p, 0)); return b / gates.size(); }
    }

    /** The Golden Dive: stay close to it for a moment; do not brush the grass below the ribbon. */
    static final class Snitch extends Flight {
        Prop ball; V mid; double k; int caught; final Map<Pupil, Integer> near = new HashMap<>(), low = new HashMap<>();
        void begin() { mid = at(0, 15, 0); k = a.rng().nextDouble() * 6; ball = prop("item:snitch", way(k)); ball.scale(0.8); Prop x = prop("mark", at(0, 3, 0), 0xFFD04030); x.scale(9); }
        private V way(double k) { double dive = Math.sin(k * 0.9); return mid.add(side.mul(Math.sin(k) * 20)).add(f.mul(Math.sin(k * 1.31 + 1) * 24)).add(0, dive * 9, 0); }
        void tick() {
            saddle(); double nearest = 99; for (Pupil p : pupils) nearest = Math.min(nearest, p.pos().dist(ball.pos()));
            k += nearest < 6 ? 0.0115 / ease() : 0.008; ball.pos(way(k)); if (t % 6 == 0) a.burst("sparkle", ball.pos(), 0xFFFFD24A, 0.4);
            for (Pupil p : pupils) {
                if (p.pos().y() < o.y() + 2.4 && t > 160) { if (low.merge(p, 1, Integer::sum) == 30) { miss(p.pos(), "grass"); if (m.game() != this) return; } if (low.get(p) > 160) low.put(p, 0); } else low.put(p, 0);
                double reach = 2.6 * ease() + Math.min(2.5, t / 1200.0); int n = p.pos().add(0, 0.8, 0).dist(ball.pos()) < reach ? near.merge(p, 1, Integer::sum) : 0;
                if (n == 1) a.sound("mastery.wings", ball.pos(), 1, 1);
                if (n >= 12) { near.put(p, 0); caught++; good(ball.pos(), 0xFFFFD24A); a.burst("sparkle", ball.pos(), 0xFFFFD24A, 2); k += 2.4; if (caught >= r.i("catches", 1)) { pass(); return; } p.say("snitch.again"); }
            }
        }
        double progress() { return caught / (double) r.i("catches", 1); }
    }

    /** Storm Post: put each letter down within three blocks of its mark. */
    static final class Post extends Flight implements Machine.Timed {
        final List<V> to = new ArrayList<>(); int i; double seconds; Prop mark, letter;
        void begin() { for (String s : r.list("targets")) to.add(a.path(s).get(0)); seconds = Math.max(r.d("limit", 90), wayTime(pupils.get(0).pos(), to, SLOW) * 1.7 + 14 * to.size()); show(); }
        public double seconds() { return seconds; }
        private void show() { drop(mark); drop(letter); mark = prop("beacon", to.get(i).add(0, 0.05, 0), color()); mark.scale(3); letter = prop("item:letter", to.get(i).add(0, 2.4, 0)); say("post." + (i + 1)); }
        void tick() {
            saddle(); if (t % 50 == 0) for (Pupil p : pupils) { a.sound("mastery.wind", p.pos(), 1, 0.9); a.burst("dust", p.pos().add(side.mul(3)), 0xFF9AA6B4, 1); }
            for (Pupil p : pupils) if (p.pos().flatDist(to.get(i)) < 3 * ease() && Math.abs(p.pos().y() - to.get(i).y()) < 3 && p.landed()) { good(to.get(i).add(0, 1, 0), color()); if (++i >= to.size()) pass(); else show(); return; }
        }
        double progress() { return i / (double) to.size(); }
    }
}
