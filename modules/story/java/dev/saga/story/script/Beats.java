package dev.saga.story.script;

import dev.saga.core.api.Subject;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.*;

/** The verbs of the story. Scenes in chapter/ and side/ are put together from these. */
public final class Beats {
    private Beats() {}
    public interface Pick { void on(World w, Hero h, int choice); }

    /** True if h looks at this point (within a hand's breadth, more tolerant when near) and it is in range. */
    public static boolean aims(Hero h, Vec3 at, double range, double width) {
        Vec3 d = at.subtract(h.eye()); double along = d.dot(h.look());
        return along > 0 && along < range && d.subtract(h.look().scale(along)).length() < width || d.length() < 2.2;
    }
    public static Vec3 toward(Vec3 a, Vec3 b, double step) { Vec3 d = b.subtract(a); double l = d.length(); return l <= step ? b : a.add(d.scale(step / l)); }

    /** The nearest point with a block of room around it. */
    public static Vec3 air(Vec3 v, Predicate<Vec3> solid) {
        Predicate<Vec3> room = q -> { for (int x = -1; x <= 1; x++) for (int y = 0; y <= 2; y++) for (int z = -1; z <= 1; z++) if (solid.test(q.add(x, y, z))) return false; return true; };
        if (room.test(v)) return v;
        for (int r = 2; r <= 14; r += 2) for (int k = 0; k < 9; k++) { Vec3 q = k == 0 ? v.add(0, r, 0) : v.add(Math.round(Math.cos(k * Math.PI / 4) * r), 0, Math.round(Math.sin(k * Math.PI / 4) * r)); if (room.test(q)) return q; }
        return v;
    }
    /** Does something at once. */
    static final class Run extends Beat {
        private final Consumer<World> c; Run(Consumer<World> c) { this.c = c; }
        @Override protected void start() { c.accept(w); }
        @Override protected boolean tick() { return true; }
    }
    public static class Wait extends Beat {
        final int ticks; public Wait(int ticks) { this.ticks = ticks; }
        @Override protected boolean tick() { return age >= ticks; }
        @Override public boolean waits() { return true; }
    }
    /** Lines spoken while the players keep control. */
    public static class Say extends Beat {
        final Function<World, String> scene;
        public Say(String s) { this(w -> s); }
        public Say(Function<World, String> s) { scene = s; }
        private int len;
        @Override protected void start() { String s = scene.apply(w); len = s == null ? 0 : w.length(s); if (s != null) w.say(track.audience(), s); }
        @Override protected boolean tick() { return age >= len; }
        @Override public boolean waits() { return true; }
    }
    /** The voice in the glass. Two players each hear their own version ("scene_a", "scene_b"), and neither knows what the other was told. */
    public static class Whisper extends Beat {
        final String scene; private int len;
        public Whisper(String scene) { this.scene = scene; }
        @Override protected void start() {
            len = 0; List<Hero> all = track.audience();
            for (int k = 0; k < all.size(); k++) { String own = scene + (k == 0 ? "_a" : "_b"), s = all.size() > 1 && w.has(own) ? own : scene; w.say(List.of(all.get(k)), s); len = Math.max(len, w.length(s)); }
        }
        @Override protected boolean tick() { return age >= len; }
        @Override public boolean waits() { return true; }
    }
    /** A camera scene with lines. Nobody can be hurt or fail here. */
    public static class Cut extends Say {
        final Function<World, double[][]> keys; public Cut(String s, Function<World, double[][]> keys) { super(s); this.keys = keys; }
        @Override protected void start() { super.start(); w.camera(track.audience(), keys.apply(w)); }
        @Override public boolean quiet() { return true; }
        @Override public boolean holds() { return true; }
        @Override public boolean deadly(Hero h) { return true; }
    }

    /** Speak to a person. One player is enough unless all() is set. */
    public static class Talk extends Beat {
        final String who; final BiFunction<World, Hero, String> scene; String marker; Pick pick; boolean all; private final Set<UUID> done = new HashSet<>();
        public Talk(String who, String scene) { this(who, (w, h) -> scene); }
        public Talk(String who, BiFunction<World, Hero, String> scene) { this.who = who; this.scene = scene; }
        /** Puts the person there first. */
        public Talk at(String m) { marker = m; return this; }
        public Talk pick(Pick p) { pick = p; return this; }
        public Talk all() { all = true; return this; }
        @Override protected void start() { done.clear(); if (marker != null) w.place(who, marker); }
        Vec3 spot() {
            Vec3 at = w.where(who);
            if (at == null) { if (marker == null && track.present().isEmpty()) return track.place(); Hero h = track.audience().getFirst(); w.place(who, marker != null ? w.at(marker) : w.ground(h.pos().add(h.look().multiply(3, 0, 3))), h.pos()); at = w.where(who); }
            return at == null ? heroes().getFirst().pos() : at;
        }
        @Override protected boolean tick() { if (age % 40 == 2) spot(); if (done.isEmpty()) first = age; return !done.isEmpty() && (!all || age - first > 1800 || track.audience().stream().allMatch(h -> done.contains(h.id()) || h.busy())); }
        @Override public boolean talk(Hero h, String x) {
            if (!x.equals(who)) return false;
            if (done.contains(h.id())) return false;                   // he has nothing new to say: a chat, a quest or a service instead
            if (!track.talking.add(h.id())) return true;
            w.open(h, who, scene.apply(w, h), i -> {
                track.talking.remove(h.id()); if (!live()) return;
                if (i < 0 && pick != null) return;                 // left without an answer: ask again
                if (pick != null) { if (!all && !done.isEmpty()) return; pick.on(w, h, i); }
                done.add(h.id());
            });
            return true;
        }
        /** Minute and a half for the second player, then the scene goes on. */
        private int first;
        @Override public List<Todo> todoFor(Hero h) { return List.of(done.contains(h.id()) ? Todo.wait_() : todo().getFirst()); }
        @Override protected void skipped() { if (pick != null) for (Hero h : heroes()) if (!done.contains(h.id())) { pick.on(w, h, 0); if (!all) return; } }
        @Override public List<Todo> todo() { Vec3 at = w.where(who); return List.of(Todo.of(Todo.Act.TALK, at == null ? marker == null ? heroes().getFirst().pos() : w.at(marker) : at, who)); }
    }

    /** Something every player present does for himself. */
    public static class Each extends Beat {
        final BiPredicate<World, Hero> ok; final BiFunction<World, Hero, Todo> act; BiPredicate<Hero, String> onTalk = (h, s) -> false, onUse = (h, s) -> false; Runnable setup = () -> {};
        public Each(BiPredicate<World, Hero> ok, BiFunction<World, Hero, Todo> act) { this.ok = ok; this.act = act; }
        public Each onTalk(BiPredicate<Hero, String> f) { onTalk = f; return this; }
        public Each onUse(BiPredicate<Hero, String> f) { onUse = f; return this; }
        /** Those who are elsewhere are not waited for once somebody is ready; they find the same thing later. */
        private int since = -1;
        private boolean far(Hero h) { Vec3 at = act.apply(w, h).at(); return at != null && h.pos().distanceTo(at) > 64; }
        @Override protected boolean tick() {
            List<Hero> l = heroes(); if (l.stream().noneMatch(h -> ok.test(w, h))) { since = -1; return false; } if (since < 0 || since > age) since = age;
            return age - since > 1800 || l.stream().allMatch(h -> h.busy() || ok.test(w, h) || far(h));                 // a minute and a half for somebody who only stands there
        }
        @Override public boolean talk(Hero h, String who) { return onTalk.test(h, who); }
        @Override public boolean use(Hero h, String prop) { return onUse.test(h, prop); }
        @Override public List<Todo> todo() { return heroes().stream().filter(h -> !ok.test(w, h)).map(h -> act.apply(w, h)).distinct().limit(3).toList(); }
        @Override public List<Todo> todoFor(Hero h) { return List.of(ok.test(w, h) ? Todo.wait_() : act.apply(w, h)); }
    }

    /** Go somewhere. */
    public static class Reach extends Beat {
        final Function<World, Vec3> where; final double r; boolean all; private int first;
        public Reach(String marker, double r) { this(w -> w.at0(marker), r); }
        public Reach(Function<World, Vec3> at, double r) { where = at; this.r = r; }
        /** Waits for everybody, 40 seconds at the most. */
        public Reach all() { all = true; return this; }
        @Override protected void start() { first = -1; }
        @Override protected boolean tick() {
            int n = near(where.apply(w), r).size(); if (n == 0) return false; if (first < 0) first = age;
            return !all || n >= track.audience().stream().filter(h -> !h.busy()).count() || age - first > 800;
        }
        @Override public List<Todo> todo() { return List.of(Todo.go(where.apply(w))); }
    }

    /** "a|b|c" gives every spot a model of its own, in the order of the spots. */
    static String model(String models, Map<String, String> spots, String id) { String[] m = models.split("\\|"); return m[Math.min(m.length - 1, new ArrayList<>(spots.keySet()).indexOf(id))]; }

    /** Look closely at some things, in any order. Each may have lines of its own: "&lt;scene&gt;.&lt;id&gt;". */
    public static class Inspect extends Beat {
        final String scene, model; final Map<String, String> spots = new LinkedHashMap<>(); final Set<String> seen = new HashSet<>(); int need; private int until; float size = .6f; int color = 0xFFFFD98A; double lift = .9; BiConsumer<World, String> on;
        public Inspect(String scene, String model, String... idAndMarker) { this.scene = scene; this.model = model; for (int i = 0; i < idAndMarker.length; i += 2) spots.put(idAndMarker[i], idAndMarker[i + 1]); need = spots.size(); }
        public Inspect need(int n) { need = n; return this; }
        public Inspect look(float size, int color, double lift) { this.size = size; this.color = color; this.lift = lift; return this; }
        public Inspect on(BiConsumer<World, String> c) { on = c; return this; }
        /** "marker#2" is the third point of a marker with several. */
        static Vec3 spot(World w, String m) {
            int o = m.indexOf('@'); if (o > 0) { String[] d = m.substring(o + 1).split(","); return spot(w, m.substring(0, o)).add(Double.parseDouble(d[0]), Double.parseDouble(d[1]), Double.parseDouble(d[2])); }       // so many blocks from a marker
            int i = m.indexOf('#'); if (i < 0) return w.at(m); List<Vec3> l = w.path(m.substring(0, i)); int n = Integer.parseInt(m.substring(i + 1)); return n < l.size() ? l.get(n) : w.beside(m.substring(0, i), n - l.size() + 1); }
        Vec3 pos(String id) { return spot(w, spots.get(id)).add(0, lift, 0); }
        @Override protected void start() { seen.clear(); until = 0; for (String id : spots.keySet()) w.prop(id, model(model, spots, id), pos(id), size, color, true, w.has("label." + id) ? id : null); }
        @Override protected void stop() { spots.keySet().forEach(w::drop); }
        @Override protected boolean tick() { return seen.size() >= need && age >= until; }
        @Override public boolean use(Hero h, String id) {
            if (!spots.containsKey(id) || !seen.add(id)) return false;
            w.fx("sparkle", pos(id), color, 1); w.sound("mastery.touch", pos(id), .6f, 1); w.drop(id);
            String s = scene + "." + id; if (w.has(s)) { w.say(List.of(h), s); until = age + w.length(s); } if (on != null) on.accept(w, id); return true;
        }
        @Override public boolean cast(Hero h, String spell) { for (String id : spots.keySet()) if (!seen.contains(id) && aims(h, pos(id), 12, .9)) return use(h, id); return false; }
        @Override public List<Todo> todo() { List<Todo> l = spots.keySet().stream().filter(i -> !seen.contains(i)).limit(3).map(i -> Todo.of(Todo.Act.USE, pos(i), i).count(seen.size(), need)).toList(); return l.isEmpty() || seen.size() >= need ? super.todo() : l; }
    }

    /**
     * A spell on one or more things. Any magic does after 40 seconds, a touch after 70. A click always has an answer: where "any" spell does, the hand does it too (somebody who has a
     * wand is first told to take it), otherwise the player reads what is missing.
     */
    public static class Cast extends Beat {
        final Set<String> spells; final String model; final Map<String, String> spots = new LinkedHashMap<>(); final Set<String> hit = new HashSet<>(); int need; float size = .8f; int color = 0xFFBFD8FF; double lift = 1; boolean stay; BiConsumer<World, String> on; private int wrong;
        private record Aside(String model, double x, double z, boolean gone) {}
        private final Map<String, Aside> asides = new HashMap<>(); private final Map<String, Float> sizes = new HashMap<>(); private final Map<String, Integer> moving = new HashMap<>(); private final Set<UUID> told = new HashSet<>(); private boolean hand; static final int GLIDE = 24;
        /** spells: "a|b"; "any" for every spell and the bolt. */
        public Cast(String spells, String model, String... idAndMarker) { this.spells = Set.of(spells.split("\\|")); this.model = model; for (int i = 0; i < idAndMarker.length; i += 2) spots.put(idAndMarker[i], idAndMarker[i + 1]); need = spots.size(); }
        public Cast look(float size, int color, double lift) { this.size = size; this.color = color; this.lift = lift; return this; }
        public Cast on(BiConsumer<World, String> c) { on = c; return this; }
        /** The things stay and light up. */
        public Cast stay() { stay = true; return this; }
        /** The bare hand does it as well as a wand. */
        public Cast hand() { hand = true; return this; }
        /** One of several things is larger or smaller than the others. */
        public Cast size(String id, float s) { sizes.put(id, s); return this; }
        /** Instead of vanishing this thing moves so many blocks away, looking like model (null: as before). gone: and is not there any more then. Whoever wrote the scene drops the others. */
        public Cast aside(String id, String model, double x, double z, boolean gone) { asides.put(id, new Aside(model, x, z, gone)); return this; }
        /** A door over the whole way: it stays, opens, and nobody has to stop in front of it. */
        private boolean gate(String id) { return model(model, spots, id).equals("gate"); }
        Vec3 pos(String id) { return Inspect.spot(w, spots.get(id)).add(0, lift, 0); }
        private Vec3 middle(String id) { return gate(id) ? pos(id).add(0, 1.2, 0) : pos(id); }
        private void put(String id, String model, boolean usable) { w.prop(id, model, pos(id), sizes.getOrDefault(id, size), color, usable, usable && w.has("label." + id) ? id : null); }
        @Override protected void start() { hit.clear(); moving.clear(); told.clear(); wrong = 0; for (String id : spots.keySet()) { put(id, model(model, spots, id), true); w.aim(id); } }
        @Override protected void stop() { if (!stay) for (String id : spots.keySet()) if (!hit.contains(id) || !gate(id) && (!asides.containsKey(id) || asides.get(id).gone)) w.drop(id); }
        @Override protected boolean tick() {
            for (var it = moving.entrySet().iterator(); it.hasNext(); ) {
                var e = it.next(); Aside a = asides.get(e.getKey()); double t = Math.min(1, (age - e.getValue()) / (double) GLIDE), q = a.gone ? t : t * (2 - t); w.moveProp(e.getKey(), pos(e.getKey()).add(a.x * q, 0, a.z * q));
                if (t >= 1) { it.remove(); if (a.gone) w.drop(e.getKey()); }
            }
            for (String id : spots.keySet()) if (gate(id) && !hit.contains(id)) { Vec3 at = pos(id); for (Hero h : heroes()) if (h.pos().multiply(1, 0, 1).distanceTo(at.multiply(1, 0, 1)) < 1.3 && Math.abs(h.pos().y - at.y) < 3) { done(id); break; } }
            return hit.size() >= need && moving.isEmpty();
        }
        boolean fits(Hero h, String spell) { return spells.contains("any") || spells.contains(spell) || age > 800 || wrong >= 4 || spells.stream().noneMatch(s -> h.has("spell:" + s)); }
        private void done(String id) {
            hit.add(id); Aside a = asides.get(id); w.fx("impact", middle(id), color, 1); w.sound("vfx.burst.impact", middle(id), .8f, 1);
            if (gate(id)) { w.lit(id, true); w.sound("story.door_open", middle(id), 1, 1); } else if (a != null) { put(id, a.model != null ? a.model : model(model, spots, id), false); moving.put(id, age); } else if (stay) w.lit(id, true); else w.drop(id);
            if (on != null) on.accept(w, id);
        }
        /** The spell this player is told to use: one he knows, if he knows one of them. */
        String wanted(Hero h) { return spells.contains("any") ? "any" : spells.stream().sorted().filter(s -> h.has("spell:" + s)).findFirst().orElse(spells.stream().sorted().findFirst().orElse("any")); }
        @Override public boolean cast(Hero h, String spell) {
            for (String id : spots.keySet()) if (!hit.contains(id) && aims(h, middle(id), 28, gate(id) ? 2.4 : 1.3)) { if (fits(h, spell)) done(id); else { wrong++; w.tell(h, "tell.wrong", wanted(h)); } return true; }
            return false;
        }
        @Override public boolean use(Hero h, String id) {
            if (!spots.containsKey(id)) return false; if (hit.contains(id)) return true;
            boolean wand = h.has("wand"); if (hand || age > 1400 || spells.contains("any") && (!wand || told.contains(h.id()))) { done(id); return true; }
            told.add(h.id()); w.tell(h, wand ? "tell.take_wand" : "tell.no_wand", wanted(h)); return true;
        }
        @Override public List<Todo> todo() { String s = spells.iterator().next(); return spots.keySet().stream().filter(i -> !hit.contains(i)).limit(3).map(i -> Todo.of(Todo.Act.CAST, middle(i), s).count(hit.size(), need)).toList(); }
    }

    /** Touch things in the right order. */
    public static class Order extends Beat {
        final String model, note; final List<String> markers; final int[] order; private int i, misses, show; double lift = 1;
        public Order(String model, String note, List<String> markers, int... order) { this.model = model; this.note = note; this.markers = markers; this.order = order; }
        String pid(int k) { return track.id + "." + name + k; }
        Vec3 pos(int k) { return Inspect.spot(w, markers.get(k)).add(0, lift, 0); }
        @Override protected void start() { i = 0; show = 20; for (int k = 0; k < markers.size(); k++) w.prop(pid(k), model, pos(k), .7f, 0xFF9FE0B0, true, null); }
        @Override protected void stop() { for (int k = 0; k < markers.size(); k++) w.drop(pid(k)); }
        private void tone(int k, float vol) { w.sound(note, pos(k), vol, .7f + .17f * k); w.fx("sparkle", pos(k), 0xFF9FE0B0, 1); }
        @Override protected boolean tick() {
            if (show > 0 && (show += 2) % 16 == 0) { int n = show / 16 - 2; if (n >= 0 && n < order.length) { tone(order[n], 1); w.lit(pid(order[n]), true); } if (n > 0 && n <= order.length) w.lit(pid(order[n - 1]), false); if (n >= order.length) show = -400; }
            else if (show < 0 && (show += 2) == 0) show = 2;      // the tune comes again
            return i >= order.length;
        }
        @Override public boolean use(Hero h, String id) {
            for (int k = 0; k < markers.size(); k++) if (pid(k).equals(id)) {
                if (i >= order.length) return true;               // two quick clicks, or two players: it is solved already
                tone(k, 1); if (order[i] == k) { i++; w.lit(id, true); } else { i = 0; misses++; show = 2; for (int j = 0; j < markers.size(); j++) w.lit(pid(j), false); if (misses == 2 && w.has("hint." + id())) w.say(track.audience(), "hint." + id()); }
                return true;
            }
            return false;
        }
        @Override public boolean cast(Hero h, String s) { for (int k = 0; k < markers.size(); k++) if (aims(h, pos(k), 12, .7)) return i < order.length && use(h, pid(k)); return false; }
        @Override public List<Todo> todo() { return i >= order.length ? super.todo() : List.of(Todo.of(Todo.Act.USE, pos(order[i]), pid(order[i])).count(i, order.length)); }
    }

    /** Enemies in a place: until a number is beaten, or for a time. */
    public static class Fight extends Beat {
        final String kind, marker; final int count, cap; final double health; int seconds; private final List<Integer> live = new ArrayList<>(); private int spawned, beaten; private final Map<Integer, Integer> since = new HashMap<>(); boolean mild; IntConsumer onBeaten;
        public Fight(String kind, String marker, int count, int cap, double health) { this.kind = kind; this.marker = marker; this.count = count; this.cap = cap; this.health = health; }
        /** Holding out this long is enough. */
        public Fight hold(int seconds) { this.seconds = seconds; return this; }
        public Fight onBeaten(IntConsumer c) { onBeaten = c; return this; }
        /** While nobody is at the place, the others beat one enemy in this many seconds. */
        public Fight helpers(int seconds) { helpers = seconds; return this; }
        private int helpers;
        /** Enemies shine through walls. */
        public Fight lit() { lit = true; return this; }
        /** A light stands where the next enemy will appear, this many ticks ahead. */
        public Fight scouts(int ticks) { ahead = ticks; return this; }
        /** Something swoops down every so many seconds and carries one enemy off. */
        public Fight swoop(int seconds) { swoop = seconds; return this; }
        private boolean lit; private int ahead, swoop, due; private Vec3 next;
        /** What was chosen before the battle stands at the gate for everybody to see. snares: pods that close round whoever steps on them. walls: barricades that stop those who come near, get broken, and stand again after Reparo. */
        public Fight works(int snares, int walls, String planter) { this.snares = snares; this.walls = walls; this.planter = planter; return this; }
        private int snares, walls; private String planter; private final List<Vec3> pods = new ArrayList<>(), barr = new ArrayList<>(); private int[] shut, whole, gnawed; private boolean peeves, told;
        private static final String[] STATE = {"barricade_down", "barricade_hurt", "barricade"};
        private String pod(int i) { return track.id + "." + name + ".snare" + i; }
        private String wall(int i) { return track.id + "." + name + ".wall" + i; }
        private void showPod(int i) { w.prop(pod(i), shut[i] > 0 ? "snare_shut" : "snare", pods.get(i), 1.1f, 0xFFFFFFFF, false, null); }
        private void showWall(int i) { w.prop(wall(i), STATE[whole[i]], barr.get(i), 2.1f, 0xFFFFFFFF, whole[i] < 2, whole[i] < 2 ? "reparo" : null); if (whole[i] < 2) w.aim(wall(i)); }
        private void raise() {
            pods.clear(); barr.clear(); Vec3 c = w.at0(marker); peeves = told = false;
            for (int i = 0; i < snares; i++) { double a = i * 2.4 + .7, r = 4 + i % 3 * 1.6; pods.add(w.ground(c.add(Math.cos(a) * r, 0, Math.sin(a) * r))); }
            for (int i = 0; i < walls; i++) { double a = Math.PI * 2 * i / walls + .3; barr.add(w.ground(c.add(Math.cos(a) * 7.5, 0, Math.sin(a) * 7.5))); }
            shut = new int[snares]; whole = new int[walls]; gnawed = new int[walls]; Arrays.fill(whole, 2); for (int i = 0; i < snares; i++) showPod(i); for (int i = 0; i < walls; i++) showWall(i);
            if (snares > 0 && planter != null && w.where(planter) == null) { w.place(planter, w.ground(c.add(-2.5, 0, 2.5)), c); w.pose(planter, 2); }
        }
        private void clear() { for (int i = 0; i < pods.size(); i++) w.drop(pod(i)); for (int i = 0; i < barr.size(); i++) w.drop(wall(i)); pods.clear(); barr.clear(); w.drop(track.id + "." + name + ".peeves"); }
        private static double flat(Vec3 a, Vec3 b) { return Math.abs(a.y - b.y) > 2.5 ? 99 : Math.hypot(a.x - b.x, a.z - b.z); }
        private void works() {
            for (int i = 0; i < pods.size(); i++) {
                if (shut[i] > 0) { if (--shut[i] == 0) showPod(i); continue; }
                for (int f : live) if (w.alive(f) && flat(w.foeAt(f), pods.get(i)) < 1.3) { shut[i] = 200; w.hold(f, 90); showPod(i); w.fx("dust", pods.get(i).add(0, .5, 0), 0xFF5A8A3A, 1.2f); w.sound("mastery.turn", pods.get(i), 1, .6f); break; }
            }
            for (int i = 0; i < barr.size(); i++) {
                if (whole[i] == 0) continue; boolean near = false;
                for (int f : live) if (w.alive(f) && flat(w.foeAt(f), barr.get(i)) < 2.2) { near = true; if (age % 10 == 0) w.hold(f, 14); }
                if (!near || ++gnawed[i] < 90) continue;
                gnawed[i] = 0; whole[i]--; showWall(i); w.fx("rubble", barr.get(i).add(0, .8, 0), 0xFF8A6A4A, whole[i] == 0 ? 2.5f : 1.3f); w.sound("vfx.burst.explosion", barr.get(i), .5f, whole[i] == 0 ? .7f : 1.2f);
                if (!told) { told = true; w.say(heroes(), "c7_gates.reparo"); }
            }
        }
        /** Once in a battle, when one side is clearly losing, something green falls from above on exactly that side. He takes no sides. */
        private void peeves() {
            if (peeves || snares == 0 || age < 200 || live.isEmpty() || near(w.at0(marker), 32).isEmpty()) return; boolean them = beaten * 3 >= total() * 2, us = fails > 0 || live.size() >= limit() && age > 900; if (!them && !us) return;
            peeves = true; Vec3 at; if (them) { int f = live.getFirst(); at = w.foeAt(f); w.hold(f, 120); } else { Hero h = near(w.at0(marker), 32).getFirst(); at = h.pos(); w.push(h, at.add(.3, 0, .3), .4); w.screen(h, "low_light", 30); }
            String id = track.id + "." + name + ".peeves"; w.prop(id, "snare_shut", w.ground(at), 1.5f, 0xFFFFFFFF, false, null); w.fx("dust", at.add(0, 3, 0), 0xFF5A8A3A, 2); w.sound("mastery.turn", at, 1, .5f); w.say(heroes(), them ? "c7_gates.peeves_them" : "c7_gates.peeves_us");
        }
        /** Reparo, or any spell of the hand for those who have not learned it, puts a barricade together again. */
        @Override public boolean cast(Hero h, String s) {
            for (int i = 0; i < barr.size(); i++) if (whole[i] < 2 && Beats.aims(h, barr.get(i).add(0, .8, 0), 18, 1.5)) {
                if (!s.equals("reparo")) { if (live.stream().anyMatch(f -> w.alive(f) && Beats.aims(h, w.foeAt(f).add(0, 1.1, 0), 24, 1.2))) return false; if (h.has("spell:reparo")) { w.tell(h, "tell.wrong", "reparo"); return false; } }
                mend(i); return true;
            }
            return false;
        }
        private void mend(int i) { whole[i] = 2; gnawed[i] = 0; showWall(i); w.fx("sparkle", barr.get(i).add(0, 1, 0), 0xFFFFE0A0, 2); w.sound("mastery.good", barr.get(i), 1, .9f); }
        @Override public boolean use(Hero h, String p) { for (int i = 0; i < barr.size(); i++) if (p.equals(wall(i))) { if (whole[i] < 2) { if (h.has("spell:reparo")) w.tell(h, "tell.wrong", "reparo"); else mend(i); } return true; } return false; }
        private String scout() { return track.id + "." + name + ".scout"; }
        private Vec3 spot() {
            List<Vec3> l = marker.indexOf('#') > 0 ? List.of(w.at0(marker)) : w.path(marker); Vec3 at = l.get(w.rng().nextInt(l.size())); if (l.size() < 3) at = at.add(w.rng().nextInt(7) - 3, 0, w.rng().nextInt(7) - 3); return w.ground(at);
        }
        /** Falling here is not a failure: the player stands up again after a moment. */
        public Fight mild() { mild = true; return this; }
        int total() { double n = count * many() / (fails >= 4 ? 1.35 : 1); return Math.max(1, (int) Math.round(n)); }
        int limit() { return Math.min(16, (int) Math.ceil(cap * many())); }
        /** More enemies for more players, but fewer for each: 1.4 times for two, 1.9 for four, 2.7 for eight. */
        private double many() { return Math.pow(Math.max(1, track.present().size()), .485); }
        /** A fight is only fought where somebody is. */
        @Override public boolean waits() { return true; }
        @Override public boolean stays() { return true; }
        @Override Vec3 home() { return w.at0(marker); }
        /** Three quarters of what a try reached count for the next one: nobody has to hold out for the whole time at once. */
        private int kept, held;
        /** The same fight, made anew by a Case for the next try. */
        void after(Fight o) { kept = o.kept; held = o.held; beaten = o.beaten; age = o.age; }
        @Override protected void start() { raise(); live.clear(); since.clear(); next = null; due = 0; if (fails == 0) kept = held = 0; else { kept += (beaten - kept + 1) * 3 / 4; held += age * 3 / 4; } spawned = beaten = kept; }
        @Override protected void stop() { live.forEach(w::dismiss); live.clear(); clear(); if (next != null) w.drop(scout()); next = null; }
        @Override protected boolean tick() {
            for (Iterator<Integer> it = live.iterator(); it.hasNext(); ) {
                int f = it.next();
                if (!w.alive(f)) { it.remove(); beaten++; if (onBeaten != null) onBeaten.accept(beaten); }
                else if (age - since.get(f) > 1200 || w.at0(marker).distanceTo(w.foeAt(f)) > 70) { w.dismiss(f); it.remove(); spawned--; }   // lost somewhere: another one comes
            }
            int total = total(); works(); peeves();
            if (helpers > 0 && age % (helpers * 20) == 0 && !live.isEmpty() && near(w.at0(marker), 32).isEmpty()) { w.dismiss(live.removeFirst()); beaten++; }
            if (seconds > 0 && age + held >= seconds * 20 || seconds == 0 && beaten >= total) return true;
            if (swoop > 0 && age % (swoop * 20) == 0 && !live.isEmpty()) { int f = live.removeFirst(); w.swoop(w.foeAt(f)); w.dismiss(f); beaten++; }
            if (age % 16 == 0 && live.size() < limit() && (seconds > 0 || spawned < total)) {
                if (ahead > 0 && next == null) { next = spot(); due = age + ahead; w.prop(scout(), "way", next.add(0, .1, 0), 1.6f, 0xFFFFC24A, false, null); w.sound("mastery.miss", next, .6f, 1.6f); }
                if (age < due) return false;
                Vec3 at = next == null ? spot() : next; if (next != null) { w.drop(scout()); next = null; }
                int f = w.foe(kind, at, health / assist()); if (f >= 0) { live.add(f); since.put(f, age); if (lit) w.shine(f); } else beaten++;
                spawned++;
                // for a group the light shows where the first of several appears, otherwise they would wait for enemies
                for (int more = (int) Math.round(many()) - 1; more > 0 && live.size() < limit() && (seconds > 0 || spawned < total); more--) { int g = w.foe(kind, spot(), health / assist()); if (g >= 0) { live.add(g); since.put(g, age); if (lit) w.shine(g); } else beaten++; spawned++; }
            }
            return false;
        }
        @Override public boolean deadly(Hero h) { if (!mild && down(h)) { fail(h, null); return true; } w.screen(h, "fade", 30); w.push(h, w.at0(marker), 1.2); return true; }
        @Override public List<Todo> todo() {
            int f = live.stream().filter(w::alive).findFirst().orElse(-1); Todo t = f < 0 ? Todo.go(w.at0(marker)) : Todo.of(Todo.Act.FIGHT, w.foeAt(f), "" + f);
            return List.of(seconds > 0 ? t.count(Math.min(secs() + held / 20, seconds), seconds) : t.count(beaten, total()));
        }
    }

    /** People who walk behind the players to a place. */
    public static class Escort extends Beat {
        final List<String> who; final String to; final double speed; private final Set<String> home = new HashSet<>(); private String behind = "";
        public Escort(String to, double speed, String... who) { this.to = to; this.speed = speed; this.who = List.of(who); }
        @Override protected void start() { home.clear(); }
        @Override protected boolean tick() {
            if (age % 10 != 0) return home.size() >= who.size();
            Vec3 goal = w.at(to);
            for (String p : who) {
                Vec3 at = w.where(p); if (home.contains(p)) continue;
                if (at == null || at.distanceTo(goal) < 5) { home.add(p); continue; }
                Hero h = nearest(at); double d = h.pos().distanceTo(at);
                if (h.pos().distanceTo(goal) < 7 && d < 24) w.walk(p, goal, speed); else if (d < 14 && d > 2.5) w.walk(p, h.pos(), speed); else if (d >= 14 && d < 40 && age % 200 == 0) w.sound("mastery.pulse", at, .8f, 1);
                if (d < 14 && age > 1200) w.walk(p, goal, speed);
            }
            return home.size() >= who.size();
        }
        @Override public List<Todo> todo() {
            // once somebody is behind the line stays on them until they are fetched, so it does not jump to and fro
            Vec3 goal = w.at(to), lag = null; String last = behind; behind = "";
            for (String p : who) if (!home.contains(p) && w.where(p) != null && nearest(w.where(p)).pos().distanceTo(w.where(p)) > (p.equals(last) ? 6 : 12)) { lag = w.where(p); behind = p; if (p.equals(last)) break; }
            return List.of((lag != null ? Todo.go(lag) : Todo.go(goal)).count(home.size(), who.size()));
        }
    }

    /** Somebody leads the way along a marker path and waits for the players. */
    public static class Follow extends Beat {
        final String who; final Function<World, List<Vec3>> path; final double speed; String shy; private int i, scared;
        public Follow(String who, String path, double speed) { this(who, w -> w.path(path), speed); }
        public Follow(String who, Function<World, List<Vec3>> path, double speed) { this.who = who; this.path = path; this.speed = speed; }
        /** A spell that sends the guide back one step. */
        public Follow shy(String spell) { shy = spell; return this; }
        @Override protected void start() { i = 0; scared = 0; w.place(who, path.apply(w).getFirst(), null); }
        @Override public boolean cast(Hero h, String s) { if (!s.equals(shy)) return false; i = Math.max(0, i - 1); scared = age + 60; if (w.has("hint." + id())) w.say(List.of(h), "hint." + id()); return false; }
        @Override protected boolean tick() {
            List<Vec3> l = path.apply(w); Vec3 at = w.where(who); if (at == null) { w.place(who, l.get(Math.min(i, l.size() - 1)), null); return false; }
            if (age < scared || age % 6 != 0) return false;
            Hero h = nearest(at);
            if (i >= l.size()) return h.pos().distanceTo(l.getLast()) < 7;
            if (at.distanceTo(l.get(i)) < 2.6) i++;
            else if (h.pos().distanceTo(at) < 13 || h.pos().distanceTo(l.get(i)) < at.distanceTo(l.get(i))) w.walk(who, l.get(i), speed);
            if (h.pos().distanceTo(at) > 60) w.place(who, l.get(Math.min(i, l.size() - 1)), h.pos());
            return false;
        }
        @Override public List<Todo> todo() { Vec3 at = w.where(who); return List.of(Todo.of(Todo.Act.FOLLOW, at == null ? path.apply(w).getLast() : at, who)); }
    }

    /** A vehicle that takes everybody along a path: boats, the vault cart, the train. */
    public static class Ride extends Beat {
        final String model, path; final int ticks; final TreeMap<Double, Consumer<World>> cues = new TreeMap<>(); private double next; private int made; String look = "";
        public Ride(String model, String path, int ticks) { this.model = model; this.path = path; this.ticks = ticks; }
        /** Something that happens at this part (0 to 1) of the way. */
        public Ride cue(double t, Consumer<World> c) { cues.put(t, c); return this; }
        public static Vec3 along(List<Vec3> l, double t) {
            double sum = 0; for (int i = 1; i < l.size(); i++) sum += l.get(i).distanceTo(l.get(i - 1));
            double s = t * sum; for (int i = 1; i < l.size(); i++) { double d = l.get(i).distanceTo(l.get(i - 1)); if (s <= d && d > 0) return l.get(i - 1).lerp(l.get(i), s / d); s -= d; }
            return l.getLast();
        }
        String pid(int k) { return track.id + "." + name + k; }
        Vec3 seat(int k, double t) { return along(w.path(path), Math.max(0, t - .035 * k)); }
        private final Set<UUID> aboard = new HashSet<>();
        /** Who was at the landing when it left; everybody else goes on with what he is doing. */
        List<Hero> riders() { return heroes().stream().filter(h -> aboard.contains(h.id())).toList(); }
        @Override protected void start() { next = -1; age = 0; int k = 0; aboard.clear(); for (Hero h : heroes()) if (!h.busy() && h.pos().distanceTo(w.at(path)) < 40) aboard.add(h.id()); for (Hero h : riders()) { w.prop(pid(k), model, seat(k, 0), 1, 0xFFFFFFFF, true, null); if (h.pos().distanceTo(seat(k, 0)) > 6) w.hopTo(h, w.ground(seat(k, 0))); w.seat(h, pid(k++)); } made = k; }
        @Override protected void stop() { for (Hero h : heroes()) w.unseat(h); for (int k = 0; k < made; k++) w.drop(pid(k)); made = 0; }
        @Override protected boolean tick() {
            if (riders().isEmpty()) { stop(); start(); return false; }
            double t = Math.min(1, age / (double) ticks); int k = 0;
            for (Hero h : riders()) { if (!w.hasProp(pid(k))) w.prop(pid(k), model, seat(k, t), 1, 0xFFFFFFFF, true, null); w.moveProp(pid(k), seat(k, t)); if (h.pos().distanceTo(seat(k, t)) > 5 && age % 20 == 0) { w.hopTo(h, seat(k, t).add(0, .4, 0)); w.seat(h, pid(k)); } k++; }
            made = Math.max(made, k); track.place(seat(0, t));
            for (var e : cues.entrySet()) if (e.getKey() <= t && e.getKey() > next) e.getValue().accept(w);
            next = t; return t >= 1;
        }
        @Override public boolean holds() { return true; }
        @Override public boolean deadly(Hero h) { return true; }
        @Override public List<Todo> todo() { return riders().isEmpty() ? List.of(Todo.go(w.at(path))) : super.todo(); }
        @Override protected void skipped() { for (Hero h : track.movers()) w.hopTo(h, w.ground(w.path(path).getLast())); }
    }

    /** A fight of module bosses. */
    public static class Boss extends Beat {
        final String id, marker; final double r; private boolean won; private int idle, tries;
        public Boss(String id, String marker, double r) { this.id = id; this.marker = marker; this.r = r; patience = 900; }
        @Override protected void start() { won = false; idle = 100; tries = 0; }
        @Override public void event(Hero h, String what) { if (what.equals("boss." + id)) won = true; }
        @Override public boolean deadly(Hero h) { return false; }
        @Override public boolean holds() { return w.bossRunning(id); }
        @Override protected boolean tick() {
            if (won) return true;
            if (!w.bossExists(id)) { if (near(w.at(marker), r).isEmpty()) return false; if (w.has("absent." + id)) w.say(heroes(), "absent." + id); return true; }
            if (w.bossRunning(id)) { idle = 0; return false; }
            idle += 2; List<Hero> l = near(w.at(marker), r);
            if (l.isEmpty() || idle < 100) return false;
            idle = 0;
            if (!w.boss(id, near(w.at(marker), r + 24).stream().filter(h -> !h.busy()).toList()) && ++tries >= 6) return true;       // cannot be started here: the story does not stop for that
            return false;
        }
        @Override public List<Todo> todo() { return List.of(Todo.of(w.bossRunning(id) ? Todo.Act.BOSS : Todo.Act.GO, w.at(marker), id)); }
    }

    /** A lesson with its teacher. Module mastery picks the other version when this one is already known. */
    public static class Lesson extends Beat {
        final Subject s; final int n; final String scene; private int refused, idle; private boolean done, on;
        /** scene: what the teacher says before it begins, or null. */
        public Lesson(Subject s, int n, String scene) { this.s = s; this.n = n; this.scene = scene; patience = 420; }
        @Override protected void start() { done = on = false; refused = 0; idle = 0; }
        @Override public void event(Hero h, String what) { if (what.startsWith("lesson." + s.id() + ".")) done = true; }
        @Override public boolean deadly(Hero h) { return false; }
        @Override protected boolean tick() {
            if (done) return heroes().stream().noneMatch(Hero::busy) || age % 1200 == 0;
            if (on) { if (heroes().stream().anyMatch(Hero::busy)) idle = 0; else if ((idle += 2) > 200) on = false; }
            return refused >= 3;
        }
        @Override public boolean talk(Hero h, String who) {
            if (!who.equals(w.teacher(s))) return false; if (on || done || !track.talking.add(h.id())) return true;
            IntConsumer go = i -> { track.talking.remove(h.id()); if (!live() || on) return; if (w.lesson(h, s, n)) { on = true; idle = 0; } else if (++refused >= 3 && w.has("absent.lesson")) w.say(track.audience(), "absent.lesson"); };
            // Learned already, on one's own: the story takes it as it is. A repetition with something new in it is there for those who want it.
            IntConsumer known = i -> { if (i < 0 || !w.has("lesson.known") || !heroes().stream().filter(x -> !x.busy() && x.pos().distanceTo(h.pos()) < 64).allMatch(x -> w.passed(x, s, n))) { go.accept(i); return; } w.open(h, who, "lesson.known", k -> { if (k == 1 && live() && !on) { track.talking.remove(h.id()); done = true; } else if (k < 0) track.talking.remove(h.id()); else go.accept(k); }); };
            if (scene != null && refused == 0) w.open(h, who, scene, known); else known.accept(0);
            return true;
        }
        @Override public List<Todo> todo() { if (on) return List.of(Todo.of(Todo.Act.LESSON, null, s.id() + "." + n)); String t = w.teacher(s); Vec3 at = w.where(t); return List.of(Todo.of(Todo.Act.TALK, at == null ? w.at("npc." + t + ".1") : at, t)); }
    }

    /** Past somebody who walks up and down. Being seen means going back to the beginning. */
    public static class Sneak extends Beat {
        final String guard, patrol, from, goal, caught; final double sight; private int leg, dir, warn;
        public Sneak(String guard, String patrol, String from, String goal, double sight, String caught) { this.guard = guard; this.patrol = patrol; this.from = from; this.goal = goal; this.sight = sight; this.caught = caught; }
        public Sneak onCaught(BiConsumer<World, Hero> c) { onCaught = c; return this; }
        private BiConsumer<World, Hero> onCaught;
        private Vec3 last = Vec3.ZERO, face = new Vec3(1, 0, 0);
        @Override protected void start() { leg = 0; dir = 1; warn = 0; last = w.path(patrol).getFirst(); w.place(guard, last, null); if (fails > 0) for (Hero h : track.movers()) if (h.pos().distanceTo(w.at(from)) < 48) w.hop(h, from); }
        @Override protected boolean tick() {
            List<Vec3> l = w.path(patrol); Vec3 at = w.where(guard); if (at == null) { w.place(guard, l.getFirst(), null); return false; }
            if (l.size() > 1 && age % 6 == 0) { if (at.distanceTo(l.get(leg)) < 1.8) { if (leg + dir < 0 || leg + dir >= l.size()) dir = -dir; leg += dir; } w.walk(guard, l.get(leg), .75); }
            if (at.distanceTo(last) > .15) { face = at.subtract(last).normalize(); last = at; }
            double r = sight / (fails >= 4 ? 2 : fails >= 2 ? 1.4 : 1); boolean seen = false; Hero who = null;
            for (Hero h : heroes()) {
                if (h.busy() || h.unseen()) continue; Vec3 d = h.pos().subtract(at); double dist = d.length();
                boolean front = d.normalize().dot(face) > .35;
                if (dist < (front ? h.sneaking() ? r * .7 : r : h.sneaking() ? 1.2 : 2.6) && Math.abs(d.y) < 3) { seen = true; who = h; }
            }
            warn = seen ? warn + 2 : Math.max(0, warn - 1);
            if (warn == 6) w.sound("mastery.miss", at, 1, 1);
            if (warn > 16 && age > 60) {
                warn = 0; Hero h = who == null ? nearest(at) : who; if (onCaught != null) onCaught.accept(w, h);
                // only the one who was seen goes back; his friends are not sent away for it
                if (track.present().size() > 1) { fails++; if (caught != null) w.say(List.of(h), caught); w.screen(h, "fade", 50); w.hop(h, from); } else fail(h, caught);
                return false;
            }
            return !near(w.at(goal), 2.6).isEmpty();
        }
        @Override public List<Todo> todo() { return List.of(Todo.of(Todo.Act.SNEAK, w.at(goal), guard)); }
    }

    /** Through rings in order, on foot, in the water or in the air. */
    /** Nobody is left standing because he has no broom, or has lost it on the way. */
    static void brooms(Beat b) { if (b.age % 40 == 30) for (Hero h : b.heroes()) if (!h.flying()) b.w.lend(h); }
    /** To a place in the air. */
    public static class Flight extends Reach {
        public Flight(Function<World, Vec3> at, double r) { super(at, r); }
        @Override protected boolean tick() { brooms(this); return super.tick(); }
    }
    public static class Race extends Beat {
        final Function<World, List<Vec3>> path; final double r; final int seconds; final boolean fly; String rival; double rivalTime; private final Map<UUID, Integer> at = new HashMap<>(); private int first; public boolean won; BiConsumer<World, Boolean> on; String model = "ring";
        public Race(String path, double r, int seconds, boolean fly) { this(w -> w.path(path), r, seconds, fly); }
        public Race(Function<World, List<Vec3>> path, double r, int seconds, boolean fly) { this.path = path; this.r = r; this.seconds = seconds; this.fly = fly; }
        /** Somebody who flies the same way in this many seconds. */
        public Race rival(String who, double seconds) { rival = who; rivalTime = seconds; return this; }
        public Race on(BiConsumer<World, Boolean> c) { on = c; return this; }
        public Race look(String m) { model = m; return this; }
        /** Rings of a flight are moved out of rock and roofs. Looked at again now and then, because a far place is not loaded at first. */
        private List<Vec3> open;
        List<Vec3> gates() {
            if (!fly) return path.apply(w); if (open == null) open = path.apply(w).stream().map(w::air).toList();
            return open;
        }
        private void look() { List<Vec3> old = open; open = null; List<Vec3> l = gates(); for (int i = 0; i < l.size(); i++) if (old == null || i >= old.size() || !old.get(i).equals(l.get(i))) w.moveProp(pid(i), l.get(i).add(0, 1, 0)); }
        String pid(int i) { return track.id + "." + name + i; }
        @Override protected void start() { at.clear(); first = -1; won = false; open = null; List<Vec3> l = gates(); for (int i = 0; i < l.size(); i++) w.prop(pid(i), model, l.get(i).add(0, 1, 0), fly ? 3 : 1.6f, 0xFFFFD36B, false, null); }
        @Override protected void stop() { for (int i = 0; i < gates().size(); i++) w.drop(pid(i)); if (rival != null) w.release(rival); }
        @Override protected boolean tick() {
            if (fly && age % 60 == 0) look(); if (fly) brooms(this); List<Vec3> l = gates(); double grow = (1 + Math.min(3, fails) * .35) * (age > 2400 ? 2 : 1);
            for (Hero h : heroes()) { int i = at.getOrDefault(h.id(), 0); if (i < l.size() && h.pos().distanceTo(l.get(i)) < r * grow) { at.put(h.id(), ++i); w.fx("sparkle", l.get(i - 1), 0xFFFFD36B, 2); w.sound("mastery.good", h.pos(), .7f, .9f + .04f * i); if (i == l.size() && first < 0) { first = age; won = rival == null || first / 20.0 < rivalTime; } } }
            if (rival != null) w.place(rival, Ride.along(l, Math.min(1, age / 20.0 / rivalTime)), null);
            if (first >= 0 && (age - first > 600 || heroes().stream().allMatch(h -> h.busy() || at.getOrDefault(h.id(), 0) >= l.size()))) { if (on != null) on.accept(w, won); return true; }
            if (seconds > 0 && first < 0 && age > seconds * 20 * assist()) fail(heroes().getFirst(), null);
            return false;
        }
        @Override public List<Todo> todoFor(Hero h) { return List.of(mine(h)); }
        Todo mine(Hero h) { List<Vec3> l = gates(); int i = at.getOrDefault(h.id(), 0); return i >= l.size() ? Todo.wait_() : Todo.of(fly ? Todo.Act.FLY : Todo.Act.GO, l.get(i), pid(i)).count(i, l.size()); }
        @Override public List<Todo> todo() { return List.of(mine(heroes().stream().max(Comparator.comparingInt(h -> at.getOrDefault(h.id(), 0))).orElseThrow())); }
    }

    /** Steps on lit places to music. Missing one costs nothing. */
    public static class Dance extends Beat {
        final String centre, music; final int steps; private int i, hits, since; private Vec3 spot;
        public Dance(String centre, String music, int steps) { this.centre = centre; this.music = music; this.steps = steps; }
        @Override protected void start() { i = hits = 0; since = 0; spot = null; w.sound(music, w.at(centre), 1, 1); }
        @Override protected void stop() { w.drop(track.id + ".step"); w.hush(music); }
        @Override protected boolean tick() {
            if (spot == null || age - since > 90 || !near(spot, 1.3).isEmpty()) {
                if (spot != null && age - since <= 90) { hits++; w.fx("sparkle", spot, 0xFFBFE8FF, 1); w.sound("mastery.good", spot, .5f, 1 + .05f * hits); }
                if (i++ >= steps) return true;
                double a = Math.PI / 2 * w.rng().nextInt(4); Vec3 c = w.at(centre).add(Math.cos(a) * 3, 0, Math.sin(a) * 3); if (c.equals(spot)) c = w.at(centre).add(-Math.cos(a) * 3, 0, -Math.sin(a) * 3);
                spot = c; since = age; w.prop(track.id + ".step", "mark", spot.add(0, .06, 0), 1.6f, 0xFFBFE8FF, false, null);
            }
            return false;
        }
        @Override public List<Todo> todo() { return List.of(Todo.go(spot == null ? w.at(centre) : spot).count(Math.max(0, i - 1), steps)); }
    }

    /** Back and forth past a place. */
    public static class Passes extends Beat {
        final String path; final int times; private final Map<UUID, int[]> state = new HashMap<>(); BiConsumer<World, Integer> on;
        public Passes(String path, int times) { this.path = path; this.times = times; }
        public Passes on(BiConsumer<World, Integer> c) { on = c; return this; }
        Vec3 end(int k) { List<Vec3> l = w.path(path); return k == 0 ? l.getFirst() : l.size() > 1 ? l.getLast() : l.getFirst().add(7, 0, 0); }
        @Override protected void start() { state.clear(); }
        int best() { return state.values().stream().mapToInt(s -> s[1]).max().orElse(0); }
        @Override protected boolean tick() {
            for (Hero h : heroes()) for (int k = 0; k < 2; k++) if (h.pos().distanceTo(end(k)) < 2.8) { int[] s = state.computeIfAbsent(h.id(), x -> new int[]{-1, -1}); if (s[0] != k) { s[0] = k; s[1]++; if (s[1] > 0 && s[1] == best()) { w.sound("mastery.room_turn", h.pos(), .8f, .8f + .1f * s[1]); if (on != null) on.accept(w, s[1]); } } }
            return best() >= times;
        }
        @Override public List<Todo> todo() { var e = state.entrySet().stream().max(Comparator.comparingInt(x -> x.getValue()[1])).orElse(null); return List.of(Todo.go(end(e == null || e.getValue()[0] == 1 ? 0 : 1)).count(Math.max(0, best()), times)); }
    }

    /** Something another module reports through SagaEvents.HAPPENED. After a while a touch on the place is enough. */
    public static class Until extends Beat {
        final String what, marker; final int help; private boolean done;
        public Until(String what, String marker, int helpAfterSeconds) { this.what = what; this.marker = marker; help = helpAfterSeconds; }
        @Override protected void start() { done = false; }
        @Override protected void stop() { w.drop(id()); }
        @Override public void event(Hero h, String x) { if (x.equals(what)) done = true; }
        @Override protected boolean tick() { if (!done && age >= help * 20 && !w.hasProp(id())) w.prop(id(), "spark", w.at(marker).add(0, .6, 0), .6f, 0xFFE8C070, true, null); return done; }
        @Override public boolean use(Hero h, String p) { if (!p.equals(id())) return false; return done = true; }
        @Override public List<Todo> todo() { return List.of(w.hasProp(id()) ? Todo.of(Todo.Act.USE, w.at(marker).add(0, .6, 0), id()) : Todo.go(w.at(marker))); }
    }

    /** Look at points for a moment each. */
    public static class Gaze extends Beat {
        final Function<World, List<Vec3>> points; final int ticks; private int i, held; final double width; BiConsumer<World, Integer> on;
        public Gaze(Function<World, List<Vec3>> points, int ticks, double width) { this.points = points; this.ticks = ticks; this.width = width; }
        public Gaze on(BiConsumer<World, Integer> c) { on = c; return this; }
        @Override protected void start() { i = held = 0; }
        @Override protected void stop() { w.drop(id()); }
        @Override protected boolean tick() {
            List<Vec3> l = points.apply(w); if (i >= l.size()) return true; Vec3 p = l.get(i); boolean seen = false;
            for (Hero h : heroes()) if (aims(h, p, 200, width * Math.max(1, h.eye().distanceTo(p) / 12))) seen = true;
            if (!w.hasProp(id())) w.prop(id(), "glow", p, 1.2f, 0xFFDDE8FF, false, null); else if (age % 10 == 0) w.moveProp(id(), p);
            held = seen ? held + 2 : Math.max(0, held - 1);
            if (held >= ticks) { held = 0; w.sound("mastery.good", heroes().getFirst().pos(), .6f, 1 + .1f * i); if (on != null) on.accept(w, i); i++; }
            return i >= l.size();
        }
        @Override public List<Todo> todo() { List<Vec3> l = points.apply(w); return i >= l.size() ? super.todo() : List.of(Todo.of(near(l.get(i), 120).isEmpty() ? Todo.Act.GO : Todo.Act.LOOK, l.get(i), id()).count(i, l.size())); }
    }

    /** Pick a thing up and bring it to one or more places. */
    public static class Carry extends Beat {
        final String model, from; final List<String> stops; private UUID who; private int i; Vec3 lies; BiConsumer<World, Integer> on; float size = .8f;
        public Carry(String model, String from, String... stops) { this.model = model; this.from = from; this.stops = List.of(stops); }
        public Carry on(BiConsumer<World, Integer> c) { on = c; return this; }
        @Override protected void start() { who = null; i = 0; lies = Inspect.spot(w, from).add(0, .8, 0); w.prop(id(), model, lies, size, 0xFFFFFFFF, true, null); }
        @Override protected void stop() { w.drop(id()); }
        Hero holder() { return heroes().stream().filter(h -> h.id().equals(who)).findFirst().orElse(null); }
        @Override public boolean use(Hero h, String p) { if (!p.equals(id())) return false; if (who != null) { if (!who.equals(h.id())) w.tell(h, "tell.carried", null); return true; } who = h.id(); w.sound("mastery.touch", h.pos(), .8f, .8f); return true; }
        @Override protected boolean tick() {
            Hero h = holder(); if (h == null) { who = null; return false; }
            lies = h.pos().add(h.look().x * .9, 1, h.look().z * .9); w.moveProp(id(), lies);
            if (h.pos().distanceTo(Inspect.spot(w, stops.get(i))) < 2.6) { if (on != null) on.accept(w, i); i++; }
            return i >= stops.size();
        }
        @Override public List<Todo> todo() { return i >= stops.size() ? super.todo() : List.of(who == null ? Todo.of(Todo.Act.USE, lies, id()) : Todo.go(Inspect.spot(w, stops.get(i))).count(i, stops.size())); }
    }

    /** Choose among things that stand in the room; "count" of them. The scene reads the result with chosen(). */
    public static class Shelf extends Beat {
        final Map<String, String> spots = new LinkedHashMap<>(); final int count; final String model; public final List<String> chosen = new ArrayList<>(); BiConsumer<World, String> on; ToIntFunction<String> tint = s -> 0xFFFFD98A;
        public Shelf(int count, String model, String... idAndMarker) { this.count = count; this.model = model; for (int i = 0; i < idAndMarker.length; i += 2) spots.put(idAndMarker[i], idAndMarker[i + 1]); }
        public Shelf on(BiConsumer<World, String> c) { on = c; return this; }
        public Shelf tint(ToIntFunction<String> t) { tint = t; return this; }
        Vec3 pos(String id) { return Inspect.spot(w, spots.get(id)).add(0, 1, 0); }
        @Override protected void start() { chosen.clear(); for (String id : spots.keySet()) w.prop(id, model, pos(id), .8f, tint.applyAsInt(id), true, id); }
        @Override protected void stop() { spots.keySet().forEach(w::drop); }
        @Override protected boolean tick() { return chosen.size() >= count; }
        @Override public boolean use(Hero h, String id) { if (!spots.containsKey(id) || chosen.contains(id) || chosen.size() >= count) return false; chosen.add(id); w.lit(id, true); w.fx("sparkle", pos(id), 0xFFFFD98A, 1.5f); w.sound("mastery.good", pos(id), .8f, 1); if (on != null) on.accept(w, id); return true; }
        @Override protected void skipped() { for (String id : spots.keySet()) if (chosen.size() < count && !chosen.contains(id)) { chosen.add(id); if (on != null) on.accept(w, id); } }
        @Override public List<Todo> todo() { return spots.keySet().stream().filter(i -> !chosen.contains(i)).limit(3).map(i -> Todo.of(Todo.Act.USE, pos(i), i).count(chosen.size(), count)).toList(); }
    }
}
