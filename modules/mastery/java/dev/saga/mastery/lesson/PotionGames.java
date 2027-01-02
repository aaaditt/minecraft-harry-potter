package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Potions: fetch by smoke, stir with your eyes round the rim, mind the fire. */
final class PotionGames {
    private PotionGames() {}
    /** Six shelves: model, smoke colour. The smoke also shows the thing itself, so colour is never the only sign. */
    static final String[] HERB = {"fern", "berries", "root", "scale", "crystal", "mushroom"};
    static final int[] SMOKE = {0xFF6FCF4F, 0xFFE0304A, 0xFFE0A030, 0xFF4FA9D6, 0xFFB070F0, 0xFFF0F0E0};

    /** Shelves, a carried thing and throwing it in: shared by the brewing games. */
    abstract static class Kitchen extends Game {
        List<V> shelves = new ArrayList<>(), pots = new ArrayList<>(); final Map<Pupil, Integer> carry = new HashMap<>(); final Map<Pupil, Prop> hand = new HashMap<>(); 
        void kitchen(int potCount) {
            List<V> s = a.path(r.s("shelves", "lesson.potions.shelves")), c = a.path(r.s("cauldrons", "lesson.potions.cauldrons"));
            for (int i = 0; i < 6; i++) { V v = s.get(i % s.size()).add(0, 0.9 + (i / s.size()) * 0.7, 0); shelves.add(v); Prop p = prop("item:jar_" + HERB[i], v.add(0, -0.4, 0)); p.scale(0.9); p.yaw(f.yaw() + 180); p.label("herb." + HERB[i]); }
            int first = m.lane % c.size();
            for (int i = 0; i < potCount; i++) { V v = i < c.size() ? c.get((first + i) % c.size()) : c.get(first).add(side.mul(3 * i)); pots.add(v.add(0, 1, 0)); if (r.b("field")) prop("item:cauldron", v).scale(1.6); }
        }
        void carryTick() { hand.forEach((p, h) -> h.pos(p.eye().add(p.look().mul(1.1)).add(0, -0.45, 0).add(p.look().flat().norm().right().mul(0.35)))); }
        void take(Pupil p, int what, String model) { take(p, what, model, -1); }
        void take(Pupil p, int what, String model, int colour) { put(p); carry.put(p, what); a.sound("mastery.pick", p.pos(), 0.7, 1); if (p.hold(model, colour, what < 6 && !model.equals("bottle") ? "herb." + HERB[what] : "bottle")) return; Prop h = prop("item:" + model, p.eye().add(p.look())); h.scale(0.5); h.color(colour); hand.put(p, h); }
        void put(Pupil p) { if (carry.remove(p) != null) p.hold(null, -1, null); drop(hand.remove(p)); }
        int pot(Pupil p) { return aimed(p, pots, 28, 4.8); }
        void left(Pupil p) { put(p); }
        /** Turns of the crosshair round the rim since the last reset, clockwise positive. */
        double turns(Pupil p, V pot, Map<Pupil, double[]> stir) {
            V e = p.eye(), d = p.look(); double k = d.y() < -0.02 ? (pot.y() - e.y()) / d.y() : -1; double[] s = stir.computeIfAbsent(p, x -> new double[]{Double.NaN, 0});
            if (k < 0 || e.flatDist(pot) > 4.5 || moved(p) > 0.06) { s[0] = Double.NaN; return s[1]; }
            V h = e.add(d.mul(k)).sub(pot).flat(); double l = h.len(); if (l < 0.12 || l > 2.6) { s[0] = Double.NaN; return s[1]; }
            double g = Math.atan2(h.z(), h.x()); if (!Double.isNaN(s[0])) { double x = g - s[0]; x -= Math.PI * 2 * Math.round(x / (Math.PI * 2)); if (Math.abs(x) < 1.9) s[1] += x / (Math.PI * 2); }
            s[0] = g; return s[1];
        }
    }

    /** The Rush: brews are lists of fetches and turns of the spoon; heat adds a fire that sinks. */
    static final class Rush extends Kitchen {
        final class Brew { V pot; Prop smoke, icon, steam, fire; int[] steps; int i, due; double heat = 0.6; int bad, shown; boolean done; final Map<Pupil, double[]> stir = new HashMap<>(); }
        final List<Brew> brews = new ArrayList<>(); int need;
        void begin() {
            int n = r.i("brews", 1); kitchen(n);
            for (int k = 0; k < n; k++) {
                Brew b = new Brew(); b.pot = pots.get(k); int adds = r.i("adds", 3), turns = r.i("turns", 2); b.steps = new int[adds + turns]; need += b.steps.length; int prev = -1;
                for (int i = 0; i < b.steps.length; i++) if (i < adds) { do b.steps[i] = rnd(6); while (b.steps[i] == prev); prev = b.steps[i]; } else b.steps[i] = rnd(2) == 0 ? 10 : 11;
                b.smoke = prop("smoke", b.pot.add(0, 0.4, 0)); if (r.b("field")) b.smoke.scale(1.5); b.icon = prop("item:" + HERB[0], b.pot.add(0, 1.5, 0)); b.icon.scale(0.8); if (r.b("heat")) b.fire = prop("fire", b.pot.add(0, -0.85, 0).add(f.mul(-0.85)));      // on the side where the players stand: inside the cauldron nobody would see it
                brews.add(b); show(b);
            }
        }
        /** A full jar of what is wanted stands on the edge. */
        private V rim(V pot) { return pot.add(side.mul(0.62)).add(0, r.b("field") ? 0.02 : 0, 0); }
        private int fetch() { return (int) (r.i("seconds", 12) * 20 * ease()); }
        private void show(Brew b) {
            b.stir.clear(); b.shown = t; int s = b.steps[b.i]; b.due = t + fetch() * (r.i("brews", 1));
            if (s < 6) { b.icon.look("item:jar_" + HERB[s]); b.icon.pos(rim(b.pot)); b.smoke.color(SMOKE[s]); b.smoke.state(0); } else { b.icon.pos(b.pot.add(0, 1.5, 0)); b.icon.look(s == 10 ? "item:stir_right" : "item:stir_left"); b.smoke.color(0xFFE8E8E8); b.smoke.state(s == 10 ? 1 : 2); }
            a.sound("mastery.bubble", b.pot, 0.8, s < 6 ? 1 : 1.3);
        }
        private void next(Brew b) { good(b.pot.add(0, 0.5, 0), color()); if (++b.i >= b.steps.length) { b.done = true; b.icon.pos(b.pot.add(0, 1.5, 0)); b.icon.look("item:bottle"); b.smoke.color(0xFFFFE9A0); b.smoke.state(3); if (b.fire != null) b.fire.state(1); } else show(b); }
        boolean fetcher(Pupil p) { return !two() || p == owner(m.round()); }
        boolean stirrer(Pupil p) { return !two() || p != owner(m.round()); }
        void tick() {
            carryTick();
            if (t == 1 && two()) { owner(m.round()).say("rush.fetch"); other(owner(m.round())).say("rush.stir"); }
            for (Brew b : brews) {
                if (b.done) continue;
                if (b.steps[b.i] >= 10 && t > b.shown + 15) for (Pupil p : pupils) if (stirrer(p)) {
                    V look = floorHit(p, b.pot.y(), 6); boolean nearest = true; for (Brew c : brews) if (c != b && look.flatDist(c.pot) < look.flatDist(b.pot)) nearest = false;
                    if (!nearest) continue;
                    double x = turns(p, b.pot, b.stir) * (b.steps[b.i] == 10 ? 1 : -1);
                    if (x >= 0.95) { next(b); break; }
                    if (x < -0.5) { b.stir.clear(); miss(b.pot, "stir"); if (m.game() != this) return; }
                }
                if (b.done) continue;
                if (t > b.due) { b.due = t + fetch() * r.i("brews", 1); miss(b.pot, "late"); if (m.game() != this) return; }
                if (b.fire != null) {
                    b.heat -= 0.0022 / brews.size(); b.fire.state(b.heat < 0.25 ? 0 : b.heat > 0.9 ? 2 : 1); b.fire.scale(0.5 + Math.max(0, b.heat));
                    if (b.heat < 0.2 || b.heat > 0.95) { if (++b.bad == 1) say(b.heat < 0.2 ? "rush.cold" : "rush.hot"); if (b.bad > 80 * ease()) { b.heat = 0.6; b.bad = 0; miss(b.pot, "fire"); if (m.game() != this) return; } } else b.bad = 0;
                }
            }
            if (brews.stream().allMatch(b -> b.done)) pass();
        }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (in == Input.WARD) return true;
            int k = pot(p); Integer c = carry.get(p);
            if (c != null && k >= 0) {
                Brew b = brews.get(k); put(p); a.sound("mastery.splash", b.pot, 0.8, 1);
                if (b.done) return true;
                if (b.steps[b.i] == c) next(b); else miss(b.pot, "herb");
                return true;
            }
            if (c == null && k >= 0 && brews.get(k).fire != null && !brews.get(k).done) { Brew b = brews.get(k); b.heat = Math.clamp(b.heat + (in == Input.BOLT ? 0.3 : -0.3), 0, 1.1); a.sound("mastery.fire", b.pot, 0.7, in == Input.BOLT ? 1 : 0.7); return true; }
            int s = aimed(p, shelves, 14, 5.5); if (s >= 0) { if (fetcher(p)) take(p, s, HERB[s]); else p.say("rush.stir"); }
            return true;
        }
        double progress() { int n = 0; for (Brew b : brews) n += b.done ? b.steps.length : b.i; return n / (double) Math.max(1, need); }
    }

    /** One real brew in the real cauldron. Nobody can get stuck here: without a usable cauldron, or after a long time, the round passes. */
    static final class Real extends Game {
        final Map<Pupil, Integer> got = new HashMap<>();
        void begin() {}
        void tick() {
            if (t % 5 != 0) return;
            List<V> c = a.path("lesson.potions.cauldrons"); int i = 0;
            for (Pupil p : pupils) {
                int k = m.lane + i++; if (got.containsKey(p)) continue;
                int x = p.brew(r.s("recipe", "wiggenweld_potion"), c.get(k % c.size()));
                if (x == 1) { got.put(p, 1); good(p.pos().add(0, 1, 0), color()); } else if (x == -1) got.put(p, 0); else if (x == 2) { miss(p.pos().add(0, 1, 0), "ruined"); if (m.game() != this) return; }
            }
            if (t == 1800) say("real.help");
            if (got.size() >= pupils.size() || t > 3600) pass();
        }
        boolean input(Pupil p, Input in, boolean sneak) { return true; }
    }

    /** Blind tasting: five bottles without labels, five stands with one line each. Sip (use) and carry each to its stand. */
    static final class Taste extends Kitchen {
        final List<V> bottles = new ArrayList<>(), stands = new ArrayList<>(); final List<Prop> glass = new ArrayList<>(); int[] what; final Set<Integer> placed = new HashSet<>(); int right;
        static final int[] LIQUID = {0xFF7FBF5A, 0xFF7FBF5A, 0xFFD05A8A, 0xFFD05A8A, 0xFFE8D080};
        void begin() {
            List<Integer> order = new ArrayList<>(List.of(0, 1, 2, 3, 4)); Collections.shuffle(order, a.rng()); what = order.stream().mapToInt(x -> x).toArray();
            for (int i = 0; i < 5; i++) {
                V s = at((i - 2) * 2.2, 1.1, r.d("far", 5.5)), b = at((i - 2) * 1.6, 1.1, r.d("near", -4.5)); stands.add(s); bottles.add(b);
                Prop st = prop("item:stand", s.add(0, -1.1, 0)); st.label("taste.stand" + i); st.yaw(f.yaw() + 180); Prop g = prop("item:bottle", b, LIQUID[what[i]]); g.label("taste.bottle", i + 1); glass.add(g);
            }
        }
        void tick() { carryTick(); if (placed.size() == 5) { if (right >= 4) pass(); else fail("taste"); } }
        boolean input(Pupil p, Input in, boolean sneak) {
            Integer c = carry.get(p);
            if (c != null) {
                int s = aimed(p, stands, 14, 4.5); if (s < 0 || in == Input.WARD) { p.say("taste.sip" + what[c]); return true; }
                put(p); placed.add(c); boolean ok = what[c] == s; if (ok) { right++; good(stands.get(s), color()); } else { a.sound("mastery.miss", stands.get(s), 0.7, 1); m.grade(1); p.say("miss.taste"); }
                return true;
            }
            List<V> free = new ArrayList<>(bottles); for (int i = 0; i < 5; i++) if (placed.contains(i) || carry.containsValue(i)) free.set(i, null);
            int b = aimed(p, free, 14, 4.5); if (b >= 0) { take(p, b, "bottle", LIQUID[what[b]]); drop(glass.get(b)); p.say("taste.sip" + what[b]); }
            return true;
        }
        double progress() { return placed.size() / 5.0; }
    }

    /** The Bottled Order: every patient shows two signs in turn; throw both herbs in, take the bottle, bring it. */
    static final class Order extends Kitchen {
        final List<V> beds = new ArrayList<>(); final List<Prop> signs = new ArrayList<>(), people = new ArrayList<>(); final List<int[]> need = new ArrayList<>(); final Set<Integer> cured = new HashSet<>(); final List<List<Integer>> mix = new ArrayList<>(); final List<Prop> fumes = new ArrayList<>();
        void begin() {
            int n = r.i("patients", 5); kitchen(pupils.size()); Set<Integer> used = new HashSet<>();
            for (V p : pots) { mix.add(new ArrayList<>()); fumes.add(prop("smoke", p.add(0, 0.4, 0), 0xFFE8E8E8)); }
            for (int i = 0; i < n; i++) {
                int x, y; do { x = rnd(6); y = rnd(6); } while (x >= y || !used.add(x * 6 + y)); need.add(new int[]{x, y});
                V v = at((i - (n - 1) / 2.0) * 2.4, 0, r.d("far", 6.5)); beds.add(v.add(0, 1.2, 0)); Prop q = prop("actor:patient" + i % 3, v); q.yaw(f.yaw() + 180); q.state(6); people.add(q); Prop s = prop("item:" + HERB[x], v.add(0, 2.6, 0)); s.scale(0.7); signs.add(s);
            }
        }
        void tick() { carryTick(); if (t % 20 == 0) for (int i = 0; i < beds.size(); i++) if (!cured.contains(i)) signs.get(i).look("item:" + HERB[need.get(i)[t / 20 % 2]]); if (cured.size() == beds.size()) pass(); }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (in == Input.WARD) { put(p); return true; }
            Integer c = carry.get(p); int k = pot(p);
            if (c == null) {
                if (k >= 0 && mix.get(k).size() == 2) { List<Integer> x = mix.get(k); take(p, 100 + Math.min(x.get(0), x.get(1)) * 6 + Math.max(x.get(0), x.get(1)), "bottle", SMOKE[x.get(0)]); x.clear(); fumes.get(k).color(0xFFE8E8E8); return true; }
                int s = aimed(p, shelves, 14, 5.5); if (s >= 0) take(p, s, HERB[s]); return true;
            }
            if (c < 6 && k >= 0) { if (mix.get(k).size() < 2) { mix.get(k).add(c); fumes.get(k).color(SMOKE[c]); put(p); a.sound("mastery.splash", pots.get(k), 0.8, 1); if (mix.get(k).size() == 2) p.say("order.ready"); } else p.say("order.full"); return true; }
            int b = aimed(p, beds, 18, 4.5);
            if (c >= 100 && b >= 0 && !cured.contains(b)) { put(p); int[] n = need.get(b); if (c - 100 == n[0] * 6 + n[1]) { cured.add(b); people.get(b).state(4); drop(signs.get(b)); good(beds.get(b), color()); } else miss(beds.get(b), "cure"); }
            else if (c < 6) { int s = aimed(p, shelves, 14, 5.5); if (s >= 0) take(p, s, HERB[s]); }
            return true;
        }
        double progress() { return cured.size() / (double) beds.size(); }
    }
}
