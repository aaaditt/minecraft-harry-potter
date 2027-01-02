package dev.saga.story.side;

import dev.saga.core.api.Stage;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.function.Consumer;

import static dev.saga.story.chapter.Chapter1.*;

/** The fifteen side quests. All of them can be had from the first day. Each is given by a person or a thing and shared by those who took it. */
public final class Quests {
    private Quests() {}
    private static final String TWO = "knuts*986", THREE = "knuts*1479";
    private static void quest(String id, String giver, Stage known, Consumer<World> place, Consumer<Track> script, String... rewards) { String[] g = giver.split("/"); Story.quest(new Story.Quest(id, g[0], g.length > 1 ? g[1] : null, known, List.of(rewards), script, place)); }
    /** Snape leaves the castle with the end of chapter 5 and does not come back. */
    private static boolean snape(World w) { return w.stage().ordinal() <= Stage.C5_TOWER.ordinal(); }
    private static void thing(World w, String prop, String model, String marker, double lift) { if (!w.hasProp(prop)) w.prop(prop, model, w.at0(marker).add(0, lift, 0), .9f, 0xFFFFFFFF, true, prop); }
    /** Points on a small ring round a marker, for things that are not worth a marker of their own. */
    private static List<Vec3> ring(World w, String marker, int n, double r, double up) { Vec3 c = w.at0(marker); List<Vec3> l = new java.util.ArrayList<>(); for (int i = 0; i < n; i++) l.add(w.ground(c.add(Math.cos(i * 2.4) * r, 0, Math.sin(i * 2.4) * r)).add(0, up, 0)); return l; }

    public static void init() {
        quest("restless_portrait", "prop:osric", null, w -> thing(w, "osric", "portrait", "exam.gallery#1", 1.4), t -> t
            .add("carry", new Carry("portrait", "exam.gallery#1", "exam.gallery#4", "exam.gallery#2", "story.trophy_shield").on((w, i) -> w.say(w.party(), "side.restless_portrait.wall" + (i + 1))))
            .add("rival", new Say("side.restless_portrait.rival")), "spell:obliviate", TWO);
        quest("sleepwalker", "imogen/flitwick", null, null, t -> t
            // He comes down the Long Gallery towards the Ravenclaw door. On his way: a bucket, a door that fills one of the arches, a cat.
            .set(w -> { w.place("sleeper", w.ground(w.at0("door.ravenclaw@27,0,-1")), w.at("door.ravenclaw")); })
            .add("doors", new Cast("any", "gate|bucket|cat", "sleep_door", "door.ravenclaw@14,0,-1", "sleep_bucket", "door.ravenclaw@18,0,-1", "sleep_cat", "door.ravenclaw@7,0,-1").look(1, 0xFFFFE0A0, 1).size("sleep_bucket", .55f).size("sleep_cat", .6f).hand()
                .aside("sleep_bucket", null, 0, 2.2, false).aside("sleep_cat", "cat_walks", -4, 1.8, true).on((w, id) -> w.say(w.party(), "side.sleepwalker." + id)))
            .add("walk", new Follow("sleeper", w -> List.of(w.where("sleeper") == null ? w.at0("door.ravenclaw@27,0,-1") : w.where("sleeper"), w.at("door.ravenclaw")), .7).patience(150))
            .add("keys", new Acts.Case(w -> w.stage().ordinal() < Stage.C7_GATES.ordinal() ? new Talk("imogen", "side.sleepwalker.keys").at("door.ravenclaw").named("imogen") : new Talk("flitwick", "side.sleepwalker.keys_late").at("door.ravenclaw").named("flitwick")))
            .run(w -> { w.hide("sleeper"); for (String x : List.of("sleep_door", "sleep_bucket")) if (w.hasProp(x)) { w.fx("dust", w.at0(x.equals("sleep_door") ? "door.ravenclaw@14,1,-1" : "door.ravenclaw@18,0,1"), 0xFFC8B090, 2); w.drop(x); } if (w.stage().ordinal() < Stage.C7_GATES.ordinal()) w.release("imogen"); else w.release("flitwick"); }), THREE);
        quest("light_fingers", "flume", null, null, t -> t
            .add("chase", new Cast("any", "niffler", "niffler1", "hogsmeade.honeydukes#1", "niffler2", "hogsmeade.post", "niffler3", "hogsmeade.zonko").look(.8f, 0xFFFFFFFF, .5).on((w, id) -> w.say(w.party(), "side.light_fingers." + id)))
            .add("loot", new Acts.Thing("sack", "hogsmeade.honeydukes#2", "side.light_fingers.loot").pick((w, h, i) -> { w.flag("honest_loot", i == 0); }))
            .add("flume", new Talk("flume", (w, h) -> w.flag("honest_loot") ? "side.light_fingers.owner" : "side.light_fingers.flume").pick((w, h, i) -> { if (w.flag("honest_loot")) for (Hero x : w.party()) x.give("spell:glacius"); })), THREE);
        quest("second_witness", "grey_lady", null, w -> { if (w.where("cadmus") == null) beside(w, "cadmus", "story.trophy_shield", 5, 2); }, t -> t
            .set(w -> { beside(w, "grey_lady", "story.trophy_shield", 3, 2); beside(w, "cadmus", "story.trophy_shield", 8, 2); })
            .add("watch", new Watch())
            .add("judge", new Talk("cadmus", "side.second_witness.judge").pick((w, h, i) -> w.num("witness", i)))
            .add("truth", new Say(w -> w.num("witness") == 2 ? "side.second_witness.both" : "side.second_witness.one")), TWO);
        quest("stubborn_broom", "hooch", null, null, t -> t
            .add("lap", new Race("path.flying.rings", 9, 0, true).patience(180))
            .add("wish", new Say("side.stubborn_broom.wish"))
            .add("sea", new Flight(w -> w.at("view.headland").add(0, 4, 0), 14).patience(180))
            .add("bow", new Say("side.stubborn_broom.bow")), THREE);
        quest("midnight_menu", "tansy", null, null, t -> t
            .add("dishes", new Inspect("side.midnight_menu", "dish", "dish1", "npc.student.morning#0", "dish2", "npc.student.morning#1", "dish3", "npc.student.morning#2", "dish4", "npc.house_elf.2", "dish5", "npc.student.noon#2").look(.7f, 0xFFFFFFFF, .9))
            .add("sneak", new Sneak("filch", "npc.student.noon", "npc.student.noon", "npc.house_elf.1", 6, "side.midnight_menu.caught"))
            .set(w -> { w.release("filch"); beside(w, snape(w) ? "snape" : "firstyear", "npc.house_elf.1", 2, 2); })
            .add("guest", new Acts.Case(w -> w.where("firstyear") == null ? new Talk("snape", "side.midnight_menu.guest").named("snape") : new Talk("firstyear", "side.midnight_menu.guest_late").named("firstyear"))).run(w -> { w.hide("firstyear"); if (snape(w)) w.release("snape"); }), "item:hogwarts_saga:pumpkin_juice*4");
        quest("shy_letters", "wendeline", null, null, t -> t
            .add("first", new Talk("wendeline", "side.shy_letters.first").pick((w, h, i) -> w.num("letter1", i + 1)))
            .add("second", new Talk("wendeline", "side.shy_letters.second").pick((w, h, i) -> w.num("letter2", i + 1)))
            .add("bring", new Carry("letter", "hogsmeade.post", "story.broomsticks_door"))
            .add("meet", new Say(w -> w.num("letter1") == w.num("letter2") ? "side.shy_letters.meet_same" : "side.shy_letters.meet")), THREE);
        quest("missing_star", "orivane", null, null, t -> t
            .add("tower", new Acts.Way("secret.star_dome", 9))
            .add("stars", new Gaze(w -> { Vec3 c = w.at("secret.star_dome"); return List.of(c.add(30, 40, 10), c.add(20, 45, -30), c.add(-25, 38, -28)); }, 30, 1.6).on((w, i) -> w.say(w.party(), "side.missing_star.star" + (i + 1))))
            .add("lake", new Acts.Thing("star", "path.crossing#6", "side.missing_star.lake").look(1, 0xFFDDE8FF, .4).patience(150))
            .add("back", new Talk("orivane", "side.missing_star.prophecy")), THREE);
        quest("boggart_cupboard", "pim", null, w -> { if (w.where("pim") == null) beside(w, "pim", "lesson.defence.wardrobe", 3, 3); }, t -> t
            .add("riddle", new Acts.Thing("wardrobe", "lesson.defence.wardrobe", "side.boggart_cupboard.riddle").look(1, 0xFFFFFFFF, 1.2).pick((w, h, i) -> { h.stat("laugh", i + 1); w.say(w.party(), "side.boggart_cupboard.shape"); }))
            .add("laugh", new Cast("riddikulus", "shade", "boggart", "lesson.defence.wardrobe").look(1.6f, 0xFFFFFFFF, 1.2))
            .add("afraid", new Say("side.boggart_cupboard.afraid")), "spell:riddikulus", TWO);
        quest("cleaning_day", "filch", null, null, t -> t
            .add("clean", new Cast("any", "dirt", "dirt1", "story.trophy_shield", "dirt2", "exam.gallery#0", "dirt3", "exam.gallery#1", "dirt4", "exam.gallery#2", "dirt5", "exam.gallery#3").look(.9f, 0xFFFFFFFF, .6))
            .add("hum", new Talk("filch", "side.cleaning_day.hum").at("story.trophy_shield")).run(w -> w.release("filch")), "spell:scourgify", TWO);
        quest("hidden_page", "prop:page_dungeon", null, w -> thing(w, "page_dungeon", "page", "lesson.potions.cauldrons#1", 1.3), t -> t
            .add("test", new Cast("any", "dummy", "test1", "lesson.potions.cauldrons#0", "test2", "lesson.potions.cauldrons#2", "test3", "lesson.potions.cauldrons#3").look(1.1f, 0xFFFFFFFF, 1.6).on((w, id) -> w.say(w.party(), "side.hidden_page." + id)))
            .add("snape", new Acts.Case(w -> snape(w) ? new Talk("snape", "side.hidden_page.snape").pick(Quests::page).named("snape") : new Acts.Thing("page", "lesson.potions.cauldrons#1", "side.hidden_page.late").look(.9f, 0xFFFFFFFF, 1.3).pick(Quests::page).named("page"))), "spell:levicorpus");
        quest("sprouts_bouquet", "sprout", null, null, t -> t
            .add("grow", new Order("flower", "mastery.vine_sleep", List.of("lesson.herbology.pods#0", "lesson.herbology.pods#1", "lesson.herbology.pods#2"), 1, 0, 2))
            .add("bring", new Carry("bouquet", "lesson.herbology.start", "npc.mcgonagall.1"))
            .add("mcgonagall", new Talk("mcgonagall", "side.sprouts_bouquet.mcgonagall")), "spell:orchideous", TWO);
        quest("wolfsbane", "lupin/pomfrey", Stage.C4_NAMES, null, t -> t
            .add("brew", new Order("bottle", "mastery.bubble", List.of("lesson.potions.cauldrons#0", "lesson.potions.cauldrons#1", "lesson.potions.cauldrons#2", "lesson.potions.cauldrons#3"), 2, 0, 1, 3))
            .add("race", new Carry("potion", "lesson.potions.cauldrons", "story.shack_room"))
            .add("door", new Acts.Thing("door", "story.shack_room@0,0,4.4", (w, h) -> lupin(w) ? "side.wolfsbane.door" : "side.wolfsbane.door_other").look(1.25f, 0xFFFFFFFF, .2).all().pick((w, h, i) -> h.stat("lupin_talk", i + 1)))
            .add("night", new Say(w -> lupin(w) ? "side.wolfsbane.night" : "side.wolfsbane.night_other")), "spell:incarcerous", THREE);
        quest("bram_apology", "bram", null, null, t -> t
            .add("one", new Talk("bram", "side.bram_apology.one").pick((w, h, i) -> w.num("bram1", i)))
            .add("throw", new Acts.Duel("quidditch.centre", 7, 3, "bram"))
            .add("two", new Talk("bram", "side.bram_apology.two").pick((w, h, i) -> w.num("bram2", i)))
            .add("say", new Say("side.bram_apology.say").first(w -> beside(w, "hooch", "quidditch.centre", 3, 2))).run(w -> { w.release("hooch"); w.release("bram"); }), "spell:bombarda", THREE);
        quest("pixie_outbreak", "luna", null, null, t -> t
            .add("catch", new Pixies("lesson.defence.floor"))
            .add("window", new Acts.Thing("window", "story.crane_desk", "side.pixie_outbreak.window")), "spell:immobulus", TWO);
    }

    /** The story has told who sits behind that door. */
    private static boolean lupin(World w) { return w.stage().ordinal() > Stage.C4_NAMES.ordinal(); }
    private static void page(World w, Hero h, int i) { if (i == 1) { h.give("spell:sectumsempra"); w.flag("page_kept", true); } }

    /** Two ghosts draw; watch closely, both move at once. */
    static final class Watch extends Beat {
        private int near;
        @Override protected void start() { near = 0; }
        @Override protected boolean tick() {
            Vec3 a = w.where("grey_lady"), b = w.where("cadmus"); if (a == null || b == null) return age > 400;
            if (near(a, 10).isEmpty()) return false; near += 2;
            if (near == 60 || near == 160) { w.pose("grey_lady", 4); w.pose("cadmus", 4); w.sound("mastery.clash", a, 1, near == 60 ? 1 : 1.2f); w.beam("spell", a.add(0, 1.3, 0), b.add(0, 1.3, 0), 0xFFDDE8FF, 6); }
            if (near == 100) { w.pose("grey_lady", 0); w.pose("cadmus", 0); w.say(heroes(), "side.second_witness.again"); }
            return near > 200;
        }
        @Override protected void stop() { w.pose("grey_lady", 0); w.pose("cadmus", 0); }
        @Override public List<Todo> todo() { return List.of(Todo.go(w.where("grey_lady") == null ? w.at("story.trophy_shield") : w.where("grey_lady"))); }
    }
    /** Eight lights that dart about (standing for twenty: they are quick). Any spell stops one. */
    static final class Pixies extends Beat {
        private final String marker; private final Vec3[] at = new Vec3[8], to = new Vec3[8]; private int left;
        Pixies(String marker) { this.marker = marker; }
        private Vec3 spot() { return w.at(marker).add(w.rng().nextDouble() * 8 - 4, 1 + w.rng().nextDouble() * 2.4, w.rng().nextDouble() * 6 - 3); }
        @Override protected void start() { left = 8; for (int i = 0; i < 8; i++) { at[i] = spot(); to[i] = spot(); w.prop("pixie" + i, "pixie", at[i], .5f, 0xFF6FB0FF, true, null); w.aim("pixie" + i); } }
        @Override protected void stop() { for (int i = 0; i < 8; i++) w.drop("pixie" + i); }
        @Override protected boolean tick() {
            for (int i = 0; i < 8; i++) if (at[i] != null) { Vec3 d = to[i].subtract(at[i]); if (d.length() < .3) to[i] = spot(); else at[i] = at[i].add(d.normalize().scale(age > 1200 ? .06 : .16)); w.moveProp("pixie" + i, at[i]); }
            return left == 0;
        }
        private void stop(int i) { w.fx("frost", at[i], 0xFF9FD0FF, .7f); w.sound("mastery.ring", at[i], .8f, 1.4f); w.drop("pixie" + i); at[i] = null; left--; }
        @Override public boolean cast(Hero h, String s) { for (int i = 0; i < 8; i++) if (at[i] != null && Beats.aims(h, at[i], 16, 1)) { stop(i); return true; } return false; }
        @Override public boolean use(Hero h, String p) { for (int i = 0; i < 8; i++) if (at[i] != null && p.equals("pixie" + i)) { stop(i); return true; } return false; }
        @Override public List<Todo> todo() { for (int i = 0; i < 8; i++) if (at[i] != null) return List.of(Todo.of(Todo.Act.CAST, at[i], "bolt").count(8 - left, 8)); return super.todo(); }
    }
}
