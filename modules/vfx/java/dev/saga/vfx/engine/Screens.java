package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Sprites.*;

import java.util.Random;

/** Drawings that lie on the screen itself: breaking glass, frost, ink, drifting light, gold, cracks of pain. Free of the game, so the contact sheet shows the same. Sizes are in GUI pixels. */
public final class Screens {
    private Screens() {}
    /** What a screen can do. image: a picture of the atlas round a middle point, w and h are whole sizes. */
    public interface Pen { void fill(int x0, int y0, int x1, int y1, int argb); void push(float x, float y, float turn); void pop(); void image(int sprite, float x, float y, float w, float h, float turn, int argb); }
    private static int a(double f, int rgb) { return (int) Math.round(Math.clamp(f, 0, 1) * 255) << 24 | rgb & 0xFFFFFF; }
    /** A straight line of one or more pixels. */
    private static void line(Pen g, double x0, double y0, double x1, double y1, int w, int argb) { if (argb >>> 24 < 3) return; double dx = x1 - x0, dy = y1 - y0; int l = (int) Math.ceil(Math.hypot(dx, dy)); g.push((float) x0, (float) y0, (float) Math.atan2(dy, dx)); g.fill(0, -w / 2, l, -w / 2 + w, argb); g.pop(); }

    // ---- the mirror
    private static final int[] MOMENTS = {0xE8B84A, 0x3F8F4A, 0xA9D8F2, 0xFF7A1F, 0xF08BB4, 0x274C8F, 0xDDE8F5, 0xB3202C, 0xFFF2CC};
    private static final double PX = .57, PY = .41; private static final double[] RAY = new double[9]; private static final double[][] BEND = new double[9][4];
    static { Random r = new Random(23); for (int i = 0; i < 9; i++) { RAY[i] = (i + (r.nextDouble() - .5) * .62) * Math.PI * 2 / 9 + .2; for (int j = 0; j < 4; j++) BEND[i][j] = (r.nextDouble() - .5) * .3; } }
    /** Point j of crack i: 0 at the blow, 4 outside the picture. */
    private static double[] crack(int i, int j, int w, int h) { double l = new double[]{0, .11, .26, .5, 1.25}[j] * w, t = RAY[i] + (j == 0 || j == 4 ? 0 : BEND[i][j - 1]); return new double[]{PX * w + Math.cos(t) * l, PY * h + Math.sin(t) * l}; }
    /**
     * One blow, nine cracks that run from it to the frame, nine pieces. Each piece takes the tint of one moment of the story, tips over and falls. With little motion they only fade.
     */
    public static void mirror(Pen g, int w, int h, float t, int life, float flash, boolean calm) {
        float s = t * 44f / Math.max(20, life); g.fill(0, 0, w, h, a((1 - Math.min(1, s / 4)) * .55 * flash, 0xFFFFFF)); double run = Math.min(1, s / 6); int[] order = {4, 1, 7, 2, 5, 0, 8, 3, 6};
        for (int i = 0; i < 9; i++) {
            double start = 9 + order[i] * 1.5, k = Math.clamp((s - start) / 19, 0, 1), show = (1 - k * k * k) * Math.min(1, s / 3); if (show <= .01) continue; double[][] q = new double[10][]; int n = 0; for (int j = 0; j < 5; j++) q[n++] = crack(i, j, w, h); for (int j = 4; j > 0; j--) q[n++] = crack((i + 1) % 9, j, w, h);
            double m = RAY[i] + ((RAY[(i + 1) % 9] - RAY[i]) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) / 2, cx = PX * w + Math.cos(m) * w * .24, cy = PY * h + Math.sin(m) * w * .2; float out = calm ? 0 : (float) Math.min(1, k * 3), dx = (float) (Math.cos(m) * out * w * .025), dy = calm ? 0 : (float) (k * k * h * 1.25 + Math.sin(m) * out * 6), turn = calm ? 0 : (float) (k * (i % 2 == 0 ? .5 : -.62) * (1 + i % 3 * .3));
            g.push((float) cx + dx, (float) cy + dy, turn); piece(g, q, n, cx, cy, w, h, MOMENTS[i], show, i); double edge = show * .95; for (int j = 1; j < n; j++) { double[] b = q[j - 1], e = q[j]; if (j == 5) continue; double f = j <= 4 ? run * 4 - (j - 1) : run * 4 - (n - 1 - j); if (f <= 0) continue; f = Math.min(1, f); boolean back = j > 5; double x0 = back ? e[0] : b[0], y0 = back ? e[1] : b[1], x1 = back ? b[0] : e[0], y1 = back ? b[1] : e[1]; line(g, x0 - cx, y0 - cy, x0 + (x1 - x0) * f - cx, y0 + (y1 - y0) * f - cy, 1, a(edge, 0xF4F8FF)); if (k > 0) line(g, x0 - cx + 1, y0 - cy + 1, x1 - cx + 1, y1 - cy + 1, 1, a(edge * .6, 0x101828)); }
            // finer cracks across the piece, near the blow
            for (int j = 1; j < 4; j++) if (run * 4 > j) { double[] u = crack(i, j, w, h), v = crack((i + 1) % 9, j, w, h); double c = j % 2 == i % 2 ? .62 : 1; line(g, u[0] - cx, u[1] - cy, u[0] + (v[0] - u[0]) * c - cx, u[1] + (v[1] - u[1]) * c - cy + (i % 3 - 1) * 3, 1, a(show * (.75 - j * .15), 0xDCE8FF)); }
            g.pop();
        }
    }
    /** Fills a polygon with flat strips; a bright band runs over it like a reflection. */
    private static void piece(Pen g, double[][] q, int n, double cx, double cy, int w, int h, int tint, double show, int i) {
        int step = 3; double lo = 1e9, hi = -1e9; for (int j = 0; j < n; j++) { lo = Math.min(lo, q[j][1]); hi = Math.max(hi, q[j][1]); } lo = Math.max(lo, -4); hi = Math.min(hi, h + 4);
        for (double y = lo; y < hi; y += step) { double m = y + step * .5, x0 = 1e9, x1 = -1e9; for (int j = 0; j < n; j++) { double[] b = q[j], e = q[(j + 1) % n]; if (b[1] <= m == e[1] <= m) continue; double x = b[0] + (m - b[1]) / (e[1] - b[1]) * (e[0] - b[0]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); } x0 = Math.max(x0, -4); x1 = Math.min(x1, w + 4); if (x1 <= x0) continue; int a0 = (int) Math.round(x0 - cx), a1 = (int) Math.round(x1 - cx), y0 = (int) Math.round(y - cy), y1 = (int) Math.round(y + step - cy); g.fill(a0, y0, a1, y1, a(show * .3, tint)); int b0 = (int) (a0 + (a1 - a0) * (.18 + i % 4 * .15) - (y - lo) * .25), b1 = b0 + 6 + (a1 - a0) / 7; b0 = Math.max(a0, b0); b1 = Math.min(a1, b1); if (b1 > b0) g.fill(b0, y0, b1, y1, a(show * .17, 0xFFFFFF)); }
    }

    // ---- frost
    /** Fern frost that grows out of the corners and along the edges. The pattern keeps its size on every screen. */
    public static void frost(Pen g, int w, int h, double k) {
        if (k <= .01) return; Random r = new Random(4); for (int c = 0; c < 4; c++) { boolean right = c % 2 == 1, low = c > 1; double in = Math.atan2(low ? -1 : 1, right ? -1 : 1);
            for (int i = 0; i < 9; i++) { double along = i < 3 ? 0 : (i - 2) / 2 * 46 + 12, grow = Math.clamp(k * 1.7 - along / 260 - i * .03, 0, 1), turn = in + (r.nextDouble() - .5) * 1.1, size = (i < 3 ? 104 : 78 - i * 4) * (.55 + .45 * grow); boolean side = i % 2 == 0; double x = i < 3 ? 14 + r.nextDouble() * 22 : side ? along + 20 : 6, y = i < 3 ? 14 + r.nextDouble() * 22 : side ? 6 : along + 20; if (grow <= 0) continue; if (i >= 3) turn = side ? (low ? -Math.PI / 2 : Math.PI / 2) + (r.nextDouble() - .5) * .8 : (right ? Math.PI : 0) + (r.nextDouble() - .5) * .8; g.image(FERN, (float) (right ? w - x : x), (float) (low ? h - y : y), (float) size, (float) size, (float) (turn + Math.PI / 2), a(grow * (i < 3 ? .8 : .62) * k, 0xE8F5FF)); } }
        int round = (int) (2L * (w + h) / 15); for (int i = 0; i < round; i++) { double[] q = frame((i + r.nextDouble() * .7) / round, w, h); double in = r.nextDouble() * r.nextDouble() * 34, f = k * (.75 - in / 60), s = 20 + r.nextDouble() * 24; g.image(i % 3 == 0 ? FERN : FROST, (float) (q[0] + q[2] * in), (float) (q[1] + q[3] * in), (float) s, (float) s, (float) (r.nextDouble() * 6.28), a(f * .6, 0xDCEEFF)); }
    }
    /** A point on the frame: u 0..1 runs once round it. */
    private static double[] frame(double u, int w, int h) { u = (u % 1 + 1) % 1; double l = u * 2 * (w + h); if (l < w) return new double[]{l, 0, 0, 1}; l -= w; if (l < h) return new double[]{w, l, -1, 0}; l -= h; if (l < w) return new double[]{w - l, h, 0, -1}; return new double[]{0, h - (l - w), 1, 0}; }
    /** Ink that curls into clear water from all sides. */
    public static void ink(Pen g, int w, int h, float t, double k) {
        for (int i = 0; i < 34; i++) { double[] q = frame(i / 34.0 + Math.sin(i * 5.1) * .01, w, h); double b = .5 + .5 * Math.sin(t * .035 + i * 2.2), in = (4 + 30 * b) * k, s = (70 + i * 29 % 50) * (.75 + .35 * b); g.image(SMOKE0 + (i * 5 + (int) (t / 40)) % 16, (float) (q[0] + q[2] * in + Math.sin(t * .02 + i) * 9), (float) (q[1] + q[3] * in + Math.cos(t * .023 + i) * 9), (float) s, (float) s, (float) (i + t * .006 * (i % 2 * 2 - 1)), a(k * .62, i % 4 == 0 ? 0x27324C : 0x10151F)); }
    }
    /** Soft lights that rise slowly through a dream. */
    public static void lights(Pen g, int w, int h, float t, double k) {
        for (int i = 0; i < 18; i++) { double u = (t * (.0016 + i % 5 * .0004) + i * .377) % 1, x = (i * .6180339 % 1) * w + Math.sin(t * .012 + i) * 22, y = h * (1.1 - u * 1.2), s = 26 + i * 37 % 60, f = Math.sin(u * Math.PI), e = .35 + .65 * Math.min(1, Math.abs(x / w - .5) * 2.4); int c = i % 3 == 0 ? 0xFFE6C4 : i % 3 == 1 ? 0xE6DCFF : 0xFFFFFF; g.image(GLOW, (float) x, (float) y, (float) s, (float) s, 0, a(k * f * e * .42, c)); if (i % 2 == 0) g.image(GLOW, (float) x, (float) y, (float) (s * .2), (float) (s * .2), 0, a(k * f * .7, 0xFFFFFF)); }
    }
    /** Liquid luck: a glint of gold that travels round the rim, with sparks behind it. */
    public static void gold(Pen g, int w, int h, float t, double k) {
        for (int n = 0; n < 2; n++) { double head = t * .0042 + n * .5; for (int i = 0; i < 26; i++) { double[] q = frame(head - i * .006, w, h); double f = 1 - i / 26.0; float s = (float) (16 + 44 * f); g.image(GLOW, (float) q[0], (float) q[1], s, s, 0, a(k * f * f * .5, 0xFFC840)); if (i % 4 == 1) { double d = 5 + (i * 7 % 11) + (1 - f) * 12; float e = (float) (3 + 5 * f * (.5 + .5 * Math.sin(t * .4 + i))); g.image(STAR, (float) (q[0] + q[2] * d), (float) (q[1] + q[3] * d), e * 2, e * 2, 0, a(k * f, 0xFFF0B0)); } } double[] q = frame(head, w, h); g.image(STAR, (float) (q[0] + q[2] * 3), (float) (q[1] + q[3] * 3), 30, 30, t * .02f, a(k * .9, 0xFFFBE0)); }
    }
    /** Pain: cracks in the colour of a curse that start where the blow came from. side = direction on the screen in radians, 0 = right, growing clockwise. */
    public static void wound(Pen g, int w, int h, double side, float age, double k) {
        double cx = w / 2.0 + Math.cos(side) * w * .56, cy = h / 2.0 + Math.sin(side) * h * .6; cx = Math.clamp(cx, 0, w); cy = Math.clamp(cy, 0, h); double in = Math.atan2(h / 2.0 - cy, w / 2.0 - cx), run = Math.min(1, (age + 1) / 4); g.image(GLOW, (float) cx, (float) cy, w * .6f, h * .7f, 0, a(k * .6, 0x9A1040)); Random r = new Random(3);
        for (int i = 0; i < 7; i++) { double d = in + (i - 3) * .36 + (r.nextDouble() - .5) * .2, x = cx, y = cy, l = (i % 2 == 0 ? .09 : .065) * h * 1.3; int n = (int) Math.ceil(5 * run); for (int j = 0; j < n; j++) { double e = d + (r.nextDouble() - .5) * .9, X = x + Math.cos(e) * l, Y = y + Math.sin(e) * l; double f = k * (1 - j / 6.0); line(g, x, y, X, Y, j < 2 ? 3 : 2, a(f * .55, 0xB01850)); line(g, x, y, X, Y, 1, a(f, 0xFFC0D8)); if (j > 0 && r.nextBoolean()) { double v = e + (r.nextBoolean() ? .9 : -.9); line(g, X, Y, X + Math.cos(v) * l * .6, Y + Math.sin(v) * l * .6, 1, a(f * .7, 0xFF90B8)); } x = X; y = Y; } }
    }
}
