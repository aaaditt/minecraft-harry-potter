package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

import static dev.saga.story.chapter.Chapter1.*;
import static dev.saga.story.chapter.Chapter4.favourite;

/** Seven Pieces. */
public final class Chapter6 {
    private Chapter6() {}
    /** Points on a ring or a rising spiral round a marker. */
    static List<Vec3> ring(World w, String marker, int n, double r, double rise, double turns) { Vec3 c = w.at(marker); List<Vec3> l = new ArrayList<>(); for (int i = 0; i < n; i++) { double a = turns * Math.PI * 2 * i / n + .6; l.add(w.ground(c.add(Math.cos(a) * r, 0, Math.sin(a) * r)).add(0, rise * i, 0)); } return l; }

    public static void init() {
        Story.script(Stage.C6_BEQUEST, (s, w) -> s.before
            .set(x -> { beside(x, "caspian", "story.gargoyle", 2, 4); x.pose("caspian", 4); })
            .add("way", new Acts.Way("story.gargoyle", 9))
            .add("caspian", new Say("c6_bequest.caspian"))
            .add("disarm", new Acts.Strike("caspian", "expelliarmus", 1).on((x, h) -> { x.remember("wand_master"); h.flag("wand_master", true); x.pose("caspian", 0); }))
            .add("thanks", new Say("c6_bequest.thanks"))
            .add("up", new Acts.Way("story.pensieve", 9))
            .add("things", new Inspect("c6_bequest", "ring_cloth|parcel|hogwarts_saga:sealed_snitch|list", "ring", "story.pensieve#1", "parcel", "npc.dumbledore.1", "snitch", "npc.dumbledore.1#1", "list", "story.pensieve#2"))
            .add("portrait", new Acts.Thing("spark", "story.portrait", "c6_bequest.portrait").look(1, 0xFFFFE8B0, 1))
            .add("end", new Say("c6_bequest.end")));
        Story.script(Stage.C6_DOE, (s, w) -> s.before
            .add("way", new Acts.Way("story.doe_path", 9))
            .add("see", new Say("c6_doe.see"))
            .add("follow", new Follow("doe", "story.doe_path", 1.05).shy("lumos").patience(300))
            .run(x -> x.hide("doe"))
            .set(x -> x.change("pool_frozen", true))
            .add("pool", new Say("c6_doe.pool"))
            .add("ice", new Cast("incendio|diffindo|confringo", "ice", "ice", "story.still_pool").look(2.4f, 0xFFBFE8FF, 3.7).then(x -> x.change("pool_frozen", false)))
            .set(x -> x.change("pool_frozen", false))
            .add("sword", new Acts.Thing("four_houses:godric_gryffindor_sword", "story.still_pool", (x, h) -> null).look(1.2f, 0xFFFFFFFF, 1.1))
            .add("end", new Say("c6_doe.end").first(x -> x.fx("water", x.at("story.still_pool"), 0xFFBFE8FF, 3))));
        Story.script(Stage.C6_RELICS, (s, w) -> {
            s.before.add("plan", new Say("c6_relics.plan"));
            locket(s.goal("locket")); cup(s.goal("cup")); diadem(s.goal("diadem"));
            s.after.run(x -> favourite(x, "c6_relics")).add("end", new Say("c6_relics.end"));
        });
        Story.script(Stage.C6_MEMORY, (s, w) -> s.before
            .add("way", new Acts.Way("story.pensieve", 8))
            .add("pour", new Acts.Thing("thread", "story.pensieve", "c6_memory.pour").look(.8f, 0xFFDDE8FF, 1.2).then(x -> { for (Hero h : x.party()) x.screen(h, "memory", 60); hopAll(x, "story.memory"); }))
            .set(x -> { x.change("memory_room", true); beside(x, "boy", "story.memory", -2, -3); beside(x, "young_thale", "story.memory", 2, -3); })
            .add("hall", new Say("c6_memory.hall"))
            .add("wrong", new Acts.Find("c6_memory", "clock|shadow|candle|trunk|window|scarf", "clock|shadow|name", "clock", "story.memory#1", "shadow", "story.memory#2", "candle", "story.memory#3", "name", "story.memory#4", "window2", "story.memory#5", "scarf", "story.memory#6"))
            .add("promise", new Cut("c6_memory.promise", x -> { Vec3 c = x.at("story.memory"); return new double[][]{{c.x, c.y + 2, c.z + 5, 180, 8, 0}, {c.x, c.y + 1.6, c.z + 1, 180, 4, 160}}; }))
            .run(x -> { x.fx("mirror_crack", x.at("story.memory").add(0, 1.4, -3), 0xFFDDE8FF, 2); x.change("memory_room", false); x.hide("boy"); x.hide("young_thale"); hopAll(x, "story.pensieve"); })
            .add("torn", new Say("c6_memory.torn")));
        Story.script(Stage.C6_NAGINI, (s, w) -> s.before
            .set(x -> x.hide("ottilie"))
            .add("way", new Acts.Way("boss.nagini", 13))
            .add("voice", new Say("c6_nagini.voice"))
            .add("boss", new Boss("nagini", "boss.nagini", 12))
            .run(x -> { x.num("cracks", 6); favourite(x, "c6_nagini"); beside(x, "ottilie", "boss.nagini", 2, 2); })
            .add("line", new Say("c6_nagini.line"))
            .add("ottilie", new Talk("ottilie", "c6_nagini.ottilie")));
        Story.script(Stage.C6_MIRROR, (s, w) -> s.before
            .set(x -> beside(x, "ottilie", "boss.voldemort_final", 3, 3))
            .add("way", new Acts.Way("boss.voldemort_final", 12))
            .add("look", new Inspect("c6_mirror", "face", "pane1", "story.fountain#0", "pane2", "story.fountain#1", "pane3", "story.bell"))
            .add("join", new Join())
            .add("mark", new Cut("c6_mirror.mark", x -> { Vec3 c = x.at("boss.voldemort_final"); return new double[][]{{c.x, c.y + 3, c.z + 3, 180, 50, 0}, {c.x, c.y + 6, c.z + 2, 180, 70, 160}}; }).first(x -> { x.fx("mirror_crack", x.at("boss.voldemort_final").add(0, 1.2, 0), 0xFF9FE0B0, 3); x.sound("vfx.mark.rise", x.at("boss.voldemort_final"), .8f, 1); }))
            .add("ottilie", new Talk("ottilie", "c6_mirror.ottilie")));
    }

    /** What all three endings share: the first relic decides which street goes dark first; each one is answered in the village. */
    private static void ending(Track t, String id, String marker) {
        t.add("relic", new Acts.Relic(id, marker)).run(x -> {
            int n = x.num("relics") + 1; x.num("relics", n); x.num("cracks", 2 + n); if (n == 1) { x.num("relic_first", id.equals("locket") ? 1 : id.equals("cup") ? 2 : 3); x.remember("relic_first"); }
            if (x.flag("relic_offer_taken") && x.party().size() > 1) x.remember("relic_kept_quiet");
            for (Hero h : x.party()) x.screen(h, "mirror_break", 24); x.card("relic", id); x.change("street_" + n, true); x.say(x.party(), "c6_relics.answer" + n);
        }).add("quiet", new Wait(120));
    }
    /** Learned subjects shine; any way works for anybody. */
    private static Shelf ways(String marker, String prefix, Subject a, Subject b, Subject c) {
        Shelf s = new Shelf(1, "way", prefix + "_" + a.id(), marker + "#1", prefix + "_" + b.id(), marker + "#2", prefix + "_" + c.id(), marker + "#3");
        return s.tint(id -> { Subject x = Subject.byId(id.substring(id.indexOf('_') + 1)); int r = s.track.heroes().stream().mapToInt(h -> s.w.rank(h, x)).max().orElse(0); return r >= 2 ? 0xFFFFF0B0 : x.color; }).on((x, id) -> x.num("way." + prefix, Subject.byId(id.substring(id.indexOf('_') + 1)).ordinal()));
    }
    private static Subject way(World w, String prefix) { return Subject.values()[w.num("way." + prefix)]; }
    private static Beat patrol(String place, String marker) {
        // "whisper" is the place that was named to the glass (1 forest, 2 bank, 3 seventh floor). A false one empties the next hiding place; the true one fills it a little more.
        int here = List.of("locket", "cup", "diadem").indexOf(place) + 1;
        return new Acts.Case(x -> x.num("whisper") > 0 && x.num("whisper") != here ? new Say("c6_relics.fooled").named("empty") : new Fight("eater", marker, x.num("whisper") == here ? 5 : 4, 4, 16).named("fight")).then(x -> x.num("whisper", 0));
    }

    private static void locket(Track t) {
        t.set(x -> { }).add("way", new Acts.Way("npc.aragog.1", 16))
            .add("aragog", new Acts.Thing("spark", "npc.aragog.1", "c6_relics.aragog").look(1.4f, 0xFFB0A0FF, 2).pick((x, h, i) -> x.num("aragog", i + 1)))
            .add("passage", new Say(x -> x.num("aragog") == 1 ? "c6_relics.aragog_true" : "c6_relics.aragog_lie"))
            .add("near", new Acts.Way("story.relic_locket", 14))
            .add("patrol", patrol("locket", "story.relic_locket"))
            .add("ways", ways("story.relic_locket", "locket", Subject.DEFENCE, Subject.HERBOLOGY, Subject.DUELLING))
            .add("middle", new Acts.Case(x -> switch (way(x, "locket")) {
                case HERBOLOGY -> new Acts.StopGo(y -> ring(y, "story.relic_locket", 6, 6, 0, 1), "hint.vines").look("vine").named("herbology");
                case DUELLING -> new Acts.Duel("story.relic_locket", 8, 4, "reflection").named("duelling");
                default -> new Acts.Guess("shade", "story.relic_locket", 4, 4, 3).named("defence");
            }))
            .run(x -> x.hide("reflection"))
            .add("twist", new Say("c6_relics.locket_twist"));
        ending(t, "locket", "story.relic_locket");
    }
    private static void cup(Track t) {
        t.set(x -> beside(x, "clerk", "hogsmeade.gringotts", 0, 0)).add("way", new Acts.Way("hogsmeade.gringotts", 9))
            .add("patrol", patrol("cup", "hogsmeade.gringotts"))
            .add("clerk", new Talk("clerk", "c6_relics.clerk"))
            .run(x -> { x.sound("mastery.whoosh", x.at("hogsmeade.gringotts"), 1, .6f); hopAll(x, "story.relic_cup.door"); })
            .add("door", new Say("c6_relics.door"))
            .add("ways", ways("story.relic_cup.door", "cup", Subject.POTIONS, Subject.CHARMS, Subject.TRANSFIGURATION))
            .add("middle", new Acts.Case(x -> switch (way(x, "cup")) {
                case CHARMS -> new Acts.Scale("ingot", "story.relic_cup.door", 9, 1, 2, 3, 4, 5).named("charms");
                case TRANSFIGURATION -> new Cast("reparo", "rail", "rail1", "story.relic_cup.door#1", "rail2", "story.relic_cup.door#2", "rail3", "story.relic_cup.door#3", "rail4", "story.relic_cup.door#4").look(.9f, 0xFFFFFFFF, .5).named("transfiguration");
                default -> new Order("bottle", "mastery.bubble", List.of("story.relic_cup.door#1", "story.relic_cup.door#2", "story.relic_cup.door#3", "story.relic_cup.door#4"), 1, 3, 0, 2).named("potions");
            }))
            .add("vault", new Reach("story.relic_cup.pedestal", 6))
            .add("copies", new Acts.Guess("hogwarts_saga:relic_cup", "story.relic_cup.pedestal", 5, 2.6, 3));
        ending(t, "cup", "story.relic_cup.pedestal");
    }
    private static void diadem(Track t) {
        t.set(x -> { x.change("room_door", true); beside(x, "grey_lady", "story.relic_diadem", 2, 4); }).add("way", new Acts.Way("story.relic_diadem", 14))
            .add("lady", new Talk("grey_lady", (x, h) -> x.num("side.second_witness") >= 2 ? "c6_relics.lady_friend" : "c6_relics.lady"))
            .add("patrol", patrol("diadem", "story.relic_diadem"))
            .add("ways", ways("story.relic_diadem", "diadem", Subject.ASTRONOMY, Subject.FLYING, Subject.CREATURES))
            .add("middle", new Acts.Case(x -> switch (way(x, "diadem")) {
                case FLYING -> new Race(y -> ring(y, "story.relic_diadem", 7, 4, .5, 1.2), 2.6, 0, false).named("flying");
                case CREATURES -> new Follow("niffler", y -> ring(y, "story.relic_diadem", 7, 5.5, 0, 1.3), 1.1).named("creatures");
                default -> new Gaze(y -> { Vec3 c = y.at("story.relic_diadem"); List<Vec3> l = new ArrayList<>(); for (int i = 0; i < 5; i++) l.add(c.add(Math.cos(i * 1.9) * 7, 6 + i % 3, Math.sin(i * 1.9) * 7)); return l; }, 30, .9).named("astronomy");
            }))
            .run(x -> x.hide("niffler"));
        ending(t, "diadem", "story.relic_diadem");
        t.add("fire", new Say("c6_relics.fire").first(x -> { x.fx("explosion", x.at("story.relic_diadem"), 0xFFFF7A2A, 5); x.sound("mastery.fire", x.at("story.relic_diadem"), 1, .5f); x.shake(x.at("story.relic_diadem"), .7f, 40); }))
            .add("escape", new Race(x -> List.of(x.at("story.relic_diadem").lerp(x.at("story.blank_wall"), .5), x.at("story.blank_wall")), 7, 45, false).patience(120));
    }

    /** Two halves, two people. Alone, Ottilie holds the other one. */
    static final class Join extends Beat {
        Vec3 c() { return w.at("boss.voldemort_final"); }
        private int held;
        @Override protected void start() { held = 0; w.prop(id(), "hogwarts_saga:mirror_shard", c().add(0, 1.2, 0), 1, 0xFFFFFFFF, false, null); }
        @Override protected void stop() { w.drop(id()); }
        @Override protected boolean tick() {
            int here = near(c(), 2.6).size(); boolean solo = heroes().size() < 2 || heroes().stream().anyMatch(h -> h.pos().distanceTo(c()) > 60);
            if (solo && here > 0 && age % 20 == 0) w.walk("ottilie", w.ground(c().add(1, 0, 1)), 1);
            held = here >= (solo || age > 1200 ? 1 : 2) ? held + 2 : 0;
            if (held > 0 && held % 10 == 0) { w.fx("sparkle", c().add(0, 1.2, 0), 0xFFDDE8FF, 1); w.shake(c(), .2f, 8); }
            return held >= 60;
        }
        @Override public List<Todo> todo() { return List.of(Todo.go(c())); }
    }
}
