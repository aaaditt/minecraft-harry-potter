package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** The Letter. */
public final class Chapter1 {
    private Chapter1() {}

    public static void init() {
        Story.script(Stage.C1_WAND, (s, w) -> {
            s.before.set(x -> x.place("ollivander", "npc.ollivander.1"))
                .add("way", new Acts.Way("story.brick_wall", 9))
                .add("bricks", new Inspect("c1_wand", "brick", "brick1", "story.brick_wall.bricks#0", "brick2", "story.brick_wall.bricks#1", "brick3", "story.brick_wall.bricks#2").look(.5f, 0xFFFFB070, 0).then(x -> { x.change("brick_wall", true); x.sound("vfx.burst.rubble", x.at("story.brick_wall"), 1, .8f); x.fx("dust", x.at("story.brick_wall").add(0, 2, 0), 0xFFB08060, 3); }))
                .set(x -> x.change("brick_wall", true))
                .add("open", new Say("c1_wand.open"))
                .add("counter", new Reach("story.wand_counter", 5))
                .add("again", new Acts.Case(x -> x.party().stream().allMatch(h -> h.has("wand")) ? new Say("c1_wand.again") : new Wait(2)))
                .add("wand", new Each((x, h) -> h.has("wand"), (x, h) -> Todo.of(Todo.Act.TALK, or(x, "ollivander", "story.wand_counter"), "ollivander")).patience(600))
                .add("boxes", new Cast("any", "box", "box1", "story.wand_counter.shelves#0", "box2", "story.wand_counter.shelves#1", "box3", "story.wand_counter.shelves#2").look(.7f, 0xFFFFFFFF, 2.2).patience(60))
                .add("done", new Say("c1_wand.done"));
        });
        Story.script(Stage.C1_STATION, (s, w) -> {
            s.extra("toad", "toad", "story.toad", .3, (x, h) -> { h.flag("toad", true); x.remember("toad_found"); x.say(x.party(), "c1_station.toad"); });
            s.before.add("way", new Acts.Way("story.pillar.start", 7))
                .add("run", new Say("c1_station.run"))
                .add("pillar", new Reach("story.pillar", 2.4).then(x -> { x.sound("mastery.whoosh", x.at("story.pillar"), 1, 1); hopAll(x, "story.train.corridor"); }))
                .set(x -> { x.place("ottilie", x.at0("story.train.seats#0").add(3, 0, 0), x.at0("story.train.seats#0")); x.pose("ottilie", 1); })
                .add("seat", new Talk("ottilie", "c1_station.ottilie"))
                .add("caspian", new Say("c1_station.caspian").first(x -> x.place("caspian", x.path("story.train.corridor").getLast(), x.at("story.train.seats"))).then(x -> x.hide("caspian")))
                .add("trolley", new Talk("trolley", "c1_station.trolley").at("story.train.corridor").pick((x, h, i) -> { if (i < 2) h.give(i == 0 ? "item:hogwarts_saga:chocolate_frog" : "item:hogwarts_saga:pumpkin_juice"); x.hide("trolley"); }))
                .add("window", new Reach("story.train.mirror", 3).then(x -> { x.lit("late", true); x.sound("vfx.mood.wind", x.at("story.train.mirror"), .6f, .7f); }))
                .add("late", new Say("c1_station.window"))
                .run(x -> { x.release("ottilie"); hopAll(x, "story.train_stop"); })
                .set(x -> { x.place("hagrid", "story.hagrid_platform"); x.place("crane", x.ground(x.at("story.hagrid_platform").add(3, 0, 1)), x.at("story.hagrid_platform")); x.place("ottilie", x.ground(x.at("story.train_stop").add(-2, 0, 2)), null); })
                .add("platform", new Say("c1_station.platform"))
                .add("hagrid", new Talk("hagrid", (x, h) -> x.flag("toad_found") ? "c1_station.hagrid_toad" : "c1_station.hagrid"))
                .add("letters", new Say("c1_station.letters"));
        });
        Story.script(Stage.C1_CROSSING, (s, w) -> {
            s.before.set(x -> x.place("hagrid", x.ground(x.at("path.crossing").add(2, 0, 2)), null))
                .add("way", new Acts.Way("path.crossing", 8).all())
                .add("boat", new Acts.Boats("path.crossing", 1500)
                    .cue(.06, x -> x.say(x.party(), "c1_crossing.start"))
                    .cue(.24, x -> { Vec3 c = Track.scene().place(); x.shake(c, .7f, 30); x.sound("mastery.splash", c, 1, .5f); x.fx("water", c, 0xFF6FA0B0, 3); x.say(x.party(), "c1_crossing.bump"); })
                    .cue(.35, x -> x.say(x.party(), "c1_crossing.grindylows"))
                    .cue(.76, x -> { x.sound("vfx.mood.choir", Track.scene().place(), 1, 1); x.say(x.party(), "c1_crossing.castle"); }))
                .run(x -> { x.release("hagrid"); hopAll(x, "story.boathouse"); })
                .add("land", new Say(x -> x.num("grindylows") >= 3 ? "c1_crossing.land_won" : "c1_crossing.land"));
        });
        Story.script(Stage.C1_SORTING, (s, w) -> {
            s.chat("ottilie", "c1_sorting.ottilie");
            s.before.set(x -> { x.place("hat", "story.hat"); beside(x, "mcgonagall", "story.hat", 2, 1); beside(x, "caspian", "story.hat", -3, 4); beside(x, "ottilie", "story.hat", 3, 6); beside(x, "dumbledore", "story.hat", -2, -2); })
                .add("way", new Acts.Way("story.hat", 11).all())
                .add("caspian", new Say("c1_sorting.caspian"))
                .add("again", new Acts.Case(x -> x.party().stream().allMatch(h -> h.house() != null) ? new Say("c1_sorting.again") : new Wait(2)))
                .add("hat", new Each((x, h) -> h.house() != null, (x, h) -> Todo.of(Todo.Act.TALK, or(x, "hat", "story.hat"), "hat")).patience(600))
                .add("feast", new Say("c1_sorting.feast").first(x -> x.fx("confetti", x.at("story.hat").add(0, 5, 4), 0xFFFFD98A, 4)))
                .add("dumbledore", new Talk("dumbledore", "c1_sorting.dumbledore").pick((x, h, i) -> h.stat("fear_answer", i + 1)).all())
                .add("night", new Say("c1_sorting.night"));
        });
        Story.script(Stage.C1_CHARMS, (s, w) -> s.before
            .add("lesson", new Lesson(Subject.CHARMS, 1, "c1_charms.flitwick"))
            .add("end", new Say("c1_charms.end")));
        Story.script(Stage.C1_MIRROR, (s, w) -> {
            s.chat("ottilie", "c1_mirror.ottilie");
            s.before.set(x -> { x.place("crane", "npc.crane.1"); beside(x, "ottilie", "npc.crane.1", 2, 2); })
                .add("way", new Acts.Way("story.crane_desk", 8))
                .add("crane", new Talk("crane", (x, h) -> x.party().size() > 2 ? "c1_mirror.crane_more" : x.party().size() > 1 ? "c1_mirror.crane_two" : "c1_mirror.crane_one").all().then(x -> { for (Hero h : x.party()) { h.flag("mirror", true); h.flag("mirror_holder", true); } if (x.party().size() < 2) { x.flag("half_with_ottilie", true); } x.remember("mirror_given"); }))
                .add("home", new Home())
                .add("voice", new Say("c1_mirror.voice").first(x -> { for (Hero h : x.party()) x.screen(h, "frost_edge", 80); }))
                .add("night", new Wait(40));
        });
        Story.script(Stage.C1_TROLL, (s, w) -> {
            s.before.set(x -> { x.place("ottilie", "story.ottilie_undercroft"); x.pose("ottilie", 5); beside(x, "imogen", "story.troll_door", 2, 4); beside(x, "filch", "story.troll_door", -3, 5); })
                .add("way", new Acts.Way("story.ball_floor", 12))
                .add("feast", new Say("c1_troll.feast"))
                .add("doors", new Say("c1_troll.doors").first(x -> { Vec3 d = x.at("story.troll_door"); x.fx("rubble", d.add(0, 2, 0), 0xFF806040, 4); x.shake(d, 1, 40); x.sound("vfx.burst.explosion", d, 1, .6f); }))
                .add("imogen", new Talk("imogen", "c1_troll.imogen"))
                .add("glass", new Say("c1_troll.glass"))
                .add("trail", new Race("story.troll_trail", 4.5, 0, false).look("claw"))
                .add("barred", new Say("c1_troll.barred"))
                .add("boss", new Boss("troll", "boss.troll", 13))
                .run(x -> { for (Hero h : x.party()) x.xp(h, Subject.CHARMS, "story:c1_troll"); x.pose("ottilie", 0); beside(x, "ottilie", "boss.troll", 2, 3); beside(x, "mcgonagall", "boss.troll", -3, 5); })
                .add("ottilie", new Talk("ottilie", "c1_troll.ottilie"))
                .add("mcgonagall", new Say("c1_troll.mcgonagall"));
        });
    }

    // ---- small helpers for all chapters
    /** Takes along who is in the scene. Followers who are elsewhere stay there and find their own way, see Doors. */
    public static void hopAll(World w, String marker) { Track t = Track.scene(); for (Hero h : t == null ? w.party() : t.movers()) if (!h.busy()) w.hop(h, marker); if (t != null) t.place(w.at(marker)); }
    public static Vec3 or(World w, String who, String marker) { Vec3 at = w.where(who); return at == null ? w.at0(marker) : at; }
    public static void beside(World w, String who, String marker, double dx, double dz) { Vec3 at = w.at0(marker); w.place(who, w.ground(at.add(dx, 0, dz)), at); }
    static Hero friend(World w, Hero h) { return w.party().stream().filter(x -> !x.id().equals(h.id())).findFirst().orElse(null); }

    /** The door of the own common room asks something, then the bed waits. */
    static final class Home extends Beat {
        Home() { patience(300); }
        private String key(Hero h) { return "home." + h.house().id(); }
        private int at(Hero h) { return h.stat("home"); }
        private boolean ok(Hero h) { return h.house() == null || at(h) >= 3; }
        private String door(Hero h) { return "door_" + h.house().id(); }
        private String bed(Hero h) { return "bed_" + h.house().id(); }
        @Override protected void start() { for (SagaState.House x : SagaState.House.values()) { w.prop("door_" + x.id(), "spark", w.at("door." + x.id()).add(0, 1.4, 0), .7f, x.accent, true, "door"); w.prop("bed_" + x.id(), "spark", w.at("dorm." + x.id()).add(0, 1, 0), .7f, x.accent, true, "bed"); } }
        @Override protected void stop() { for (SagaState.House x : SagaState.House.values()) { w.drop("door_" + x.id()); w.drop("bed_" + x.id()); } }
        @Override protected boolean tick() { return all(this::ok); }
        @Override protected void skipped() { for (Hero h : heroes()) h.stat("home", 3); }
        @Override public boolean use(Hero h, String p) {
            if (ok(h)) return false;
            if (p.equals(door(h)) && at(h) == 0) { if (!track.talk(h)) return true; w.open(h, "door_" + h.house().id(), key(h), i -> { track.quiet(h); if (i == 1) { h.stat("home", 1); w.sound("mastery.good", h.pos(), 1, 1); w.say(List.of(h), key(h) + ".open"); } else if (i >= 0) w.say(List.of(h), key(h) + ".no"); }); return true; }
            if (p.equals(bed(h))) { h.stat("home", 3); w.say(List.of(h), "c1_mirror.bed"); w.screen(h, "fade", 40); return true; }
            return p.startsWith("door_") || p.startsWith("bed_");
        }
        private Todo one(Hero h) {
            if (h.house() == null || ok(h)) return Todo.wait_();
            return at(h) == 0 ? Todo.of(Todo.Act.USE, w.at("door." + h.house().id()).add(0, 1.4, 0), door(h)) : Todo.of(Todo.Act.USE, w.at("dorm." + h.house().id()).add(0, 1, 0), bed(h)).text("task.c1_mirror.bed");
        }
        @Override public List<Todo> todo() { return heroes().stream().filter(h -> !ok(h)).map(this::one).toList(); }
        @Override public List<Todo> todoFor(Hero h) { return List.of(one(h)); }
    }
}
