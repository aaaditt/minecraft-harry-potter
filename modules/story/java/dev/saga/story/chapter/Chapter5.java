package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import java.util.List;

import static dev.saga.story.chapter.Chapter1.*;
import static dev.saga.story.chapter.Chapter4.favourite;

/** The Room That Was Needed. */
public final class Chapter5 {
    private Chapter5() {}
    /** On the wall beside the Great Hall door: one decree more for every finished stage. */
    private static void decrees(Scene s) {
        int n = Math.min(8, s.w.stage().ordinal() - Stage.C5_DECREE.ordinal() + 1);
        for (int i = 1; i <= n; i++) s.notice("decree_" + i, "decree", "story.decree", new Vec3(-((i - 1) % 5) * .95, i > 5 ? 3.3 : 2.4, -.25), "decree." + i);
    }
    static void room(World x) { x.change("room_door", true); }

    public static void init() {
        Story.script(Stage.C5_DECREE, (s, w) -> s.before
            .set(x -> { beside(x, "umbridge", "story.decree", 3, 3); beside(x, "ottilie", "story.decree", -2, 3); x.place("flitwick", "npc.flitwick.1"); beside(x, "hagrid", "story.arrival", 3, -4); })
            .add("way", new Acts.Way("story.decree", 8))
            .add("read", new Acts.Thing("decree", "story.decree", "c5_decree.read").look(1.2f, 0xFFFFFFFF, 1.6))
            .add("umbridge", new Say("c5_decree.umbridge"))
            .add("ottilie", new Talk("ottilie", "c5_decree.ottilie"))
            .add("warn", new Acts.Either("c5_decree.warn", (x, who) -> { x.remember("warned_" + who); String other = who.equals("flitwick") ? "hagrid" : "flitwick"; beside(x, other, "story.decree", 1, 6); beside(x, "umbridge", "story.decree", 3, 7); }, "flitwick", "hagrid"))
            .add("hall", new Acts.Way("story.decree", 14))
            .add("march", new Say(x -> x.flag("warned_flitwick") ? "c5_decree.hagrid_out" : "c5_decree.flitwick_out").first(x -> { String other = x.flag("warned_flitwick") ? "hagrid" : "flitwick"; x.walk(other, x.at("story.arrival"), .8); x.walk("umbridge", x.at("story.arrival"), .7); }))
            .add("night", new Say("c5_decree.night").first(x -> { x.num("cracks", 2); for (Hero h : x.party()) { x.screen(h, "mirror_break", 30); x.fx("mirror_crack", h.pos().add(0, 1, 0), 0xFFDDE8FF, 1); } }))
            .add("hand", new Say("c5_decree.hand")));
        Story.script(Stage.C5_LESSON, (s, w) -> { decrees(s); s.before
            .add("lesson", new Lesson(Subject.TRANSFIGURATION, 1, "c5_lesson.mcgonagall"))
            .add("end", new Say("c5_lesson.end")); });
        Story.script(Stage.C5_ROOM, (s, w) -> { decrees(s); s.before
            .add("way", new Acts.Way("story.blank_wall", 9))
            .add("think", new Say("c5_room.think"))
            .add("walk", new Passes("story.blank_wall", 3).on((x, n) -> { if (n < 3) x.say(x.party(), "c5_room.pass" + n); }))
            .set(Chapter5::room)
            .add("door", new Say("c5_room.door").first(x -> { Vec3 d = x.at("story.blank_wall"); x.fx("runes", d.add(0, 2, 0), 0xFFFFD98A, 3); x.sound("vfx.burst.rubble", d, .7f, .6f); })); });
        Story.script(Stage.C5_RECRUIT, (s, w) -> {
            decrees(s);
            s.goal("ottilie").set(x -> x.place("ottilie", "npc.ottilie.library"))
                .add("ask", new Talk("ottilie", "c5_recruit.ottilie"))
                .add("sneak", new Sneak("umbridge", "story.writing", "npc.ottilie.library", "npc.pomfrey.1", 6.5, "c5_recruit.caught"))
                .add("done", new Say("c5_recruit.ottilie_done").first(x -> x.release("umbridge")));
            s.goal("bram").set(x -> beside(x, "bram", "story.decree", -3, 5))
                .add("ask", new Talk("bram", "c5_recruit.bram"))
                .add("broom", new Acts.Or(new Carry("four_houses:nimbus_2000", "story.pink_office", "story.decree").then(x -> x.flag("bram_lent", false)).named("office"), new Lend().then(x -> x.flag("bram_lent", true)).named("lend")))
                .add("done", new Say(x -> x.flag("bram_lent") ? "c5_recruit.bram_lent" : "c5_recruit.bram_done"));
            s.goal("luna").set(x -> x.place("luna", "npc.luna.1"))
                .add("ask", new Talk("luna", "c5_recruit.luna"))
                .add("find", new Cast("revelio", "shoe|earring|magazine", "shoe", "npc.student.gallery#0", "earring", "npc.student.gallery#1", "magazine", "npc.student.gallery#2").look(.6f, 0xFFFFE8B0, .8))
                .add("back", new Talk("luna", "c5_recruit.luna_done"));
            s.goal("caspian").set(x -> x.place("caspian", "npc.caspian.1"))
                .add("ask", new Talk("caspian", "c5_recruit.caspian").pick((x, h, i) -> { if (i == 0) x.remember("caspian_trusted"); }))
                .add("done", new Say(x -> x.flag("caspian_trusted") ? "c5_recruit.caspian_yes" : "c5_recruit.caspian_no"));
            s.after.add("coin", new Say("c5_recruit.coin"));
        });
        Story.script(Stage.C5_CLUB, (s, w) -> {
            decrees(s);
            s.chat("ottilie", "c5_club.ottilie"); s.chat("neville", "c5_club.neville");
            s.before.set(Chapter5::room).set(Chapter5::club)
                .add("door", new Acts.Door("adept:any").patience(120))
                .add("way", new Acts.Way("lesson.duelling.strip2", 10))
                .add("lesson", new Lesson(Subject.DUELLING, 1, "c5_club.caspian"))
                .add("picture", new Say("c5_club.picture").first(x -> { for (Hero h : x.party()) x.fx("sun", h.pos().add(0, 2, 0), 0xFFFFC070, 2); }));
        });
        Story.script(Stage.C5_VISION, (s, w) -> { decrees(s); s.before
            .set(x -> { x.place("lupin", x.path("story.vision").getLast(), x.at("story.vision")); x.pose("lupin", 2); beside(x, "ottilie", "story.hospital_bed", 2, 2); })
            .add("see", new Say("c5_vision.start").first(x -> { for (Hero h : x.party()) x.screen(h, "vision", 120); }))
            .add("ottilie", new Talk("ottilie", (x, h) -> x.party().size() > 1 ? "c5_vision.two" : "c5_vision.one"))
            .add("way", new Acts.Way("story.vision", 12))
            .add("fight", new Acts.Vision("eater", "story.vision", 3, 3, 16))
            .run(x -> { for (Hero h : x.party()) x.xp(h, Subject.DEFENCE, "story:c5_vision"); x.pose("lupin", 0); })
            .add("lupin", new Talk("lupin", "c5_vision.lupin"))
            .add("back", new Whisper("c5_vision.back").first(x -> { for (Hero h : x.party()) x.screen(h, "vision", 60); })); });
        Story.script(Stage.C5_TOURNAMENT, (s, w) -> {
            decrees(s);
            s.chat("ottilie", "c5_tournament.ottilie");
            s.before.set(Chapter5::room).set(Chapter5::club)
                .add("way", new Acts.Way("lesson.duelling.strip2", 10))
                .add("luna", new Talk("luna", "c5_tournament.luna"))
                .add("duel", new Acts.Duel("lesson.duelling.strip2", 9, 5, "caspian", "imogen").on((x, won) -> x.flag("final_won", won)))
                .run(x -> favourite(x, "c5_tournament"))
                .add("end", new Say(x -> x.flag("final_won") ? "c5_tournament.won" : "c5_tournament.lost"));
        });
        Story.script(Stage.C5_BREACH, (s, w) -> { decrees(s); s.before
            .set(Chapter5::room).set(Chapter5::club)
            .add("way", new Acts.Way("lesson.duelling.strip2", 10))
            .add("caspian", new Say(x -> x.flag("caspian_trusted") ? "c5_breach.caspian_early" : "c5_breach.caspian"))
            .add("ready", new Acts.Case(x -> new Wait(x.flag("caspian_trusted") ? 400 : 20).named("time")))
            .add("burst", new Say("c5_breach.burst").first(x -> { Vec3 d = x.at("story.blank_wall").add(0, 2, 0); x.fx("explosion", d, 0xFFFF9A40, 4); x.shake(d, 1, 40); x.sound("vfx.burst.explosion", d, 1, .6f); for (String p : List.of("luna", "neville", "ottilie", "bram")) x.walk(p, x.at("story.gargoyle"), 1.2); }))
            .add("hold", new Fight("eater", "story.blank_wall", 9, 3, 16).hold(90))
            .run(x -> { for (String p : List.of("luna", "neville", "ottilie", "bram", "caspian", "imogen")) x.release(p); })
            .set(x -> { beside(x, "umbridge", "story.umbridge_run", 0, 0); x.place("fred", x.ground(x.at("story.umbridge_run").add(5, 0, 2)), null); x.place("george", x.ground(x.at("story.umbridge_run").add(6, 0, 1)), null); })
            .add("lawn", new Say("c5_breach.lawn").first(x -> { x.walk("umbridge", x.path("story.umbridge_run").getLast(), 1.3); for (int i = 0; i < 4; i++) x.fx("firework", x.at("story.umbridge_run").add(i * 4 - 6, 9 + i, i * 3), i % 2 == 0 ? 0xFFFF5AA0 : 0xFFFFC040, 4); }))
            .add("hooves", new Say("c5_breach.hooves").first(x -> x.hide("umbridge"))); });
        Story.script(Stage.C5_TOWER, (s, w) -> s.before
            .set(x -> { x.sky("dark_mark"); x.place("dumbledore", x.ground(x.at0("story.tower_landings#0").add(-3, 0, 0)), null); })
            .add("way", new Acts.Way("story.tower_landings", 10))
            .add("mark", new Say("c5_tower.mark"))
            .add("first", new Fight("eater", "story.tower_landings#0", 3, 2, 16))
            .add("second", new Fight("eater", "story.tower_landings#1", 3, 3, 16).first(x -> { x.place("dumbledore", x.ground(x.at0("story.tower_landings#1").add(-3, 0, 0)), null); x.say(x.party(), "c5_tower.lean"); }))
            .add("third", new Fight("duellist", "story.tower_landings#2", 2, 2, 24).first(x -> { x.place("dumbledore", x.ground(x.at0("story.tower_landings#2").add(-3, 0, 0)), null); x.say(x.party(), "c5_tower.saved"); }))
            .add("top", new Acts.Way("story.tower_curtain", 4))
            .set(x -> { Vec3 p = x.at("story.parapet"); x.place("dumbledore", p, x.at("story.tower_curtain")); x.place("caspian", x.ground(p.add(-5, 0, -2)), p); x.place("crane", x.ground(p.add(-6, 0, 0)), p); x.place("snape", x.ground(p.add(-7, 0, 2)), p); })
            .add("disarm", new Cut("c5_tower.disarm", x -> view(x, 100, 90)).first(x -> { for (Hero h : x.party()) x.screen(h, "petrify", 60); }))
            .add("order", new Cut("c5_tower.order", x -> view(x, 100, 110)))
            .add("fall", new Cut("c5_tower.fall", x -> view(x, 60, 120)).then(x -> { x.fx("green_flash", x.at("story.parapet").add(0, 1.4, 0), 0xFF4AE08A, 3); x.hide("dumbledore"); x.hide("snape"); x.hide("caspian"); x.hide("crane"); }))
            .set(x -> { for (String p : List.of("mcgonagall", "flitwick", "ottilie", "imogen", "luna", "bram", "neville", "hagrid")) { int i = List.of("mcgonagall", "flitwick", "ottilie", "imogen", "luna", "bram", "neville", "hagrid").indexOf(p); double a = i * Math.PI / 4; Vec3 c = x.at("story.tower_foot"); x.place(p, x.ground(c.add(Math.cos(a) * 6, 0, Math.sin(a) * 6)), c); x.pose(p, 4); } })
            .add("foot", new Acts.Way("story.tower_foot", 8))
            .add("light", new Cast("lumos", "mark_piece", "light1", "story.tower_foot", "light2", "story.tower_foot#1", "light3", "story.tower_foot#2").look(3, 0xFF4AE08A, 14).on((x, id) -> x.sound("vfx.mark.piece", x.at("story.tower_foot"), 1, 1)))
            .run(x -> x.sky("clear"))
            .add("out", new Say("c5_tower.out")));
    }
    /** Whoever has a broom may lend it to him; it comes back at once, so nothing is taken. */
    static final class Lend extends Talk {
        Lend() { super("bram", "c5_recruit.lend"); }
        @Override public boolean talk(Hero h, String who) { return h.has("broom") && super.talk(h, who); }
        @Override public List<Todo> todo() { return track.heroes().stream().anyMatch(h -> h.has("broom")) ? super.todo() : List.of(); }
        @Override public List<Todo> todoFor(Hero h) { return h.has("broom") ? super.todoFor(h) : List.of(); }
    }
    /** From behind the curtain towards the parapet. */
    private static double[][] view(World x, int in, int stay) { Vec3 c = x.at("story.tower_curtain").add(0, 1.7, 0), p = x.at("story.parapet").add(0, 1.2, 0), d = p.subtract(c); double yaw = Math.toDegrees(Math.atan2(-d.x, d.z)), pitch = -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z))); return new double[][]{{c.x, c.y, c.z, yaw, pitch, 0}, {c.x + d.x * .2, c.y, c.z + d.z * .2, yaw, pitch, in}, {c.x + d.x * .25, c.y, c.z + d.z * .25, yaw, pitch, stay}}; }
    private static void club(World x) { String[] who = {"ottilie", "luna", "neville", "caspian", "bram", "imogen"}; for (int i = 0; i < who.length; i++) { double a = Math.PI * i / 3; x.place(who[i], x.ground(x.at("lesson.duelling.strip2").add(Math.cos(a) * 7, 0, Math.sin(a) * 5)), x.at("lesson.duelling.strip2")); } }
}
