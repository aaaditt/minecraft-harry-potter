package dev.saga.score;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.random.RandomGenerator;

/**
 * Decides once a second what should sound: which piece, or nothing. Knows nothing of the game, so the test can let it play for days.
 * Rules: a piece is heard to its end when the place allows it; afterwards it is quiet for a while; the same piece never comes twice running if there is another;
 * walking through a door does not change the music, staying does; danger and flying come at once and go soon after.
 */
public final class Conductor {
    /** other: a fight, a dance or a record already plays. calm: how long the silences are, 1 = normal. */
    public record Scene(boolean menu, boolean here, String place, boolean night, String mood, String stage, boolean danger, boolean flying, boolean other, double calm) {}
    private static final Set<String> QUIET_MOOD = Set.of("truce", "white"), QUIET_STAGE = Set.of("c7_goodbye", "c7_forest"), URGENT = Set.of("danger", "flying", "quidditch");
    private static final int AWAY = 12, ROUNDS = 3, REST = 90;

    private final RandomGenerator rnd; private final Map<String, Integer> heard = new HashMap<>(), resting = new HashMap<>();
    private String now; private int clock, since, away, pause = 4, fade = 20; private boolean arrived;
    public Conductor(RandomGenerator r) { rnd = r; }

    /** What fits here. Empty: silence is right. */
    public static List<String> pieces(Scene s, boolean arrived) {
        if (s.menu) return List.of("title");
        if (!s.here || s.other || QUIET_MOOD.contains(s.mood) || QUIET_STAGE.contains(s.stage) || s.place.equals("white")) return List.of();
        if (s.danger) return List.of("danger");
        if (s.flying) return List.of(s.place.equals("pitch") ? "quidditch" : "flying");
        if (s.stage.equals("c7_dawn") || s.stage.equals("c2_waking") || s.stage.equals("c3_truth")) return List.of("hope");
        if (s.stage.equals("c4_return") || s.stage.equals("c5_tower")) return s.place.equals("chamber") ? List.of("chamber") : List.of("sorrow");
        boolean dark = switch (s.mood) { case "battle", "dark_mark", "grave", "rust" -> true; default -> false; };
        if (!arrived && !dark && switch (s.place) { case "castle", "hall", "stairs", "lake", "grounds" -> true; default -> false; }) return List.of("title");
        List<String> l = new ArrayList<>(switch (s.place) {
            case "chamber" -> List.of("chamber"); case "dungeon" -> List.of("dungeon"); case "common" -> List.of("common_room", "study"); case "hall" -> s.night ? List.of("great_hall", "castle_night") : List.of("great_hall", "castle_day");
            case "library" -> List.of("study", s.night ? "castle_night" : "common_room"); case "class" -> List.of("study", s.night ? "castle_night" : "castle_day"); case "stairs" -> List.of("staircases", s.night ? "castle_night" : "castle_day");
            case "greenhouse" -> List.of("study", "grounds"); case "castle" -> s.night ? List.of("castle_night", "staircases") : List.of("castle_day", "staircases", "study");
            case "village", "diagon" -> List.of("hogsmeade"); case "station" -> List.of("hogsmeade", "hope"); case "forest" -> List.of("forest"); case "graveyard", "shack" -> List.of("sorrow", "dungeon");
            default -> s.night ? List.of("castle_night", "grounds") : List.of("grounds", "hope");
        });
        if (dark) { l.removeAll(List.of("great_hall", "hogsmeade", "castle_day", "hope", "study", "staircases")); if (!l.contains("sorrow")) l.add("sorrow"); if (l.size() < 2) l.add(s.mood.equals("battle") || s.mood.equals("dark_mark") ? "dungeon" : "castle_night"); }
        return l;
    }
    /** The piece that should be playing now, or null. */
    public String now() { return now; }
    /** How long the last change should take, in ticks. */
    public int fade() { return fade; }
    /** The game could not play it or stopped it by itself. */
    public void lost() { now = null; pause = Math.max(pause, 6); }
    /** Another world, another evening. */
    public void leave() { now = null; fade = 30; pause = 5; away = 0; arrived = false; }

    public void second(Scene s) {
        clock++; List<String> fit = pieces(s, arrived || "title".equals(now) && since >= 0 && s.here);
        if (now != null) {
            ScoreSounds.Tune t = ScoreSounds.MUSIC.get(now); since++; boolean urgent = URGENT.contains(now), keep = fit.contains(now) || now.equals("title") && s.here && !s.danger && !s.flying && !fit.isEmpty();
            if (s.other || fit.isEmpty() && s.here) { stop(s.other ? 30 : 70, 20); return; }
            if (keep) away = 0; else away++;
            boolean hurry = !fit.isEmpty() && URGENT.contains(fit.getFirst());
            if (away > (hurry ? 1 : urgent ? 5 : AWAY)) { if (!t.loop() && t.seconds() - since < 20 && !hurry) return; stop(hurry ? 30 : urgent ? 80 : 110, hurry ? 0 : urgent ? 25 + rnd.nextInt(30) : 4 + rnd.nextInt(5)); return; }
            if (t.loop() ? since >= t.seconds() * ROUNDS : since >= t.seconds()) { if (t.loop()) resting.put(now, clock + REST); stop(t.loop() ? 140 : 20, silence(s)); }
            return;
        }
        if (pause > 0) pause--; if (s.other) pause = Math.max(pause, 20); if (fit.isEmpty()) return;
        boolean hurry = URGENT.contains(fit.getFirst()); if (hurry) { if (clock < resting.getOrDefault(fit.getFirst(), 0)) return; } else if (pause > 0) return;
        String next = null; int best = Integer.MAX_VALUE;
        for (String p : fit) { int h = heard.getOrDefault(p, -1000 - rnd.nextInt(1000)); if (h < best) { best = h; next = p; } }
        now = next; heard.put(now, clock); since = 0; away = 0; fade = hurry ? 15 : 50; if (now.equals("title") && s.here) arrived = true;
    }
    private void stop(int ticks, int quiet) { heard.put(now, clock); now = null; fade = ticks; pause = quiet; away = 0; }
    /** One to three minutes without music; the menu waits only a breath. */
    private int silence(Scene s) { return s.menu ? 8 : (int) ((60 + rnd.nextInt(110)) * s.calm); }
}
