package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;

import static dev.saga.story.chapter.Chapter1.*;

/** What the Walls Remember. */
public final class Chapter2 {
    private Chapter2() {}
    /** The tune of the taps: which of the four plays when. */
    static final int[] TUNE = {2, 0, 3, 1};

    static void stoneOttilie(World x) { x.place("ottilie", x.ground(x.at0("story.writing").add(1.5, 0, -1)), x.at0("story.writing")); x.pose("ottilie", 6); }
    static void bed(World x, boolean stone) { x.place("ottilie", x.at("story.hospital_bed"), null); x.pose("ottilie", stone ? 6 : 1); }

    public static void init() {
        Story.script(Stage.C2_WRITING, (s, w) -> {
            s.chat("ottilie", "c2_writing.stone"); s.chat("caspian", "c2_writing.caspian");
            s.before.set(Chapter2::stoneOttilie).set(x -> { beside(x, "imogen", "story.writing", -3, -2); beside(x, "caspian", "story.writing", 5, -3); })
                .add("way", new Acts.Way("story.writing", 7))
                .add("see", new Say("c2_writing.see"))
                .add("look", new Inspect("c2_writing", "writing|puddle|handmirror", "writing", "story.writing#0", "puddle", "story.writing#1", "handmirror", "story.writing#2"))
                .add("imogen", new Talk("imogen", "c2_writing.imogen"))
                .add("glass", new Whisper("c2_writing.glass"));
        });
        Story.script(Stage.C2_DEFENCE, (s, w) -> s.before
            .add("lesson", new Lesson(Subject.DEFENCE, 1, "c2_defence.crane"))
            .add("after", new Talk("crane", "c2_defence.after").pick((x, h, i) -> h.stat("told_crane", i + 1)))
            .add("sleeve", new Say("c2_defence.sleeve")));
        Story.script(Stage.C2_CLUES, (s, w) -> {
            s.before.set(x -> beside(x, "flitwick", "npc.ottilie.library", 1, 1))
                .add("way", new Acts.Way("npc.ottilie.library", 9))
                .add("flitwick", new Talk("flitwick", "c2_clues.flitwick"));
            s.goal("page").set(x -> beside(x, "caspian", "story.clue_page", 3, 2))
                .add("find", new Cast("revelio", "page", "page", "story.clue_page").look(.6f, 0xFFFFE8B0, 1.2).then(x -> x.fx("revelio_wave", x.at("story.clue_page"), 0xFFFFE8B0, 2)))
                .add("read", new Say("c2_clues.page"));
            s.goal("spiders").set(x -> x.place("hagrid", "npc.hagrid.hut"))
                .add("hagrid", new Talk("hagrid", "c2_clues.hagrid"))
                .add("trail", new Race("story.clue_spiders", 4, 0, false).look("spider"))
                .add("read", new Say("c2_clues.spiders"));
            s.goal("ghost").set(x -> x.place("myrtle", "story.clue_ghost"))
                .add("myrtle", new Talk("myrtle", "c2_clues.myrtle").pick((x, h, i) -> x.num("myrtle", i + 1)))
                .add("tell", new Say(x -> x.num("myrtle") == 2 ? "c2_clues.ghost_kind" : "c2_clues.ghost"));
            s.after.add("sum", new Say("c2_clues.sum"));
        });
        Story.script(Stage.C2_REMEDY, (s, w) -> {
            s.any = true;
            s.before.add("pomfrey", new Say("c2_remedy.pomfrey"));
            s.goal("potions").add("lesson", new Lesson(Subject.POTIONS, 1, "c2_remedy.snape"));
            s.goal("herbology").add("lesson", new Lesson(Subject.HERBOLOGY, 1, "c2_remedy.sprout"));
            s.after.add("done", new Say("c2_remedy.done"));
        });
        Story.script(Stage.C2_ENTRANCE, (s, w) -> s.before
            .add("way", new Acts.Way("story.taps", 7))
            .add("listen", new Say("c2_entrance.listen"))
            // the tune, or the only one who has heard it often enough to hum it
            .add("taps", new Acts.Or(new Order("tap", "mastery.note", java.util.List.of("story.taps#0", "story.taps#1", "story.taps#2", "story.taps#3"), TUNE).named("tune"), new Talk("myrtle", (x, h) -> x.num("myrtle") == 2 ? "c2_entrance.myrtle_kind" : "c2_entrance.myrtle").named("myrtle"))
                .then(x -> { x.shake(x.at("story.pipe_top"), .8f, 24); x.sound("vfx.burst.rubble", x.at("story.pipe_top"), 1, .5f); x.fx("dust", x.at("story.pipe_top"), 0xFF90A8A0, 3); }))
            .set(x -> x.change("pipe", true))
            .add("open", new Say("c2_entrance.open")));
        Story.script(Stage.C2_DESCENT, (s, w) -> s.before
            .add("way", new Acts.Way("story.pipe_top", 3.2).then(x -> hopAll(x, "story.pipe_bottom")))
            .add("dark", new Say("c2_descent.dark"))
            .add("eyes", new Acts.Eyes("story.snake_hall"))
            .add("web", new Cast("diffindo", "web", "web", "story.snake_hall#3").look(1.4f, 0xFFFFFFFF, 1.4))
            .add("satchel", new Say("c2_descent.satchel"))
            .add("diary", new Acts.Thing("diary", "story.diary", "c2_descent.diary").look(.7f, 0xFFFFFFFF, .5).pick((x, h, i) -> h.stat("diary_answer", i + 1)))
            .add("answer", new Say("c2_descent.answer")));
        Story.script(Stage.C2_BASILISK, (s, w) -> s.before
            .add("before", new Say("c2_basilisk.before"))
            .add("boss", new Boss("basilisk", "boss.basilisk", 24))
            .run(x -> { for (Hero h : x.party()) { x.xp(h, Subject.DEFENCE, "story:c2_basilisk"); x.screen(h, "mirror_break", 30); } x.num("cracks", 1); })
            .add("crack", new Say("c2_basilisk.crack"))
            .run(x -> hopAll(x, "story.taps")));
        Story.script(Stage.C2_WAKING, (s, w) -> s.before
            .set(x -> { bed(x, true); beside(x, "dumbledore", "story.hospital_bed", 2, 1); beside(x, "pomfrey", "story.hospital_bed", -3, 2); beside(x, "snape", "story.taps", 4, 3); })
            .add("snape", new Say("c2_waking.snape"))
            .add("way", new Acts.Way("story.hospital_bed", 8))
            .add("hand", new Talk("dumbledore", "c2_waking.dumbledore"))
            .add("cure", new Acts.Thing("hogwarts_saga:mandrake_restorative", "story.hospital_bed", (x, h) -> null).look(.7f, 0xFFFFFFFF, 1.3).pick((x, h, i) -> { for (Hero p : x.party()) p.take("hogwarts_saga:mandrake_restorative", 1); x.fx("heal", x.at("story.hospital_bed"), 0xFF8AE697, 2); }))
            .set(x -> bed(x, false))
            .add("ottilie", new Talk("ottilie", "c2_waking.ottilie"))
            .add("favourite", new Each((x, h) -> x.favourite(h) != null, (x, h) -> Todo.of(Todo.Act.TALK, or(x, "dumbledore", "story.hospital_bed"), "dumbledore")) {
                @Override public boolean talk(Hero h, String who) { if (!who.equals("dumbledore") || w.favourite(h) != null) return false; Services.favourite(w, h, who, 0); return true; }
                @Override protected void skipped() { for (Hero h : heroes()) if (w.favourite(h) == null) w.favourite(h, Subject.DEFENCE); }
            })
            .add("end", new Say("c2_waking.end")));
        Story.script(Stage.C2_FLIGHT, (s, w) -> s.before
            .add("lesson", new Lesson(Subject.FLYING, 1, "c2_flight.hooch"))
            .add("lap", new Say("c2_flight.lap"))
            .add("circuit", new Race("path.flying.circuit", 9, 0, true).patience(180))
            .run(x -> { for (Hero h : x.party()) x.fx("sun", h.pos().add(0, 2, 0), 0xFFFFC070, 2); })
            .add("picture", new Say("c2_flight.picture")));
    }
}
