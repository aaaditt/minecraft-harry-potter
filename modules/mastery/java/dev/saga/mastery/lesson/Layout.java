package dev.saga.mastery.lesson;

import java.util.ArrayList;
import java.util.List;

/** Stand-in points for a marker the map does not have (yet), so that every lesson can always be played: round the given place, north ahead. */
public final class Layout {
    private Layout() {}
    public static List<V> points(String marker, V c) {
        return switch (marker) {
            case "lesson.charms.board" -> List.of(c.add(0, 2, -7));
            case "lesson.potions.cauldrons" -> row(c, 4, 3, 0, 0);
            case "lesson.potions.shelves" -> row(c, 6, 2, 0, -7);
            case "lesson.herbology.pods" -> zig(c, 8, 2.6, 3.2);
            case "lesson.duelling.strip", "lesson.duelling.strip2" -> List.of(c.add(0, 0, 7), c.add(0, 0, -7));
            case "path.flying.rings" -> ring(c, 14, 36, 11, 4);
            case "path.flying.circuit" -> ring(c, 14, 100, 34, 10);
            case "exam.sky_gates" -> { List<V> l = new ArrayList<>(); for (int i = 0; i < 10; i++) l.add(c.add(Math.sin(i * 0.8) * 9, 24 + Math.sin(i * 1.3) * 5, -16 * (i + 1))); yield l; }
            case "exam.late_corridor" -> zig(c, 6, 9, 1);
            case "exam.night_patrol" -> zig(c, 6, 12, 2);
            case "exam.gallery" -> zig(c, 5, 4, 0.2);
            case "exam.tracks" -> zig(c, 10, 8, 3);
            case "story.forest_tracks" -> zig(c, 8, 12, 4);
            case "exam.forest_gathering" -> ring(c, 8, 9, 0, 0);
            case "exam.circle" -> List.of(c.add(30, 0, -60));
            case "story.willow_knot" -> List.of(c.add(-12, 1, -17));
            default -> List.of(c);
        };
    }
    private static List<V> row(V c, int n, double gap, double x, double z) { List<V> l = new ArrayList<>(); for (int i = 0; i < n; i++) l.add(c.add(x + (i - (n - 1) / 2.0) * gap, 0, z)); return l; }
    private static List<V> zig(V c, int n, double step, double wide) { List<V> l = new ArrayList<>(); for (int i = 0; i < n; i++) l.add(c.add(i % 2 == 0 ? -wide : wide, 0, -step * (i + 1))); return l; }
    private static List<V> ring(V c, int n, double r, double up, double wave) { List<V> l = new ArrayList<>(); for (int i = 0; i < n; i++) { double k = Math.PI * 2 * i / n; l.add(c.add(Math.sin(k) * r, up + Math.sin(k * 3) * wave, -Math.cos(k) * r)); } return l; }
}
