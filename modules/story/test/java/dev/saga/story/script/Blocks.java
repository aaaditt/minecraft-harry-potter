package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

import java.io.DataInputStream;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** The blocks of the built map (a file made by modules/mastery/test/mapdump.py), so that the bots notice people and things inside walls or over a drop. Without the file nothing is checked. */
final class Blocks {
    static int x0, y0, z0, nx, ny, nz; static byte[] cells; static final Map<String, String> found = new TreeMap<>(); static int looked;
    static void load(String file) throws Exception {
        if (file == null || !Files.exists(Path.of(file))) { System.out.println("no map file: places are not checked"); return; }
        try (DataInputStream in = new DataInputStream(new GZIPInputStream(Files.newInputStream(Path.of(file))))) { x0 = in.readInt(); y0 = in.readInt(); z0 = in.readInt(); nx = in.readInt(); ny = in.readInt(); nz = in.readInt(); in.readFully(new byte[in.readInt()]); cells = in.readNBytes(nx * ny * nz); }
    }
    /** 0 free, 1 lower half, 2 full, 3 fence, 4 water, 5 upper half. */
    static int cell(int x, int y, int z) { x -= x0; y -= y0; z -= z0; return x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz ? 0 : cells[y * nx * nz + z * nx + x]; }
    static int fl(double d) { return (int) Math.floor(d); }
    static boolean stands(int x, int y, int z) { int in = cell(x, y, z), up = cell(x, y + 1, z), under = cell(x, y - 1, z); return in <= 1 && (up == 0 || up == 4) && (in == 1 || under == 1 || under == 2 || under == 5); }
    /** The same search as Stagehand.ground. */
    static Vec3 ground(Vec3 v) {
        if (cells == null) return v; int bx = fl(v.x), by = fl(v.y + .01), bz = fl(v.z);
        for (int r = 0; r <= 3; r++) for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) { if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue;
            for (int d = 0; d <= 5; d++) for (int s = 1; s >= -1; s -= 2) { if (d == 0 && s < 0) continue; int y = by + d * s; if (stands(bx + dx, y, bz + dz)) { double top = y + (cell(bx + dx, y, bz + dz) == 1 ? .5 : 0); return r == 0 ? new Vec3(v.x, top, v.z) : new Vec3(bx + dx + .5, top, bz + dz + .5); } } }
        return v;
    }
    static void check(String what, Vec3 at) { if (cells == null) return; looked++; int c = cell(fl(at.x), fl(at.y), fl(at.z)); double h = at.y - Math.floor(at.y); if (c == 2 || c == 3 || c == 1 && h < .5 || c == 5 && h >= .5) note(what + ": in a block", at); }
    static void floor(String what, Vec3 at) { if (cells == null) return; looked++; for (double k = 0; k < 1.6; k += .5) if (cell(fl(at.x), fl(at.y - .1 - k), fl(at.z)) != 0) return; note(what + ": nothing below", at); }
    static void note(String what, Vec3 at) { found.putIfAbsent(what, String.format(Locale.ROOT, "%.1f %.1f %.1f", at.x, at.y, at.z)); }
    static void report() { if (cells == null) return; System.out.println(looked + " places looked at in the built map, " + found.size() + " to look at"); found.forEach((k, v) -> System.out.println("  PLACE " + k + " at " + v)); }
}
