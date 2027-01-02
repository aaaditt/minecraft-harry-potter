package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** The two Charms exams that are not tracing. */
final class CharmsGames {
    private CharmsGames() {}

    /** Clean the Hall: lift what you look at (use), hurl it into its basket (attack). */
    static final class Sort extends Game {
        static final String[] KIND = {"cushion", "goblet", "book"};
        final List<Prop> things = new ArrayList<>(); final List<Integer> kind = new ArrayList<>(); final List<V> at = new ArrayList<>(), baskets = new ArrayList<>(); final int[] fly = new int[64], goal = new int[64];
        final Map<Pupil, Integer> held = new HashMap<>(); int in;
        void begin() {
            for (int b = 0; b < 3; b++) { V v = at((b - 1) * 4.5, 0, 6.5); baskets.add(v.add(0, 0.6, 0)); prop("item:basket", v).scale(1.6); prop("item:" + KIND[b], v.add(0, 1.5, 0)).scale(0.6); }
            int n = r.i("things", 12);
            for (int i = 0; i < n; i++) { V v = at((i % 4 - 1.5) * 2.6 + a.rng().nextDouble() - .5, 1.2 + rnd(3) * 0.7, -4.5 + i / 4 * 2.2); at.add(v); kind.add(i % 3); things.add(prop("item:" + KIND[i % 3], v)); }
        }
        void tick() {
            for (int i = 0; i < at.size(); i++) {
                if (at.get(i) == null) continue;
                if (fly[i] > 0) {
                    V b = baskets.get(goal[i]); at.set(i, at.get(i).towards(b, 0.7)); 
                    if (at.get(i).dist(b) < 0.1) {
                        fly[i] = 0;
                        if (goal[i] == kind.get(i)) { good(b, color()); drop(things.get(i)); at.set(i, null); in++; }
                        else { at.set(i, at(rnd(5) - 2, 1.6, -2)); miss(b, "basket"); if (m.game() != this) return; }
                    }
                }
                if (at.get(i) != null) things.get(i).pos(at.get(i).add(0, held.containsValue(i) ? 0 : Math.sin((t + i * 9) * 0.08) * 0.12, 0));
            }
            held.forEach((p, i) -> { if (at.get(i) != null) at.set(i, at.get(i).lerp(p.eye().add(p.look().mul(3)).add(0, -0.4, 0), 0.4)); });
            if (in >= r.i("need", 9)) pass();
        }
        boolean input(Pupil p, Input i, boolean sneak) {
            if (i == Input.SPELL) {
                if (held.remove(p) != null) return true;
                List<V> free = new ArrayList<>(at); for (int k = 0; k < free.size(); k++) if (fly[k] > 0 || held.containsValue(k)) free.set(k, null);
                int k = aimed(p, free, 10, 12); if (k >= 0) { held.put(p, k); a.sound("mastery.pick", at.get(k), 0.7, 1.2); a.beam(p.eye().add(0, -0.3, 0), at.get(k), color(), 6); }
            } else if (i == Input.BOLT && held.containsKey(p)) {
                int b = aimed(p, baskets, 14, 24); if (b < 0) { p.say("sort.aim"); return true; }
                int k = held.remove(p); goal[k] = b; fly[k] = 1; a.sound("mastery.whoosh", at.get(k), 0.8, 1);
            }
            return true;
        }
        double progress() { return in / (double) r.i("need", 9); }
    }

    /** The Late Corridor: a walk with one real spell at each stop. If the spell cannot work there, the bolt does after a while. */
    static final class Route extends Game implements Machine.RealSpells, Machine.Timed {
        List<V> stops = new ArrayList<>(); List<String> spells, models; Prop target; int i = -1, since; double seconds;
        void begin() {
            List<V> path = a.path(r.s("path", "")); spells = r.list("spells"); models = r.list("models");
            for (int k = 0; k < spells.size(); k++) stops.add(path.get(Math.round((path.size() - 1) * (k + 1) / (float) spells.size())));
            seconds = Math.max(r.d("time", 90), wayTime(pupils.get(0).pos(), stops, 2.6) + 12 * spells.size()); nextStop();
        }
        public double seconds() { return seconds; }
        private void nextStop() { drop(target); target = null; i++; since = 0; if (i >= spells.size()) { pass(); return; } target = prop("target:" + models.get(i), stops.get(i), color()); say("route." + spells.get(i)); }
        void tick() {
            if (t % 30 == 0) a.burst("sparkle", stops.get(i).add(0, 1.5, 0), color(), 0.6);
            for (Pupil p : pupils) if (p.pos().dist(stops.get(i)) < 12) { if (++since == 400) say("cast.help"); break; }
        }
        private boolean near(Pupil p) { return i < stops.size() && p.pos().dist(stops.get(i)) < 14 && aim(p, stops.get(i).add(0, 0.8, 0), 30); }
        boolean wants(Pupil p, String spell) { return i < spells.size() && spell.equals(spells.get(i)) && (near(p) || spell.equals("lumos") && p.pos().dist(stops.get(i)) < 14); }
        void happened(Pupil p, String what) { if (what.startsWith("cast.") && wants(p, what.substring(5))) { good(stops.get(i), color()); nextStop(); } }
        boolean input(Pupil p, Input in, boolean sneak) { if (in == Input.BOLT && since > 400 && near(p)) { good(stops.get(i), color()); nextStop(); } return in != Input.SPELL; }
    }
}
