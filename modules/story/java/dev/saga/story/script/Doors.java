package dev.saga.story.script;

import dev.saga.core.api.Stage;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.function.Predicate;

/**
 * The sealed places below the ground (yard, platform, train, chamber, vault, memory, white station) and how one gets in and out of them without a scene: a light to use at both ends.
 * A task inside one of them sends a player who is elsewhere to its entrance, so nobody is dragged into a scene and nobody is locked out of it.
 */
public final class Doors {
    private Doors() {}
    /** out: marker outside; in: where one arrives; lo, hi: the place itself; free: open to everybody, whatever the story does. */
    public record Door(String id, String out, String in, Vec3 lo, Vec3 hi, Predicate<World> free) {
        boolean holds(Vec3 p) { return p.x >= lo.x && p.x <= hi.x && p.y >= lo.y && p.y <= hi.y && p.z >= lo.z && p.z <= hi.z; }
        String way() { return "way_" + id; } String back() { return "back_" + id; }
    }
    private static Predicate<World> after(Stage s) { return w -> w.stage().ordinal() > s.ordinal(); }
    private static Vec3 v(double x, double y, double z) { return new Vec3(x, y, z); }
    public static final List<Door> ALL = List.of(
        new Door("yard", "story.broomsticks_door", "story.brick_wall", v(-24, 4, 198), v(24, 30, 246), w -> true),
        new Door("platform", "story.train_stop", "story.pillar.start", v(54, 4, 215), v(112, 30, 246), w -> true),
        new Door("train", "story.pillar", "story.train.corridor", v(54, 4, 198), v(112, 30, 214.9), after(Stage.C1_STATION)),
        new Door("chamber", "story.pipe_top", "story.pipe_bottom", v(-46, 22, -56), v(46, 60, 30), after(Stage.C2_BASILISK)),
        new Door("memory", "story.pensieve", "story.memory", v(124, 4, 314), v(158, 30, 346), w -> false),
        new Door("vault", "hogsmeade.gringotts", "story.relic_cup.door", v(34, 50, 298), v(62, 63.5, 328), after(Stage.C6_RELICS)),
        new Door("white", "story.crane_kneel", "story.kings_cross", v(78, 4, 316), v(118, 30, 346), w -> false));

    /** What stands between a player who explores on his own and a place that the story has not opened yet: a small riddle, or nothing. The followers wait for their scene. */
    private static final java.util.Map<String, String> RIDDLE = java.util.Map.of("train", "", "chamber", "riddle.chamber", "vault", "riddle.vault"); private static final int ANSWER = 2;
    private static boolean explores(World w, Hero h) { return w.party().stream().noneMatch(x -> x.id().equals(h.id())); }
    private static boolean mine(World w, Door d, Hero h, boolean task) { return d.free.test(w) || task || RIDDLE.containsKey(d.id) && explores(w, h); }
    static Door at(Vec3 p) { for (Door d : ALL) if (d.holds(p)) return d; return null; }
    private static Vec3 lamp(World w, String marker, int side) { return w.beside(marker, side).add(0, 1.2, 0); }
    /** The task as this player finds it from where he is: himself, or through the next door on the way. */
    static Todo via(World w, Hero h, Todo d) {
        if (d.at() == null || d.act() == Todo.Act.WAIT) return d; Door in = at(d.at()), me = at(h.pos()); if (in == me) return d;
        // the train is entered from the platform, everything else from the open
        boolean up = me != null && !(in != null && me.holds(w.at(in.out)));
        if (up) return w.hasProp(me.back()) ? new Todo(Todo.Act.USE, d.text(), lamp(w, me.in, 1), me.back(), 0, 0) : d;
        Vec3 way = lamp(w, in.out, 2); Door outer = at(way); if (outer != me) return via(w, h, new Todo(Todo.Act.USE, d.text(), way, in.way(), 0, 0));
        return w.hasProp(in.way()) ? new Todo(Todo.Act.USE, d.text(), way, in.way(), 0, 0) : d;
    }
    /** Every second. tasks: where the tasks of the story and the side quests are now. */
    static void tick(World w, List<Vec3> tasks) {
        for (Door d : ALL) {
            boolean free = d.free.test(w), task = tasks.stream().anyMatch(d::holds), lone = RIDDLE.containsKey(d.id) && w.here().stream().anyMatch(h -> explores(w, h) && !d.holds(h.pos())), stuck = w.here().stream().anyMatch(h -> explores(w, h) && d.holds(h.pos())),
                out = w.here().stream().anyMatch(h -> !d.holds(h.pos())), in = w.here().stream().anyMatch(h -> d.holds(h.pos()));
            // the platform is on the way into the train
            if (d.id.equals("platform")) task |= tasks.stream().anyMatch(ALL.get(2)::holds);
            show(w, d.way(), d.out, 2, d.id, (free || task) && out || lone); show(w, d.back(), d.in, 1, d.id + "_back", in && (free || !task) || stuck); if (task) BUSY.add(d.id); else BUSY.remove(d.id);
        }
    }
    private static final java.util.Set<String> BUSY = new java.util.HashSet<>();
    private static void show(World w, String id, String marker, int side, String label, boolean on) {
        if (on == w.hasProp(id)) return; if (on) w.prop(id, "doorlamp", lamp(w, marker, side), .7f, 0xFFFFE8B0, true, "door." + label); else w.drop(id);
    }
    static boolean use(World w, Hero h, String prop) {
        for (Door d : ALL) if (prop.equals(d.way()) || prop.equals(d.back())) {
            if (!w.hasProp(prop)) return true; boolean task = BUSY.contains(d.id), down = prop.equals(d.way());
            if (down && !mine(w, d, h, task) || !down && task && !d.free.test(w) && !explores(w, h)) { w.tell(h, "tell.not_yet", null); return true; }
            String riddle = RIDDLE.get(d.id);
            if (down && riddle != null && !riddle.isEmpty() && !d.free.test(w) && explores(w, h) && !h.flag(riddle)) { w.open(h, "narrator", riddle, i -> { if (i == ANSWER) { h.flag(riddle, true); w.sound("mastery.good", h.pos(), .8f, 1); use(w, h, prop); } else if (i >= 0) w.tell(h, "tell.riddle", null); }); return true; }
            if (d.id.equals("yard") && w.stage().ordinal() > Stage.C1_WAND.ordinal()) w.change("brick_wall", true);
            w.sound("mastery.whoosh", h.pos(), .8f, 1); w.screen(h, "fade", 20); w.hopTo(h, w.ground(w.at(prop.equals(d.way()) ? d.in : d.out))); return true;
        }
        return false;
    }
}
