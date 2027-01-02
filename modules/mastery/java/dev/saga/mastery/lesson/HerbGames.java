package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Herbology: vines sleep lightly. */
final class HerbGames {
    private HerbGames() {}

    /** Move while they rustle, stand still while they listen. With mandrakes: pull, carry, pot, and mind the clock. */
    static final class Creep extends Game {
        static final int RUSTLE = 0, CREAK = 1, LISTEN = 2; static final String[] LOOK = {"vine_sleep", "vine_creak", "vine_awake"};
        final boolean mandrake; V start, far; List<V> pods = new ArrayList<>(); final List<Prop> podProps = new ArrayList<>(), vines = new ArrayList<>(); final Set<Integer> got = new HashSet<>();
        int phase, since, length = 60, lanterns; final List<V> lights = new ArrayList<>(); final List<Integer> lightEnd = new ArrayList<>(); final List<Prop> lightProps = new ArrayList<>(); final Map<Pupil, Integer> grace = new HashMap<>();
        Pupil bearer; Prop held; int wake = -1, potted; boolean calmed; final List<Prop> sweep = new ArrayList<>();
        Creep(boolean mandrake) { this.mandrake = mandrake; }
        void begin() {
            start = a.path(r.s("start", "lesson.herbology.start")).get(0); List<V> all = new ArrayList<>(a.path(r.s("pods", "lesson.herbology.pods"))); all.sort(Comparator.comparingDouble(v -> v.dist(start))); far = all.get(all.size() - 1);
            int n = Math.min(r.i("pods_wanted", 3), all.size()), from = Math.min(r.i("skip", 0), all.size() - n); lanterns = r.i("lanterns", 0);
            for (int i = 0; i < n; i++) { V v = all.get(from + (all.size() - from - 1) * i / Math.max(1, n - 1 == 0 ? 1 : n - 1)); pods.add(v); podProps.add(prop(mandrake ? "item:mandrake" : r.b("flower") ? "item:flower" : "item:pod", v.add(0, mandrake || r.b("flower") ? 0.2 : 0.02, 0))); }
            V way = far.sub(start).flat(), s = way.norm().right();
            for (int i = 0; i < 10; i++) { Prop v = prop("item:vine_sleep", start.add(way.mul((i / 2 + 1) / 6.0)).add(s.mul(i % 2 == 0 ? 2.6 : -2.6))); v.pos(a.ground(v.pos())); v.yaw(rnd(360)); v.scale(1.7); vines.add(v); }
            for (int i = 0; i < r.i("sweepers", 0); i++) { Prop v = prop("item:vine_awake", start.add(way.mul((i + 1) / (r.i("sweepers", 0) + 1.0)))); v.scale(1.2); sweep.add(v); }
            if (mandrake) { prop("item:pot", start.add(s.mul(1.5))).scale(1.4); for (Pupil p : pupils) p.lend("earmuffs"); }
            for (Pupil p : pupils) if (p.pos().dist(start) > 3) warp(p, start, way.yaw());
        }
        private void phase(int next) {
            phase = next; since = 0; length = next == RUSTLE ? (int) ((r.i("move", 45) + rnd(r.i("spread", 35))) * ease()) : next == CREAK ? (int) (12 * ease()) + 4 : (int) ((r.i("listen", 30) + rnd(20)) / ease());
            for (Prop v : vines) { v.look("item:" + LOOK[next]); v.state(next); }
            a.sound(new String[]{"mastery.vine_sleep", "mastery.vine_creak", "mastery.vine_listen"}[next], start.lerp(far, 0.5), 1, 1);
        }
        private boolean lit(Pupil p) {
            for (V l : lights) if (l.flatDist(p.pos()) < 3.5) return true;
            Pupil q = other(p); return q != p && moved(q) < 0.02 && aim(q, p.pos().add(0, 1, 0), 15);
        }
        void tick() {
            if (++since >= length) phase((phase + 1) % 3);
            for (int i = lights.size() - 1; i >= 0; i--) if (t > lightEnd.get(i)) { lights.remove(i); lightEnd.remove(i); drop(lightProps.remove(i)); }
            V way = far.sub(start).flat(), s = way.norm().right();
            for (int i = 0; i < sweep.size(); i++) sweep.get(i).pos(start.add(way.mul((i + 1) / (sweep.size() + 1.0))).add(s.mul(Math.sin(t * 0.045 + i * 2) * 4.2)));
            for (Pupil p : pupils) {
                if (grace.getOrDefault(p, 0) > t) continue;
                boolean home = p.pos().flatDist(start) < 2.2, touched = false; for (Prop v : sweep) if (v.pos().flatDist(p.pos()) < 0.9) touched = true;
                if (!home && (touched || phase == LISTEN && since > 5 && moved(p) > 0.02 && !lit(p))) {
                    V back = start.sub(p.pos()).flat(); V to = back.len() < 4 ? start : p.pos().add(back.norm().mul(4)); a.beam(p.pos().add(0, 0.6, 0), to.add(0, 0.6, 0), 0xFF4E7A30, 10); a.sound("mastery.lash", p.pos(), 1, 1);
                    warp(p, to, p.look().yaw()); grace.put(p, t + 20); miss(to.add(0, 1, 0), "vine"); if (m.game() != this) return; continue;
                }
                if (mandrake) root(p); else for (int i = 0; i < pods.size(); i++) if (!got.contains(i) && p.pos().flatDist(pods.get(i)) < 1.7) { got.add(i); if (r.b("flower")) podProps.get(i).remove(); else podProps.get(i).state(5); good(pods.get(i).add(0, 1, 0), color()); if (got.size() == pods.size()) say("creep.back"); }
                if (m.game() != this) return;
            }
            if (mandrake) cry(); else if (got.size() == pods.size()) for (Pupil p : pupils) if (p.pos().flatDist(start) < 2.2) { pass(); return; }
        }
        private void root(Pupil p) {
            if (bearer == null) { if (potted < pods.size() && p.pos().flatDist(pods.get(potted)) < 1.7) { bearer = p; held = podProps.get(potted); wake = (int) (160 * ease()); calmed = false; good(p.pos().add(0, 1, 0), color()); p.say("creep.pulled"); a.sound("mastery.mandrake_pull", p.pos(), 1, 1); } }
            else if (bearer == p && p.pos().flatDist(start) < 2.4) { drop(held); bearer = null; wake = -1; potted++; good(start.add(0, 1, 0), color()); prop("item:mandrake", start.add(far.sub(start).flat().norm().right().mul(1.5 + potted * .5)).add(0, 0.6, 0)).scale(0.6); if (potted == pods.size()) pass(); }
        }
        private void cry() {
            if (bearer == null) return;
            if (!pupils.contains(bearer)) { bearer = null; held.pos(pods.get(potted).add(0, 0.2, 0)); return; }
            held.pos(bearer.eye().add(bearer.look().flat().norm().mul(0.8)).add(0, -0.7, 0)); wake--;
            if (wake == 40) bearer.say("creep.stirs");
            if (wake == 0) { a.sound("mastery.mandrake_cry", held.pos(), 1.2, 1); a.burst("note_sparks", held.pos(), 0xFFF0D060, 1); wake = (int) (160 * ease()); phase(LISTEN); miss(held.pos(), "cry"); }
        }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (mandrake && bearer == p && !calmed && in == Input.SPELL) { calmed = true; wake = Math.max(wake, (int) (160 * ease())); a.sound("mastery.splash", p.pos(), 0.7, 1.2); p.say("creep.water"); }
            else if (in == Input.BOLT && lanterns > 0) { lanterns--; lights.add(p.pos()); lightEnd.add(t + (int) (120 * ease())); Prop l = prop("item:lantern", p.pos()); lightProps.add(l); a.burst("sparkle", p.pos().add(0, 0.6, 0), 0xFFFFD890, 1); }
            return true;
        }
        double progress() { return mandrake ? potted / (double) pods.size() : got.size() / (double) pods.size(); }
    }

    /** Four plants from drawings. The drawing is held up beside your view; the plants look alike in pairs. */
    static final class Gather extends Game implements Machine.Timed {
        static final String[] PLANT = {"moonpetal", "sunpetal", "silverfern", "bellfern", "bloodroot", "honeyroot", "starcap", "dullcap"};
        List<V> spots; final List<Integer> order = new ArrayList<>(); final List<Prop> plants = new ArrayList<>(); final Set<Integer> picked = new HashSet<>(); int i; final Map<Pupil, Prop> card = new HashMap<>(); double seconds;
        void begin() {
            spots = a.path(r.s("spots", "exam.forest_gathering")); int n = Math.min(8, spots.size()); List<Integer> at = new ArrayList<>(); for (int k = 0; k < n; k++) at.add(k); Collections.shuffle(at, a.rng());
            for (int k = 0; k < n; k++) plants.add(prop("item:" + PLANT[at.get(k)], spots.get(k).add(0, 0.1, 0)));
            this.kinds = at; for (int k = 0; k < Math.min(r.i("wanted", 4), n); k++) order.add(at.get(k)); Collections.shuffle(order, a.rng());
            List<V> way = new ArrayList<>(); for (int x : order) way.add(spots.get(at.indexOf(x))); seconds = Math.max(r.d("time", 150), wayTime(pupils.get(0).pos(), way, 2.5) + 40);
            for (Pupil p : pupils) { Prop c = prop("item:" + PLANT[order.get(0)], p.eye()); c.only(p); c.scale(0.35); card.put(p, c); } ask();
        }
        List<Integer> kinds;
        public double seconds() { return seconds; }
        private void ask() { for (Pupil p : pupils) { if (card.containsKey(p)) card.get(p).look("item:" + PLANT[order.get(i)]); p.say("gather." + PLANT[order.get(i)]); } }
        void tick() { card.forEach((p, c) -> { V l = p.look(); c.pos(p.eye().add(l.mul(1.3)).add(l.flat().norm().right().mul(0.75)).add(0, 0.25, 0)); }); }
        boolean input(Pupil p, Input in, boolean sneak) {
            for (int k = 0; k < plants.size(); k++) if (!picked.contains(k) && p.pos().flatDist(spots.get(k)) < 3 && aim(p, spots.get(k).add(0, 0.5, 0), 35)) {
                if (kinds.get(k).equals(order.get(i))) { picked.add(k); drop(plants.get(k)); good(spots.get(k).add(0, 0.6, 0), color()); if (++i >= order.size()) { pass(); return true; } ask(); }
                else miss(spots.get(k).add(0, 0.6, 0), "plant");
                return true;
            }
            return true;
        }
        double progress() { return i / (double) order.size(); }
    }

    /** The real willow, if it is there. A bolt at the knot from ten blocks counts as well, so the exam works whatever the tree does. */
    static final class Willow extends Game {
        V knot;
        void begin() { knot = a.path("story.willow_knot").get(0); prop("goal", knot.add(0, 0.5, 0), color()).scale(1); }      // a ring round the block
        void tick() { if (t % 30 == 0) a.burst("sparkle", knot, color(), 0.5); }
        void happened(Pupil p, String what) { if (what.equals("willow.frozen")) pass(); }
        boolean input(Pupil p, Input in, boolean sneak) { if (in != Input.WARD && p.eye().dist(knot) < 10 && aim(p, knot, 6 * ease())) { good(knot, color()); pass(); } return in != Input.SPELL; }
    }
}
