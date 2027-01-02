package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.BiConsumer;

/** One stage: a track before, one per goal side by side, a track after. */
public final class Scene {
    public final String id; public final World w;
    public final Track before, after; public final Map<String, Track> goals = new LinkedHashMap<>();
    /** One finished goal is enough. */
    public boolean any;
    /** Things and lines that are there but that nobody has to touch: prop id -> action, person -> scene. */
    public record Extra(String id, String model, String marker, double lift, BiConsumer<World, Hero> on, String label, Vec3 side, boolean stays) {}
    final Map<String, Extra> extras = new LinkedHashMap<>(); final Map<String, String> chats = new HashMap<>(); final Set<String> taken = new HashSet<>();

    public Scene(String id, World w) { this.id = id; this.w = w; before = new Track(id); after = new Track(id + "_end"); }
    public Track goal(String g) { return goals.computeIfAbsent(g, x -> new Track(id + "_" + g)); }
    public void extra(String prop, String model, String marker, double lift, BiConsumer<World, Hero> on) { extras.put(prop, new Extra(prop, model, marker, lift, on, null, Vec3.ZERO, false)); }
    /** Something to read. It stays where it is; side: how far from the marker. */
    public void notice(String prop, String model, String marker, Vec3 side, String scene) { extras.put(prop, new Extra(prop, model, marker, 0, (w, h) -> w.say(List.of(h), scene), prop, side, true)); }
    /** What somebody says during this stage when nothing depends on it. */
    public void chat(String who, String scene) { chats.put(who, scene); }

    public List<Track> tracks() { List<Track> l = new ArrayList<>(); l.add(before); l.addAll(goals.values()); l.add(after); return l; }
    public List<Track> active() {
        if (!before.over()) return List.of(before);
        List<Track> l = goals.values().stream().filter(t -> !t.over()).toList();
        return l.isEmpty() || any && goals.values().stream().anyMatch(Track::over) ? after.over() ? List.of() : List.of(after) : l;
    }
}
