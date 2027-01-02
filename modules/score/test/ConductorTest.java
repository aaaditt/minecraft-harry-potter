import dev.saga.core.api.Anchors;
import dev.saga.score.Conductor;
import dev.saga.score.Conductor.Scene;
import dev.saga.score.Place;
import dev.saga.score.ScoreSounds;
import java.util.*;

/** The conductor plays for days without a game: silences, repeats, doors, danger, fights, quiet scenes, and every piece has its place. */
public final class ConductorTest {
    static int faults; static void check(boolean ok, String what) { if (!ok) { faults++; System.out.println("FAIL " + what); } }
    static Scene at(String place, boolean night, String mood, String stage, boolean danger, boolean fly, boolean other) { return new Scene(false, true, place, night, mood, stage, danger, fly, other, 1); }
    static Scene in(String place, boolean night) { return at(place, night, "clear", "c8_after", false, false, false); }
    public static void main(String[] a) {
        String[] places = {"castle", "stairs", "class", "library", "common", "hall", "dungeon", "chamber", "greenhouse", "village", "diagon", "station", "forest", "graveyard", "shack", "pitch", "lake", "grounds"};
        Set<String> used = new HashSet<>(); String[] moods = {"clear", "lamplight", "storm", "damp", "festival", "cold", "grave", "decree", "dark_mark", "rust", "battle", "truce", "white", "dawn"};
        for (String p : places) for (boolean n : new boolean[]{true, false}) for (String m : moods) for (boolean f : new boolean[]{true, false}) for (boolean d : new boolean[]{true, false}) { var l = Conductor.pieces(at(p, n, m, "c8_after", d, f, false), true); used.addAll(l); for (String x : l) check(ScoreSounds.MUSIC.containsKey(x), "unknown piece " + x); boolean quiet = m.equals("truce") || m.equals("white"); check(l.isEmpty() == quiet, p + " " + m + " " + l); check(new HashSet<>(l).size() == l.size(), "double in " + l); }
        used.addAll(Conductor.pieces(new Scene(true, false, "", false, "", "", false, false, false, 1), false)); check(used.equals(ScoreSounds.MUSIC.keySet()), "never used: " + ScoreSounds.MUSIC.keySet().stream().filter(x -> !used.contains(x)).toList());
        for (String s : new String[]{"c7_goodbye", "c7_forest"}) check(Conductor.pieces(at("hall", true, "battle", s, true, true, false), true).isEmpty(), s + " stays quiet");
        // six hours in every place
        for (String p : places) { Conductor c = new Conductor(new Random(5)); int on = 0, run = 0, long1 = 0, shortest = 99999; String last = null, was = null; boolean two = Conductor.pieces(in(p, false), true).size() > 1; Map<String, Integer> n = new TreeMap<>();
            for (int t = 0; t < 21600; t++) { c.second(in(p, false)); String x = c.now(); if (x != null) { on++; if (was == null) { check(!two || !x.equals(last), p + ": " + x + " twice running"); if (last != null) shortest = Math.min(shortest, run); last = x; n.merge(x, 1, Integer::sum); } run = 0; } else { run++; long1 = Math.max(long1, run); } was = x; }
            double k = on / 21600.0; System.out.printf(Locale.ROOT, "%-11s music %2.0f%%, silences %d to %d s, %s%n", p, k * 100, shortest, long1, n); check(k > .3 && k < .75, p + " plays " + k); check(shortest >= 20 && long1 < 260, p + " silences"); }
        // through the door and back: nothing changes; staying changes it
        Conductor c = new Conductor(new Random(1)); for (int i = 0; i < 20; i++) c.second(in("castle", false)); String first = c.now(); check("title".equals(first), "arrival opens with " + first); for (int i = 0; i < 110; i++) c.second(in("castle", false)); check(c.now() == null, "arrival ends"); for (int i = 0; i < 180 && c.now() == null; i++) c.second(in("castle", false)); first = c.now(); check(first != null && !first.equals("title"), "then " + first);
        for (int i = 0; i < 9; i++) c.second(in("dungeon", false)); check(first.equals(c.now()), "nine seconds in the dungeon must not change the music"); for (int i = 0; i < 5; i++) c.second(in("castle", false)); for (int i = 0; i < 40; i++) c.second(in("dungeon", false)); check("dungeon".equals(c.now()), "forty seconds do: " + c.now());
        // danger comes at once, goes soon, and is followed by quiet
        int t = 0; while (!"danger".equals(c.now()) && t < 20) { c.second(at("dungeon", false, "clear", "c8_after", true, false, false)); t++; } check(t <= 3, "danger after " + t + " s"); t = 0; while (c.now() != null && t < 30) { c.second(in("dungeon", false)); t++; } check(t <= 8, "danger lasts " + t); for (int i = 0; i < 20; i++) { c.second(in("dungeon", false)); check(c.now() == null, "a breath after danger"); }
        // somebody else's music
        for (int i = 0; i < 200 && c.now() == null; i++) c.second(in("dungeon", false)); c.second(at("dungeon", false, "clear", "c8_after", false, false, true)); check(c.now() == null, "steps back for a fight"); for (int i = 0; i < 300; i++) { c.second(at("dungeon", false, "clear", "c8_after", true, true, true)); check(c.now() == null, "stays back"); } for (int i = 0; i < 15; i++) { c.second(in("dungeon", false)); check(c.now() == null, "and waits a little"); }
        // a storm of changes never ends in a crash or in two starts a second
        Random r = new Random(9); Conductor w = new Conductor(r); String old = null; int starts = 0; for (int i = 0; i < 400000; i++) { w.second(new Scene(r.nextInt(50) == 0, r.nextInt(30) != 0, places[r.nextInt(places.length)], r.nextBoolean(), moods[r.nextInt(moods.length)], "c1_wand", r.nextInt(9) == 0, r.nextInt(9) == 0, r.nextInt(20) == 0, r.nextDouble())); if (r.nextInt(5000) == 0) w.leave(); if (r.nextInt(900) == 0) w.lost(); if (w.now() != null && !w.now().equals(old)) starts++; old = w.now(); } System.out.println("storm: " + starts + " starts");
        // places
        Map<Anchors, String> want = new EnumMap<>(Anchors.class); for (Anchors x : Anchors.values()) want.put(x, switch (x.name()) { case "GREAT_HALL" -> "hall"; case "CHARMS", "TRANSFIGURATION", "DADA", "HOSPITAL", "HEADMASTER" -> "class"; case "GREENHOUSE" -> "greenhouse"; case "POTIONS" -> "dungeon"; case "LIBRARY" -> "library"; case "GRYFFINDOR", "RAVENCLAW", "SLYTHERIN", "HUFFLEPUFF", "KITCHENS" -> "common"; case "CHAMBER" -> "chamber"; case "DIAGON" -> "diagon"; case "QUIDDITCH" -> "pitch"; case "HOGSMEADE", "SHOP" -> "village"; case "STATION" -> "station"; case "SHACK" -> "shack"; case "GRAVEYARD" -> "graveyard"; case "LAKE" -> "lake"; case "FOREST" -> "forest"; case "ARRIVAL", "COURTYARD", "REQUIREMENT", "ASTRONOMY", "OWLERY" -> "castle"; default -> "grounds"; });
        for (Anchors x : Anchors.values()) { boolean out = switch (x.name()) { case "ARRIVAL", "COURTYARD", "HOGSMEADE", "STATION", "QUIDDITCH", "LAKE", "FOREST", "DRAGON", "GRAVEYARD", "WILLOW" -> true; default -> false; }; String biome = switch (x.name()) { case "FOREST" -> "forest_edge"; case "HOGSMEADE", "SHOP" -> "village"; default -> "grounds"; }, got = Place.of(x.x + .5, x.y, x.z + .5, biome, !out); check(got.equals(want.get(x)), x + " is " + got + ", not " + want.get(x)); }
        System.out.println(faults == 0 ? "ALL PASS" : faults + " FAULTS"); System.exit(faults == 0 ? 0 : 1);
    }
}
