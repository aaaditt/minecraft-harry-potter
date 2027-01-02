package dev.saga.story.chapter;

import dev.saga.core.api.*;
import dev.saga.story.script.*;
import dev.saga.story.script.Beats.*;
import net.minecraft.world.phys.Vec3;

import java.util.List;

import static dev.saga.story.chapter.Chapter1.*;

/** The Battle of Hogwarts, and what comes after it. */
public final class Chapter7 {
    private Chapter7() {}
    static final String[] SPOTS = new String[18];
    static { for (Subject x : Subject.values()) { SPOTS[x.ordinal() * 2] = "def_" + x.id(); SPOTS[x.ordinal() * 2 + 1] = "story.defences#" + x.ordinal(); } }
    static boolean has(World w, Subject s) { return w.flag("def_" + s.id()); }
    /** A chosen defence counts once, twice with an Expert in the party. */
    static int power(World w, Subject s) { return !has(w, s) ? 0 : w.party().stream().anyMatch(h -> w.rank(h, s) >= 3) ? 2 : 1; }

    public static void init() {
        Story.script(Stage.C7_BELL, (s, w) -> {
            for (String p : List.of("ottilie", "luna", "bram", "lupin", "neville", "fred", "caspian", "rosmerta")) s.chat(p, "c7_bell." + p);
            s.before.set(Chapter7::hall)
                .add("way", new Acts.Way("story.ball_floor", 13))
                .add("mcgonagall", new Talk("mcgonagall", "c7_bell.mcgonagall"))
                .add("voice", new Cast("sonorus", "bell", "voice", "story.bell").look(1.4f, 0xFFFFD98A, 2).then(x -> { x.sound("mastery.bell", x.at("story.bell"), 1, .6f); x.sound("vfx.mood.bell", x.at("story.bell"), 1, .8f); x.shake(x.at("story.bell"), .5f, 50); }))
                .add("wake", new Say("c7_bell.wake"))
                .add("here", new Say(x -> x.flag("warned_flitwick") ? "c7_bell.hagrid_back" : "c7_bell.flitwick_back"))
                .add("missing", new Say("c7_bell.missing"))
                .add("his", new Say(x -> x.flag("relic_kept_quiet") ? "c7_bell.his_quiet" : "c7_bell.his"));
        });
        Story.script(Stage.C7_PREPARE, (s, w) -> {
            s.extra("chest", "chest", "story.bell@1.7,-5,0", .5, (x, h) -> { h.give("item:four_houses:wiggenweld_potion*3"); x.say(x.party(), x.flag("warned_flitwick") ? "c7_prepare.chest_flitwick" : "c7_prepare.chest_hagrid"); });
            s.before.add("way", new Acts.Way("boss.voldemort_final", 20))
                .add("choose", new Shelf(3, "way", SPOTS).tint(id -> Subject.byId(id.substring(4)).color).on((x, id) -> { x.flag(id, true); x.say(x.party(), "c7_prepare." + id.substring(4)); }).patience(240))
                .add("bell", new Acts.Thing("bell", "story.bell@0,-5,0", (x, h) -> null).look(1, 0xFFFFD98A, 1.3).patience(60))
                .add("rung", new Say("c7_prepare.rung").first(x -> x.sound("vfx.mood.bell", x.at("story.bell"), 1, 1)));
        });
        Story.script(Stage.C7_GATES, (s, w) -> {
            s.before.set(x -> { x.place("imogen", "story.gate_bridge"); beside(x, "bram", "story.gate_west", 2, 2); beside(x, "lupin", "story.gate_bridge", -3, -3); beside(x, "luna", "story.gate_west", -3, 1); })
                .add("start", new Say("c7_gates.start"));
            gate(s.goal("bridge"), "bridge"); gate(s.goal("west"), "west");
            s.after.add("caspian", new Say(x -> x.flag("caspian_trusted") ? "c7_gates.caspian_gate" : "c7_gates.caspian_bridge").first(x -> beside(x, "caspian", x.flag("caspian_trusted") ? "story.gate_west" : "story.gate_bridge", 0, 2)))
                .add("imogen", new Say("c7_gates.imogen").first(x -> x.hide("imogen")))
                .add("truce", new Say("c7_gates.truce"));
        });
        Story.script(Stage.C7_TRUCE, (s, w) -> s.before
            .set(x -> { x.place("snape", "story.boathouse.bench"); x.pose("snape", 3); })
            .add("way", new Acts.Way("story.boathouse", 7))
            .add("snape", new Talk("snape", "c7_truce.snape"))
            .add("pour", new Acts.Thing("thread", "story.boathouse.basin", "c7_truce.pour").look(.8f, 0xFFDDE8FF, .4))
            .add("nights", new Cut("c7_truce.nights", x -> { Vec3 b = x.at("story.boathouse.basin"); return new double[][]{{b.x, b.y + 4, b.z + 2, 180, 60, 0}, {b.x, b.y + 2, b.z + 1, 180, 65, 200}}; }).first(x -> { for (Hero h : x.party()) x.screen(h, "memory", 200); }))
            .add("shore", new Say("c7_truce.shore"))
            .add("gone", new Say("c7_truce.gone")));
        Story.script(Stage.C7_GOODBYE, (s, w) -> {
            for (String p : List.of("mcgonagall", "bram", "lupin", "luna", "hagrid", "flitwick", "sprout", "hooch", "neville", "caspian")) s.chat(p, "c7_goodbye." + p);
            s.before.set(x -> { x.place("mcgonagall", x.at0("story.goodbye#0"), null); x.place("bram", x.at0("story.goodbye#1"), null); x.place("lupin", x.at0("story.goodbye#2"), null); beside(x, "luna", "story.goodbye#0", 3, 2); beside(x, "caspian", "story.goodbye#1", -3, 1); beside(x, "ottilie", "story.goodbye#3", 1, 1); })
                .add("message", new Say("c7_goodbye.message"))
                .add("door", new Reach("story.goodbye#3", 4))
                .add("ottilie", new Talk("ottilie", (x, h) -> x.party().size() < 2 ? "c7_goodbye.with_you" : x.flag("toad_found") ? "c7_goodbye.toad" : "c7_goodbye.lamp"));
        });
        Story.script(Stage.C7_FOREST, (s, w) -> s.before
            .set(x -> { x.hide("snape"); x.hide("imogen"); })
            .add("way", new Acts.Way("story.stone_walk", 8))
            .add("snitch", new Acts.Thing("hogwarts_saga:sealed_snitch", "story.stone_walk", "c7_forest.snitch").look(.6f, 0xFFFFE8B0, 1.3))
            .add("walk", new Walk().patience(300))
            .set(x -> { x.hide("ghost_dumbledore"); x.hide("ghost_snape"); x.hide("ghost_imogen"); Vec3 k = x.at("story.crane_kneel"); x.place("voldemort", x.ground(k.add(0, 0, -9)), k); x.place("crane", x.ground(k.add(3, 0, -8)), k); })
            .add("clearing", new Reach("story.crane_kneel", 7))
            .add("offer", new Say("c7_forest.offer"))
            .add("picture", new Give().patience(300))
            .add("break", new Cut("c7_forest.breaks", x -> { Vec3 k = x.at("story.crane_kneel"); return new double[][]{{k.x, k.y + 1.6, k.z + 4, 180, 0, 0}, {k.x, k.y + 8, k.z + 2, 180, 75, 120}}; }).first(x -> { x.fx("mirror_crack", x.at("story.crane_kneel").add(0, 1.2, 0), 0xFFFFFFFF, 4); x.sound("vfx.screen.mirror_break", x.at("story.crane_kneel"), 1, 1); x.num("cracks", 7); for (Hero h : x.party()) { x.screen(h, "mirror_break", 60); h.take("hogwarts_saga:mirror_shard", 9); } }))
            .add("kneel", new Cut("c7_forest.kneel", x -> { Vec3 k = x.at("story.crane_kneel"); return new double[][]{{k.x, k.y + .4, k.z, 180, -20, 0}, {k.x, k.y + .4, k.z, 180, -14, 200}}; }).first(x -> { Vec3 k = x.at("story.crane_kneel"); x.place("crane", x.ground(k.add(0, 0, -2)), k); x.pose("crane", 2); }))
            .run(x -> { x.hide("voldemort"); x.hide("crane"); }));
        Story.script(Stage.C7_STATION, (s, w) -> {
            s.chat("friend_thale", "c7_station.thale");
            s.before.run(x -> hopAll(x, "story.kings_cross"))
                .set(x -> { x.place("boy", "story.kings_cross.bench"); x.pose("boy", 1); x.place("friend_thale", "story.kings_cross.far"); x.place("ghost_dumbledore", "story.kings_cross.exit"); })
                .add("fog", new Say("c7_station.fog"))
                .add("boy", new Talk("boy", (x, h) -> x.party().size() < 2 ? "c7_station.boy" : x.party().getFirst().id().equals(h.id()) ? "c7_station.boy_a" : "c7_station.boy_b").all().patience(120))
                .add("frame", new Talk("boy", "c7_station.frame").pick((x, h, i) -> { if (i == 0) x.remember("frame_given"); }))
                .add("answer", new Say(x -> x.flag("frame_given") ? "c7_station.given" : "c7_station.kept"))
                .add("dumbledore", new Talk("ghost_dumbledore", (x, h) -> "c7_station.fear" + Math.clamp(h.stat("fear_answer"), 0, 4)).all().patience(120))
                .run(x -> { x.hide("boy"); x.hide("friend_thale"); x.hide("ghost_dumbledore"); hopAll(x, "boss.voldemort_final"); });
        });
        Story.script(Stage.C7_FINAL, (s, w) -> s.before
            .set(x -> { x.hide("dumbledore"); x.hide("snape"); x.hide("imogen"); beside(x, "ottilie", "story.bell", 3, 0); beside(x, "bram", "story.bell", -3, 0); beside(x, "lupin", "story.bell", -5, 1); beside(x, "mcgonagall", "story.bell", 5, 1); })
            .add("way", new Acts.Way("boss.voldemort_final", 22))
            .add("learns", new Say("c7_final.learns").first(x -> { beside(x, "crane", "boss.voldemort_final", 2, 6); }))
            .run(x -> x.hide("crane"))
            .add("boss", new Boss("voldemort_final", "boss.voldemort_final", 23))
            .add("end", new Say(x -> x.flag("frame_given") ? "c7_final.end_frame" : "c7_final.end"))
            .run(x -> { Vec3 c = x.at("boss.voldemort_final"); beside(x, "crane", "boss.voldemort_final", 2, 6); x.pose("crane", 3); x.sky("dawn"); x.sound("vfx.mood.birds", c, 1, 1); })
            .add("quiet", new Wait(60)));
        Story.script(Stage.C7_DAWN, (s, w) -> {
            s.chat("caspian", w.flag("caspian_trusted") ? "c7_dawn.caspian_trusted" : "c7_dawn.caspian"); s.chat("luna", "c7_dawn.luna"); s.chat("george", "c7_dawn.ottilie_after"); s.chat("rosmerta", "c7_dawn.rosmerta"); s.chat("sprout", "c7_dawn.sprout"); s.chat("hooch", "c7_dawn.hooch"); s.chat("filch", "c7_dawn.filch"); s.chat("pomfrey", "c7_dawn.pomfrey"); s.chat("sinistra", "c7_dawn.sinistra"); s.chat("neville", "c7_dawn.neville"); s.chat("fred", "c7_dawn.fred");
            s.chat("hagrid", w.flag("warned_hagrid") ? "c7_dawn.hagrid_warned" : "c7_dawn.hagrid"); s.chat("flitwick", w.flag("warned_flitwick") ? "c7_dawn.flitwick_warned" : "c7_dawn.flitwick"); s.chat("lupin", w.flag("trusted_lupin") ? "c7_dawn.lupin_trusted" : w.num("side.wolfsbane") >= 2 ? "c7_dawn.lupin_potion" : "c7_dawn.lupin");
            s.before.set(x -> { hall(x); x.hide("imogen"); x.hide("dumbledore"); x.hide("snape"); x.hide("crane"); x.change("memorial", true); })
                .add("way", new Acts.Way("story.ball_floor", 13))
                .add("breakfast", new Say("c7_dawn.breakfast"))
                .add("people", new Meet(5, "ottilie", "bram", "mcgonagall", "lupin", "hagrid", "caspian", "luna", "flitwick").patience(150))
                .add("badge", new Carry("badge", "story.ball_floor#1", "story.memorial").on((x, i) -> x.say(x.party(), "c7_dawn.imogen")))
                .add("stone", new Acts.Thing("memorial", "story.memorial", "c7_dawn.stone").look(.8f, 0xFFFFE8B0, 1.4).pick((x, h, i) -> { if (i == 0) x.remember("crane_named"); else x.flag("crane_blank", true); }))
                .add("named", new Say(x -> x.flag("crane_named") ? "c7_dawn.named" : "c7_dawn.blank"))
                .add("cup", new Say("c7_dawn.cup").first(x -> { x.fx("confetti", x.at("story.hat").add(0, 5, 4), 0xFFFFD98A, 5); x.sound("vfx.mood.crowd", x.at("story.hat"), 1, 1); }))
                .add("spear", new Say("c7_dawn.spear"));
        });
        Story.script(Stage.C8_AFTER, (s, w) -> { });
        Story.LAST = t -> t.run(x -> { x.time(SchoolTime.MORNING); hopAll(x, "story.train_stop"); })
            .set(x -> { String[] all = {"ottilie", "bram", "caspian", "luna", "lupin", "hagrid", "neville", "mcgonagall"}; for (int i = 0; i < all.length; i++) x.place(all[i], x.ground(x.at("story.train_stop").add(-6 + i * 1.7, 0, i % 2 == 0 ? -4 : -5)), x.at("story.train_stop")); beside(x, "firstyear", "story.train_stop", 3, 3); x.pose("firstyear", 5); })
            .add("platform", new Say("last.platform"))
            .add("letter", new Talk("firstyear", "last.letter").pick((x, h, i) -> x.num("last_answer", i + 1)))
            .add("open", new Say(x -> x.num("last_answer") == 1 ? "last.open" : "last.sit"))
            .add("end", new Say("last.end").first(x -> x.card("last", "last_title")))
            .run(World::releaseAll);
    }

    static void hall(World x) {
        String[] who = {"mcgonagall", "ottilie", "bram", "luna", "lupin", "neville", "caspian", "rosmerta", "flitwick", "hagrid", "sprout", "hooch", "fred", "george", "pomfrey", "filch", "sinistra"};
        for (int i = 0; i < who.length; i++) { double a = Math.PI * 2 * i / who.length; x.place(who[i], x.ground(x.at("story.ball_floor").add(Math.cos(a) * 5.5, 0, Math.sin(a) * 9)), x.at("story.ball_floor")); }
    }
    /** Three waves; both gates run side by side, so two players can split. A gate without players is held by the others, one after the other. */
    private static void gate(Track t, String g) {
        String m = "story.gate_" + g; int[] n = {4, 5, 6};
        for (int i = 0; i < 3; i++) {
            int wave = i + 1, count = n[i];
            // the tower rings eight seconds before a wave; with an Expert the pause is longer too
            t.add("ready" + wave, new Acts.Case(x -> new Wait(has(x, Subject.ASTRONOMY) ? 160 * power(x, Subject.ASTRONOMY) : wave == 1 ? 20 : 120).first(y -> { if (has(y, Subject.ASTRONOMY)) y.sound("vfx.mood.bell", y.at(m), 1, 1.5f); })))
                .add("wave" + wave, new Acts.Case(x -> {
                int less = power(x, Subject.HERBOLOGY) + power(x, Subject.TRANSFIGURATION) + (g.equals("west") && x.flag("helped_bram") ? 1 : 0), charms = power(x, Subject.CHARMS), flying = power(x, Subject.FLYING), beast = power(x, Subject.CREATURES);
                Fight f = new Fight(wave == 3 ? "duellist" : "eater", m, Math.max(2, count - less), wave == 1 ? 2 : 3, 16 - 2 * power(x, Subject.DEFENCE) - (charms > 1 ? 2 : 0)).helpers(Math.max(3, 9 - 2 * power(x, Subject.DUELLING)));
                if (charms > 0) f.lit(); if (flying > 0) f.scouts(30 + 20 * flying); if (beast > 0) f.swoop(beast > 1 ? 13 : 25);
                f.works(3 * power(x, Subject.HERBOLOGY), power(x, Subject.TRANSFIGURATION) > 0 ? 3 : 0, g.equals("bridge") ? "neville" : null);
                f.first(y -> {
                    if (g.equals("bridge")) y.say(y.party(), "c7_gates.wave" + wave);
                    if (charms > 0) y.fx("sun", y.at(m).add(0, 3, 0), 0xFFF2C14E, 2);
                    if (wave == 1 && g.equals("bridge")) for (Subject d : Subject.values()) if (has(y, d) && y.has("c7_gates.def_" + d.id())) y.say(y.party(), "c7_gates.def_" + d.id());
                    for (int k = 0; k < power(y, Subject.POTIONS); k++) for (Hero h : y.party()) h.give("item:four_houses:wiggenweld_potion");
                    if (y.num("gate_first") == 0) for (Hero h : y.party()) if (h.pos().distanceTo(y.at(m)) < 30 && y.num("gate_first") == 0) { y.num("gate_first", g.equals("bridge") ? 1 : 2); y.remember("gate_first"); }
                });
                f.named("fight"); return f;
            }));
        }
        t.add("breath", new Wait(20));
    }

    /** The quiet path. Three who are gone walk beside the players, a little ahead. */
    static final class Walk extends Beat {
        private static final String[] WHO = {"ghost_dumbledore", "ghost_snape", "ghost_imogen"}; private int i, said;
        @Override protected void start() { i = 0; said = 0; }
        @Override protected void stop() { for (String p : WHO) w.hide(p); }
        @Override public boolean deadly(Hero h) { return true; }
        @Override protected boolean tick() {
            List<Vec3> l = w.path("story.stone_walk"); Hero h = nearest(l.get(Math.min(i, l.size() - 1)));
            while (i < l.size() && h.pos().distanceTo(l.get(i)) < 5) i++;
            if (age % 10 == 0) for (int k = 0; k < 3; k++) if (i * 3 / Math.max(1, l.size()) >= k) { double a = Math.atan2(h.look().z, h.look().x) + (k == 0 ? 1.1 : k == 1 ? -1.1 : 1.9); Vec3 to = w.ground(h.pos().add(Math.cos(a) * 2.6, 0, Math.sin(a) * 2.6)); if (w.where(WHO[k]) == null) w.place(WHO[k], to, h.pos()); else w.walk(WHO[k], to, 1); }
            int now = i * 3 / Math.max(1, l.size()); if (now >= said && said < 3) { w.say(heroes(), "c7_forest.walk" + (said + 1)); said++; }
            return i >= l.size();
        }
        @Override public List<Todo> todo() { List<Vec3> l = w.path("story.stone_walk"); return List.of(i >= l.size() ? Todo.wait_() : Todo.go(l.get(i))); }
    }
    /** Everybody gives one picture back, alone, without seeing what the other gives. */
    static final class Give extends Beat {
        @Override protected void start() { w.prop(id(), "hogwarts_saga:mirror_shard", w.at("story.crane_kneel").add(0, 1.2, 0), 1, 0xFFFFFFFF, true, "give"); }
        @Override protected void stop() { w.drop(id()); }
        @Override protected boolean tick() { boolean ok = all(h -> h.flag("picture_given")); if (ok) skipped(); return ok; }
        @Override public boolean use(Hero h, String p) { if (!p.equals(id())) return false; if (!h.flag("picture_given")) Services.picture(w, h, 0); return true; }
        @Override protected void skipped() { for (Hero h : heroes()) if (!h.flag("picture_given")) { h.flag("picture_given", true); h.flag("picture_given.c1_mirror", true); } }
        @Override public List<Todo> todo() { return List.of(Todo.of(Todo.Act.USE, w.at("story.crane_kneel").add(0, 1.2, 0), id())); }
        @Override public List<Todo> todoFor(Hero h) { return h.flag("picture_given") ? List.of(Todo.wait_()) : todo(); }
    }
    /** Talk to some of the people in the hall, whichever you like. */
    static final class Meet extends Beat {
        final int need; final String[] who; private final java.util.Set<String> met = new java.util.HashSet<>();
        Meet(int need, String... who) { this.need = need; this.who = who; }
        private String scene(String x) {
            if (x.equals("bram")) return w.num("side.bram_apology") >= 2 ? "c7_dawn.bram_sorry" : w.flag("helped_bram") ? "c7_dawn.bram_helped" : "c7_dawn.bram";
            if (x.equals("ottilie")) return w.flag("toad_found") ? "c7_dawn.ottilie_toad" : "c7_dawn.ottilie";
            if (x.equals("caspian")) return w.flag("caspian_trusted") ? "c7_dawn.caspian_trusted" : "c7_dawn.caspian";
            if (x.equals("mcgonagall")) return w.num("gate_first") == 2 ? "c7_dawn.mcgonagall_west" : "c7_dawn.mcgonagall";
            if (x.equals("hagrid")) return w.flag("warned_hagrid") ? "c7_dawn.hagrid_warned" : "c7_dawn.hagrid";
            if (x.equals("flitwick")) return w.flag("warned_flitwick") ? "c7_dawn.flitwick_warned" : "c7_dawn.flitwick";
            if (x.equals("lupin")) return w.flag("trusted_lupin") ? "c7_dawn.lupin_trusted" : w.num("side.wolfsbane") >= 2 ? "c7_dawn.lupin_potion" : "c7_dawn.lupin";
            return "c7_dawn." + x;
        }
        @Override protected void start() { met.clear(); }
        @Override protected boolean tick() { return met.size() >= need; }
        @Override public boolean talk(Hero h, String x) { if (!List.of(who).contains(x)) return false; w.open(h, x, scene(x), i -> met.add(x)); return true; }
        @Override public List<Todo> todo() { for (String x : who) if (!met.contains(x) && w.where(x) != null) return List.of(Todo.of(Todo.Act.TALK, w.where(x), x).count(met.size(), need)); return List.of(Todo.go(w.at("story.ball_floor"))); }
    }
}
