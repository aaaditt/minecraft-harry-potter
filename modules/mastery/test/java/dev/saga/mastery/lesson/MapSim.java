package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.DataInputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.TreeMap;
import java.util.zip.GZIPInputStream;

/** The bots again, but at the real markers among the real blocks (test/mapdump.py): things in walls, targets behind walls, players in walls or over a drop. args: lessons, map file, [lesson id]. */
public final class MapSim {
    static int x0, y0, z0, nx, ny, nz; static byte[] cells; static final Map<String, List<V>> marks = new TreeMap<>(); static int problems;
    static int cell(int x, int y, int z) { x -= x0; y -= y0; z -= z0; return x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz ? 0 : cells[y * nx * nz + z * nx + x]; }
    static boolean solid(V p) {
        int x = (int) Math.floor(p.x()), y = (int) Math.floor(p.y()), z = (int) Math.floor(p.z()); double h = p.y() - y;
        return switch (cell(x, y, z)) { case 1 -> h < .5; case 2, 3 -> true; case 5 -> h >= .5; default -> cell(x, y - 1, z) == 3 && h < .5; };
    }
    static V blocked(V a, V b) { double d = a.dist(b); for (double k = .3; k < d - .45; k += .1) { V q = a.lerp(b, k / d); if (solid(q)) return q; } return null; }
    /** Can be stood on, within one block of this height. */
    static boolean footing(V p) { for (double k = -1; k <= 1.05; k += .5) if (solid(p.add(0, -k - .1, 0))) return true; return cell((int) Math.floor(p.x()), (int) Math.floor(p.y() - .5), (int) Math.floor(p.z())) == 4; }
    static List<V> marker(String m) { return marks.get(m); }

    static final class Count { int n, bad; V where; void add(boolean b, V at) { n++; if (b) { bad++; if (where == null) where = at; } } }
    static final class World extends LessonSim.FArena {
        final Map<String, Count> in = new TreeMap<>(), sight = new TreeMap<>(); final V floor, shift; List<LessonSim.FPupil> ps = List.of();
        World(long seed, V floor, V shift) { super(seed, floor); this.floor = floor; this.shift = shift; }
        @Override public Prop spawn(String k, V at) { LessonSim.FProp p = (LessonSim.FProp) super.spawn(k, at); p.kind = k; return p; }
        /** Looked at one tick after the spawn, so that the game has set its place. */
        void look() {
            for (LessonSim.FProp p : props) if (!p.gone && !p.seen && p.kind != null) { p.seen = true; boolean stands = p.kind.startsWith("actor") || p.kind.startsWith("target") || p.kind.startsWith("mob"); V mid = p.at.add(0, stands ? .8 : .15, 0);
                in.computeIfAbsent(p.kind, x -> new Count()).add(solid(mid), p.at); double best = 1e9; V wall = null; for (LessonSim.FPupil q : ps) { V b = blocked(q.eye(), mid); double d = q.eye().dist(mid); if (d < 14 && d < best) { best = d; wall = b; } } if (best < 14 && !solid(mid)) sight.computeIfAbsent(p.kind, x -> new Count()).add(wall != null, wall); }
        }
        @Override public V ground(V at) { for (int d : new int[]{0, 1, -1, 2, -2, 3, -3}) { V q = new V(at.x(), Math.floor(at.y() + .01) + d, at.z()); if (solid(q.add(0, .1, 0)) && !solid(q.add(0, .6, 0))) return q.add(0, .5, 0); if (!solid(q.add(0, .1, 0)) && solid(q.add(0, -.1, 0))) return q; } return at; }
        @Override public boolean sees(V x, V y) { double d = x.dist(y); for (double k = 0; k < d; k += .1) if (solid(x.lerp(y, k / d))) return false; return true; }
        @Override public List<V> path(String m) { List<V> l = marker(m); if (l == null) { System.out.println("  no marker " + m); return super.path(m); } return m.equals("lesson.charms.board") ? l.stream().map(v -> v.add(shift)).toList() : l; }
    }
    static V square(V d) { return Math.abs(d.x()) > Math.abs(d.z()) ? new V(Math.signum(d.x()), 0, 0) : new V(0, 0, d.z() == 0 ? -1 : Math.signum(d.z())); }
    /** The same choice as Sessions.room. */
    static V[] room(Def d, boolean hidden) {
        String r = d.room; if (r.equals("duelling") || hidden) r = hidden ? "lesson.duelling.strip2" : "lesson.duelling.strip"; List<V> l = marker(r);
        if (r.startsWith("lesson.duelling")) return new V[]{l.get(0).lerp(l.get(1), .5), square(l.get(1).sub(l.get(0)))};
        V o = l.get(0); V to = d.face.isEmpty() ? null : d.face.equals("south") ? o.add(0, 0, 5) : marker(d.face).get(d.face.endsWith(".pods") ? marker(d.face).size() - 1 : 0); return new V[]{o, to == null || to.flatDist(o) < .5 ? new V(0, 0, -1) : square(to.sub(o))};
    }
    static String at(V v) { return v == null ? "" : String.format(java.util.Locale.ROOT, " e.g. %.1f %.1f %.1f", v.x(), v.y(), v.z()); }
    static void run(Def d, boolean hidden, int lane) {
        V[] r = room(d, hidden); Map<String, Count> in = new TreeMap<>(), sight = new TreeMap<>(); Count body = new Count(), drop = new Count(), out = new Count(); int passed = 0; final int N = 4; double secs = 0;
        for (int i = 0; i < N; i++) {
            V shift = lane == 0 ? V.ZERO : r[1].right().mul(5), floor = r[0].add(shift); World a = new World(i + 1, floor, shift); Random rng = new Random(i * 31 + 7); List<LessonSim.FPupil> ps = new ArrayList<>();
            for (int k = 0; k < (lane == 0 ? 1 + i % 2 : 1); k++) { LessonSim.FPupil p = new LessonSim.FPupil("p" + k, floor.add(r[1].right().mul(k))); p.rng = rng; ps.add(p); }
            a.ps = ps; Machine m = new Machine(d, a, new ArrayList<Pupil>(ps), floor, r[1], -1, 0); m.lane = lane; for (var p : ps) p.m = m;
            int t = 0; for (; t < 20 * 60 * 9 && !m.over(); t++) {
                m.tick(); a.look(); for (var p : ps) { V was = p.pos; LessonSim.play(m, p, t); out.add(p.pos.flatDist(floor) > d.radius + 6, p.pos);
                    if (!p.mounted && was.dist(p.pos) > .01 && p.landed) { body.add(solid(p.pos.add(0, 1.1, 0)) || solid(p.pos.add(0, 1.6, 0)), p.pos); drop.add(!footing(p.pos), p.pos); } } }
            if (m.phase() == Machine.Phase.PASSED) passed++; secs += t / 20.0; m.stop();
            a.in.forEach((k, c) -> merge(in, k, c)); a.sight.forEach((k, c) -> merge(sight, k, c));
        }
        StringBuilder s = new StringBuilder(); if (passed < N) s.append("\n    passed ").append(passed).append('/').append(N);
        in.forEach((k, c) -> { if (c.bad > 0) s.append("\n    in a block: ").append(k).append(' ').append(c.bad).append('/').append(c.n).append(at(c.where)); });
        sight.forEach((k, c) -> { if (c.bad * 5 > c.n) s.append("\n    behind a block: ").append(k).append(' ').append(c.bad).append('/').append(c.n).append(at(c.where)); });
        if (body.bad * 50 > body.n) s.append("\n    player in a block ").append(body.bad).append('/').append(body.n).append(at(body.where)); if (drop.bad * 50 > drop.n) s.append("\n    player over a drop ").append(drop.bad).append('/').append(drop.n).append(at(drop.where)); if (out.bad > 0) s.append("\n    outside the lesson").append(at(out.where));
        if (!s.isEmpty()) problems++; System.out.printf("%-24s %s%s %4.0f s%s%n", d.id, hidden ? "hidden room" : "", lane == 1 ? "lane 2" : "", secs / N, s.isEmpty() ? " good" : s);
    }
    static void merge(Map<String, Count> to, String k, Count c) { Count o = to.computeIfAbsent(k, x -> new Count()); o.n += c.n; o.bad += c.bad; if (o.where == null) o.where = c.where; }
    public static void main(String[] args) throws Exception {
        try (DataInputStream f = new DataInputStream(new GZIPInputStream(Files.newInputStream(Path.of(args[1])), 1 << 16))) {
            x0 = f.readInt(); y0 = f.readInt(); z0 = f.readInt(); nx = f.readInt(); ny = f.readInt(); nz = f.readInt(); byte[] j = f.readNBytes(f.readInt()); cells = f.readNBytes(nx * ny * nz); JsonObject o = JsonParser.parseString(new String(j, StandardCharsets.UTF_8)).getAsJsonObject();
            for (var e : o.entrySet()) { List<V> l = new ArrayList<>(); var q = e.getValue().getAsJsonArray(); if (q.get(0).isJsonArray()) q.forEach(x -> { var w = x.getAsJsonArray(); l.add(new V(w.get(0).getAsInt() + .5, w.get(1).getAsInt(), w.get(2).getAsInt() + .5)); }); else l.add(new V(q.get(0).getAsInt() + .5, q.get(1).getAsInt(), q.get(2).getAsInt() + .5)); marks.put(e.getKey(), l); }
        }
        List<Path> files; try (var s = Files.list(Path.of(args[0]))) { files = s.sorted().toList(); }
        for (Path p : files) { Def d = new Def(p.getFileName().toString().replace(".json", ""), JsonParser.parseString(Files.readString(p)).getAsJsonObject()); if (args.length > 2 && !d.id.matches(args[2])) continue;
            run(d, false, 0); if (d.lanes > 1) run(d, false, 1); if (d.room.equals("duelling") || d.room.equals("lesson.defence.floor")) run(d, true, 0); }
        System.out.println(problems + " places to look at");
    }
}
