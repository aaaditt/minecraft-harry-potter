package dev.saga.story.script;

import dev.saga.core.api.Stage;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.*;

/** Plays the stage scripts and the side quests. Knows nothing of Minecraft; the server calls it from its events. */
public final class Story {
    public interface Script { void write(Scene s, World w); }
    private static final Map<Stage, Script> SCRIPTS = new EnumMap<>(Stage.class);
    /**
     * A side quest, to be had from the first day on. heir: who gives it while the giver is not there. known: the story has to tell first who the giver is; up to the end of that stage the heir
     * speaks for him, and nobody learns the name. Null: always himself.
     */
    public record Quest(String id, String giver, String heir, Stage known, List<String> rewards, Consumer<Track> write, Consumer<World> place) {
        public String giver(World w) { return heir != null && (!known(w) || w.where(giver) == null) ? heir : giver; }
        public boolean known(World w) { return known == null || w.stage().ordinal() > known.ordinal(); }
        String ask(World w) { return "side." + id + (giver(w).equals(giver) ? ".ask" : ".ask_other"); }
    }
    private static final Map<String, Quest> QUESTS = new LinkedHashMap<>();
    public static void script(Stage s, Script x) { if (SCRIPTS.put(s, x) != null) throw new IllegalStateException("two scripts for " + s); }
    public static void quest(Quest q) { QUESTS.put(q.id, q); }
    public static Map<String, Quest> quests() { return QUESTS; }
    public static Set<Stage> scripted() { return SCRIPTS.keySet(); }

    public final World w; private Scene scene; private Stage loaded; private Track last;
    private final Map<String, Track> running = new LinkedHashMap<>(); private final Map<UUID, Integer> idle = new HashMap<>(); private boolean questsLoaded;
    public Story(World w) { this.w = w; }
    public Scene scene() { return scene; }

    private void load(Stage s) {
        Vec3 from = null; if (scene != null) { for (Track t : scene.tracks()) if (t.place() != null) from = t.place(); scene.tracks().forEach(t -> { if (t.active()) t.pause(); }); scene.extras.keySet().forEach(w::drop); w.releaseAll(); }
        loaded = s;
        if (w.num("stage") != s.ordinal() + 1) { w.forget("beat.c"); w.num("stage", s.ordinal() + 1); w.forget("fails."); }
        scene = new Scene(s.id(), w); Script x = SCRIPTS.get(s); if (x != null) x.write(scene, w);
        List<Track> all = scene.tracks(); for (Track t : all) if (t.active()) t.pause();
        scene.before.open(w, w::party, from); if (scene.before.over()) openGoals();
        for (Hero h : w.party()) w.supply(h);
    }
    private Vec3 left() { return scene.before.place(); }
    private boolean goalsOpen;
    private void openGoals() { goalsOpen = true; scene.goals.forEach((g, t) -> { t.open(w, w::party, left()); if (w.goalDone(g) && !t.over()) t.close(); }); if (scene.goals.isEmpty()) scene.after.open(w, w::party, left()); }
    private boolean afterOpen;

    /** Every two ticks. */
    public void tick() {
        Stage s = w.stage(); if (s != loaded) { goalsOpen = afterOpen = false; load(s); }
        List<Hero> party = w.party();
        if (!questsLoaded) { questsLoaded = true; for (Quest q : QUESTS.values()) if (w.num("side." + q.id) == 1) run(q); }
        if (!party.isEmpty() && scene != null) {
            for (Scene.Extra e : scene.extras.values()) if (!scene.taken.contains(e.id()) && !w.hasProp(e.id()) && w.now() % 40 < 2) w.prop(e.id(), e.model(), Beats.Inspect.spot(w, e.marker()).add(e.side()).add(0, e.lift(), 0), .7f, 0xFFFFFFFF, true, e.label());
            if (!scene.before.over()) scene.before.tick();
            else {
                if (!goalsOpen) openGoals();
                if (!scene.goals.isEmpty()) {
                    boolean all = true, one = false;
                    for (var e : scene.goals.entrySet()) { Track t = e.getValue(); if (!t.over()) t.tick(); if (t.over()) { one = true; if (!w.goalDone(e.getKey())) w.goal(e.getKey()); } else all = false; if (w.stage() != loaded) return; }
                    if (all || scene.any && one) { if (!afterOpen) { afterOpen = true; Vec3 at = left(); for (Track t : scene.goals.values()) if (t.place() != null && !t.present().isEmpty()) at = t.place(); scene.goals.values().forEach(Track::close); scene.after.open(w, w::party, at); } }
                } else afterOpen = true;
                if (afterOpen) { if (!scene.after.over()) scene.after.tick(); if (scene.after.over() && SCRIPTS.containsKey(loaded) && loaded != Stage.C8_AFTER) { w.finish(); return; } }
            }
        } else if (scene != null) scene.tracks().forEach(t -> { if (t.active()) t.pause(); });
        for (var it = running.entrySet().iterator(); it.hasNext(); ) { var e = it.next(); Track t = e.getValue(); t.tick(); if (t.over()) { it.remove(); if (w.num("side." + e.getKey()) == 1) done(QUESTS.get(e.getKey())); } }
        if (last != null) { if (party.isEmpty()) last.pause(); else last.tick(); if (last.over()) last = null; }
        if (w.now() % 200 < 2) for (Quest q : QUESTS.values()) if (q.place != null && w.here().stream().anyMatch(h -> offers(q, h))) q.place.accept(w);
        if (w.now() % 20 < 2 && !w.here().isEmpty()) { List<Vec3> l = new ArrayList<>(); for (Track t : tracks()) { if (t.away()) l.add(t.place()); else if (t.active()) { for (Todo d : t.now().todo()) if (d.at() != null) l.add(d.at()); for (Hero h : t.heroes()) for (Todo d : t.now().todoFor(h)) if (d.at() != null) l.add(d.at()); } } Doors.tick(w, l); }
    }
    private List<Track> tracks() { List<Track> l = new ArrayList<>(); if (scene != null) l.addAll(scene.active()); l.addAll(running.values()); if (last != null) l.add(last); return l; }
    /** Followers are in the middle of a scene: the clock and the sky belong to it. */
    public boolean attended() { return scene != null && scene.active().stream().anyMatch(Track::engaged) || last != null && last.active(); }
    public boolean sceneAt(Vec3 at, double r) { return scene != null && scene.active().stream().anyMatch(t -> t.engaged() && t.place().distanceTo(at) <= r); }

    // ---- side quests: each belongs to those who play it, whether they follow the story or not
    private static String on(Quest q) { return "on.side." + q.id; }
    private static String paid(Quest q) { return "paid.side." + q.id; }
    public boolean running(Quest q) { return w.num("side." + q.id) == 1; }
    /** May this player begin it now? What a friend has finished can still be played by the other one. */
    public boolean open(Quest q, Hero h) { return !running(q) && !h.flag(paid(q)); }
    /** Somebody else is at it already. */
    public boolean joins(Quest q, Hero h) { return running(q) && !h.flag(on(q)) && !h.flag(paid(q)); }
    private boolean offers(Quest q, Hero h) { return open(q, h) || joins(q, h) && crew(q).isEmpty(); }
    private List<Hero> crew(Quest q) { return w.here().stream().filter(h -> h.flag(on(q))).toList(); }
    /** The same world, in which only those who play this quest are the party. */
    private World world(Quest q) {
        return (World) java.lang.reflect.Proxy.newProxyInstance(World.class.getClassLoader(), new Class<?>[]{World.class}, (o, m, a) -> {
            if (m.getName().equals("party")) return crew(q);
            try { return m.invoke(w, a); } catch (java.lang.reflect.InvocationTargetException e) { throw e.getCause(); }
        });
    }
    private void run(Quest q) { Track t = new Track("side_" + q.id); q.write.accept(t); World x = world(q); t.open(x, x::party); running.put(q.id, t); }
    public void begin(Quest q, Hero by) {
        w.forget("beat.side_" + q.id); w.num("side." + q.id, 1); by.flag(on(q), true); run(q);
        for (Hero h : w.here()) if (h != by && !h.busy() && !h.flag(paid(q)) && h.pos().distanceTo(by.pos()) < 24) w.ask(h, "ask.side", 25, a -> { if (a == 1 && running(q)) h.flag(on(q), true); });
    }
    private void done(Quest q) {
        w.num("side." + q.id, 2); w.forget("beat.side_" + q.id); List<Hero> l = crew(q); l.forEach(h -> pay(q, h));
        if (!l.isEmpty()) w.points(l.getFirst(), 10, "sidequest");
        if (w.has("side." + q.id + ".end")) w.say(l, "side." + q.id + ".end");
    }
    private void pay(Quest q, Hero h) { h.flag(on(q), false); h.flag(paid(q), true); for (String r : q.rewards) h.give(r); w.happened(h, "sidequest." + q.id); }
    /** A player comes in: what was finished while he was away is still his. */
    public void entered(Hero h) { for (Quest q : QUESTS.values()) if (h.flag(on(q)) && w.num("side." + q.id) == 2) pay(q, h); }
    private boolean offer(Hero h, String who, Predicate<Quest> from, Consumer<Quest> begun) {
        if (h.busy()) return false;
        for (Quest q : QUESTS.values()) if (from.test(q)) {
            if (open(q, h)) { w.open(h, who, q.ask(w), i -> { if (i == 0 && open(q, h)) { begun.accept(q); begin(q, h); } }); return true; }
            if (joins(q, h)) { w.open(h, who, "side.join", i -> { if (i == 0 && joins(q, h)) h.flag(on(q), true); }); return true; }
        }
        return false;
    }
    private Vec3 spot(String who, String marker) { var at = w.where(who); return at == null ? w.at(marker) : at; }
    public Map<String, Track> running() { return running; }
    public static long finishedQuests(Hero h) { return QUESTS.values().stream().filter(q -> h.flag(paid(q))).count(); }

    // ---- input from the game, in this order: story, side quests, services, the offer of a quest, a chat
    private List<Beat> beats() {
        List<Beat> l = new ArrayList<>(); if (scene != null) for (Track t : scene.active()) if (t.active() && t.now() != null) l.add(t.now());
        for (Track t : running.values()) if (t.active() && t.now() != null) l.add(t.now());
        if (last != null && last.active() && last.now() != null) l.add(last.now()); return l;
    }
    /** Only what this player takes part in: the story if he follows it, and the side quests he plays. */
    private List<Beat> beats(Hero h) { return beats().stream().filter(b -> in(b.track, h)).toList(); }
    private static boolean in(Track t, Hero h) { return t.heroes().stream().anyMatch(x -> x.id().equals(h.id())); }
    private boolean follows(Hero h) { return w.party().stream().anyMatch(x -> x.id().equals(h.id())); }
    private static boolean with(Beat b, BooleanSupplier f) { boolean[] r = new boolean[1]; Track.in(b.track, () -> r[0] = f.getAsBoolean()); return r[0]; }
    /** False: nothing special, the caller may ask other modules and then call idle(). */
    public boolean talk(Hero h, String who) {
        if (quiet(h) || w.talking(h)) return true;
        for (Beat b : beats(h)) if (b.track.failing == 0 && with(b, () -> b.talk(h, who))) return true;
        if (Services.talk(w, h, who)) return true;
        if (offer(h, who, q -> q.giver(w).equals(who), q -> {})) return true;
        if (scene != null && follows(h) && scene.chats.containsKey(who)) { w.open(h, who, scene.chats.get(who), i -> {}); return true; }
        return false;
    }
    /** Something to say when nothing else is: the newest lines this person has up to this chapter, in turn. */
    public void idle(Hero h, String who) {
        for (int c = w.stage().chapter; c >= 0; c--) { String s = c == 0 ? "idle." + who : "idle." + who + "." + c; int n = 0; while (w.has(s + (n == 0 ? "" : "_" + (n + 1)))) n++; if (n > 0) { int k = idle.merge(h.id(), 1, Integer::sum) % n; w.open(h, who, s + (k == 0 ? "" : "_" + (k + 1)), i -> {}); return; } }
        if (w.has("idle.anybody")) w.open(h, who, "idle.anybody", i -> {});
    }
    public boolean use(Hero h, String prop) {
        if (w.talking(h)) return true; if (Doors.use(w, h, prop)) return true;
        if (scene != null && follows(h)) { var e = scene.extras.get(prop); if (e != null && e.stays()) { e.on().accept(w, h); return true; } if (e != null && scene.taken.add(prop)) { w.drop(prop); e.on().accept(w, h); return true; } }
        for (Beat b : beats(h)) if (b.track.failing == 0 && with(b, () -> b.use(h, prop))) return true;
        return offer(h, "thing", q -> q.giver(w).equals("prop:" + prop), q -> w.drop(prop));
    }
    /** Things that are also touched by hand come last: a bolt at the dummy is not meant for the bottle beside it. */
    public boolean cast(Hero h, String spell) { for (Beat b : beats(h).stream().sorted(Comparator.comparing(b -> b instanceof Beats.Order)).toList()) if (b.track.failing == 0 && with(b, () -> b.cast(h, spell))) return true; return false; }
    public void event(Hero h, String what) {
        if (what.equals("menu.last_scene") && w.stage() == Stage.C8_AFTER && last == null) { last = new Track("last"); w.forget("beat.last"); LAST.accept(last); List<Hero> l = w.here().stream().filter(x -> x.id().equals(h.id()) || follows(x)).toList(); last.open(w, () -> l.stream().filter(x -> w.here().contains(x)).toList()); return; }
        for (Beat b : beats(h)) with(b, () -> { b.event(h, what); return true; });
    }
    /** The scene the menu offers at the very end. */
    public static Consumer<Track> LAST = t -> {};
    public boolean hit(Hero h, int foe) { for (Beat b : beats(h)) if (with(b, () -> b.hit(h, foe))) return true; return false; }
    public boolean deadly(Hero h) { for (Beat b : beats(h)) if (b.near1(h) && with(b, () -> b.deadly(h))) return true; return false; }
    public boolean quiet(Hero h) { return beats(h).stream().anyMatch(b -> b.quiet() && b.near1(h)); }
    public boolean holds(Hero h) { return beats(h).stream().anyMatch(b -> b.holds() && b.near1(h)); }

    /** What a player should see: story lines first, then the side quests he plays. At most four. */
    public List<Todo> todo(Hero h) { return todo(h, false); }
    public List<Todo> hud(Hero h) { return todo(h, true); }
    private List<Todo> todo(Hero h, boolean hud) {
        List<Todo> l = new ArrayList<>(); int s = w.stage().ordinal();
        boolean on = follows(h);                                            // somebody who explores is told nothing he did not ask for
        // whoever stands at one of several places is told what to do there first, then which others wait, the nearest before the far ones
        List<Todo> back = new ArrayList<>(); if (on) for (Track t : scene == null ? List.<Track>of() : scene.active()) if (t.away() && t.now() != null) back.add(t.back());
        back.sort(Comparator.comparingDouble(d -> d.at() == null ? 0 : d.at().distanceToSqr(h.pos())));
        boolean busy = !back.isEmpty() && beats(h).stream().filter(b -> scene.active().contains(b.track)).flatMap(b -> b.todoFor(h).stream()).anyMatch(d -> d.at() != null && d.at().distanceTo(h.pos()) < 72);
        if (!busy) l.addAll(back);
        if (!on) { }
        else if (s > Stage.C1_WAND.ordinal() && !h.has("wand")) l.add(Todo.of(Todo.Act.TALK, spot("ollivander", "hogsmeade.ollivander"), "ollivander").text("task.late.wand"));
        else if (s > Stage.C1_SORTING.ordinal() && h.house() == null) l.add(Todo.of(Todo.Act.TALK, spot("hat", "story.hat"), "hat").text("task.late.house"));
        else if (Services.half(w, h) && w.where("ottilie") != null) l.add(Todo.of(Todo.Act.TALK, w.where("ottilie"), "ottilie").text("task.late.mirror"));
        for (Beat b : beats(h)) {
            Beat x = b instanceof Acts.Case c ? c.inner() : b; if (x == null) continue;
            List<Todo> t = hud ? x.hud(h).stream().sorted(Comparator.comparingDouble(d -> d.at() == null ? 0 : d.at().distanceToSqr(h.pos()))).toList() : x.todoFor(h);
            int cap = b.track.id.startsWith("side_") ? 1 : 3;
            for (Todo d : t) if (cap-- > 0) l.add(d.text() != null ? d : d.text("task." + x.track.id + "." + x.name));
        }
        if (busy) l.addAll(back);
        for (Track t : running.values()) if (t.away() && t.now() != null && in(t, h)) l.add(t.back());
        List<Todo> out = new ArrayList<>();
        // three things to do at one place are one line: the nearest of them
        for (Todo d : l) if (!hud || out.stream().noneMatch(x -> d.text() != null && d.text().equals(x.text()))) out.add(Doors.via(w, h, d));
        return out.size() > 4 ? out.subList(0, 4) : out;
    }
}
