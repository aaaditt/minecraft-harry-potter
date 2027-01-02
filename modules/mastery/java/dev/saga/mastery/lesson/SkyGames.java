package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Astronomy: quiet logic. The stars and the orrery are ours, so the weather does not matter. */
final class SkyGames {
    private SkyGames() {}

    /**
     * Rings of eight places. Turning a ring also turns the next one inwards. One orrery: outer, middle, inner.
     * Two orreries share the outer ring: 0 shared, 1 and 2 left, 3 and 4 right.
     */
    static final class Orrery extends Game {
        final int sets, n; int[] pos, goal; int turns, best, paid, wait; Prop machine; final List<Prop> marks = new ArrayList<>(), knobs = new ArrayList<>(); final List<V> knobAt = new ArrayList<>(); int solvedAt = -1;
        Orrery(int sets) { this.sets = sets; n = sets == 1 ? 3 : 5; }
        /** Which rings move when ring k is turned. */
        static int[] moves(int k, int n) { return n == 3 ? (k == 0 ? new int[]{0, 1} : k == 1 ? new int[]{1, 2} : new int[]{2}) : k == 0 ? new int[]{0, 1, 3} : k == 1 ? new int[]{1, 2} : k == 3 ? new int[]{3, 4} : new int[]{k}; }
        static int[] turn(int[] p, int k, int d) { int[] q = p.clone(); for (int i : moves(k, p.length)) q[i] = Math.floorMod(q[i] + d, 8); return q; }
        /** Fewest turns from a to b. Turns commute, so the rings can be solved from the outside in. */
        static int least(int[] a, int[] b) { int[] p = a.clone(); int sum = 0; for (int k : p.length == 3 ? new int[]{0, 1, 2} : new int[]{0, 1, 2, 3, 4}) { int d = Math.floorMod(b[k] - p[k], 8); if (d > 4) d -= 8; p = turn(p, k, d); sum += Math.abs(d); } return sum; }
        void begin() {
            pos = new int[n]; for (int i = 0; i < n; i++) pos[i] = rnd(8); goal = pos.clone(); int want = r.i("turns", 3);
            do { goal = pos.clone(); for (int i = 0; i < want; i++) goal = turn(goal, rnd(n), rnd(2) == 0 ? 1 : -1); } while (least(pos, goal) != want);
            best = want; for (Pupil p : pupils) if (p.pos().dist(at(0, 0, -0.5)) > 3) warp(p, at(two() ? pupils.indexOf(p) * 2 - 1 : 0, 0, -0.5), f.yaw());
            machine = prop("item:orrery", centre()); machine.yaw(f.yaw() + 180); machine.state(places());
            for (int i = 0; i < n; i++) {
                V k = at((i - (n - 1) / 2.0) * 1.5, 1.2, 2.2); knobAt.add(k); Prop h = prop("item:dial", k, ringColor(i)); h.label("orrery.ring" + n + i); h.scale(0.85); h.yaw(f.yaw() + 180); h.state(8 + pos[i]); knobs.add(h);
                Prop g = prop("goal", place(i, goal[i]), ringColor(i)); g.scale(0.7); marks.add(g);
                if (two()) { g.only(owner(m.round())); }
            }
            if (two()) { owner(m.round()).say("orrery.eyes"); other(owner(m.round())).say("orrery.hands"); }
        }
        static int ringColor(int i) { return new int[]{0xFFF2C14E, 0xFF6FA8FF, 0xFFE07A9A, 0xFF6FA8FF, 0xFFE07A9A}[i]; }
        private V centre() { return at(0, n == 5 ? 6.2 : 4.3, 6.8); }
        /** How many rings and where each stands, in one number for the machine: see Draw.orrery. */
        private int places() { int s = n; for (int i = 0; i < n; i++) s |= pos[i] << 3 + i * 3; return s; }
        /** Rings lean towards the pupil like a clock face; lying flat at eye level nobody could tell front from back. */
        V place(int ring, int at) {
            double k = Math.PI / 4 * at, x = 0, rad = new double[]{3, 2.1, 1.2, 2.1, 1.2}[ring]; double lean = 0.8; V c = centre();
            if (n == 5) { x = ring == 0 ? 0 : ring < 3 ? -3 : 3; rad = ring == 0 ? 5.4 : ring % 2 == 1 ? 2.1 : 1.2; }
            return c.add(side.mul(x + Math.sin(k) * rad)).add(0, Math.cos(k) * rad * lean, 0).add(f.mul(Math.cos(k) * rad * 0.6));
        }
        void tick() {
            if (wait > 0) wait--;
            for (int i = 0; i < n; i++) marks.get(i).state(pos[i] == goal[i] ? 1 : 0);
            if (Arrays.equals(pos, goal)) { if (solvedAt < 0) { solvedAt = t; good(at(0, 2, 6), color()); } if (t - solvedAt > 12) pass(); }
        }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (solvedAt >= 0 || wait > 0) return true; int k = aimed(p, knobAt, 16, 7); if (k < 0) return true;
            if (two() && p == owner(m.round())) { p.say("orrery.eyes"); return true; }
            int d = in == Input.BOLT && !sneak ? 1 : -1; pos = turn(pos, k, d); wait = 3; turns++; machine.state(places()); for (int i = 0; i < n; i++) knobs.get(i).state(8 + pos[i]); a.sound("mastery.dial", knobAt.get(k), 0.8, d > 0 ? 1.1 : 0.9);
            if (turns > best && (turns - best) / 3 > paid && !Arrays.equals(pos, goal)) { paid++; miss(knobAt.get(k), "turns"); }
            return true;
        }
    }

    /** The missing star: the chart on the left, the sky ahead. Hold the crosshair on what differs. */
    static final class Stars extends Game {
        final List<V> sky = new ArrayList<>(); int odd, chart, hold, at = -1, until; V c; final List<Prop> all = new ArrayList<>();
        void begin() { next(); }
        private void next() {
            for (Prop p : all) drop(p); all.clear(); sky.clear(); hold = 0; at = -1; until = t + (int) (r.i("seconds", 20) * 20 * ease()) + 20; c = at(1.5, 9, 13); int n = r.i("stars", 9); V up = V.UP;
            V eye = at(0, 1.6, 0); int tries = 0;      // no star behind a rib of the tower
            while (sky.size() < n) { V v = c.add(side.mul((a.rng().nextDouble() - .5) * 13)).add(up.mul((a.rng().nextDouble() - .5) * 7)); if (sky.stream().allMatch(x -> x.dist(v) > 1.7) && (++tries > 400 || a.sees(eye, v))) sky.add(v); }
            odd = rnd(n); int kind = rnd(3); V board = at(-3.4, 2.7, 4.6);
            for (int i = 0; i < n; i++) {
                V d = sky.get(i).sub(c), b = board.add(side.mul(d.dot(side) * 0.17)).add(0, d.y() * 0.17, 0); boolean gold = rnd(4) == 0, x = i == odd; int col = gold ? 0xFFFFC94A : 0xFFE8F0FF;
                if (!(x && kind == 0)) star(sky.get(i), x && kind == 2 ? (gold ? 0xFFE8F0FF : 0xFFFFC94A) : col, 0.55, 1);
                if (!(x && kind == 1)) star(b, col, 0.13, 0);
            }
            for (int k = 0; k < 4; k++) star(board.add(side.mul(k % 2 == 0 ? 1.25 : -1.25)).add(0, k < 2 ? 0.72 : -0.72, 0), 0xFF8A7A5A, 0.06, 0);
        }
        private void star(V v, int col, double s, int who) { Prop p = prop("star", v, col); p.scale(s); if (two()) p.only(owner(chart + who)); all.add(p); }
        void tick() {
            for (Pupil p : pupils) if (!two() || p == owner(chart + 1)) {
                int k = -1; double best = 3.2 * ease(); for (int i = 0; i < sky.size(); i++) { double g = V.angle(p.look(), sky.get(i).sub(p.eye())); if (g < best) { best = g; k = i; } }
                if (k != at) { at = k; hold = 0; } else if (k >= 0 && ++hold == 20) {
                    if (k == odd) { good(sky.get(k), color()); if (++chart >= r.i("charts", 1)) pass(); else { say("stars.next"); next(); } } else { miss(sky.get(k), "star"); if (m.game() == this) until = Math.max(until, t + 100); }
                    return;
                }
                break;
            }
            if (t > until) { miss(c, "slow"); if (m.game() == this) next(); }
        }
        double progress() { return chart / (double) r.i("charts", 1); }
    }

    /** Without a compass: one named star always stands over the next lamp. */
    static final class Walk extends Game implements Machine.Timed {
        static final int[] COLOR = {0xFFFF6A5A, 0xFF7FD0FF, 0xFFFFC94A, 0xFFB9F08A}; List<V> way = new ArrayList<>(); int i, order; final Map<Pupil, List<Prop>> stars = new HashMap<>(); Prop lamp; double seconds; int legStart;
        void begin() {
            List<String> names = r.list("legs"); if (names.size() == 1) way.addAll(a.path(names.get(0))); else for (String s : names) way.add(a.path(s).get(0));
            order = rnd(4); seconds = r.d("limit", 0) > 0 ? Math.max(r.d("limit", 0), wayTime(pupils.get(0).pos(), way, 2.2) + 30) : 0;
            for (Pupil p : pupils) { List<Prop> l = new ArrayList<>(); for (int k = 0; k < 4; k++) { Prop s = prop("star", p.eye().add(0, 12, 0), COLOR[(order + k) % 4]); s.only(p); s.scale(1.1); l.add(s); } stars.put(p, l); } leg();
        }
        public double seconds() { return seconds; }
        private void leg() { drop(lamp); lamp = prop("item:lantern", way.get(i)); legStart = t; say("walk.star" + (order + i) % 4); }
        void tick() {
            for (Pupil p : pupils) if (stars.containsKey(p)) for (int k = 0; k < 4; k++) {
                V d = way.get(i).sub(p.pos()).flat().norm(); if (d.len() < .5) d = f; double turn = Math.toRadians((k - i % 4) * 90 + (k == i % 4 ? 0 : 20)); V q = new V(d.x() * Math.cos(turn) - d.z() * Math.sin(turn), 0, d.x() * Math.sin(turn) + d.z() * Math.cos(turn));
                stars.get(p).get(k).pos(p.eye().add(q.mul(24)).add(0, 15 + k, 0));
            }
            if (seconds <= 0 && t - legStart > 1800 && (t - legStart) % 1800 == 1) { miss(pupils.get(0).pos().add(0, 2, 0), "lost"); if (m.game() != this) return; }
            for (Pupil p : pupils) if (p.pos().dist(way.get(i)) < 4) { good(way.get(i).add(0, 1, 0), color()); if (++i >= way.size()) pass(); else leg(); return; }
        }
        double progress() { return i / (double) way.size(); }
    }

    /** Moon Door: dials in three places; each clue names the sign and the next place. */
    static final class Dials extends Game implements Machine.Timed {
        static final String[] SIGN = {"moon", "sun", "lion", "ship", "crown", "tree", "key", "swan"}; List<V> at = new ArrayList<>(); int i, sign, now, wait; Prop dial; double seconds; List<String> places;
        void begin() { places = r.list("places"); for (String s : places) at.add(a.path(s).get(0)); seconds = Math.max(r.d("limit", 200), wayTime(pupils.get(0).pos(), at, 2.4) + 20 * at.size()); next(); }
        public double seconds() { return seconds; }
        private void next() { drop(dial); sign = rnd(8); do now = rnd(8); while (now == sign); dial = prop("item:sign_" + SIGN[now], at.get(i).add(0, 1.4, 0), color()); dial.scale(1.3); say("dials.place" + i); say("dials." + SIGN[sign]); }
        void tick() { if (wait > 0) wait--; if (t % 40 == 0) a.burst("sparkle", at.get(i).add(0, 1.4, 0), color(), 0.5); if (now == sign && wait == 0) { good(at.get(i).add(0, 1.4, 0), color()); if (++i >= at.size()) pass(); else next(); } }
        boolean input(Pupil p, Input in, boolean sneak) { if (wait == 0 && p.eye().dist(at.get(i).add(0, 1.4, 0)) < 7 && aim(p, at.get(i).add(0, 1.4, 0), 25)) { now = Math.floorMod(now + (in == Input.BOLT && !sneak ? 1 : -1), 8); dial.look("item:sign_" + SIGN[now]); a.sound("mastery.dial", at.get(i), 0.8, 1); wait = now == sign ? 20 : 3; } else if (wait == 0) p.say("dials." + SIGN[sign]); return true; }
        double progress() { return i / (double) at.size(); }
    }
}
