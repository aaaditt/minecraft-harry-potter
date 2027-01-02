package dev.saga.score;

import dev.saga.core.api.Anchors;

/** Which part of the map somebody is in, as far as music and background sound care. Plain numbers in, a word out. */
public final class Place {
    private Place() {}
    public static final int TOWER = 104;
    private static boolean box(double x, double y, double z, double x0, double x1, double y0, double y1, double z0, double z1) { return x >= x0 && x <= x1 && y >= y0 && y <= y1 && z >= z0 && z <= z1; }
    private static boolean by(Anchors a, double x, double y, double z, double r, double up) { return Math.abs(x - a.x) <= r && Math.abs(z - a.z) <= r && y >= a.y - 3 && y <= a.y + up; }
    private static double flat(Anchors a, double x, double z) { return Math.hypot(x - a.x, z - a.z); }
    /** biome: its path, or "". roof: something is overhead. */
    public static String of(double x, double y, double z, String biome, boolean roof) {
        if (biome.equals("white")) return "white";
        if (y < 30 && z > 180 && z < 360) return box(x, y, z, -50, 50, 0, 30, 190, 245) ? "diagon" : "station";
        if (y < 58 && Math.abs(x) < 60 && z > -75 && z < 40) return "chamber";
        if (Math.hypot(x, z) < 130) {
            if (by(Anchors.GRYFFINDOR, x, y, z, 14, 20) || by(Anchors.RAVENCLAW, x, y, z, 14, 20) || by(Anchors.SLYTHERIN, x, y, z, 14, 9) || by(Anchors.HUFFLEPUFF, x, y, z, 14, 8) || by(Anchors.KITCHENS, x, y, z, 12, 8)) return "common";
            if (box(x, y, z, 27, 53, 79, 116, -31, 7)) return "hall";
            if (y < 78) return roof ? "dungeon" : "castle";
            if (by(Anchors.LIBRARY, x, y, z, 14, 9)) return "library";
            if (roof) for (Anchors a : new Anchors[]{Anchors.CHARMS, Anchors.TRANSFIGURATION, Anchors.DADA, Anchors.HEADMASTER, Anchors.HOSPITAL}) if (by(a, x, y, z, 10, 8)) return "class";
            if (by(Anchors.GREENHOUSE, x, y, z, 15, 8)) return "greenhouse";
            if (roof && box(x, y, z, -42, -8, 79, 128, -32, 6)) return "stairs";
            return "castle";
        }
        if (flat(Anchors.QUIDDITCH, x, z) < 64) return "pitch";
        if (by(Anchors.SHACK, x, y, z, 15, 18)) return "shack";
        if (biome.equals("graveyard") || flat(Anchors.GRAVEYARD, x, z) < 32) return "graveyard";
        if (biome.startsWith("forest")) return "forest";
        if (biome.equals("village") || flat(Anchors.HOGSMEADE, x, z) < 70) return "village";
        if (flat(Anchors.STATION, x, z) < 28) return "station";
        if (flat(Anchors.LAKE, x, z) < 80) return "lake";
        return "grounds";
    }
}
