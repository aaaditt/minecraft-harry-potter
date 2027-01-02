package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/**
 * A line of beats, played one after the other. A stage has one track, or one for each of its goals, which run side by side so that two players can split up.
 * Only the number of the current beat is saved.
 */
public final class Track {
    public final String id;
    private final List<Beat> beats = new ArrayList<>();
    private World w; private Supplier<List<Hero>> who;
    private int index; private boolean running, over; private Vec3 place; private Hero mover; private boolean away; private Beat asked;
    /** The track whose beat is being worked on: helpers such as hopAll need to know for whom. */
    static Track current;
    public static Track scene() { return current; }
    /** What a conversation or a question leads to belongs to the scene that opened it. */
    public static void in(Track t, Runnable r) { Track was = current; current = t; try { r.run(); } finally { current = was; } }
    /** So near is somebody who takes part. */
    static final double NEAR = 72;
    private int nextOffer, tried, offered = -1;
    /** Ticks until the current beat starts again after a failure. */
    int failing;
    /** An open conversation of a player in this track; nobody is asked twice. */
    final java.util.Set<java.util.UUID> talking = new java.util.HashSet<>();

    /** False if this player is in a conversation of this track already. */
    public boolean talk(Hero h) { return talking.add(h.id()); }
    public void quiet(Hero h) { talking.remove(h.id()); }

    public Track(String id) { this.id = id; }
    public Track add(String name, Beat b) {
        b.name = name; b.track = this;
        for (Beat x : beats) if (x.name.equals(name)) throw new IllegalArgumentException(id + ": two beats called " + name);
        beats.add(b); return this;
    }
    public Track run(java.util.function.Consumer<World> c) { return add("run" + beats.size(), new Beats.Run(c)); }
    /** People and things in place; done again when the story resumes later in this track. */
    public Track set(java.util.function.Consumer<World> c) { Beat b = new Beats.Run(c); b.setting = true; return add("set" + beats.size(), b); }

    public List<Beat> beats() { return beats; }
    public Beat now() { return over || index >= beats.size() ? null : beats.get(index); }
    public boolean over() { return over; }
    public List<Hero> heroes() { return who.get(); }
    /** Those who are near the work of this track; everybody if nobody is. Lines are spoken to them, so that two players who split up do not hear each other's scenes. */
    public List<Hero> audience() {
        List<Hero> all = heroes(); if (now() == null || all.size() < 2) return all;
        List<Hero> l = present(); return l.isEmpty() ? all : l;
    }
    /** Where this track is being played: the place of its task, or of the last one that had a place. Null at the very beginning. */
    public Vec3 place() { return place; }
    public void place(Vec3 at) { place = at; }
    private void keep() { w.num("beat." + id + ".at", place == null ? 0 : 1); if (place != null) { w.num("beat." + id + ".x", (int) Math.floor(place.x)); w.num("beat." + id + ".y", (int) Math.floor(place.y)); w.num("beat." + id + ".z", (int) Math.floor(place.z)); } }
    private Vec3 kept() { return w.num("beat." + id + ".at") == 0 ? null : new Vec3(w.num("beat." + id + ".x") + .5, w.num("beat." + id + ".y"), w.num("beat." + id + ".z") + .5); }
    private void look(Beat b) { for (Todo t : b.todo()) if (t.at() != null) { place = t.at(); return; } }
    public List<Hero> present() { return place == null ? heroes() : heroes().stream().filter(h -> h.pos().distanceTo(place) < NEAR).toList(); }
    /** Somebody is in the middle of it, not only passing by the place where it would begin. */
    public boolean engaged() {
        if (over || !running || place == null) return false;
        boolean begun = false; for (int i = 0; i <= index && !begun; i++) { Beat b = beats.get(i); begun = !b.setting && !(b instanceof Beats.Run) && !(b instanceof Acts.Way) && !(b instanceof Beats.Lesson); }
        double r = begun ? NEAR : 20;
        for (Hero h : heroes()) if (h.pos().distanceTo(place) < r) return true; return false;
    }
    /** The scene has stopped because everybody went away. */
    public boolean away() { return away && !over; }
    /** Those whom a hop of the scene takes along: who is there, or else the one who chose to go on. Nobody is fetched from elsewhere. */
    public List<Hero> movers() { List<Hero> l = present(); return !l.isEmpty() ? l : mover != null && heroes().contains(mover) ? List.of(mover) : List.of(); }

    public void open(World world, Supplier<List<Hero>> heroes) { open(world, heroes, null); }
    /** from: where the players were left by what came before. */
    public void open(World world, Supplier<List<Hero>> heroes, Vec3 from) {
        w = world; who = heroes; for (Beat b : beats) b.w = world; place = kept(); if (place == null) place = from;
        index = Math.min(world.num("beat." + id), beats.size());
        for (int i = 0; i < index; i++) if (beats.get(i).setting) beats.get(i).begin();
        if (index >= beats.size()) over = true;
    }
    /** Every two ticks. */
    public void tick() {
        if (over) return;
        if (heroes().isEmpty()) { pause(); return; }
        Track was = current; current = this; try { step(); } finally { current = was; }
    }
    private void step() {
        for (int guard = 0; guard < 64 && !over; guard++) {
            Beat b = beats.get(index);
            if (!running && b.waits() && b.home() != null) place = b.home();
            away = (running ? b.stays() : b.waits()) && present().isEmpty(); if (away) { pause(); return; }
            if (!running) { running = true; nextOffer = b.patience * 20; tried = 0; offered = -1; b.begin(); }
            look(b);
            if (failing > 0) { failing -= 2; if (failing <= 0) { failing = 0; b.stop(); b.begin(); } return; }
            b.age += 2; if (atWork(b)) tried += 2;
            if (!b.tick()) { if (failing <= 0) offer(b); return; }
            next(b, false);
        }
    }
    private void next(Beat b, boolean skipped) {
        Track was = current; current = this; try { leave(b, skipped); } finally { current = was; mover = null; }
    }
    private void leave(Beat b, boolean skipped) {
        failing = 0; talking.clear(); b.stop(); if (skipped) b.skipped(); b.end();
        if (over) return;                                       // the last line of a beat may have closed the track
        running = false; index++; w.num("beat." + id, index); keep();
        if (index >= beats.size()) over = true;
    }
    /** Only time spent at the place counts; somebody who explores the castle is not asked. */
    private boolean atWork(Beat b) { for (Todo t : b.todo()) { if (t.at() == null) return true; for (Hero h : heroes()) if (h.pos().distanceTo(t.at()) < 40) return true; } return false; }
    /** Nobody is held: after a while everybody present may choose to go on. */
    private void offer(Beat b) {
        boolean far = tried < nextOffer; if (offered >= 0 && w.now() - offered < 1200 || far && (id.startsWith("side_") || asked == b || b.age < 24000 + nextOffer)) return;     // from afar once at the most
        // Counts as asked only if somebody could be asked, and an answer that never comes does not end the offers.
        for (Hero h : heroes()) if (!h.busy()) { offered = w.now(); if (far) asked = b; w.ask(h, "ask.skip", 25, a -> { offered = -1; nextOffer = tried + 2400; if (a == 1 && !over && now() == b) { mover = h; next(b, true); } }); }
    }
    /** What brings a player back to a scene that has stopped. */
    Todo back() { Beat b = now(); String t = "task." + (b == null ? id : b.id()); return Todo.go(place).text(w.has(t) ? t : "task.back"); }
    /** For the bots and /saga admin: leave the current beat as if the players had chosen to. */
    public void skip() { Beat b = now(); if (b != null && running) next(b, true); }
    /** Everybody left. The beat starts from its beginning when somebody is back. */
    public void pause() { if (running && !over) { beats.get(index).stop(); running = false; failing = 0; talking.clear(); } }
    public void close() { pause(); over = true; }
    public boolean active() { return running && !over; }
    /** Forgets the progress, so that a side quest can be played by somebody else. */
    public void rewind() { w.num("beat." + id, 0); }
}
