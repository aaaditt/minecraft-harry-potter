package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import static dev.saga.story.chapter.Chapter1.*;

/** The Goblet Burns Twice. */
public final class Chapter4 {
    private Chapter4() {}
    static void favourite(World x, String stage) { for (Hero h : x.party()) x.xp(h, x.favourite(h) == null ? Subject.DEFENCE : x.favourite(h), "story:" + stage); }

    public static void init() {
        Story.script(Stage.C4_NAMES, (s, w) -> {
            s.chat("ottilie", "c4_names.ottilie"); s.chat("caspian", "c4_names.caspian");
            s.before.set(x -> { x.prop("goblet", "goblet", x.at("story.goblet").add(0, 1, 0), 1.6f, 0xFFFFFFFF, false, null); beside(x, "dumbledore", "story.goblet", 2, 1); beside(x, "bram", "story.goblet", -4, 5); beside(x, "ottilie", "story.goblet", 4, 7); beside(x, "caspian", "story.goblet", -6, 8); beside(x, "mcgonagall", "story.goblet", 4, 1); })
                .add("way", new Acts.Way("story.goblet", 11).all())
                .add("start", new Say("c4_names.start"))
                .add("first", new Say("c4_names.first").first(x -> flare(x, 0xFF5AA0FF)))
                .add("yours", new Say("c4_names.yours").first(x -> flare(x, 0xFFFF5A3A)))
                .add("bram", new Talk("bram", "c4_names.bram"))
                .add("dumbledore", new Talk("dumbledore", "c4_names.dumbledore").pick((x, h, i) -> h.stat("goblet_answer", i + 1)))
                .add("end", new Say("c4_names.end"))
                .run(x -> x.drop("goblet"));
        });
        Story.script(Stage.C4_FLYING, (s, w) -> s.before
            .add("lesson", new Lesson(Subject.FLYING, 2, "c4_flying.hooch"))
            .set(x -> beside(x, "bram", "quidditch.centre", 4, 3))
            .add("bram", new Talk("bram", "c4_flying.bram"))
            .add("race", new Race("path.flying.circuit", 9, 0, true).rival("bram", 80).on((x, won) -> x.flag("bram_beaten", won)).patience(200))
            .set(x -> beside(x, "bram", "quidditch.centre", 4, 3))
            .add("end", new Say(x -> x.flag("bram_beaten") ? "c4_flying.won" : "c4_flying.lost")));
        Story.script(Stage.C4_DRAGON, (s, w) -> s.before
            .set(x -> x.place("hooch", "npc.hooch.dragon"))
            .add("way", new Acts.Way("boss.dragon", 26))
            .add("roar", new Say("c4_dragon.roar"))
            .add("boss", new Boss("dragon", "boss.dragon", 26))
            .run(x -> favourite(x, "c4_dragon"))
            .add("end", new Say("c4_dragon.end")));
        Story.script(Stage.C4_BALL, (s, w) -> {
            s.chat("bram", "c4_ball.bram"); s.chat("caspian", "c4_ball.caspian"); s.chat("dumbledore", "c4_ball.dumbledore");
            s.before.set(x -> { x.change("ball", true); beside(x, "mcgonagall", "story.ball_floor", 3, 8); beside(x, "ottilie", "story.ball_floor", 5, 7); beside(x, "luna", "story.ball_floor", -5, 7); beside(x, "bram", "story.ball_floor", -7, 4); beside(x, "caspian", "story.ball_floor", 8, 2); beside(x, "dumbledore", "story.ball_floor", 0, -8); })
                .add("way", new Acts.Way("story.ball_floor", 12))
                .add("ask", new Talk("mcgonagall", (x, h) -> x.party().size() > 1 ? "c4_ball.ask_two" : "c4_ball.ask_one").pick((x, h, i) -> x.num("partner", i + 1)))
                .add("dance", new Acts.Case(x -> x.num("partner") == 4 ? new Wait(2).named("none") : new Dance("story.ball_floor", "story.waltz", 14).first(y -> partner(y, true)).named("floor")))
                .add("end", new Say(x -> x.num("partner") == 4 ? "c4_ball.early" : x.num("partner") == 3 ? "c4_ball.luna" : x.num("partner") == 2 ? "c4_ball.finch" : "c4_ball.friend").first(x -> partner(x, false)))
                .run(x -> x.change("ball", false));
        });
        Story.script(Stage.C4_LAKE, (s, w) -> s.before
            .set(x -> { beside(x, "ottilie", "story.boathouse", 2, 1); x.place("toby", x.at0("story.hostages#0"), null); x.place("caspian", x.at0("story.hostages#1"), null); x.pose("toby", 3); x.pose("caspian", 3); })
            .add("way", new Acts.Way("story.boathouse", 8))
            .add("ottilie", new Talk("ottilie", "c4_lake.ottilie"))
            .add("egg", new Acts.Thing("hogwarts_saga:golden_egg", "story.boathouse.basin", "c4_lake.egg").look(1, 0xFFFFFFFF, -1))
            .add("dive", new Say("c4_lake.dive").first(x -> x.party().forEach(x::supply)))
            .add("ropes", new Acts.Rescue("diffindo|incendio", "rope", 260, "c4_lake.late", "rope1", "story.hostages#0", "rope2", "story.hostages#1").look(1.2f, 0xFFFFFFFF, 1).on((x, id) -> { String who = id.equals("rope1") ? "toby" : "caspian"; Vec3 at = x.where(who); if (at != null) x.fx("bubbles", at, 0xFFBFE8FF, 2); x.say(x.party(), "c4_lake." + who); }))
            .set(x -> { beside(x, "toby", "story.boathouse", 1, 3); beside(x, "caspian", "story.boathouse", 3, 3); beside(x, "bram", "story.boathouse", 0, 4); x.pose("toby", 0); x.pose("caspian", 0); })
            .add("up", new Acts.Way("story.boathouse", 9))
            .add("bram", new Talk("bram", "c4_lake.bram"))
            .add("end", new Say("c4_lake.end")));
        Story.script(Stage.C4_MAZE, (s, w) -> s.before
            .set(x -> { x.change("maze", true); beside(x, "hooch", "path.maze", 2, 2); })
            .add("way", new Acts.Way("path.maze", 7))
            .add("hooch", new Talk("hooch", "c4_maze.hooch"))
            .add("rooms", new Race(x -> x.path("path.maze").subList(0, Math.max(1, Math.min(3, x.path("path.maze").size() - 1))), 4.5, 0, false))
            .add("bram", new Acts.Help("bram", "skrewt", "path.maze#2", "story.cup", (x, helped) -> { if (helped) x.remember("helped_bram"); x.say(x.party(), helped ? "c4_maze.helped" : "c4_maze.passed"); }))
            .add("cup", new Acts.Thing("cup", "story.cup", (x, h) -> x.flag("helped_bram") ? "c4_maze.cup_together" : "c4_maze.cup").look(1, 0xFFFFFFFF, 1))
            .run(x -> { x.release("bram"); x.change("maze", false); for (Hero h : x.party()) { x.fx("smoke_apparate", h.pos(), 0xFF5AA0FF, 2); x.screen(h, "fade", 40); } hopAll(x, "boss.voldemort_return"); }));
        Story.script(Stage.C4_GRAVEYARD, (s, w) -> s.before
            .set(x -> { beside(x, "crane", "boss.voldemort_return", 0, -9); beside(x, "bram", "boss.voldemort_return", 3, 5); if (!x.flag("helped_bram")) x.pose("bram", 2); x.prop("cauldron", "cauldron", x.at("boss.voldemort_return").add(0, .5, -7), 2, 0xFFFFFFFF, false, null); })
            .add("way", new Acts.Way("boss.voldemort_return", 14))
            .add("crane", new Say("c4_graveyard.crane"))
            .add("slip", new Say("c4_graveyard.slip"))
            .add("rise", new Cut("c4_graveyard.rise", x -> { Vec3 c = x.at("boss.voldemort_return"); return new double[][]{{c.x + 5, c.y + 3, c.z + 2, 150, 12, 0}, {c.x + 2, c.y + 2, c.z - 2, 160, -4, 110}}; }).first(x -> { Vec3 c = x.at("boss.voldemort_return").add(0, 1, -7); x.fx("green_flash", c, 0xFF4AE08A, 3); x.sound("vfx.mark.rise", c, 1, .8f); }))
            .add("boss", new Boss("voldemort_return", "boss.voldemort_return", 18))
            .run(x -> { x.drop("cauldron"); favourite(x, "c4_graveyard"); hopAll(x, "quidditch.centre"); })
            .add("home", new Say(x -> x.flag("helped_bram") ? "c4_graveyard.home_friend" : "c4_graveyard.home")));
        Story.script(Stage.C4_RETURN, (s, w) -> s.before
            .set(x -> x.place("dumbledore", "npc.dumbledore.1"))
            .add("way", new Acts.Way("story.gargoyle", 6))
            .add("stair", new Say("c4_return.stair"))
            .add("up", new Acts.Way("story.pensieve", 9))
            .add("tell", new Talk("dumbledore", "c4_return.tell").pick((x, h, i) -> x.num("told", i + 1)))
            .add("mirror", new Talk("dumbledore", "c4_return.mirror"))
            .add("end", new Say("c4_return.end")));
    }
    private static void flare(World x, int color) { Vec3 g = x.at("story.goblet").add(0, 2, 0); x.fx("sun", g, color, 2.5f); x.sound("mastery.fire", g, 1, .7f); }
    private static void partner(World x, boolean on) {
        int p = x.num("partner"); String who = p == 2 || p == 1 && x.party().size() < 2 ? "ottilie" : p == 3 ? "luna" : null;
        if (who != null) { if (on) beside(x, who, "story.ball_floor", 1, 1); x.pose(who, on ? 8 : 0); }
    }
}
