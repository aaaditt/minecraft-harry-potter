package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import static dev.saga.story.chapter.Chapter1.*;

/** The Cold. */
public final class Chapter3 {
    private Chapter3() {}
    static final String[] FOUR = {"villager_a", "villager_b", "villager_c", "villager_d"};

    public static void init() {
        Story.script(Stage.C3_MATCH, (s, w) -> {
            s.chat("caspian", "c3_match.caspian");
            s.before.set(x -> { beside(x, "hooch", "quidditch.centre", 2, 2); beside(x, "caspian", "quidditch.centre", -3, 2); beside(x, "fred", "quidditch.centre", 4, -2); beside(x, "george", "quidditch.centre", 5, -1); })
                .add("way", new Acts.Way("quidditch.centre", 16))
                .add("fred", new Talk("fred", "c3_match.fred"))
                .add("match", new Acts.Match("quidditch.centre", "caspian", "rival_a", "rival_b").on((x, won) -> x.flag("match_won", won)))
                .add("end", new Say(x -> x.flag("match_won") ? "c3_match.won" : "c3_match.lost"));
        });
        Story.script(Stage.C3_LIGHTS, (s, w) -> s.before
            .set(x -> { beside(x, "rosmerta", "story.broomsticks_door", 1, 2); for (int i = 0; i < 4; i++) beside(x, FOUR[i], "story.braziers#" + i, 3, 2); })
            .add("way", new Acts.Way("story.broomsticks_door", 12))
            .add("butterbeer", new Say("c3_lights.butterbeer"))
            .add("dark", new Say("c3_lights.dark").first(x -> { x.change("street_all", true); x.sound("vfx.mood.shutter", x.at("story.street_lamps"), 1, .8f); for (Hero h : x.party()) x.screen(h, "cold", 100); }))
            .set(x -> { x.change("street_all", true); for (String v : FOUR) x.pose(v, 5); })
            .add("rosmerta", new Talk("rosmerta", "c3_lights.rosmerta"))
            .add("braziers", new Cast("incendio", "brazier", "brazier1", "story.braziers#0", "brazier2", "story.braziers#1", "brazier3", "story.braziers#2", "brazier4", "story.braziers#3").look(1, 0xFFFF9A40, 1).stay().on((x, id) -> { int i = id.charAt(7) - '1'; x.pose(FOUR[i], 0); x.sound("mastery.fire", x.at0("story.braziers#" + i), 1, 1); }))
            .add("crane", new Say("c3_lights.crane").first(x -> beside(x, "crane", "story.braziers#1", -2, 1)))
            .add("escort", new Escort("story.broomsticks_door", 1, FOUR))
            .run(x -> { x.change("street_all", false); for (String v : FOUR) x.release(v); for (int i = 1; i < 5; i++) x.drop("brazier" + i); })
            .add("end", new Say("c3_lights.end")));
        Story.script(Stage.C3_PATRONUS, (s, w) -> s.before
            .add("lesson", new Lesson(Subject.DEFENCE, 2, "c3_patronus.crane"))
            .add("end", new Say("c3_patronus.end")));
        Story.script(Stage.C3_MAP, (s, w) -> s.before
            .set(x -> beside(x, "ottilie", "exam.night_patrol", 2, 2))
            .add("way", new Acts.Way("exam.night_patrol", 8))
            .add("ottilie", new Talk("ottilie", "c3_map.ottilie"))
            .add("exam", new Acts.TryExam(Subject.DEFENCE, 2))
            // past him, or with somebody who makes a noise elsewhere
            .add("sneak", new Acts.Or(new Sneak("filch", "path.filch", "exam.night_patrol", "story.filch_office", 8, "c3_map.caught").onCaught((x, h) -> x.points(h, -5, "filch")).named("past"),
                new Talk("fred", "c3_map.fred").then(x -> { x.hide("filch"); x.sound("vfx.burst.explosion", x.at("exam.night_patrol"), .7f, 1.4f); }).named("noise")))
            .add("drawer", new Acts.Thing("drawer", "story.filch_office", "c3_map.drawer"))
            .add("filch", new Say("c3_map.filch").first(x -> { beside(x, "filch", "story.filch_office", 3, 0); beside(x, "crane", "story.filch_office", 4, 2); }))
            .add("crane", new Talk("crane", "c3_map.crane"))
            .add("name", new Say("c3_map.name")));
        Story.script(Stage.C3_FOREST, (s, w) -> {
            s.extra("shield", "spark", "story.trophy_shield", 1.4, (x, h) -> x.say(x.party(), "c3_forest.shield"));
            s.extra("stone", "gravestone", "story.thale_stone", 1, (x, h) -> x.say(x.party(), "c3_forest.stone"));
            s.before.set(x -> x.place("hagrid", x.ground(x.at("story.hippogriff").add(3, 0, 2)), x.at("story.hippogriff")))
                .add("lesson", new Lesson(Subject.CREATURES, 1, "c3_forest.hagrid"))
                .add("ride", new Say("c3_forest.ride"))
                .add("tracks", new Race("story.forest_tracks", 8, 0, false).look("footprint").patience(180))
                .add("landing", new Acts.Way("story.clearing_landing", 10))
                .add("end", new Whisper("c3_forest.end"));
        });
        Story.script(Stage.C3_WILLOW, (s, w) -> s.before
            .set(x -> beside(x, "hagrid", "story.willow_trunk", 16, 8))
            .add("way", new Acts.Way("story.willow_trunk", 24))
            .add("see", new Say("c3_willow.see"))
            .add("knot", new Until("willow.frozen", "story.willow_knot", 60))
            .add("still", new Say("c3_willow.still"))
            .add("tunnel", new Reach("story.tunnel_a", 3).then(x -> hopAll(x, "story.tunnel_b"))));
        Story.script(Stage.C3_SHACK, (s, w) -> {
            s.chat("crane", "c3_shack.crane");
            s.before.set(x -> { x.place("lupin", x.ground(x.at("story.shack_room").add(-2, 0, 0)), x.at("story.shack_room")); x.pose("lupin", 1); })
                .add("way", new Acts.Way("story.shack_room", 6))
                .add("lupin", new Talk("lupin", "c3_shack.lupin"))
                .set(x -> x.place("crane", x.ground(x.at("story.shack_room").add(3, 0, 0)), x.at("story.shack_room")))
                .add("crane", new Say("c3_shack.enter"))
                .add("choice", new Acts.Either("c3_shack.trust", (x, who) -> { if (who.equals("lupin")) x.remember("trusted_lupin"); else x.flag("trusted_lupin", false); x.flag("trust_made", true); x.pose("lupin", who.equals("lupin") ? 0 : 1); }, "lupin", "crane"))
                .add("end", new Say(x -> x.flag("trusted_lupin") ? "c3_shack.lupin_free" : "c3_shack.crane_free"))
                .run(x -> hopAll(x, "boss.dementors"));
        });
        Story.script(Stage.C3_LAKE, (s, w) -> s.before
            .set(x -> { boolean l = x.flag("trusted_lupin"); x.place(l ? "lupin" : "crane", x.at0("story.shore_patients#0"), null); x.place(l ? "crane" : "lupin", x.at0("story.shore_patients#1"), null); x.pose(l ? "crane" : "lupin", 1); beside(x, "ottilie", "story.shore_patients#2", 2, 1); x.pose("ottilie", 4); })
            .add("way", new Acts.Way("boss.dementors", 16))
            .add("cold", new Say("c3_lake.cold").first(x -> { for (Hero h : x.party()) x.screen(h, "cold", 80); }))
            .add("boss", new Boss("dementors", "boss.dementors", 18))
            .run(x -> x.beam("patronus_link", x.at("story.far_shore").add(0, 2, 0), x.at("boss.dementors").add(0, 2, 0), 0xFFDDEBFF, 40))
            .add("after", new Say(x -> x.flag("trusted_lupin") ? "c3_lake.lupin" : "c3_lake.crane").first(x -> x.hide("crane")))
            .add("laugh", new Say("c3_lake.laugh")));
        Story.script(Stage.C3_TRUTH, (s, w) -> s.before
            .set(x -> { x.hide("crane"); beside(x, "lupin", "story.hospital_bed", 1, 2); beside(x, "dumbledore", "story.hospital_bed", -3, 1); beside(x, "ottilie", "story.hospital_bed", 3, 3); })
            .add("way", new Acts.Way("story.hospital_bed", 8))
            .add("lupin", new Talk("lupin", "c3_truth.lupin"))
            .add("test", new Inspect("c3_truth", "stove|basin|window", "fire", "npc.pomfrey.1", "water", "story.hospital_bed#1", "window", "story.hospital_bed#2"))
            .add("hears", new Talk("lupin", "c3_truth.hears"))
            .add("dumbledore", new Talk("dumbledore", "c3_truth.dumbledore")));
        Story.script(Stage.C3_SHORE, (s, w) -> s.before
            .add("way", new Acts.Way("story.far_shore", 8))
            .set(x -> { Vec3 c = x.at("boss.dementors"); x.place("echo_a", x.ground(c), null); if (x.party().size() > 1) x.place("echo_b", x.ground(c.add(2, 0, 1)), null); x.pose("echo_a", 2); x.pose("echo_b", 2); })
            .add("watch", new Say("c3_shore.watch"))
            .add("cast", new Acts.Rescue("patronus", "dementor", 90, "c3_shore.late", "cold1", "story.far_shore#1", "cold2", "story.far_shore#2", "cold3", "story.far_shore#3").look(1.6f, 0xFF203040, 3))
            .run(x -> { Vec3 a = x.at("story.far_shore").add(0, 2, 0), b = x.at("boss.dementors").add(0, 2, 0); x.beam("patronus_link", a, b, 0xFFDDEBFF, 80); x.fx("sun", b, 0xFFDDEBFF, 5); x.sound("vfx.mood.choir", a, 1, 1.2f); x.hide("echo_a"); x.hide("echo_b"); })
            .add("yours", new Say("c3_shore.yours"))
            .run(x -> { for (Hero h : x.party()) { x.fx("glass_ripple", h.pos().add(0, 1, 0), 0xFFE8C070, 1); h.flag("turner_broken", true); } x.sound("vfx.burst.mirror_crack", x.at("story.far_shore"), 1, 1.6f); })
            .add("broken", new Say("c3_shore.broken")));
    }
}
