import dev.saga.vfx.engine.*;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;

/**
 * Voldemort's aura without the game. `check`: motes and quads stay in their limits. Otherwise one scene per line of the file in a[0]:
 *   out level ticks camx camy camz yaw pitch height burst burstAge walk pt | x y z of eyes ...      (level 0: no aura; walk: blocks a tick towards +z for the last 20 ticks; burst "-": none; "figure": the omen)
 * and writes the quads the game would draw, sorted as the game sorts them: per quad layer, then 4 x (x y z u v r g b a), relative to the camera. gen/voldemort_preview.py of bosses paints them.
 */
public class DreadScene {
    record Stand(double[] z, double h) implements Body { public boolean alive() { return true; } public V3 at(float pt) { return new V3(0, 0, z[0] + (z[1] - z[0]) * pt); } public double width() { return .8; } public double height() { return h; } public V3 look(float pt) { return new V3(0, 0, 1); } }
    static Field field(List<V3> people) { Field f = new Field(); f.rnd.setSeed(11); f.env = new Field.Env() { public double floor(double x, double y, double z) { return 0; } public float light(double x, double y, double z) { return 1; } @Override public List<V3> people(V3 at, double r) { return people.stream().filter(e -> e.sub(at).len() < r).sorted(Comparator.comparingDouble(e -> e.sub(at).len())).limit(8).toList(); } }; return f; }
    static Painter camera(double x, double y, double z, double yaw, double pitch) { Painter p = new Painter(); double a = Math.toRadians(yaw), b = Math.toRadians(pitch); V3 f = new V3(-Math.sin(a) * Math.cos(b), -Math.sin(b), Math.cos(a) * Math.cos(b)), r = f.side(), u = r.cross(f); p.begin(x, y, z); p.axes((float) r.x(), (float) r.y(), (float) r.z(), (float) u.x(), (float) u.y(), (float) u.z(), (float) f.x(), (float) f.y(), (float) f.z()); return p; }
    public static void main(String[] a) throws Exception { if (a[0].equals("check")) { check(); return; } for (String l : Files.readAllLines(Path.of(a[0]))) if (!l.isBlank()) scene(l); }
    static void scene(String line) throws Exception {
        String[] half = line.split("\\|"), s = half[0].trim().split("\\s+"); double[] e = half.length < 2 || half[1].isBlank() ? new double[0] : Arrays.stream(half[1].trim().split("\\s+")).mapToDouble(Double::parseDouble).toArray(); List<V3> people = new ArrayList<>(); for (int i = 0; i + 2 < e.length; i += 3) people.add(new V3(e[i], e[i + 1], e[i + 2]));
        int level = Integer.parseInt(s[1]), ticks = Integer.parseInt(s[2]), age = Integer.parseInt(s[10]); double walk = Double.parseDouble(s[11]), h = Double.parseDouble(s[8]); float pt = Float.parseFloat(s[12]); Field f = field(people); Stand b = new Stand(new double[]{-walk * 20, -walk * 20}, h); Dread d = level > 0 ? new Dread(level) : null;
        for (int t = 0; t < ticks; t++) { b.z[0] = b.z[1]; if (t >= ticks - 20) b.z[1] += walk; if (!s[9].equals("-") && !s[9].equals("figure") && t == ticks - age) Bursts.spawn(f, s[9], b.at(1).add(0, 1.2, 0), 0xFF040406, 1); if (d != null) d.tick(f, b, 1); f.tick(); }
        Painter p = camera(Double.parseDouble(s[3]), Double.parseDouble(s[4]), Double.parseDouble(s[5]), Double.parseDouble(s[6]), Double.parseDouble(s[7])); f.draw(p, pt); if (d != null) d.draw(p, b, pt, 1); if (s[9].equals("figure")) Dread.figure(p, new V3(0, 0, 0), 1, 20);
        ByteBuffer o = ByteBuffer.allocate((p.quads[0] + p.quads[1]) * 148).order(ByteOrder.LITTLE_ENDIAN);
        for (int layer : new int[]{Painter.SOFT, Painter.GLOW}) { int n = p.quads[layer]; float[] v = p.v[layer]; Integer[] order = new Integer[n]; double[] far = new double[n]; for (int i = 0; i < n; i++) { order[i] = i; double x = 0, y = 0, z = 0; for (int k = 0; k < 4; k++) { x += v[i * 20 + k * 5]; y += v[i * 20 + k * 5 + 1]; z += v[i * 20 + k * 5 + 2]; } far[i] = x * x + y * y + z * z; } Arrays.sort(order, (i, j) -> Double.compare(far[j], far[i]));
            for (int i : order) { o.putFloat(layer); for (int k = 0; k < 4; k++) { for (int q = 0; q < 5; q++) o.putFloat(v[i * 20 + k * 5 + q]); int c = p.c[layer][i * 4 + k]; o.putFloat(c >> 16 & 255).putFloat(c >> 8 & 255).putFloat(c & 255).putFloat(c >>> 24); } } }
        Files.write(Path.of(s[0]), o.array()); System.out.println(Path.of(s[0]).getFileName() + ": " + (p.quads[0] + p.quads[1]) + " quads, " + f.motes() + " motes");
    }
    static void check() {
        boolean bad = false;
        for (int level = 1; level <= 3; level++) for (int crowd : new int[]{1, 8}) for (float amount : new float[]{1, .25f}) {
            List<V3> people = new ArrayList<>(); for (int i = 0; i < crowd; i++) people.add(Field.circle(i * .8, 5 + i).add(0, 1.62, 0)); Field f = field(people); f.amount = amount; Stand b = new Stand(new double[]{0, 0}, 2.6); Dread d = new Dread(level); int motes = 0, quads = 0; long ns = 0; Painter p = camera(0, 1.62, 6, 180, 0);
            for (int t = 0; t < 2400; t++) { b.z[0] = b.z[1]; b.z[1] += t % 200 < 40 ? .12 : 0; long n = System.nanoTime(); d.tick(f, b, 1); f.tick(); p.begin(0, 1.62, b.z[1] + 6); f.draw(p, .5f); d.draw(p, b, .5f, 1); if (t > 1200) ns += System.nanoTime() - n; motes = Math.max(motes, f.motes()); quads = Math.max(quads, p.quads[0] + p.quads[1]); }
            boolean ok = motes <= Dread.MOTES && quads < 900; bad |= !ok; System.out.printf(Locale.ROOT, "%s level %d, %d players, particles %.0f%%: at most %d motes, %d quads, %.3f ms a tick and frame%n", ok ? "PASS" : "FAIL", level, crowd, amount * 100, motes, quads, ns / 1200 / 1e6);
        }
        for (String n : List.of("dark_arrival", "dark_step", "dark_surge", "dread_end")) { Field f = field(List.of()); if (!Bursts.spawn(f, n, new V3(0, 1.2, 0), 0xFF040406, 1)) { bad = true; System.out.println("FAIL unknown burst " + n); } int most = 0, t = 0; Painter p = camera(0, 1.62, 6, 180, 0); for (; t < 400 && !f.idle(); t++) { f.tick(); p.begin(0, 1.62, 6); f.draw(p, .5f); most = Math.max(most, f.motes()); } boolean ok = f.idle() && most < 200; bad |= !ok; System.out.println((ok ? "PASS " : "FAIL ") + n + ": " + most + " motes, over after " + t + " ticks"); }
        System.exit(bad ? 1 : 0);
    }
}
