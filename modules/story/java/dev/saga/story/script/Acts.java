package dev.saga.story.script;

import dev.saga.core.api.Subject;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.*;

/** Larger scenes with rules of their own. */
public final class Acts {
    private Acts() {}

    /** The way to the next place: walk, or accept the offer to be taken there when it is far. */
    public static class Way extends Beats.Reach {
        /** Offered once to each, as soon as he is free to answer. Later the menu takes a player there, when he wants to. */
        private final Set<UUID> asked = new HashSet<>(); private int next; private final String marker;
        public Way(String marker, double r) { super(marker, r); this.marker = marker; }
        @Override protected void start() { super.start(); next = 40; }
        private final Set<Hero> open = new HashSet<>();
        @Override protected void stop() { super.stop(); for (Hero h : open) w.unask(h, "ask.go"); open.clear(); }
        @Override protected boolean tick() {
            if (super.tick()) return true; for (Hero h : List.copyOf(open)) if (h.pos().distanceTo(w.at0(marker)) <= 70) { open.remove(h); w.unask(h, "ask.go"); }
            if (age >= next && age % 10 == 0) { for (Hero h : List.copyOf(heroes())) if (!h.busy() && h.pos().distanceTo(w.at0(marker)) > 70 && asked.add(h.id())) { open.add(h); w.ask(h, "ask.go", 30, a -> { open.remove(h); if (a == 1 && live() && heroes().stream().anyMatch(x -> x.id().equals(h.id()))) w.hop(h, marker); }); } }
            return false;
        }
    }

    /** One thing to use; it may answer with lines and a choice. */
    public static class Thing extends Beat {
        final String model, marker; final BiFunction<World, Hero, String> scene; Beats.Pick pick; boolean all, dark; double lift = 1; float size = .8f; int color = 0xFFFFFFFF; private final Set<UUID> done = new HashSet<>();
        public Thing(String model, String marker, String scene) { this(model, marker, (w, h) -> scene); }
        public Thing(String model, String marker, BiFunction<World, Hero, String> scene) { this.model = model; this.marker = marker; this.scene = scene; }
        public Thing pick(Beats.Pick p) { pick = p; return this; }
        public Thing all() { all = true; return this; }
        public Thing look(float size, int color, double lift) { this.size = size; this.color = color; this.lift = lift; return this; }
        Vec3 pos() { return Beats.Inspect.spot(w, marker).add(0, lift, 0); }
        @Override protected void start() { done.clear(); w.prop(id(), model, pos(), size, color, true, w.has("label." + id()) ? id() : null); }
        @Override protected void stop() { w.drop(id()); }
        private int first;
        @Override public List<Todo> todoFor(Hero h) { return List.of(done.contains(h.id()) ? Todo.wait_() : todo().getFirst()); }
        @Override protected boolean tick() { if (done.isEmpty()) first = age; return !done.isEmpty() && (!all || age - first > 1800 || track.audience().stream().allMatch(h -> h.busy() || done.contains(h.id()))); }
        private void done(Hero h, int i) { if (pick != null) pick.on(w, h, i); done.add(h.id()); }
        @Override public boolean use(Hero h, String p) {
            if (!p.equals(id())) return false;
            if (done.contains(h.id())) { w.tell(h, "tell.wait", null); return true; } String s = scene.apply(w, h); w.sound("mastery.touch", pos(), .8f, 1);
            if (s == null) { done(h, 0); return true; }
            if (!track.talking.add(h.id())) return true;
            w.open(h, "thing", s, i -> { track.talking.remove(h.id()); if (!live() || i < 0 && pick != null || !all && !done.isEmpty()) return; done(h, Math.max(0, i)); });
            return true;
        }
        @Override protected void skipped() { if (done.isEmpty() && pick != null) for (Hero h : heroes()) { pick.on(w, h, 0); if (!all) return; } }
        @Override public List<Todo> todo() { return List.of(Todo.of(Todo.Act.USE, pos(), id())); }
    }

    /** Two people, and time for only one of them. */
    public static class Either extends Beat {
        final String[] who; final String scene; final BiConsumer<World, String> on; private String chosen;
        public Either(String scene, BiConsumer<World, String> on, String... who) { this.scene = scene; this.on = on; this.who = who; }
        @Override protected void start() { chosen = null; }
        @Override protected boolean tick() { return chosen != null; }
        @Override public boolean talk(Hero h, String x) {
            if (!List.of(who).contains(x)) return false; if (chosen != null || !track.talking.add(h.id())) return true;
            w.open(h, x, scene + "." + x, i -> { track.talking.remove(h.id()); if (i == 0 && chosen == null && live()) { chosen = x; on.accept(w, x); } });
            return true;
        }
        @Override protected void skipped() { if (chosen == null) on.accept(w, who[0]); }
        @Override public List<Todo> todo() { return Arrays.stream(who).filter(x -> w.where(x) != null).map(x -> Todo.of(Todo.Act.TALK, w.where(x), x).text("task." + id() + "." + x)).toList(); }
    }

    /** Which beat it is gets decided when it begins. */
    public static class Case extends Beat {
        final Function<World, Beat> make; private Beat b;
        public Case(Function<World, Beat> make) { this.make = make; }
        @Override protected void start() { Beat was = b; if (was != null) fails = Math.max(fails, was.fails); b = make.apply(w); if (fails > 0 && was instanceof Beats.Fight o && b instanceof Beats.Fight n) n.after(o); b.name = b.name.isEmpty() ? name : name + "_" + b.name; b.track = track; b.w = w; b.fails = fails; b.begin(); }
        @Override protected boolean tick() { b.age += 2; boolean r = b.tick(); fails = Math.max(fails, b.fails); return r; }
        @Override protected void stop() { if (b != null) b.stop(); }
        @Override protected void skipped() { if (b != null) b.skipped(); }
        @Override void end() { b.end(); super.end(); }
        @Override public boolean talk(Hero h, String x) { return b != null && b.talk(h, x); }
        @Override public boolean use(Hero h, String x) { return b != null && b.use(h, x); }
        @Override public boolean cast(Hero h, String x) { return b != null && b.cast(h, x); }
        @Override public void event(Hero h, String x) { if (b != null) b.event(h, x); }
        @Override public boolean hit(Hero h, int f) { return b != null && b.hit(h, f); }
        @Override public boolean quiet() { return b != null && b.quiet(); }
        @Override public boolean deadly(Hero h) { return b == null || b.deadly(h); }
        @Override public boolean holds() { return b != null && b.holds(); }
        @Override public boolean waits() { return b != null && b.waits(); }
        @Override public boolean stays() { return b != null && b.stays(); }
        @Override boolean contains(Beat x) { return b != null && (b == x || b.contains(x)); }
        @Override public List<Todo> todo() { return b == null ? super.todo() : b.todo(); }
        public Beat inner() { return b; }
    }

    /** Several ways to the same end, side by side. The first one that is finished decides; its own "then" runs, and the others are cleared away. */
    public static class Or extends Beat {
        private final Beat[] ways; private Beat done;
        public Or(Beat... ways) { this.ways = ways; }
        private boolean ready;
        @Override boolean contains(Beat x) { for (Beat b : ways) if (b == x || b.contains(x)) return true; return false; }
        private void prepare() { if (ready) return; ready = true; for (Beat b : ways) { b.name = name + "_" + b.name; b.track = track; b.w = w; } }
        @Override protected void start() { prepare(); done = null; for (Beat b : ways) { b.fails = fails; b.begin(); } }
        @Override protected boolean tick() { for (Beat b : ways) { b.age += 2; if (b.tick()) { done = b; return true; } fails = Math.max(fails, b.fails); } return false; }
        @Override protected void stop() { if (ready) for (Beat b : ways) b.stop(); }
        @Override protected void skipped() { done = ways[0]; ways[0].skipped(); }
        @Override void end() { if (done != null) done.end(); super.end(); }
        @Override public boolean talk(Hero h, String x) { for (Beat b : ways) if (b.talk(h, x)) return true; return false; }
        @Override public boolean use(Hero h, String x) { for (Beat b : ways) if (b.use(h, x)) return true; return false; }
        @Override public boolean cast(Hero h, String x) { for (Beat b : ways) if (b.cast(h, x)) return true; return false; }
        @Override public void event(Hero h, String x) { for (Beat b : ways) b.event(h, x); }
        private List<Todo> each(java.util.function.Function<Beat, List<Todo>> f) { List<Todo> l = new ArrayList<>(); if (ready) for (Beat b : ways) for (Todo t : f.apply(b)) l.add(t.text() != null ? t : t.text("task." + b.id())); return l; }
        @Override public List<Todo> todo() { return each(Beat::todo); }
        @Override public List<Todo> todoFor(Hero h) { return each(b -> b.todoFor(h)); }
        @Override public List<Todo> hud(Hero h) { return each(b -> b.hud(h)); }
    }

    /** A spell at a person. */
    public static class Strike extends Beat {
        final String who, spell; final int times; private int n; BiConsumer<World, Hero> on;
        public Strike(String who, String spell, int times) { this.who = who; this.spell = spell; this.times = times; }
        public Strike on(BiConsumer<World, Hero> c) { on = c; return this; }
        private Hero last;
        @Override protected void start() { n = 0; last = null; }
        @Override protected boolean tick() { return n >= times; }
        @Override protected void skipped() { if (on != null) on.accept(w, heroes().getFirst()); }
        @Override void end() { if (on != null && last != null) on.accept(w, last); super.end(); }
        @Override public boolean cast(Hero h, String s) {
            Vec3 at = w.where(who); if (at == null || !Beats.aims(h, at.add(0, 1.1, 0), 20, 1.4)) return false;
            if (!s.equals(spell) && h.has("spell:" + spell) && age < 800) { w.tell(h, "tell.wrong", spell); return true; }
            struck(h, at); return true;
        }
        private void struck(Hero h, Vec3 at) { n++; last = h; w.fx("impact", at.add(0, 1.2, 0), 0xFFFF6A5A, 1); }
        /** A click on the person is answered too, and after a while a push is enough. */
        @Override public boolean talk(Hero h, String x) {
            if (!x.equals(who)) return false; Vec3 at = w.where(who); if (age > 1400 && at != null) struck(h, at); else w.tell(h, h.has("wand") ? "tell.take_wand" : "tell.no_wand", spell); return true;
        }
        @Override public List<Todo> todo() { Vec3 at = w.where(who); return List.of(at == null ? Todo.wait_() : Todo.of(Todo.Act.CAST, at.add(0, 1.1, 0), spell).count(n, times > 1 ? times : 0)); }
    }

    /**
     * A duel by touches. The rival raises the wand, and 18 ticks later the spell goes where you stood: step aside, or raise the ward.
     * Losing is allowed: after the last touch it simply counts who has more, unless must is set.
     */
    public static class Duel extends Beat {
        final String[] who; final String marker; final int touches; int mine, theirs; final double radius; private final int[] aim, stun; private final Vec3[] line; BiConsumer<World, Boolean> on; boolean must; private final Map<UUID, Integer> ward = new HashMap<>();
        public Duel(String marker, double radius, int touches, String... who) { this.marker = marker; this.radius = radius; this.touches = touches; this.who = who; aim = new int[who.length]; stun = new int[who.length]; line = new Vec3[who.length]; }
        public Duel on(BiConsumer<World, Boolean> c) { on = c; return this; }
        public Duel must() { must = true; return this; }
        Vec3 stand(int i) { double a = age / 90.0 + i * Math.PI + Math.sin(age / 37.0 + i); return w.at(marker).add(Math.cos(a) * radius * .55, 0, Math.sin(a) * radius * .55); }
        @Override protected void start() { mine = theirs = 0; for (int i = 0; i < who.length; i++) { aim[i] = -40 - 24 * i; stun[i] = 0; w.place(who[i], w.ground(stand(i)), heroes().getFirst().pos()); } }
        @Override protected void stop() { for (String x : who) w.pose(x, 0); }
        @Override public boolean deadly(Hero h) { return true; }
        @Override protected boolean tick() {
            ward.replaceAll((k, v) -> v - 2); ward.values().removeIf(v -> v <= 0);
            if (near(w.at(marker), radius + 14).isEmpty()) return false;
            for (int i = 0; i < who.length; i++) {
                Vec3 at = w.where(who[i]); if (at == null) { w.place(who[i], w.ground(stand(i)), null); continue; }
                if (stun[i] > 0) { stun[i] -= 2; continue; }
                if (aim[i] < 0) { aim[i] += 2; if (age % 10 == 0) w.walk(who[i], w.ground(stand(i)), 1); if (aim[i] >= 0) { aim[i] = 1; w.pose(who[i], 4); w.sound("mastery.tell_guard", at, .9f, 1); line[i] = nearest(at).pos(); } continue; }
                aim[i] += 2;
                if (aim[i] >= (fails >= 1 ? 26 : 20)) {
                    Vec3 to = line[i]; w.beam("spell", at.add(0, 1.3, 0), to.add(0, 1, 0), 0xFFFF6A5A, 6); w.pose(who[i], 0); aim[i] = -44 - w.rng().nextInt(24);
                    for (Hero h : heroes()) if (h.pos().distanceTo(to) < 1.1) { if (ward.containsKey(h.id())) { w.sound("mastery.good", h.pos(), 1, 1.2f); aim[i] = -90; stun[i] = 20; } else { theirs++; w.fx("impact", h.pos().add(0, 1, 0), 0xFFFF6A5A, 1); w.screen(h, "shock", 8); w.sound("mastery.touch", h.pos(), 1, .6f); } break; }
                }
            }
            if (mine >= touches) { if (on != null) on.accept(w, true); return true; }
            if (theirs >= touches) { if (must) { fail(heroes().getFirst(), null); return false; } if (on != null) on.accept(w, false); return true; }
            return false;
        }
        @Override public boolean cast(Hero h, String s) {
            if (s.equals("ward") || s.equals("protego")) { ward.put(h.id(), 14); return false; }
            for (int i = 0; i < who.length; i++) { Vec3 at = w.where(who[i]); if (at != null && stun[i] <= 0 && Beats.aims(h, at.add(0, 1.1, 0), 24, 1)) { mine++; stun[i] = 24; aim[i] = -40; w.pose(who[i], 0); w.fx("impact", at.add(0, 1.2, 0), 0xFFBFD8FF, 1); w.sound("mastery.touch", at, 1, 1.2f); return true; } }
            return false;
        }
        @Override protected void skipped() { if (on != null) on.accept(w, false); }
        @Override public List<Todo> todo() { Vec3 at = w.where(who[0]); return List.of(at == null ? Todo.go(w.at(marker)) : Todo.of(Todo.Act.CAST, at.add(0, 1.1, 0), "bolt").count(mine, touches)); }
    }

    /** Several things look alike, one behaves differently. Find it, some rounds long. */
    public static class Guess extends Beat {
        final String model, marker; final int rounds, n; private int round, odd, wrong; final double r;
        public Guess(String model, String marker, int n, double r, int rounds) { this.model = model; this.marker = marker; this.n = n; this.r = r; this.rounds = rounds; }
        String pid(int i) { return id() + i; }
        Vec3 pos(int i) { double a = Math.PI * 2 * i / n + .4; return w.at(marker).add(Math.cos(a) * r, 1, Math.sin(a) * r); }
        private void deal() { odd = w.rng().nextInt(n); for (int i = 0; i < n; i++) w.prop(pid(i), model, pos(i), .8f, 0xFFFFE0A0, true, null); }
        @Override protected void start() { round = wrong = 0; deal(); }
        @Override protected void stop() { for (int i = 0; i < n; i++) w.drop(pid(i)); }
        @Override protected boolean tick() {
            if (round >= rounds) return true;
            // all breathe together; the odd one is out of step
            if (age % 4 == 0) for (int i = 0; i < n; i++) { double t = age / 14.0 + (i == odd ? Math.PI : 0); w.moveProp(pid(i), pos(i).add(0, Math.sin(t) * .18, 0)); }
            if (wrong >= 3 && age % 40 == 0) w.fx("sparkle", pos(odd), 0xFFFFE0A0, 1);
            return false;
        }
        @Override public boolean use(Hero h, String p) {
            for (int i = 0; i < n; i++) if (p.equals(pid(i))) {
                if (i == odd) { round++; w.sound("mastery.good", pos(i), 1, 1); w.fx("sparkle", pos(i), 0xFFFFE0A0, 2); if (round < rounds) deal(); } else { wrong++; w.sound("mastery.miss", pos(i), 1, 1); w.push(h, pos(i), .5); }
                return true;
            }
            return false;
        }
        @Override public boolean cast(Hero h, String s) { for (int i = 0; i < n; i++) if (round < rounds && Beats.aims(h, pos(i), 14, .7)) return use(h, pid(i)); return false; }
        @Override public List<Todo> todo() { return round >= rounds ? super.todo() : List.of(Todo.of(Todo.Act.USE, pos(odd), pid(odd)).count(round, rounds).text("task." + id())); }
        /** The HUD must not give the answer away: the marker stands in the middle. */
        @Override public List<Todo> hud(Hero h) { Vec3 at = w.at(marker); return todoFor(h).stream().map(t -> t.act() == Todo.Act.WAIT ? t : new Todo(Todo.Act.GO, t.text(), at, "", t.done(), t.goal())).toList(); }
    }

    /** Walk while it sleeps, stand while it listens. */
    public static class StopGo extends Beats.Race {
        private final Map<UUID, Vec3> was = new HashMap<>(); private boolean awake; private int swap; final String caught;
        public StopGo(Function<World, List<Vec3>> path, String caught) { super(path, 2.6, 0, false); this.caught = caught; }
        @Override protected void start() { super.start(); awake = false; swap = 80; was.clear(); }
        @Override protected boolean tick() {
            if (super.tick()) return true;
            if (age >= swap) { awake = !awake; swap = age + (awake ? 40 : 60) + w.rng().nextInt(30); for (int i = 0; i < gates().size(); i++) w.lit(pid(i), awake); w.sound(awake ? "mastery.vine_listen" : "mastery.vine_sleep", heroes().getFirst().pos(), 1, 1); was.clear(); }
            if (awake && age > swap - 100 && age % 8 == 0) for (Hero h : near(gates().getFirst(), 40)) { Vec3 o = was.put(h.id(), h.pos()); if (o != null && !h.sneaking() && o.distanceTo(h.pos()) > .45 / assist()) { w.sound("mastery.lash", h.pos(), 1, 1); w.screen(h, "shock", 10); w.push(h, mine(h).at() == null ? h.pos().add(h.look()) : mine(h).at(), .9); was.remove(h.id()); if (++fails == 2 && caught != null) w.say(List.of(h), caught); } }
            return false;
        }
        public boolean awake() { return awake; }
    }

    /** Down a hall in which one must not meet the eyes of the statues. */
    public static class Eyes extends Beats.Race {
        private final Map<UUID, Integer> held = new HashMap<>();
        public Eyes(String path) { super(path, 3.2, 0, false); }
        String eye(int i) { return track.id + ".eye" + i; }
        Vec3 eyeAt(int i) { List<Vec3> l = gates(); Vec3 g = l.get(i / 2 % l.size()), n = l.get(Math.min(l.size() - 1, i / 2 + 1)); Vec3 d = n.subtract(g); if (d.length() < .1) d = new Vec3(0, 0, 1); d = d.normalize(); return g.add(-d.z * (i % 2 == 0 ? 5 : -5), 2.6, d.x * (i % 2 == 0 ? 5 : -5)); }
        @Override protected void start() { super.start(); held.clear(); for (int i = 0; i < gates().size() * 2; i++) w.prop(eye(i), "eyes", eyeAt(i), 1.2f, 0xFFE8D24A, false, null); }
        @Override protected void stop() { super.stop(); for (int i = 0; i < gates().size() * 2; i++) w.drop(eye(i)); }
        @Override protected boolean tick() {
            if (super.tick()) return true;
            for (Hero h : heroes()) { boolean seen = false; for (int i = 0; i < gates().size() * 2; i++) if (h.eye().distanceTo(eyeAt(i)) < 16 && Beats.aims(h, eyeAt(i), 16, .8)) seen = true;
                int n = seen ? held.merge(h.id(), 2, Integer::sum) : held.merge(h.id(), 0, (a, b) -> 0);
                if (n == 10) w.sound("vfx.tell.open", h.pos(), 1, .7f);
                if (n >= (fails >= 4 ? 44 : 24)) { held.put(h.id(), 0); fails++; w.screen(h, "petrify", 50); Todo t = mine(h); int k = Math.max(0, t.done() - 1); w.hopTo(h, w.ground(gates().get(k))); if (fails == 2) w.say(List.of(h), "hint." + id()); }
            }
            return false;
        }
    }

    /** Boats over the lake, with uninvited passengers. */
    public static class Boats extends Beats.Ride {
        private final Map<Integer, Integer> gone = new HashMap<>(); private int knocked; private boolean up;
        public Boats(String path, int ticks) { super("boat", path, ticks); }
        String gid(int i) { return track.id + ".grindylow" + i; }
        Vec3 gAt(int i) { double t = Math.min(1, age / (double) ticks); return seat(i % Math.max(1, riders().size()), t).add(i % 2 == 0 ? 1.4 : -1.4, .5, (i % 3 - 1) * .9); }
        @Override protected boolean tick() {
            double t = age / (double) ticks;
            if (t > .34 && !up) { up = true; for (int i = 0; i < 5; i++) { w.prop(gid(i), "grindylow", gAt(i), .9f, 0xFFFFFFFF, true, null); w.aim(gid(i)); } }
            if (up) for (int i = 0; i < 5; i++) if (!gone.containsKey(i)) { if (t > .66) knock(i, false); else w.moveProp(gid(i), gAt(i)); }
            return super.tick();
        }
        private void knock(int i, boolean mine) { gone.put(i, age); w.fx("water", gAt(i), 0xFF9FD0E0, 1); w.sound("mastery.splash", gAt(i), 1, 1); w.drop(gid(i)); if (mine) knocked++; if (gone.size() == 5) w.num("grindylows", knocked); }
        @Override protected void start() { super.start(); gone.clear(); knocked = 0; up = false; }
        @Override protected void stop() { super.stop(); for (int i = 0; i < 5; i++) w.drop(gid(i)); }
        @Override public boolean use(Hero h, String p) { for (int i = 0; i < 5; i++) if (up && p.equals(gid(i)) && !gone.containsKey(i)) { knock(i, true); return true; } return false; }
        @Override public boolean cast(Hero h, String s) { for (int i = 0; i < 5; i++) if (up && !gone.containsKey(i) && Beats.aims(h, gAt(i), 16, 1)) { knock(i, true); return true; } return false; }
        @Override public List<Todo> todo() { if (up && gone.size() < 5) for (int i = 0; i < 5; i++) if (!gone.containsKey(i)) return List.of(Todo.of(Todo.Act.CAST, gAt(i), "bolt").count(gone.size(), 5)); return super.todo(); }
    }

    /** The short game: take the ball, throw it through a ring. First to 30 or two minutes; winning is not needed. */
    public static class Match extends Beat {
        final String marker; int us, them; private Vec3 ball; private Vec3 speed = Vec3.ZERO; private UUID mine; private int theirs, cool; private final String[] bots; BiConsumer<World, Boolean> on; private boolean over;
        public Match(String marker, String... bots) { this.marker = marker; this.bots = bots; patience = 400; }
        public Match on(BiConsumer<World, Boolean> c) { on = c; return this; }
        Vec3 c() { return w.at(marker).add(0, 14, 0); }
        Vec3 ring(boolean ours) { List<Vec3> l = w.path(ours ? "quidditch.hoops_south" : "quidditch.hoops_north"); return l.get(l.size() / 2); }
        @Override protected void start() { us = them = 0; over = false; w.prop(id() + ".ring", "ring", ring(true), 4, 0xFFFFD36B, false, null); w.prop(id() + ".ring2", "ring", ring(false), 4, 0xFF9FB0C8, false, null); face(); }
        private void face() { mine = null; theirs = -1; cool = 30; ball = c(); speed = Vec3.ZERO; w.prop(id(), "quaffle", ball, 1.2f, 0xFFFFFFFF, true, null); for (int i = 0; i < bots.length; i++) w.place(bots[i], c().add(i * 4 - 4, 2, 12), c()); }
        @Override protected void stop() { w.drop(id()); w.drop(id() + ".ring"); w.drop(id() + ".ring2"); for (String b : bots) w.release(b); }
        private void goal(boolean ours) { if (ours) us += 10; else them += 10; w.fx("confetti", ring(ours), ours ? 0xFFFFD36B : 0xFF9FB0C8, 3); w.sound("vfx.mood.crowd", c(), 1, ours ? 1.2f : .8f); String s = track.id + (ours ? ".goal_us" : ".goal_them") + (ours ? us : them); if (w.has(s)) w.say(heroes(), s); face(); }
        @Override protected boolean tick() {
            if (heroes().stream().noneMatch(Hero::flying) && age < 1200) { age = Math.min(age, 60); return false; }
            if (us >= 30 || them >= 30 || age >= 2400) { if (!over) { over = true; if (on != null) on.accept(w, us >= them); } return true; }
            if (cool > 0) cool -= 2;
            for (int i = 0; i < bots.length; i++) { Vec3 at = w.where(bots[i]); if (at == null) continue; Vec3 to = theirs == i ? ring(false) : theirs >= 0 ? ring(false).add(i * 5 - 5, 3, 8) : ball; at = Beats.toward(at, to, assist() > 1 ? .5 : .72); w.place(bots[i], at, to); if (theirs == -1 && mine == null && cool <= 0 && at.distanceTo(ball) < 2) { theirs = i; cool = 30; } if (theirs == i) { ball = at.add(0, .8, 0); if (at.distanceTo(ring(false)) < 3.5) { goal(false); return false; } } if (mine != null && cool <= 0 && at.distanceTo(ball) < 1.6 && w.rng().nextInt(18) == 0) { mine = null; theirs = i; cool = 40; w.sound("mastery.bludger", at, 1, 1); } }
            for (Hero h : heroes()) if (!h.id().equals(mine) && cool <= 0 && h.pos().add(0, 1, 0).distanceTo(ball) < 3.2) { mine = h.id(); theirs = -1; cool = 16; speed = Vec3.ZERO; w.sound("mastery.pick", h.pos(), 1, 1); }
            Hero m = heroes().stream().filter(h -> h.id().equals(mine)).findFirst().orElse(null);
            if (m != null) ball = m.pos().add(m.look().scale(1.4)).add(0, .6, 0); else if (theirs < 0) { ball = ball.add(speed); speed = speed.scale(.98).add(0, -.02, 0); if (ball.y < c().y - 11 || ball.distanceTo(c()) > 60) { ball = c(); speed = Vec3.ZERO; } }
            w.moveProp(id(), ball);
            if (ball.distanceTo(ring(true)) < 4.2 * assist()) goal(true);
            return false;
        }
        private boolean shoot(Hero h) { if (!h.id().equals(mine)) return false; mine = null; cool = 14; speed = h.look().scale(1.5).add(0, .1, 0); w.sound("mastery.whoosh", h.pos(), 1, 1); return true; }
        @Override public boolean use(Hero h, String p) { return p.equals(id()) && shoot(h); }
        @Override public boolean cast(Hero h, String s) { return shoot(h); }
        @Override public boolean deadly(Hero h) { return true; }
        @Override protected void skipped() { if (on != null && !over) on.accept(w, us >= them); }
        @Override public List<Todo> todo() { return List.of(Todo.of(Todo.Act.FLY, mine != null ? ring(true) : ball, id()).count(us, 30)); }
    }

    /** Something has to be reached by magic before time is up; the picture grows darker. */
    public static class Rescue extends Beats.Cast {
        @Override public boolean waits() { return true; }
        @Override public boolean stays() { return true; }
        @Override Vec3 home() { return pos(spots.keySet().iterator().next()); }
        final int seconds; final String late;
        public Rescue(String spells, String model, int seconds, String late, String... spots) { super(spells, model, spots); this.seconds = seconds; this.late = late; }
        @Override protected boolean tick() { if (super.tick()) return true; int left = (int) (seconds * assist()) - secs(); if (age % 40 == 0) { for (Hero h : heroes()) w.screen(h, left < 30 ? "cold" : "low_light", 50); } if (left <= 0) { for (Hero h : heroes()) w.supply(h); fail(heroes().getFirst(), late); } return false; }
    }

    /** The third relic of chapter 6 and the club ask for some learning. Never a wall: the offer to go on comes after a while. */
    public static class Door extends Beat {
        final String need; public Door(String need) { this.need = need; }
        @Override protected boolean tick() { return heroes().stream().anyMatch(h -> h.has(need)); }
        /** The subject in which this party is nearest. */
        Subject best() { Subject b = Subject.DEFENCE; int r = -1; for (Subject s : Subject.values()) for (Hero h : heroes()) { int x = w.rank(h, s) * 2 + (s == w.favourite(h) ? 1 : 0); if (x > r && s != Subject.DUELLING) { r = x; b = s; } } return b; }
        @Override protected void start() { if (!tick() && w.has("hint." + id())) w.say(heroes(), "hint." + id()); }
        @Override public List<Todo> todo() { String t = w.teacher(best()); Vec3 at = w.where(t); return List.of(Todo.of(Todo.Act.LESSON, at == null ? w.at("npc." + t + ".1") : at, "door")); }
    }

    /**
     * The end of a relic. The one who carries it hears it: an offer for standing still, then a shade. A friend's spell or laying it down frees the carrier.
     * Then one hit with the Sword or the fang.
     */
    public static class Relic extends Beat {
        final String relic, marker; private UUID carrier; private int phase, t, shade = -1; private boolean took;
        public Relic(String relic, String marker) { this.relic = relic; this.marker = marker; patience = 200; }
        Vec3 pos() { return w.at(marker).add(0, 1, 0); }
        @Override protected void start() { phase = 0; t = 0; carrier = null; took = false; shade = -1; w.prop(id(), relic, pos(), .9f, 0xFFFFFFFF, true, null); }
        @Override protected void stop() { w.drop(id()); w.drop(id() + ".blade"); if (shade >= 0) w.dismiss(shade); }
        Hero carrier() { return heroes().stream().filter(h -> h.id().equals(carrier)).findFirst().orElse(null); }
        @Override public boolean use(Hero h, String p) {
            if (p.equals(id()) && phase == 0) { carrier = h.id(); phase = 1; t = 0; w.sound("vfx.tell.open", h.pos(), 1, .5f); return true; }
            if (p.equals(id()) && phase == 3 || p.equals(id() + ".blade")) { strike(h); return true; }
            return false;
        }
        @Override public boolean cast(Hero h, String s) { if (phase == 2 && !h.id().equals(carrier) || phase == 2 && heroes().size() < 2) { t += 60; w.fx("sparkle", h.pos().add(0, 1, 0), 0xFFBFD8FF, 1); return shade < 0; } return false; }
        private void strike(Hero h) { if (phase != 3) return; phase = 4; w.fx("relic_scream", pos(), 0xFF2A0A12, 2); w.sound("vfx.burst.relic_scream", pos(), 1, 1); w.shake(pos(), .8f, 24); for (Hero x : heroes()) w.screen(x, "hurt_magic", 30); w.happened(h, "relic." + relic + ".destroyed"); }
        @Override protected boolean tick() {
            t += 2; Hero c = carrier();
            if (phase > 0 && phase < 3 && c == null) { stop(); start(); return false; }
            switch (phase) {
                case 1 -> { w.moveProp(id(), c.pos().add(0, 1.2, 0).add(c.look().multiply(.7, 0, .7))); if (age % 40 == 0) w.screen(c, "low_light", 60);
                    if (t >= 100 && !w.talking(c)) { phase = -1; w.open(c, "glass", "relic." + relic + ".offer", i -> { if (!live() || phase != -1) return; took = i == 0; phase = 2; t = 0; if (took) { c.give("knuts*1479"); w.flag("relic_offer_taken", true); if (heroes().size() > 1) w.say(heroes().stream().filter(x -> x != c).toList(), "relic.kept_quiet"); } shade = w.foe("shade", w.ground(c.pos().add(4, 0, 3)), 18); }); } }
                case -1 -> { if (t > 1200) { phase = 2; t = 0; } }
                case 2 -> { w.moveProp(id(), c.pos().add(0, 1.2, 0)); if (age % 40 == 0) w.screen(c, "low_light", 60); if ((shade < 0 || !w.alive(shade)) && t > 40 || t > 800) { if (shade >= 0) w.dismiss(shade); shade = -1; phase = 3; w.moveProp(id(), pos()); w.lit(id(), true); w.prop(id() + ".blade", "four_houses:godric_gryffindor_sword", pos().add(.9, .1, 0), 1, 0xFFFFFFFF, true, null); w.say(track.audience(), "relic.strike"); } }
                case 4 -> { return true; }
                default -> {}
            }
            return false;
        }
        @Override protected void skipped() { if (phase != 4) { phase = 3; strike(heroes().getFirst()); } }
        @Override public List<Todo> todo() {
            return List.of(switch (phase) { case 0 -> Todo.of(Todo.Act.USE, pos(), id()); case 2 -> shade >= 0 && w.alive(shade) ? Todo.of(Todo.Act.FIGHT, w.foeAt(shade), "" + shade).text("task.relic.shade") : Todo.wait_(); case 3 -> Todo.of(Todo.Act.USE, pos().add(.9, .1, 0), id() + ".blade").text("task.relic.strike"); default -> Todo.wait_(); });
        }
    }

    /** Toggle things until the pointer stands in the middle. */
    public static class Scale extends Beat {
        final String model, marker; final int[] weights; final int target; private final Set<Integer> on = new TreeSet<>(); private int still;
        public Scale(String model, String marker, int target, int... weights) { this.model = model; this.marker = marker; this.target = target; this.weights = weights; }
        String pid(int i) { return id() + i; }
        Vec3 pos(int i) { return w.at(marker).add((i - (weights.length - 1) / 2.0) * 1.5, 1 + (on.contains(i) ? 1.1 : 0), 2); }
        int sum() { return on.stream().mapToInt(i -> weights[i]).sum(); }
        private void needle() { double d = Math.clamp((sum() - target) / 6.0, -1, 1); w.moveProp(id() + ".needle", w.at(marker).add(d * 2, 2.4, 0)); w.lit(id() + ".needle", sum() == target); }
        @Override protected void start() { on.clear(); still = 0; for (int i = 0; i < weights.length; i++) w.prop(pid(i), model, pos(i), .35f + .13f * weights[i], 0xFFE8C070, true, null); w.prop(id() + ".mid", "mark", w.at(marker).add(0, 2.4, .1), .5f, 0xFFBFE8FF, false, null); w.prop(id() + ".needle", "glow", w.at(marker).add(0, 2.4, 0), .5f, 0xFFFFD36B, false, null); needle(); }
        @Override protected void stop() { for (int i = 0; i < weights.length; i++) w.drop(pid(i)); w.drop(id() + ".mid"); w.drop(id() + ".needle"); }
        @Override public boolean use(Hero h, String p) { for (int i = 0; i < weights.length; i++) if (p.equals(pid(i))) { if (!on.remove((Integer) i)) on.add(i); w.moveProp(p, pos(i)); w.sound("mastery.turn", pos(i), .8f, 1); needle(); return true; } return false; }
        @Override public boolean cast(Hero h, String s) { for (int i = 0; i < weights.length; i++) if (Beats.aims(h, pos(i), 14, .7)) return use(h, pid(i)); return false; }
        @Override protected boolean tick() { still = sum() == target ? still + 2 : 0; return still >= 20; }
        private int next() { int n = weights.length; for (int m = 0; m < 1 << n; m++) { int s = 0; for (int i = 0; i < n; i++) if ((m >> i & 1) == 1) s += weights[i]; if (s == target) for (int i = 0; i < n; i++) if ((m >> i & 1) == 1 != on.contains(i)) return i; } return 0; }
        @Override public List<Todo> todo() { return sum() == target ? super.todo() : List.of(Todo.of(Todo.Act.USE, pos(next()), pid(next())).text("task." + id())); }
        @Override public List<Todo> hud(Hero h) { Vec3 at = w.at(marker); return todoFor(h).stream().map(t -> t.act() == Todo.Act.WAIT ? t : new Todo(Todo.Act.GO, t.text(), at, "", t.done(), t.goal())).toList(); }
    }

    /** Find the few things that do not belong. */
    public static class Find extends Beats.Inspect {
        final Set<String> right;
        public Find(String scene, String model, String right, String... idAndMarker) { super(scene, model, idAndMarker); this.right = new LinkedHashSet<>(List.of(right.split("\\|"))); need(this.right.size()); }
        @Override public boolean use(Hero h, String id) { if (!spots.containsKey(id) || seen.contains(id)) return false; if (!right.contains(id)) { w.sound("mastery.miss", pos(id), .8f, 1); if (w.has(scene + ".no")) w.say(List.of(h), scene + ".no"); return true; } return super.use(h, id); }
        @Override public List<Todo> todo() { List<Todo> l = right.stream().filter(i -> !seen.contains(i)).limit(1).map(i -> Todo.of(Todo.Act.USE, pos(i), i).count(seen.size(), need)).toList(); return l.isEmpty() ? super.todo() : l; }
        @Override public List<Todo> hud(Hero h) { Vec3 at = spot(w, spots.values().iterator().next()); return todoFor(h).stream().map(t -> t.act() == Todo.Act.WAIT ? t : new Todo(Todo.Act.GO, t.text(), at, "", t.done(), t.goal())).toList(); }
    }

    /** An exam if the subject allows it; otherwise nothing. */
    public static class TryExam extends Beat {
        final Subject s; final int rank; private boolean on; private int idle;
        public TryExam(Subject s, int rank) { this.s = s; this.rank = rank; patience = 400; }
        @Override protected void start() { on = false; idle = 0; for (Hero h : heroes()) if (!h.busy() && w.rank(h, s) == rank - 1 && w.exam(h, s, rank)) on = true; }
        @Override protected boolean tick() { if (!on) return true; idle = heroes().stream().anyMatch(Hero::busy) ? 0 : idle + 2; return idle > 60; }
        @Override public List<Todo> todo() { return List.of(Todo.of(Todo.Act.LESSON, null, "exam." + s.id())); }
    }

    /** One sees through other eyes and guides; the other fights. Alone the pictures come in flashes. */
    public static class Vision extends Beats.Fight {
        public Vision(String kind, String marker, int count, int cap, double health) { super(kind, marker, count, cap, health); }
        @Override protected boolean tick() {
            if (heroes().size() > 1) { if (age % 60 == 2) w.screen(heroes().getLast(), "vision", 80); if (age % 160 == 40) w.say(List.of(heroes().getLast()), "c5_vision.see" + (1 + age / 160 % 3)); }
            else if (age % 240 == 60) { w.screen(heroes().getFirst(), "vision", 34); w.say(heroes(), "c5_vision.see" + (1 + age / 240 % 3)); }
            return super.tick();
        }
    }

    /** Bram in a corner: help him, or run past to the cup. */
    public static class Help extends Beat {
        final String who, kind, marker, past; private int foe; private boolean helped, fought; final BiConsumer<World, Boolean> on;
        public Help(String who, String kind, String marker, String past, BiConsumer<World, Boolean> on) { this.who = who; this.kind = kind; this.marker = marker; this.past = past; this.on = on; }
        @Override protected void start() { helped = false; Vec3 at = w.at0(marker); w.place(who, w.ground(at.add(2, 0, 2)), at); w.pose(who, 5); foe = w.foe(kind, w.ground(at.add(-1, 0, -1)), 40 / assist()); fought = foe >= 0; }
        @Override protected void stop() { w.pose(who, 0); if (fought) w.dismiss(foe); }
        @Override protected boolean tick() { if (fought && !w.alive(foe)) { helped = true; return true; } return age > 40 && !near(w.at0(past), 4).isEmpty(); }
        @Override void end() { on.accept(w, helped || !fought); super.end(); }
        @Override public List<Todo> todo() { return fought && w.alive(foe) ? List.of(Todo.of(Todo.Act.FIGHT, w.foeAt(foe), "" + foe), Todo.go(w.at0(past)).text("task." + id() + ".past")) : List.of(Todo.go(w.at0(past))); }
    }
}
