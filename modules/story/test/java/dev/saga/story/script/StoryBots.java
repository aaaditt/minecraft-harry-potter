package dev.saga.story.script;

import com.google.gson.*;
import dev.saga.core.api.*;
import net.minecraft.world.phys.Vec3;

import java.nio.file.*;
import java.util.*;
import java.util.function.IntConsumer;

/**
 * Bots play the whole story and every side quest without Minecraft. They know only what the HUD tells them (Story.todo), so a run that ends proves that every
 * step can be reached and finished from its objective alone. args: project folder, runs. Exit code 1 on any problem.
 */
public final class StoryBots {
    static final Set<String> problems = new TreeSet<>(), seenScenes = new TreeSet<>(), models = new TreeSet<>(), sounds = new TreeSet<>(), bursts = new TreeSet<>(), screens = new TreeSet<>(), changes = new TreeSet<>(), markersUsed = new TreeSet<>(), folk = new TreeSet<>();
    static JsonObject lines, people; static final Set<String> keys = new HashSet<>(); static final Map<String, List<Vec3>> markers = new HashMap<>(); static final Map<String, Integer> longest = new TreeMap<>(), skips = new TreeMap<>();
    static void bad(String s) { if (problems.add(s)) System.out.println("  PROBLEM " + s); }

    static final class Bot implements Hero {
        final UUID id; final String name; Vec3 pos = Vec3.ZERO, look = new Vec3(0, 0, 1); final Set<String> has = new HashSet<>(); SagaState.House house; final Map<String, Integer> stats = new HashMap<>(); final Set<String> flags = new HashSet<>();
        int busy, cool, dialog, stuck; IntConsumer answer; int answerWith; Runnable after; Subject fav; boolean sneak, fly, own; int wander, far, roam; Vec3 to, back; Story.Quest plan; boolean idle; final List<Object[]> asks = new ArrayList<>();
        Bot(String n) { name = n; id = UUID.nameUUIDFromBytes(n.getBytes()); }
        public UUID id() { return id; } public String name() { return name; } public Vec3 pos() { return pos; } public Vec3 look() { return look; } public boolean sneaking() { return sneak; } public boolean sprinting() { return true; } public boolean flying() { return fly; }
        public boolean has(String w) { return w.equals("wand") ? has.contains("wand") : w.equals("broom") ? has.stream().anyMatch(x -> x.startsWith("item:four_houses:") && x.matches(".*(shooting_star|nimbus|broom|cleansweep|firebolt).*")) : w.endsWith(":any") ? stats.getOrDefault("rank", 0) >= (w.startsWith("adept") ? 2 : 3) : has.contains(w); }
        public SagaState.House house() { return house; }
        public void give(String r) { String s = r.split("\\*")[0]; if (!Rewards.problems(List.of(r)).isEmpty() && !r.matches("((item|spell|bundle|look):[a-z0-9_:/]+|knuts|points)(\\*[1-9]\\d*)?")) bad("reward " + r); has.add(s); }
        public void take(String i, int c) { has.remove("item:" + i); }
        public boolean flag(String n) { return flags.contains(n); } public void flag(String n, boolean on) { if (on) flags.add(n); else flags.remove(n); }
        public int stat(String n) { return stats.getOrDefault(n, 0); } public void stat(String n, int v) { stats.put(n, v); } public boolean busy() { return busy > 0; }
        void walk(Vec3 to, double v) { Vec3 d = to.subtract(pos); double l = d.length(); pos = l <= v ? to : pos.add(d.scale(v / l)); }
        boolean explores() { return flags.contains(StoryMode.EXPLORE); }
        void face(Vec3 at) { Vec3 d = at.subtract(eye()); if (d.length() > .01) look = d.normalize(); }
    }
    static final class Foe { Vec3 at; double hp; Foe(Vec3 a, double h) { at = a; hp = h; } }
    static final class Save { final Map<String, Integer> num = new HashMap<>(); final Set<String> flags = new HashSet<>(), goals = new HashSet<>(); Stage stage = Stage.C1_WAND; }

    static final class Fake implements World {
        final Save s; final List<Bot> bots; final Random r; int now; Story story; Encounters enc; boolean noModules, clumsy; boolean offline;
        final Map<String, Vec3> who = new HashMap<>(), walk = new HashMap<>(); final Map<String, Double> speed = new HashMap<>(); final Map<String, Vec3> props = new HashMap<>(); final Map<Integer, Foe> foes = new TreeMap<>(); int nextFoe; String boss; int bossT, bossFails;
        final Map<String, String> seats = new HashMap<>();
        Fake(Save s, List<Bot> b, long seed) { this.s = s; bots = b; r = new Random(seed); }
        /** The story as it is after a start of the server. */
        Fake begin() { story = new Story(this); enc = new Encounters(this, story); enc.from = 900; enc.spread = 900; releaseAll(); return this; }
        public boolean room(Vec3 v) { return Blocks.cells == null || Blocks.stands(Blocks.fl(v.x), Blocks.fl(v.y + .01), Blocks.fl(v.z)); } public boolean outside(Vec3 v) { return r.nextInt(3) > 0; }
        void nan(Vec3 v) { if (Double.isNaN(v.x + v.y + v.z)) throw new IllegalStateException("NaN"); }
        public List<Hero> party() { return offline ? List.of() : bots.stream().filter(b -> !b.explores()).map(b -> (Hero) b).toList(); } public List<Hero> here() { return offline ? List.of() : List.copyOf(bots); }
        /** Nobody is moved by a scene in which he is not. */
        void moved(Hero h, String how) { Bot b = (Bot) h; if (b.own) return; Track t = Track.scene(); if (t == null) { if (StackWalker.getInstance().walk(s -> s.anyMatch(f -> f.getClassName().endsWith("script.Doors") && f.getMethodName().equals("use")))) return; bad("moved outside a scene: " + how); return; } if (t.heroes().stream().noneMatch(x -> x == h)) bad(s.stage + ": " + how + " drags an explorer"); else if (b.wander > 0 && t.place() != null && b.pos.distanceTo(t.place()) > 100) bad(s.stage + ": " + how + " drags somebody who is elsewhere"); }
        public int now() { return now; } public Random rng() { return r; } public Stage stage() { return s.stage; }
        public boolean flag(String n) { return s.flags.contains(n); } public void flag(String n, boolean on) { if (on) s.flags.add(n); else s.flags.remove(n); }
        public int num(String n) { return s.num.getOrDefault(n, 0); } public void num(String n, int v) { s.num.put(n, v); } public void forget(String p) { s.num.keySet().removeIf(k -> k.startsWith(p)); }
        public boolean goalDone(String g) { return s.goals.contains(s.stage.id() + "/" + g); } public void goal(String g) { s.goals.add(s.stage.id() + "/" + g); }
        public void finish() { if (trace) System.out.println("    " + s.stage + " done at " + now); s.stage = s.stage.next(); } public void supply(Hero h) { String e = ENTER.get(s.stage.id()); if (e != null) for (String x : e.split(",\\s*")) h.give(x); }
        public List<Vec3> path(String m) { markersUsed.add(m); List<Vec3> l = markers.get(m); if (l == null || l.isEmpty()) { bad("marker " + m); return List.of(Vec3.ZERO); } return l; }
        public Vec3 ground(Vec3 v) { nan(v); return Blocks.ground(v); } public Vec3 air(Vec3 v) { return Blocks.cells == null ? v : Beats.air(v, q -> Blocks.cell(Blocks.fl(q.x), Blocks.fl(q.y), Blocks.fl(q.z)) % 4 != 0); }
        public void place(String w, Vec3 at, Vec3 f) { nan(at); if (!people.has(w) || !people.getAsJsonObject(w).get("body").getAsBoolean()) bad("person " + w); folk.add(w); Blocks.check(s.stage + " person " + w, at.add(0, .1, 0)); Blocks.check(s.stage + " person " + w, at.add(0, 1.2, 0)); if (!w.contains("ghost") && !w.equals("myrtle")) Blocks.floor(s.stage + " person " + w, at); who.put(w, at); walk.remove(w); }
        public void hide(String w) { who.remove(w); } public Vec3 where(String w) { return who.get(w); } public void walk(String w, Vec3 to, double sp) { nan(to); if (who.containsKey(w)) { walk.put(w, to); speed.put(w, sp); } } public void pose(String w, int p) {} public void release(String w) { who.remove(w); defaults(w); } public void releaseAll() { who.clear(); walk.clear(); for (String p : people.keySet()) defaults(p); }
        void defaults(String w) { if (!people.has(w)) return; for (JsonElement e : people.getAsJsonObject(w).getAsJsonArray("at")) { JsonArray a = e.getAsJsonArray(); Stage f = Stage.byId(a.get(0).getAsString()), t = Stage.byId(a.get(1).getAsString()); if (f == null || t == null) { bad("spot of " + w); continue; } if (s.stage.ordinal() >= f.ordinal() && s.stage.ordinal() <= t.ordinal()) who.put(w, at0(a.get(2).getAsString())); } }
        public void prop(String i, String m, Vec3 at, float sz, int c, boolean u, String l) { nan(at); models.add(m); Blocks.check(s.stage + " prop " + i + " (" + m + ")", at); props.put(i, at); if (l != null && !keys.contains("label." + l)) bad("no text label." + l); } public void moveProp(String i, Vec3 to) { nan(to); if (props.containsKey(i)) props.put(i, to); } public void lit(String i, boolean on) {} public void drop(String i) { props.remove(i); } public boolean hasProp(String i) { return props.containsKey(i); }
        public void seat(Hero h, String p) { seats.put(h.name(), p); } public void unseat(Hero h) { seats.remove(h.name()); }
        public int foe(String k, Vec3 at, double hp) { foes.put(++nextFoe, new Foe(at, hp)); return nextFoe; } public boolean alive(int f) { return foes.containsKey(f); } public Vec3 foeAt(int f) { return foes.get(f).at; } public void dismiss(int f) { foes.remove(f); }
        public void say(List<Hero> to, String sc) { Track t = Track.scene(); if (t != null) for (Hero h : to) if (t.heroes().stream().noneMatch(x -> x == h)) bad("somebody who is not in it hears " + sc); if (t != null && t.now() instanceof Beats.Say x && x.age == 0 && t.place() != null && t.present().isEmpty()) bad("nobody is there for " + sc); scene(sc); if (length(sc) > 900) bad("too long: " + sc); } void scene(String sc) { seenScenes.add(sc); if (!lines.has(sc)) bad("no scene " + sc); }
        public int length(String sc) { if (!lines.has(sc)) return 20; int n = 0; for (JsonElement e : lines.getAsJsonObject(sc).getAsJsonArray("len")) n += Math.clamp(30 + e.getAsInt() * 3 / 2, 50, 170); return n; }
        public boolean has(String sc) { return lines.has(sc) || keys.contains(sc); }
        public boolean talking(Hero h) { return ((Bot) h).answer != null; }
        int choices(String sc) { return lines.has(sc) ? lines.getAsJsonObject(sc).get("choices").getAsInt() : 0; }
        public void open(Hero h, String w, String sc, IntConsumer then) { Track in = Track.scene(); IntConsumer done = i -> Track.in(in, () -> then.accept(i)); scene(sc); Bot b = (Bot) h; if (b.answer != null) { bad("two dialogs for one player: " + sc); return; } int n = choices(sc); b.answer = done; b.dialog = 20; b.answerWith = sc.equals("side.join") || sc.startsWith("side.") && sc.contains(".ask") && b.roam > 0 ? 0 : n == 0 ? 0 : r.nextInt(25) == 0 ? -1 : r.nextInt(n); }
        public void ask(Hero h, String q, int sec, IntConsumer then) { Track in = Track.scene(); IntConsumer a = i -> Track.in(in, () -> then.accept(i)); if (((Bot) h).explores() && !q.equals("ask.side") && (in == null || !in.id.startsWith("side_"))) bad("an explorer is asked " + q); if (!keys.contains(q)) bad("no question " + q); if (q.equals("ask.skip")) { String at = story == null ? "?" : story.todo(h).stream().map(Todo::text).findFirst().orElse("?"); skips.merge(at, 1, Integer::sum); } ((Bot) h).asks.add(new Object[]{now + 40, a, q.equals("ask.skip") ? (noModules && ((Bot) h).wander == 0 ? 1 : 0) : ((Bot) h).wander > 0 ? 0 : 1}); }
        public void card(String a, String b) { if (!keys.contains("card." + a) || !keys.contains("card." + b)) bad("card " + a + " " + b); } public void toast(Hero h, String t, String i) {}
        public void fx(String b, Vec3 a, int c, float s) { nan(a); bursts.add(b); } public void beam(String k, Vec3 a, Vec3 b, int c, int t) { nan(a); nan(b); } public void sound(String i, Vec3 a, float v, float p) { nan(a); sounds.add(i); } public void screen(Hero h, String e, int t) { screens.add(e); } public void shake(Vec3 a, float x, float y) {} public void sky(String m) {} public void time(int t) {}
        public boolean passed(Hero h, Subject x, int n) { return ((Bot) h).has.contains("lesson:" + x.id() + n); }
        public void camera(List<Hero> who, double[]... k) { for (Hero h : who) if (((Bot) h).explores()) bad("an explorer sees a camera scene"); for (double[] d : k) if (d.length != 6) bad("camera key"); } public void change(String w, boolean on) { changes.add(w); }
        public void hop(Hero h, String m) { moved(h, "hop " + m); ((Bot) h).pos = at0(m); Blocks.check(s.stage + " hop " + m, at0(m).add(0, 1.2, 0)); Blocks.floor(s.stage + " hop " + m, at0(m)); } public void hopTo(Hero h, Vec3 to) { nan(to); moved(h, "hopTo"); Blocks.check(s.stage + " hopTo", to.add(0, 1.2, 0)); Blocks.floor(s.stage + " hopTo", to); ((Bot) h).pos = to; } public void push(Hero h, Vec3 f, double st) { Vec3 d = h.pos().subtract(f).multiply(1, 0, 1); if (d.length() > .01) ((Bot) h).pos = h.pos().add(d.normalize().scale(st * 2)); }
        public boolean lesson(Hero h, Subject x, int n) { if (noModules) return false; for (Bot b : bots) if (b == h || !b.explores() && b.busy == 0 && b.answer == null && b.pos.distanceTo(h.pos()) < 64) { b.has.add("lesson:" + x.id() + n); if (x == Subject.FLYING) b.has.add("item:four_houses:shooting_star"); b.busy = 260; b.after = () -> { b.stats.merge("lessons", 1, Integer::sum); if (b.stats.get("lessons") >= 6) b.stats.put("rank", 2); if (b.stats.get("lessons") >= 9) b.stats.put("rank", 3); story.event(b, "lesson." + x.id() + "." + n); }; } return true; }
        public boolean exam(Hero h, Subject x, int rank) { return false; } public Subject favourite(Hero h) { return ((Bot) h).fav; } public void favourite(Hero h, Subject x) { ((Bot) h).fav = x; }
        public String teacher(Subject x) { return switch (x) { case CHARMS -> "flitwick"; case DEFENCE -> s.stage.ordinal() <= Stage.C3_LAKE.ordinal() ? "crane" : "lupin"; case FLYING -> "hooch"; case POTIONS -> "snape"; case HERBOLOGY -> "sprout"; case CREATURES -> "hagrid"; case ASTRONOMY -> "sinistra"; case TRANSFIGURATION -> "mcgonagall"; case DUELLING -> "caspian"; }; }
        public boolean boss(String id, List<Hero> l) { if (noModules) return false; if (boss == null) { boss = id; bossT = 500; } return true; } public boolean bossExists(String id) { return !noModules; } public boolean bossRunning(String id) { return id.equals(boss); }
        public void xp(Hero h, Subject x, String src) {} public void happened(Hero h, String w) {} public void points(Hero h, int a, String re) {} public int rank(Hero h, Subject x) { return h.stat("rank"); }
        public void wand(Hero h, String i) { ((Bot) h).has.add("wand"); } public void sort(Hero h, String ho) { ((Bot) h).house = SagaState.House.byId(ho); }

        // ---- the world and the bots move
        void tick() {
            now++;
            for (var e : List.copyOf(walk.entrySet())) { Vec3 at = who.get(e.getKey()); if (at == null) { walk.remove(e.getKey()); continue; } Vec3 n = Beats.toward(at, e.getValue(), .14 * speed.get(e.getKey())); who.put(e.getKey(), n); if (n.equals(e.getValue())) walk.remove(e.getKey()); }
            if (boss != null && --bossT <= 0) { String b = boss; boss = null; if (bossFails-- > 0) return; for (Bot x : bots) story.event(x, "boss." + b); }
            if (!bots.isEmpty()) for (Foe f : foes.values()) { Bot b = bots.stream().min(Comparator.comparingDouble(x -> x.pos.distanceToSqr(f.at))).orElseThrow(); if (b.pos.distanceTo(f.at) > 4 && b.pos.distanceTo(f.at) < 24) f.at = Beats.toward(f.at, b.pos, .1); }
            if (now % 2 == 0) story.tick(); if (now % 20 == 0) enc.tick();
            if (!offline) for (Bot b : bots) act(b);
        }
        /** Somebody who does what he likes: walks about, talks to anybody, touches anything, casts at nothing, changes his mind about people's wishes. */
        void roam(Bot b) {
            // now and then he remembers what somebody wanted from him, and goes there on purpose
            if (b.explores() && b.wander == 0 && b.plan == null && r.nextInt(1500) == 0) { List<Story.Quest> l = Story.quests().values().stream().filter(q -> story.open(q, b)).toList(); if (!l.isEmpty()) b.plan = l.get(r.nextInt(l.size())); }
            if (b.plan != null) {
                String g = b.plan.giver(this); boolean thing = g.startsWith("prop:"); Vec3 at = thing ? props.get(g.substring(5)) : who.get(g); if (!story.open(b.plan, b) || at == null) { if (at == null && !thing) absent.merge(b.plan.id() + " " + s.stage, 1, Integer::sum); b.plan = null; return; }
                if (Doors.at(at) != Doors.at(b.pos)) { b.to = at; b.own = true; Door(b); b.own = false; if (b.to == null) b.plan = null; return; }
                if (b.pos.distanceTo(at) > 2.5) { b.walk(at, .9); return; } b.own = true; if (thing) story.use(b, g.substring(5)); else story.talk(b, g); b.own = false; b.plan = null; return;
            }
            Vec3 small = enc.of(b); if (small != null && b.cool == 0) { if (b.pos.distanceTo(small) > 3) b.to = small; else { b.cool = 15; List<String> l = new ArrayList<>(); for (var e : who.entrySet()) if (e.getKey().startsWith("student_") && e.getValue().distanceTo(b.pos) < 7) l.add(e.getKey()); String p = Encounters.PROP + b.id.toString().substring(0, 8); int k = r.nextInt(3); if (k == 0 && !l.isEmpty()) enc.talk(b, l.get(r.nextInt(l.size()))); else if (props.containsKey(p)) { b.face(props.get(p)); if (k == 1) enc.cast(b); else enc.use(b, p); } if (b.answer != null) return; } }
            if (b.to == null || b.pos.distanceTo(b.to) < 3) { List<Vec3> l = r.nextInt(3) > 0 ? List.copyOf(who.values()) : List.copyOf(props.values()); if (!l.isEmpty()) b.to = l.get(r.nextInt(l.size())); if (b.explores() && r.nextInt(3) == 0) for (Story.Quest q : Story.quests().values()) if (story.open(q, b) && r.nextInt(3) == 0) { String g = q.giver(this); Vec3 at = g.startsWith("prop:") ? props.get(g.substring(5)) : who.get(g); if (at != null) b.to = at; break; } if (b.to != null && Doors.at(b.to) != Doors.at(b.pos)) { b.own = true; Door(b); b.own = false; } }
            if (b.explores() && b.to != null && r.nextInt(500) == 0) b.to = !b.has("wand") ? who.get("ollivander") : b.house == null ? who.get("hat") : b.to;
            if (b.to != null && Doors.at(b.to) != Doors.at(b.pos)) { b.own = true; Door(b); b.own = false; }
            if (b.to != null) b.walk(b.to, .9); if (b.cool > 0) return; b.cool = 10;
            for (var e : List.copyOf(who.entrySet())) if (e.getValue().distanceTo(b.pos) < 3 && r.nextInt(3) == 0) { if (!story.talk(b, e.getKey())) { if (r.nextInt(3) > 0) story.idle(b, e.getKey()); else for (Subject x : Subject.values()) if (teacher(x).equals(e.getKey())) { int n = 1; while (n < 3 && passed(b, x, n)) n++; lesson(b, x, n); return; } } if (b.answer != null) return; }
            for (var e : List.copyOf(props.entrySet())) if (e.getValue().distanceTo(b.pos) < 3 && r.nextInt(3) == 0) { b.own = true; story.use(b, e.getKey()); b.own = false; if (b.answer != null) { IntConsumer then = b.answer; if (e.getKey().startsWith("way_")) b.answer = i -> { b.own = true; then.accept(i); b.own = false; }; return; } }
            if (r.nextInt(6) == 0) story.cast(b, "bolt");
        }
        /** Explorers get into the open places by the lights at their doors, and out again. */
        private void Door(Bot b) { Doors.Door in = Doors.at(b.pos); if (in != null) { if (props.containsKey(in.back())) story.use(b, in.back()); } else { Doors.Door d = Doors.at(b.to); if (d != null && props.containsKey(d.way())) story.use(b, d.way()); else if (d != null) b.to = null; } }
        /** 1: takes the other way wherever there are two. */
        static final Set<String> OTHER = Set.of("task.c2_entrance.taps_myrtle", "task.c3_map.sneak_noise", "task.c5_recruit_bram.broom_lend");
        int pick;
        /** Alone he finishes what is in front of him before he crosses the map. */
        private static boolean close(Bot b, Todo t) { return t.at() != null && b.pos.distanceTo(t.at()) < 60 && Doors.at(t.at()) == Doors.at(b.pos); }
        void act(Bot b) {
            if (b.idle) { Bot a = bots.getFirst(); if (b.pos.distanceTo(a.pos) > 2) b.pos = a.pos.add(1, 0, 1); for (Object[] x : List.copyOf(b.asks)) if (now >= (int) x[0] + 500) { b.asks.remove(x); ((IntConsumer) x[1]).accept(0); } return; }
            if (b.cool > 0) b.cool--;
            for (Object[] a : List.copyOf(b.asks)) if (now >= (int) a[0]) { b.asks.remove(a); ((IntConsumer) a[1]).accept(b.wander > 0 ? 0 : (int) a[2]); }
            if (b.busy > 0) { if (--b.busy == 0 && b.after != null) { Runnable x = b.after; b.after = null; x.run(); } return; }
            if (b.answer != null) { if (--b.dialog <= 0) { IntConsumer a = b.answer; b.answer = null; a.accept(b.answerWith); } return; }
            if (b.explores() && story.todo(b).stream().anyMatch(t -> t.text() != null && !t.text().startsWith("task.side_") && !t.text().equals("task.back"))) bad("an explorer is told " + story.todo(b));
            if (b.wander > 0) { b.wander--; roam(b); return; }
            List<Todo> l = story.todo(b); for (Todo t : l) if (t.act() != Todo.Act.WAIT && t.text() != null && !keys.contains(t.text())) missing.add(t.text());
            List<Todo> can = l.stream().filter(t -> t.act() != Todo.Act.WAIT).toList(); if (can.isEmpty()) { if (b.explores()) roam(b); return; }
            Todo t = can.getFirst().text().startsWith("task.late") ? can.getFirst() : pick == 1 && can.stream().anyMatch(x -> OTHER.contains(x.text())) ? can.stream().filter(x -> OTHER.contains(x.text())).findFirst().orElseThrow() : can.stream().anyMatch(x -> close(b, x)) && bots.size() == 1 ? can.stream().filter(x -> close(b, x)).findFirst().orElseThrow() : can.get(bots.indexOf(b) % can.size()); b.sneak = false; b.fly = t.act() == Todo.Act.FLY || t.act() == Todo.Act.WAIT;
            if (b.fly) for (Bot x : bots) if (!x.explores()) x.fly = true;
            double v = b.fly ? .7 : .27; Vec3 at = t.at();
            // who has set out to return to a scene goes all the way, and does not turn round where its circle begins
            if (b.back != null && (b.pos.distanceTo(b.back) < 12 || ++b.far > 3000)) { b.back = null; b.far = 0; } if (b.back == null && "task.back".equals(t.text()) && b.pos.distanceTo(at) > 60 && Doors.at(at) == Doors.at(b.pos)) b.back = at; if (b.back != null) { b.walk(b.back, v); return; }
            if (at != null && Doors.at(at) != Doors.at(b.pos)) { if (++b.far > 400) bad(s.stage + ": no door to " + t + " from " + b.pos + " " + props.keySet() + " " + story.running().keySet()); } else b.far = 0;
            switch (t.act()) {
                case GO, FLY, BOSS, CHOOSE -> { if (at != null) { b.walk(at, v); b.face(at); if (t.act() == Todo.Act.FLY && b.cool == 0 && b.pos.distanceTo(at) < 26 && t.id().endsWith("match")) { b.cool = 15; story.cast(b, "bolt"); } } }
                case FOLLOW -> { if (at != null && b.pos.distanceTo(at) > 5) b.walk(at, v); }
                case LOOK -> { if (!clumsy || r.nextInt(30) > 0) b.face(at); }
                case SNEAK -> { if (clumsy && r.nextInt(5) > 0) { b.walk(at, v); return; } Vec3 g = who.get(t.id()); b.sneak = true; boolean close = g != null && g.distanceTo(b.pos) < 10 && g.distanceTo(at) > 6; if (!close || r.nextInt(3) == 0) b.walk(at, .09); }
                case LESSON -> { if (t.id().equals("door")) { b.walk(at, v); if (b.pos.distanceTo(at) < 4 && b.cool == 0) { b.cool = 100; b.stats.put("rank", b.stat("rank") + 1); } } }
                case TALK -> { if (b.pos.distanceTo(at) > 2.5) b.walk(at, v); else if (b.cool == 0) { b.cool = 15; b.face(at); if (!story.talk(b, t.id())) bad("nobody answers: " + t.id() + " in " + t.text()); } }
                case USE -> { if (b.pos.distanceTo(at) > 2.5) b.walk(at.add(0, -1, 0), v); else if (b.cool == 0) { b.cool = 12; b.face(at); b.own = t.id().startsWith("way_") || t.id().startsWith("back_"); if (!props.containsKey(t.id())) bad("nothing to use: " + t.id() + " in " + t.text()); story.use(b, clumsy && r.nextInt(3) == 0 ? props.keySet().stream().skip(r.nextInt(props.size())).findFirst().filter(x -> !x.startsWith("way_") && !x.startsWith("back_")).orElse("") : t.id()); if (r.nextInt(4) == 0 && b.answer == null && !t.id().startsWith("way_") && !t.id().startsWith("back_")) story.use(b, t.id()); b.own = false; } }
                case CAST -> { if (b.pos.distanceTo(at) > 14) b.walk(at, v); else { b.face(at); if (b.cool == 0) { b.cool = 15; story.cast(b, t.id()); if (r.nextInt(4) == 0) story.cast(b, "bolt"); } } }
                case FIGHT -> { int f = Integer.parseInt(t.id()); if (b.pos.distanceTo(at) > 14) b.walk(at, v); else if (b.cool == 0 && foes.containsKey(f)) { b.cool = 15; if (!story.hit(b, f)) { Foe x = foes.get(f); x.hp -= 3; if (x.hp <= 0) foes.remove(f); } if (r.nextInt(clumsy ? 25 : 400) == 0) story.deadly(b); } }
                default -> {}
            }
        }
    }
    static final Set<String> missing = new TreeSet<>(); static boolean trace; static final Map<String, String> ENTER = new HashMap<>();

    static JsonElement read(Path p) throws Exception { return JsonParser.parseString(Files.readString(p)); }
    static void load(Path root) throws Exception {
        Path st = root.resolve("modules/story/data/hogwarts_saga/story"); lines = read(st.resolve("lines.json")).getAsJsonObject(); people = read(st.resolve("people.json")).getAsJsonObject(); for (JsonElement e : read(st.resolve("keys.json")).getAsJsonArray()) keys.add(e.getAsString());
        for (JsonElement e : read(root.resolve("design/stages.json")).getAsJsonArray()) { JsonObject o = e.getAsJsonObject(); if (!o.get("enter").getAsString().equals("-")) ENTER.put(o.get("id").getAsString(), o.get("enter").getAsString()); }
        try (var d = Files.newDirectoryStream(root.resolve("modules"))) { for (Path m : d) { Path f = m.resolve("data/hogwarts_saga/saga_map"); if (!Files.isDirectory(f)) continue; try (var g = Files.newDirectoryStream(f, "*.json")) { for (Path j : g) { JsonObject o = read(j).getAsJsonObject(); if (o.has("markers")) for (var e : o.getAsJsonObject("markers").entrySet()) markers.put(e.getKey(), points(e.getValue().getAsJsonArray())); } } } }
        Path extra = root.resolve("build/castle-marks.json"); if (Files.exists(extra)) for (var e : read(extra).getAsJsonObject().entrySet()) markers.putIfAbsent(e.getKey(), points(e.getValue().getAsJsonArray()));
    }
    static List<Vec3> points(JsonArray a) { List<Vec3> l = new ArrayList<>(); if (a.size() > 0 && a.get(0).isJsonPrimitive()) l.add(v(a)); else for (JsonElement e : a) l.add(v(e.getAsJsonArray())); return l; }
    static Vec3 v(JsonArray a) { return new Vec3(a.get(0).getAsDouble() + .5, a.get(1).getAsDouble(), a.get(2).getAsDouble() + .5); }

    /** A window that closes because its player left answers -1, as on the server. */
    static void leave(Bot b) { b.busy = 0; b.after = null; b.asks.clear(); IntConsumer a = b.answer; b.answer = null; if (a != null) a.accept(-1); }
    /** STORY: straight on. ROAMFIRST: explores for a long time, then joins. WANDER: leaves in the middle again and again, also by changing the choice. FRIEND: the second one explores all the time. */
    /** IDLE: the last one stands in every scene, does nothing and answers nothing. */
    enum Plan { STORY, ROAMFIRST, WANDER, FRIEND, IDLE }
    /** Two who never begin the story: it waits, and they still get a wand, a house, lessons and all fifteen side quests. */
    static void never(long seed) {
        Save s = new Save(); List<Bot> all = new ArrayList<>(List.of(new Bot("Ann"), new Bot("Ben"))); for (Bot b : all) { b.flags.add(StoryMode.EXPLORE); b.roam = 1; }
        Fake w = new Fake(s, all, seed); w.begin(); int t = 0; long want = Story.quests().size();
        for (; t < 400000; t++) { w.tick(); if (s.stage != Stage.C1_WAND || !s.goals.isEmpty() || w.num("beat.c1_wand") > 0) { bad("the story moves without anybody who follows it: " + s.stage + " " + s.num); return; } if (t > 60000 && all.stream().allMatch(b -> Story.finishedQuests(b) >= want && b.house != null && b.has("wand") && b.has.stream().anyMatch(x -> x.startsWith("lesson:")))) break; }
        for (Bot b : all) { if (!b.has("wand") || b.house == null) bad("an explorer has no wand or house"); if (Story.finishedQuests(b) < want) bad("an explorer finished only " + Story.quests().values().stream().filter(q -> b.flag("paid.side." + q.id())).map(Story.Quest::id).toList() + " running " + w.story.running().keySet() + " todo " + w.story.todo(b) + " at " + b.pos); if (b.has.stream().noneMatch(x -> x.startsWith("lesson:"))) bad("an explorer had no lesson"); }
        System.out.println("never began the story: all side quests, wand and house after " + t / 1200 + " minutes");
    }
    /**
     * The story stops in the middle of this stage: whoever followed it goes away or prefers to explore. Then somebody comes who has never been here and does everything else first:
     * wand, house, every side quest. Nothing of the story may move meanwhile. After that he follows it, as an Expert who has all lessons and spells behind him, to the end.
     */
    static void parked(Stage at, long seed) {
        Random r = new Random(seed * 13 + at.ordinal()); Save s = new Save(); List<Bot> here = new ArrayList<>(List.of(new Bot("Ann"))); Bot ann = here.getFirst(), cid = new Bot("Cid"); Fake w = new Fake(s, here, seed + at.ordinal()).begin(); int t = 0, more = r.nextInt(1500);
        while (s.stage.ordinal() < at.ordinal() || s.stage == at && more-- > 0) { w.tick(); if (++t > 4000000) { bad("never came to " + at); return; } }
        Stage stop = s.stage; if (r.nextBoolean()) { leave(ann); here.remove(ann); } else { ann.flags.add(StoryMode.EXPLORE); ann.roam = 1; w.seats.remove(ann.name); }
        for (int i = 0; i < 40; i++) w.tick(); Map<String, Integer> beats = beats(s); Set<String> goals = Set.copyOf(s.goals); if (r.nextInt(3) == 0) { for (Bot b : here) leave(b); int now = w.now; w = new Fake(s, here, seed + 7); w.now = now; w.begin(); }
        cid.flags.add(StoryMode.EXPLORE); cid.roam = 1; cid.pos = w.at("story.arrival"); here.add(cid);
        for (t = 0; t < 400000 && !(Story.finishedQuests(cid) >= Story.quests().size() && cid.house != null && cid.has("wand")); t++) w.tick();
        if (s.stage != stop || !beats(s).equals(beats) || !s.goals.equals(goals)) bad("parked in " + stop + ": the story moves without a follower, " + beats + " " + beats(s));
        if (Story.finishedQuests(cid) < Story.quests().size() || cid.house == null || !cid.has("wand")) bad("parked in " + stop + ": a newcomer who explores lacks " + Story.quests().values().stream().filter(q -> !cid.flag("paid.side." + q.id())).map(q -> q.id() + " from " + q.giver(w0(s, here))).toList() + " wand " + cid.has("wand") + " house " + cid.house + " running " + w.story.running().keySet() + " todo " + w.story.todo(cid) + " at " + cid.pos);
        waited = Math.max(waited, t); leave(cid);
        cid.stats.put("rank", 3); for (String x : List.of("lumos", "incendio", "revelio", "diffindo", "expelliarmus", "reparo", "riddikulus", "expecto_patronum", "protego", "stupefy", "wingardium_leviosa", "alohomora")) cid.has.add("spell:" + x); for (Subject x : Subject.values()) for (int n = 1; n < 4; n++) cid.has.add("lesson:" + x.id() + n);
        cid.flags.remove(StoryMode.EXPLORE); cid.roam = 0; Stage was = s.stage; int since = 0;
        for (t = 0; s.stage != Stage.C8_AFTER; t++) { w.tick(); if (s.stage != was) { was = s.stage; since = t; } if (t - since > 60000) { bad("parked in " + stop + ", taken up again by an Expert: stuck in " + s.stage + " todo " + w.story.todo(cid) + " at " + cid.pos); return; } }
    }
    static final Map<String, Integer> absent = new TreeMap<>(); static int waited; private static Fake w0(Save s, List<Bot> here) { return new Fake(s, here, 1).begin(); }
    private static Map<String, Integer> beats(Save s) { Map<String, Integer> m = new TreeMap<>(); s.num.forEach((k, v) -> { if (k.matches("beat\\.c\\d_[a-z_]+")) m.put(k, v); }); return m; }
    /** One whole story. chaos: people leave, the server restarts in the middle, bosses are lost. */
    static int run(long seed, int players, boolean chaos, boolean noModules, Plan plan) {
        Save s = new Save(); List<Bot> all = new ArrayList<>(List.of(new Bot("Ann"))); for (String n : List.of("Ben", "Cleo", "Dan", "Eva", "Finn", "Gus", "Hal").subList(0, players - 1)) all.add(new Bot(n)); Random r = new Random(seed * 31);
        List<Bot> here = new ArrayList<>(all); if (chaos && players > 1) here.subList(1 + (players - 1) / 2, players).clear();               // the second one, or half of them, join later
        if (plan == Plan.IDLE) all.getLast().idle = true;
        Fake w = new Fake(s, here, seed); w.noModules = noModules; w.clumsy = seed % 3 == 1; w.pick = (int) (seed % 5) % 3; w.begin(); if (plan == Plan.ROAMFIRST) for (Bot b : all) { b.flags.add(StoryMode.EXPLORE); b.roam = 30000 + r.nextInt(30000); } if (plan == Plan.FRIEND) { for (Bot b : all.subList(1, (players + 2) / 2)) { b.flags.add(StoryMode.EXPLORE); b.roam = 1; } } Stage was = s.stage; int since = 0, t = 0;
        while (s.stage != Stage.C8_AFTER || w.story.running().values().stream().anyMatch(x -> !x.heroes().isEmpty()) || Story.finishedQuests(here.getFirst()) < Story.quests().size() || here.stream().anyMatch(b -> !b.explores() && !b.idle && (!b.has("wand") || b.house == null))) {
            w.tick(); t++; if (trace && t % 1200 == 0 && s.stage == Stage.C6_RELICS) System.out.println(t + " " + here.getFirst().pos + " cool " + here.getFirst().cool + " busy " + here.getFirst().busy + " " + w.story.running().keySet() + " " + w.story.todo(here.getFirst()).stream().map(x -> x.text() + "@" + x.at() + x.done()).toList());
            if (plan == Plan.ROAMFIRST) for (Bot b : all) if (b.roam > 0 && --b.roam == 0) { b.flags.remove(StoryMode.EXPLORE); since = t; if (s.stage != Stage.C1_WAND && players == 1) bad("the story began by itself"); }
            if (plan == Plan.WANDER) for (Bot b : here) if (s.stage != Stage.C8_AFTER && b.wander == 0 && b.roam == 0 && b.busy == 0 && b.answer == null && r.nextInt(3000) == 0) { b.wander = 400 + r.nextInt(1500); b.to = null; w.seats.remove(b.name); if (r.nextBoolean()) { b.flags.add(StoryMode.EXPLORE); b.roam = b.wander + 200; } } else if (b.roam > 0 && --b.roam == 0) b.flags.remove(StoryMode.EXPLORE);
            if (s.stage != was) { if (System.getProperty("saga.slow") != null && t - since > 20000) System.out.println("SLOW " + was + " " + (t - since) / 20 + " s seed " + seed + " players " + players + " chaos " + chaos + " none " + noModules + " " + plan); longest.merge(was.id() + (players > 1 ? " x" + players : ""), t - since, Math::max); was = s.stage; since = t; if (chaos && r.nextInt(3) == 0) w.bossFails = 2; if (chaos && players > 1) { List<Bot> away = all.stream().filter(b -> !here.contains(b)).toList(); if (!away.isEmpty() && r.nextInt(3) == 0) { Bot b = away.get(r.nextInt(away.size())); b.pos = here.getFirst().pos; here.add(b); } else if (here.size() > 1 && r.nextInt(12) == 0) leave(here.remove(r.nextInt(here.size()))); } }
            if (s.stage == Stage.C6_RELICS && t % 3000 == 300 && r.nextBoolean()) w.num("whisper", 1 + r.nextInt(3));
            if (t == since + 200) for (var e : w.story.scene().chats.entrySet()) { w.scene(e.getValue()); if (!w.who.containsKey(e.getKey())) bad(s.stage + ": " + e.getKey() + " has a line but is not there"); }
            if (t == since + 210 && r.nextBoolean()) for (String x : List.copyOf(w.story.scene().extras.keySet())) if (w.hasProp(x)) w.story.use(here.getFirst(), x);
            if (chaos && r.nextInt(4000) == 0) { w.offline = true; for (int i = 0; i < 100; i++) w.tick(); w.offline = false; }
            if (chaos && r.nextInt(5000) == 0) { boolean run = false; for (Bot b : here) { b.busy = 0; b.after = null; b.answer = null; b.asks.clear(); } Fake n = new Fake(s, here, seed + t); n.noModules = noModules; n.clumsy = w.clumsy; n.pick = w.pick; n.now = w.now; n.bossFails = w.bossFails; w = n; w.begin(); }
            // side quests are taken when nothing else is asked of the first bot, at the end or on the way
            if (t % 400 == 0 && w.story.running().values().stream().allMatch(x -> x.heroes().isEmpty()) && (s.stage == Stage.C8_AFTER || r.nextInt(6) == 0)) for (Story.Quest q : Story.quests().values()) if (w.story.open(q, here.getFirst()) || w.story.joins(q, here.getFirst())) { Bot b = here.getFirst(); if (b.answer != null || b.busy()) break; String g = q.giver(w); int before = w.num("side." + q.id()); if (g.startsWith("prop:")) { if (w.hasProp(g.substring(5))) w.story.use(b, g.substring(5)); } else if (w.who.containsKey(g)) w.story.talk(b, g); else if (s.stage == Stage.C8_AFTER) { bad("quest " + q.id() + ": " + g + " is not there after the story"); } if (w.num("side." + q.id()) != before || b.answer != null) break; }
            if (t - since > (s.stage == Stage.C8_AFTER ? 400000 : plan == Plan.STORY ? 40000 : 90000) && here.stream().anyMatch(b -> !b.explores())) { bad("stuck in " + s.stage + " seed " + seed + " players " + here.size() + " todo " + w.story.todo(here.getFirst()) + " at " + here.getFirst().pos + " running " + w.story.running().keySet()); return t; }
        }
        // the last scene from the menu
        w.story.event(here.getFirst(), "menu.last_scene"); for (int i = 0; i < 4000; i++) w.tick(); if (!w.story.todo(here.getFirst()).isEmpty()) bad("the last scene does not end: " + w.story.todo(here.getFirst()));
        for (Bot b : here) if (!b.explores() && !b.idle) { if (!b.has("wand")) bad("no wand"); if (b.house == null) bad("no house"); }
        return t;
    }
    public static void main(String[] a) throws Exception {
        load(Path.of(a[0])); Blocks.load(System.getProperty("saga.map")); int runs = Integer.parseInt(a[1]); trace = a.length > 2 && a[2].equals("trace");
        dev.saga.story.chapter.Chapters.init();
        for (Stage x : Stage.values()) if (x != Stage.C1_LETTER && !Story.scripted().contains(x)) bad("no script for " + x);
        if (a.length > 2 && a[2].startsWith("parked:")) { String[] q = a[2].split(":"); trace = true; parked(Stage.byId(q[1]), Long.parseLong(q[2])); System.out.println(problems.size() + " problems"); return; }
        if (a.length > 2 && a[2].startsWith("story:")) { String[] q = a[2].split(":"); trace = true; run(Long.parseLong(q[1]), Integer.parseInt(q[2]), q[3].equals("1"), q[4].equals("1"), Plan.valueOf(q[5])); System.out.println(problems.size() + " problems"); return; }
        long ticks = 0; int n = 0;
        for (int i = 0; i < runs; i++) for (int k = 0; k < 6; k++) { try { ticks += run(i * 17L + k, k % 2 + 1, k == 2 || k == 3, k > 3, Plan.STORY); } catch (RuntimeException e) { bad("run " + i + "/" + k + ": " + e); e.printStackTrace(System.out); } n++; }
        for (int i = 0; i < runs; i++) for (int k = 0; k < 5; k++) { Plan p = k < 2 ? Plan.ROAMFIRST : k < 4 ? Plan.WANDER : Plan.FRIEND; try { ticks += run(i * 23L + 100 + k, k == 4 ? 2 : k % 2 + 1, false, false, p); } catch (RuntimeException e) { bad("run " + p + " " + i + "/" + k + ": " + e); e.printStackTrace(System.out); } n++; }
        for (int i = 0; i < runs; i++) for (int k = 0; k < 7; k++) { int many = new int[]{4, 8, 4, 8, 2, 4, 8}[k]; Plan p = k < 2 ? Plan.STORY : k < 4 ? Plan.STORY : k == 6 ? Plan.FRIEND : Plan.IDLE; try { ticks += run(i * 29L + 200 + k, many, k == 2 || k == 3, false, p); } catch (RuntimeException e) { bad("run " + p + " x" + many + " " + i + "/" + k + ": " + e); e.printStackTrace(System.out); } n++; }
        for (int i = 0; i < runs; i++) try { never(i * 7L + 3); } catch (RuntimeException e) { bad("never " + e); e.printStackTrace(System.out); }
        for (int i = 0; i < Math.max(1, runs / 5); i++) for (Stage x : Stage.values()) if (x != Stage.C1_LETTER && x != Stage.C8_AFTER) try { parked(x, i * 11L + 5); } catch (RuntimeException e) { bad("parked " + x + " " + e); e.printStackTrace(System.out); }
        System.out.println("the story waiting in each stage: a newcomer did everything else in " + waited / 1200 + " minutes at the most, then followed it to the end");
        System.out.println("givers who were not there: " + absent);
        for (String k : Encounters.kinds()) if (!seenScenes.contains("enc." + k) && !seenScenes.contains("enc." + k + ".0")) bad("nobody met " + k);
        for (String m : missing) bad("HUD text missing: " + m);
        Set<String> unused = new TreeSet<>(lines.keySet()); unused.removeAll(seenScenes); unused.removeIf(x -> x.startsWith("idle.") || x.startsWith("whisper") || x.startsWith("half."));
        System.out.println(n + " stories, " + ticks / n / 1200 + " minutes each on average; scenes never heard: " + unused);
        System.out.println("offers to skip: " + skips);
        System.out.println("longest stage in seconds: " + longest.entrySet().stream().sorted((x, y) -> y.getValue() - x.getValue()).limit(14).map(e -> e.getKey() + " " + e.getValue() / 20).toList());
        if (trace) System.out.println("models " + models + "\nsounds " + sounds + "\nbursts " + bursts + "\nscreens " + screens + "\nchanges " + changes + "\nfolk " + folk + "\nmarkers " + markersUsed);
        if (System.getProperty("saga.models") != null) Files.writeString(Path.of(System.getProperty("saga.models")), String.join(",", models));
        Blocks.report(); System.out.println(problems.size() + " problems"); System.exit(problems.isEmpty() ? 0 : 1);
    }
}
