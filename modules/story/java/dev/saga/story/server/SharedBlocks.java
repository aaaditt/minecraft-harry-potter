package dev.saga.story.server;

import dev.saga.core.api.*;
import dev.saga.story.script.Hero;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** The world has only one set of blocks, and several stories may want something of it. Each says what it wants ("want.&lt;what&gt;" in its numbers); here it is decided. */
final class SharedBlocks {
    /** They stand in the way of others: the hedges on the pitch, the dance floor, the dark street, the ice. There while a scene with them is played, gone when it waits. */
    private static final Map<String, String> GUARDED = Map.of("maze", "path.maze", "ball", "story.ball_floor", "street_all", "story.street_lamps", "pool_frozen", "story.still_pool");
    /** Lamps that stay dark in one story: not while somebody from another one is in the street. */
    static final List<String> STREETS = List.of("street_1", "street_2", "street_3");
    final Changes changes; private final Stagehand first; private final Map<String, Integer> seen = new HashMap<>();
    /** first: the hands of the first company, which are there as long as the server runs; only for places and ground. */
    SharedBlocks(java.util.function.Function<SharedBlocks, Stagehand> first) { this.first = first.apply(this); changes = new Changes(this.first); }
    Stagehand first() { return first; }

    void look(String what) {
        List<Stagehand> all = Director.hands(), want = all.stream().filter(h -> h.num("want." + what) == 1).toList();
        if (GUARDED.containsKey(what)) {
            if (want.isEmpty()) { changes.set(what, false); return; } int now = first.server.getTickCount(); Vec3 at = first.at(GUARDED.get(what));
            if (want.stream().anyMatch(h -> h.story != null && h.story.sceneAt(at, 110))) { seen.put(what, now); if (!what.equals("maze") || !match()) changes.set(what, true); }
            else if (now - seen.computeIfAbsent(what, k -> now) > 600) changes.set(what, false);
        } else if (STREETS.contains(what)) {
            Vec3 at = first.at("story.street_lamps"); boolean other = all.stream().filter(h -> !want.contains(h)).anyMatch(h -> near(h, at)), mine = want.stream().anyMatch(h -> near(h, at));
            if (other || want.isEmpty()) changes.set(what, false); else if (mine) changes.set(what, true);
        } else changes.set(what, !want.isEmpty());                              // doors that a story has opened stay open for everybody
    }
    private static boolean near(Stagehand h, Vec3 at) { for (Hero x : h.here()) if (x.pos().distanceTo(at) < 150) return true; return false; }
    /** Every second. */
    void guard() {
        if (changes.walled()) changes.set("room_door", false); else if (!changes.on("room_door") && !changes.busy("room_door") && Director.hands().stream().anyMatch(h -> h.num("want.room_door") == 1)) look("room_door");
        for (String c : GUARDED.keySet()) if (changes.on(c) || Director.hands().stream().anyMatch(h -> h.num("want." + c) == 1)) look(c); for (String c : STREETS) if (changes.on(c) || Director.hands().stream().anyMatch(h -> h.num("want." + c) == 1)) look(c); }
    /** Somebody in the air over the pitch who may not leave now: he plays Quidditch, and the hedges wait until he has landed. */
    private boolean match() { Vec3 c = first.at("path.maze"); for (Stagehand s : Director.hands()) for (Hero h : s.here()) if (h.flying() && h.pos().distanceTo(c) < 110 && Travel.refusal(Stagehand.of(h)) != null) return true; return false; }
}
