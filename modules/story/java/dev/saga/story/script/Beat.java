package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.function.Consumer;

/** One thing to do in a scene. A beat sets up everything it needs in start(), so that it can begin again after a failure, a restart or an empty server. */
public abstract class Beat {
    /** Unique inside its track; the HUD text is "task.&lt;track&gt;.&lt;name&gt;". */
    public String name = "";
    public Track track; public World w;
    /** Active time in ticks: stands still while nobody is there. */
    public int age;
    public int fails;
    /** Seconds until the players are offered to move on. No beat can hold them longer than they want. */
    int patience = 240;
    /** Run again when the story resumes behind it: people and lights that have to be in place. */
    boolean setting;
    private Consumer<World> after, before;

    protected void start() {}
    /** Every two ticks. True when finished. */
    protected abstract boolean tick();
    /** Clears what start() made. Called on success, failure, skip and pause. */
    protected void stop() {}
    /** The players chose to move on: set the outcome a scene needs. */
    protected void skipped() {}

    // ---- input; true = this beat used it
    public boolean talk(Hero h, String who) { return false; }
    public boolean use(Hero h, String prop) { return false; }
    /** spell is "bolt" for the basic bolt. */
    public boolean cast(Hero h, String spell) { return false; }
    /** SagaEvents.HAPPENED and "boss.&lt;id&gt;". */
    public void event(Hero h, String what) {}
    /** True: the hit does no damage. */
    public boolean hit(Hero h, int foe) { return false; }
    /** A deadly hit. True: the beat dealt with it. By default the scene starts again, but only when nobody of those who are there is still standing. */
    public boolean deadly(Hero h) { if (down(h)) fail(h, null); else w.screen(h, "fade", 30); return true; }
    private final java.util.Map<java.util.UUID, Integer> fallen = new java.util.HashMap<>();
    /** Somebody fell. False while a friend at the scene has not fallen in the last ten seconds: the friends go on, and he stands up again. */
    protected boolean down(Hero h) {
        fallen.put(h.id(), age); fallen.values().removeIf(t -> age - t > 200);
        return track.present().stream().allMatch(x -> x.busy() || fallen.containsKey(x.id()));
    }
    /** Is this player part of what happens here? */
    boolean near1(Hero h) { for (Todo t : todo()) { Vec3 at = t.at() == null ? track.place() : t.at(); if (at == null || h.pos().distanceTo(at) < 48) return true; } return false; }
    /** True for whatever runs by itself (lines, pauses, fights): it waits while nobody is at the scene, and begins again when somebody comes back. */
    public boolean waits() { return false; }
    /** Not only to begin, also to go on: somebody has to be there all the time. Lines once begun are spoken to the end. */
    public boolean stays() { return false; }
    /** Still the beat that is being played, by itself or as one of the ways of another one. */
    protected boolean live() { Beat n = track.now(); return n == this || n != null && n.contains(this); }
    boolean contains(Beat b) { return false; }
    /** Where it will happen, if that is known before it begins. */
    Vec3 home() { return null; }
    /** True while the wand must not work (camera scenes). */
    public boolean quiet() { return false; }
    /** Scenes that must not be left through the travel menu. */
    public boolean holds() { return false; }

    public List<Todo> todo() { return List.of(Todo.wait_()); }
    /** The same for one player, where it differs. */
    public List<Todo> todoFor(Hero h) { return todo(); }
    /** What the HUD shows: the same, except where that would give a riddle away. */
    public List<Todo> hud(Hero h) { return todoFor(h); }

    // ---- for subclasses
    protected List<Hero> heroes() { return track.heroes(); }
    /** Heroes within r of a place. */
    protected List<Hero> near(Vec3 at, double r) { return heroes().stream().filter(h -> h.pos().distanceTo(at) <= r).toList(); }
    protected Hero nearest(Vec3 at) { return heroes().stream().min(java.util.Comparator.comparingDouble(h -> h.pos().distanceToSqr(at))).orElse(null); }
    private int firstOk = -1;
    /** True once everybody is ready; a minute and a half after the first one the scene goes on without those who are elsewhere. */
    protected boolean all(java.util.function.Predicate<Hero> ok) {
        if (heroes().stream().noneMatch(ok)) { firstOk = -1; return false; } if (firstOk < 0 || firstOk > age) firstOk = age;
        return age - firstOk > 1800 || heroes().stream().allMatch(h -> h.busy() || ok.test(h));
    }
    protected int secs() { return age / 20; }
    protected String id() { return track.id + "." + name; }
    /** 1, and a quarter more after four failures. */
    protected double assist() { return fails >= 4 ? 1.25 : 1; }
    protected void fail(Hero h, String line) {
        if (track.failing > 0) return;
        fails++; track.failing = 60;
        if (line != null) w.say(track.audience(), line);
        else if (fails == 2 && w.has("hint." + id())) w.say(track.audience(), "hint." + id());
        for (Hero x : heroes()) w.screen(x, "fade", 50);
    }

    // ---- building
    public Beat patience(int seconds) { patience = seconds; return this; }
    public Beat then(Consumer<World> c) { after = after == null ? c : after.andThen(c); return this; }
    /** For the variants of a Case: its texts end in this word. */
    public Beat named(String n) { name = n; return this; }
    public Beat first(Consumer<World> c) { before = c; return this; }
    void begin() { fallen.clear(); if (before != null) before.accept(w); start(); age = 0; }
    void end() { if (after != null) after.accept(w); }
}
