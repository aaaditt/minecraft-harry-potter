package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Care of Magical Creatures: soft hands. Nothing here can be hurt. */
final class CreatureGames {
    private CreatureGames() {}

    /** Meet a hippogriff: stop when the head goes up, bow, feed, take it round the pen. */
    static final class Bow extends Game {
        Prop beast; V home; int stage, clock = 60; boolean raised; final Map<Pupil, Integer> bow = new HashMap<>(); final Set<Pupil> ok = new HashSet<>(); List<V> lap = new ArrayList<>(); final List<Prop> posts = new ArrayList<>(); int post, fright = -1, frights;
        void begin() {
            home = r.b("lap") ? at(0, 0, 0) : at(0, 0, 3.5); beast = prop("mob:hippogriff", home); beast.yaw(f.yaw() + 180); stage = r.b("feed") ? 2 : r.b("lap") ? 3 : 0;
            if (stage == 0) for (Pupil p : pupils) warp(p, at(pupils.indexOf(p) * 2 - (two() ? 1 : 0), 0, -5.8), f.yaw());
            if (stage == 3) for (int i = 0; i < 4; i++) { double k = Math.PI / 2 * i; V v = at(Math.sin(k) * 4.6, 0, Math.cos(k) * 4.6); lap.add(v); posts.add(prop("mark", v.add(0, 0.05, 0), color())); }
            frights = r.i("frights", 0);
        }
        void tick() {
            if (stage < 3) for (Pupil p : pupils) { beast.yaw(p.pos().sub(home).yaw()); break; }
            if (stage == 0) approach(); else if (stage == 1) bowing(); else if (stage == 2) feeding(); else lap();
        }
        private void approach() {
            if (--clock <= 0) { raised = !raised; clock = raised ? (int) (40 / ease()) : 55 + rnd(30); beast.state(raised ? 1 : 0); if (raised) { a.sound("mastery.beast_alert", home, 1, 1); clock += 14; } }
            int alert = (int) (40 / ease()) + 14; boolean all = true;
            for (Pupil p : pupils) {
                if (raised && clock < alert - 14 * ease() - 4 && moved(p) > 0.03 || p.sprinting() && moved(p) > 0.15) { warp(p, p.pos().add(p.pos().sub(home).flat().norm().mul(2)), home.sub(p.pos()).yaw()); miss(home.add(0, 2, 0), "beast"); if (m.game() != this) return; }
                if (p.pos().flatDist(home) > 5.6) all = false;
            }
            if (all) { stage = 1; beast.state(0); say("bow.now"); }
        }
        private void bowing() {
            for (Pupil p : pupils) if (!ok.contains(p)) {
                int n = p.sneaking() && aim(p, home.add(0, 1.1, 0), 24) ? bow.merge(p, 1, Integer::sum) : 0; if (n == 0) bow.put(p, 0);
                if (n >= p.bowTicks()) { ok.add(p); beast.state(2); good(home.add(0, 1.8, 0), color()); }
            }
            if (ok.size() >= pupils.size()) pass();
        }
        private void feeding() {
            if (frights > 0 && fright < 0 && t % 70 == 40) { fright = (int) (28 * ease()); beast.state(1); a.sound("mastery.bark", at(5, 0, 0), 1, 1); say("bow.bark"); }
            if (fright >= 0) {
                boolean calm = true; for (Pupil p : pupils) if (!p.sneaking()) calm = false;
                if (calm) { fright = -1; frights--; beast.state(0); good(home.add(0, 1.6, 0), color()); if (frights == 0) say("bow.feed"); }
                else if (--fright < 0) { fright = -1; beast.state(0); miss(home.add(0, 2, 0), "fright"); }
            }
        }
        private void lap() {
            if (t == 1) say("bow.ride");
            for (Pupil p : pupils) if (!p.mounted() && t % 60 == 20 && p.pos().dist(beast.pos()) < 5 && p == owner(0)) p.mount("hippogriff", beast);
            Pupil lead = owner(0); if (!lead.mounted() && lead.pos().flatDist(beast.pos()) > 3) { beast.pos(beast.pos().towards(lead.pos(), 0.18)); beast.yaw(lead.pos().sub(beast.pos()).yaw()); }
            for (int i = 0; i < 4; i++) posts.get(i).state(i == post ? 1 : i < post ? 2 : 0);
            if (post < 4) { for (Pupil p : pupils) if (p.pos().flatDist(lap.get(post)) < 2.2) { good(lap.get(post).add(0, 1, 0), color()); post++; break; } }
            else { for (Pupil p : pupils) p.dismount(); pass(); }
        }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (stage == 2 && in != Input.WARD && frights == 0 && fright < 0 && p.pos().dist(home) < 5 && aim(p, home.add(0, 1.2, 0), 25) && ok.add(p)) { beast.state(3); a.sound("mastery.eat", home, 1, 1); a.burst("heal", home.add(0, 1.8, 0), 0xFFF08AA0, 0.8); if (ok.size() >= pupils.size()) pass(); }
            return true;
        }
    }

    /** Nifflers run to what shines. Throw a borrowed coin (attack or use) and lead them into the ring. */
    static final class Niffler extends Game {
        final List<Prop> beasts = new ArrayList<>(), coinProps = new ArrayList<>(); final List<V> coins = new ArrayList<>(); final List<Integer> flee = new ArrayList<>(); final Set<Integer> in = new HashSet<>(); V ring; int left, wait;
        void begin() {
            ring = at(0, 0, 4); Prop k = prop("mark", ring.add(0, 0.05, 0), color()); k.scale(2.6); left = (int) Math.ceil(r.i("coins", 6) * ease());
            for (int i = 0; i < r.i("nifflers", 3); i++) { V v = at((i - 1.5) * 3 + 0.5, 0, -4 + rnd(3)); beasts.add(prop("mob:niffler", v)); flee.add(0); }
        }
        void tick() {
            if (wait > 0) wait--;
            for (int c = coins.size() - 1; c >= 0; c--) for (Pupil p : pupils) if (p.pos().flatDist(coins.get(c)) < 0.9 && c < coins.size()) { coins.remove(c); drop(coinProps.remove(c)); left++; break; }
            for (int i = 0; i < beasts.size(); i++) {
                if (in.contains(i)) continue;
                Prop b = beasts.get(i); V at = b.pos(); Pupil near = null; for (Pupil p : pupils) if (p.pos().flatDist(at) < (p.sneaking() ? 1.8 : 3)) near = p;
                if (flee.get(i) > 0) flee.set(i, flee.get(i) - 1);
                int c = -1; double best = 12; for (int k = 0; k < coins.size(); k++) if (coins.get(k).flatDist(at) < best) { best = coins.get(k).flatDist(at); c = k; }
                if (near != null && flee.get(i) == 0 && c >= 0) { flee.set(i, 30); if (best < 2) { coins.remove(c); drop(coinProps.remove(c)); miss(at.add(0, 0.6, 0), "niffler"); if (m.game() != this) return; continue; } }
                V to = flee.get(i) > 0 && near != null ? at.add(at.sub(near.pos()).flat().norm()) : c >= 0 ? coins.get(c) : null;
                if (to != null) { V n = clampRoom(at.towards(new V(to.x(), at.y(), to.z()), flee.get(i) > 0 ? 0.24 : 0.17)); b.yaw(n.sub(at).yaw()); b.pos(n); }
                if (c >= 0 && coins.get(c).flatDist(b.pos()) < 0.5) { boolean home = b.pos().flatDist(ring) < 2.7; coins.remove(c); drop(coinProps.remove(c)); a.sound("mastery.coin", at, 0.8, 1.4); if (home) { in.add(i); b.state(1); good(at.add(0, 0.7, 0), color()); } }
            }
            if (in.size() == beasts.size()) { m.grade(Math.max(0, 1 - left)); pass(); return; }
            if (left == 0 && coins.isEmpty()) { miss(ring, "coins"); if (m.game() == this) fail("coins"); }
        }
        private V clampRoom(V v) { V d = v.sub(o); return o.add(side.mul(Math.clamp(d.dot(side), -5.8, 5.8))).add(f.mul(Math.clamp(d.dot(f), -5.8, 5.8))).add(0, v.y() - o.y(), 0); }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (in == Input.WARD || wait > 0 || left <= 0) return true;
            left--; wait = 6; V v = clampRoom(floorHit(p, o.y() + 0.1, 10)); coins.add(v); coinProps.add(prop("item:coin", v)); a.sound("mastery.coin", v, 0.8, 1); a.beam(p.eye().add(0, -0.3, 0), v, 0xFFFFD24A, 6); if (left <= 2) p.say("niffler.left", left);
            return true;
        }
        double progress() { return this.in.size() / (double) beasts.size(); }
    }

    /** The frightened foal: head low = kneel, ears back = turn away, nose out = offer food. */
    static final class Foal extends Game {
        static final int CALM = 0, KNEEL = 1, AWAY = 2, OFFER = 3;
        Prop foal; List<V> way = new ArrayList<>(); final List<Prop> posts = new ArrayList<>(); int i, mood, until, hold; Pupil lead;
        void begin() { foal = prop("mob:foal", at(-3, 0, -4)); double[][] p = {{4, -4}, {4, 3}, {-3, 3.5}, {-4, -1}, {1, -1}, {0, 4.6}}; for (int k = 0; k < Math.min(p.length, r.i("legs", 6)); k++) { V v = at(p[k][0], 0, p[k][1]); way.add(v); posts.add(prop("mark", v.add(0, 0.05, 0), color())); } }
        void tick() {
            lead = owner(i); for (int k = 0; k < posts.size(); k++) posts.get(k).state(k == i ? 1 : k < i ? 2 : 0);
            if (mood == CALM) {
                double d = lead.pos().flatDist(foal.pos());
                if (lead.sprinting() && moved(lead) > 0.15 && d < 8) { scare(); miss(foal.pos().add(0, 1.4, 0), "sprint"); return; }
                if (d > 2 && d < 9) { V n = foal.pos().towards(lead.pos(), 0.13); foal.yaw(n.sub(foal.pos()).yaw()); foal.pos(n); }
                if (i < way.size() && foal.pos().flatDist(way.get(i)) < 2.4) { good(way.get(i).add(0, 1, 0), color()); i++; if (i >= way.size()) { a.burst("heal", foal.pos().add(0, 1.2, 0), 0xFFF08AA0, 1.2); pass(); return; } if (i % 2 == 1) scare(); }
                return;
            }
            boolean away = V.angle(lead.look().flat(), foal.pos().sub(lead.pos()).flat()) > 100;
            if (mood == KNEEL && lead.sneaking() && !away || mood == AWAY && away) { if (++hold > 14) calm(); } else hold = 0;
            if (t > until && mood != CALM) { until = t + (int) (80 * ease()); miss(foal.pos().add(0, 1.4, 0), "foal" + mood); }
        }
        private void scare() { mood = 1 + rnd(3); hold = 0; until = t + (int) (80 * ease()); foal.state(mood); a.sound("mastery.beast_alert", foal.pos(), 1, 1.4); owner(i).say("foal." + mood); }
        private void calm() { mood = CALM; foal.state(0); good(foal.pos().add(0, 1.2, 0), color()); }
        boolean input(Pupil p, Input in, boolean sneak) { if (mood == CALM || p != lead || in == Input.WARD) return true; if (mood == OFFER && p.pos().dist(foal.pos()) < 9) { a.sound("mastery.eat", foal.pos(), 0.8, 1.3); calm(); } else miss(foal.pos().add(0, 1.4, 0), "foal" + mood); return true; }
        double progress() { return i / (double) way.size(); }
    }

    /** Tracks: fresh prints show their toes and a broken twig; old ones point back at you. */
    static final class Tracks extends Game implements Machine.Timed {
        List<V> path; int i = 0; final List<Prop> prints = new ArrayList<>(); final List<V> decoys = new ArrayList<>(); final List<Prop> old = new ArrayList<>(); double seconds;
        void begin() { path = a.path(r.s("path", "exam.tracks")); seconds = Math.max(r.d("time", 180), wayTime(pupils.get(0).pos(), path, 2) + 45); show(); }
        public double seconds() { return seconds; }
        private void show() {
            for (Prop p : old) drop(p); old.clear(); decoys.clear(); V to = path.get(i), from = i == 0 ? pupils.get(0).pos() : path.get(i - 1), d = to.sub(from).flat().norm(); if (d.len() < .5) d = f;
            for (int k = 1; k <= 3; k++) { Prop p = prop("item:track_fresh", a.ground(from.lerp(to, k / 3.0)).add(0, 0.05, 0)); p.yaw(d.yaw()); prints.add(p); }
            if (i > 0) for (int s = -1; s <= 1; s += 2) { V side = from.add(d.mul(4)).add(d.right().mul(s * 4.5)); decoys.add(side); Prop p = prop("item:track_old", a.ground(side).add(0, 0.05, 0)); p.yaw(d.yaw() + 180 + s * 20); old.add(p); }
        }
        void tick() {
            for (Pupil p : pupils) {
                for (int k = 0; k < decoys.size(); k++) if (decoys.get(k) != null && decoys.get(k).flatDist(p.pos()) < 1.4 && path.get(i).flatDist(p.pos()) > 2.6) { decoys.set(k, null); miss(p.pos().add(0, 0.5, 0), "track"); if (m.game() != this) return; }
                if (p.pos().dist(path.get(i)) < 3) { good(path.get(i).add(0, 0.6, 0), color()); if (++i >= path.size()) { Prop h = prop("mob:hippogriff", a.ground(path.get(path.size() - 1).add(f.mul(3)))); h.state(2); pass(); return; } show(); return; }
            }
        }
        double progress() { return i / (double) path.size(); }
    }

    /** Beast Speaker: spiders follow a thrown lure, not you, as long as you give them one. */
    static final class Lure extends Game {
        List<V> path; final List<Prop> spiders = new ArrayList<>(); final List<V> home = new ArrayList<>(); V lure; Prop lureProp; int lureEnd, wait; final Map<Pupil, Integer> at = new HashMap<>(), grace = new HashMap<>();
        void begin() { path = a.path(r.s("path", "")); for (int i = 1; i < path.size() - 1; i++) if (i % 2 == 1 || path.size() < 5) { home.add(path.get(i)); spiders.add(prop("mob:acromantula", path.get(i))); } }
        void tick() {
            if (wait > 0) wait--; if (lure != null && t > lureEnd) { lure = null; drop(lureProp); }
            for (int i = 0; i < spiders.size(); i++) {
                Prop s = spiders.get(i); V v = s.pos(), to = lure != null && lure.flatDist(v) < 14 ? lure : home.get(i).add(Math.sin(t * 0.03 + i) * 1.5, 0, Math.cos(t * 0.03 + i) * 1.5);
                if (v.flatDist(to) > 0.8) { V n = v.towards(new V(to.x(), v.y(), to.z()), lure == to ? 0.26 : 0.08); s.yaw(n.sub(v).yaw()); s.pos(n); }
            }
            for (Pupil p : pupils) {
                int k = at.getOrDefault(p, 0); if (k < path.size() && p.pos().dist(path.get(k)) < 3.2) { at.put(p, k + 1); if (k + 1 >= path.size()) { pass(); return; } p.say("lure.next"); }
                if (k < path.size() && t % 20 == 0) a.burst("sparkle", path.get(Math.min(k, path.size() - 1)).add(0, 1.2, 0), color(), 0.5);
                if (grace.getOrDefault(p, 0) > t) continue;
                for (Prop s : spiders) if (s.pos().dist(p.pos()) < 2) { V back = path.get(Math.max(0, k - 2)); warp(p, back, p.look().yaw()); grace.put(p, t + 60); miss(back.add(0, 1, 0), "spider"); if (m.game() != this) return; break; }
            }
        }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (in == Input.WARD || wait > 0) return true; wait = 24; drop(lureProp); double y = path.get(Math.min(at.getOrDefault(p, 0), path.size() - 1)).y(); lure = floorHit(p, y + 0.1, 12); lureEnd = t + (int) (110 * ease()); lureProp = prop("item:roast", lure); a.sound("mastery.whoosh", p.pos(), 0.7, 1); a.beam(p.eye().add(0, -0.3, 0), lure, 0xFFC08050, 6); return true;
        }
        double progress() { double b = 0; for (Pupil p : pupils) b = Math.max(b, at.getOrDefault(p, 0)); return b / path.size(); }
    }
}
