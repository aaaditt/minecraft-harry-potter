package dev.saga.vfx.engine;

import static dev.saga.vfx.engine.Painter.GLOW;
import static dev.saga.vfx.engine.Painter.SOFT;
import static dev.saga.vfx.engine.Painter.SOLID;
import static dev.saga.vfx.engine.Sprites.STONE;
import static dev.saga.vfx.engine.Sprites.WHITE;
import static dev.saga.vfx.engine.Sprites.WINDOW;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;

/**
 * The castle from afar, for as long as its real chunks are not loaded: the outline and the colours of the real blocks (gen/far.py), its windows, the trees on its slope
 * and the glints of the lit windows on the lake. Written with depth, so its parts hide each other as in the real castle.
 */
public final class Impostor {
    private Impostor() {}
    /** Tells whether there is open water at a place; asked for every glint. */
    public interface Water { boolean at(double x, double z); }
    /** Surface of the lake. */
    public static final double LAKE = 62.9;
    /** The castle is faded out chunk by chunk: index = (z / 16 + 8) * 16 + x / 16 + 8. */
    public static final int CHUNKS = 256;
    private static final int CELL = 3, LOW = 56, CORNER = -128;
    private static int faces, panes, trees; private static float[] at; private static int[] color; private static byte[] side, kind; private static short[] chunk;
    private static float[] pane; private static byte[] paneSide; private static boolean[] burns; private static int[] tree; private static float[] spire; private static int[] spireColor; private static short[] size;

    public static boolean loaded() { return at != null; }
    public static void load(InputStream raw) throws IOException {
        try (DataInputStream in = new DataInputStream(new java.io.BufferedInputStream(raw))) {
            int n = in.readShort(), w = in.readShort(), t = in.readShort(), sp = in.readShort(); float[] v = new float[n * 12]; int[] c = new int[n * 4]; byte[] s = new byte[n], k = new byte[n]; short[] h = new short[n], g = new short[n];
            for (int i = 0; i < n; i++) {
                int d = in.readByte(); s[i] = (byte) d; k[i] = in.readByte(); int a = d / 2; double[] o = {in.readUnsignedByte() * CELL + CORNER, in.readUnsignedByte() * CELL + LOW, in.readUnsignedByte() * CELL + CORNER}; int ew = in.readUnsignedByte(), fw = in.readUnsignedByte(); g[i] = (short) (ew << 8 | fw); double e = ew * CELL, f = fw * CELL; if (d % 2 == 1) o[a] += CELL; int p = a == 0 ? 1 : 0, q = a == 2 ? 1 : 2; double mx = 0, mz = 0;
                for (int j = 0; j < 4; j++) { double[] x = o.clone(); if (j >= 2) x[p] += e; if (j == 1 || j == 2) x[q] += f; for (int l = 0; l < 3; l++) v[i * 12 + j * 3 + l] = (float) x[l]; mx += x[0] / 4; mz += x[2] / 4; int r = in.readUnsignedShort(); c[i * 4 + j] = (r >> 11) * 255 / 31 << 16 | (r >> 5 & 63) * 255 / 63 << 8 | (r & 31) * 255 / 31; }
                h[i] = (short) chunk(mx, mz);
            }
            float[] y = new float[w * 5]; byte[] b = new byte[w]; boolean[] l = new boolean[w]; for (int i = 0; i < w; i++) { b[i] = in.readByte(); for (int j = 0; j < 3; j++) y[i * 5 + j] = in.readShort() / 4f; y[i * 5 + 3] = in.readUnsignedByte() / 4f; y[i * 5 + 4] = in.readUnsignedByte() / 4f; l[i] = in.readByte() == 1; }
            int[] z = new int[t * 5]; for (int i = 0; i < t; i++) { for (int j = 0; j < 3; j++) z[i * 5 + j] = in.readShort(); z[i * 5 + 3] = in.readUnsignedByte(); z[i * 5 + 4] = in.readUnsignedByte(); }
            float[] o = new float[sp * 5]; int[] oc = new int[sp]; for (int i = 0; i < sp; i++) { o[i * 5] = in.readShort() / 4f; o[i * 5 + 1] = in.readShort() / 4f; o[i * 5 + 2] = in.readShort(); o[i * 5 + 3] = in.readShort(); o[i * 5 + 4] = in.readUnsignedByte() / 4f; int r = in.readUnsignedShort(); oc[i] = (r >> 11) * 255 / 31 << 16 | (r >> 5 & 63) * 255 / 63 << 8 | (r & 31) * 255 / 31; }
            spire = o; spireColor = oc; size = g; faces = n; panes = w; trees = t; color = c; side = s; kind = k; chunk = h; pane = y; paneSide = b; burns = l; tree = z; at = v;
        }
    }
    private static int chunk(double x, double z) { return Math.clamp((int) Math.floor(z / 16) + 8, 0, 15) * 16 + Math.clamp((int) Math.floor(x / 16) + 8, 0, 15); }

    private static double view; private static int haze; private static float near, all, lr, lg, lb; private static final float[] X = new float[12]; private static final int[] K = new int[4];
    /** Light on the six sides; it comes from the south-west, high up. */
    private static final float[] LIGHT = {.98f, .74f, .5f, 1.14f, .68f, 1.06f};
    /**
     * Within the view a corner stays where it is (a little nearer, so that it lies over the real wall); beyond it is drawn just before the fog that hides the last chunks. What was behind stays behind. Returns the real distance.
     */
    private static double put(Painter p, int j, double x, double y, double z, double pull) {
        x -= p.cx; y -= p.cy; z -= p.cz; double d = Math.sqrt(x * x + y * y + z * z), e = view * .88, k = (d < e ? Math.max(d * .5, d - 2) : e - 2 + view * .08 * Math.min(1, (d - e) / 900)) * pull / Math.max(1, d); X[j * 3] = (float) (x * k); X[j * 3 + 1] = (float) (y * k); X[j * 3 + 2] = (float) (z * k); return d;
    }
    /** 0 where the real castle is drawn, 1 where the view ends; between them both are there and one dissolves into the other, so no wall is cut off along a line. */
    private static float band(double x, double z) { double q = Math.clamp((Math.hypot(x - cx, z - cz) / view - .66) / .2, 0, 1); return (float) (q * q * (3 - 2 * q)); }
    private static float there(float[] alpha, double x, double z) { return Math.max(alpha[chunk(x, z)], band(x, z)); }
    private static double cx, cz;
    private static float hazy(double d) { return (float) Math.clamp((d - 110) / 800, near, .55); }
    private static int shade(int c, float l, double d, float alpha) {
        float h = hazy(d); int r = (int) Math.min(255, (c >> 16 & 255) * l * lr * (1 - h) + (haze >> 16 & 255) * h), g = (int) Math.min(255, (c >> 8 & 255) * l * lg * (1 - h) + (haze >> 8 & 255) * h), b = (int) Math.min(255, (c & 255) * l * lb * (1 - h) + (haze & 255) * h); return Math.round(alpha * 255) << 24 | r << 16 | g << 8 | b;
    }
    private static void flush(Painter p, int layer, int sprite) { p.quad(layer, sprite, X[0], X[1], X[2], X[3], X[4], X[5], X[6], X[7], X[8], X[9], X[10], X[11], K[0], K[1], K[2], K[3]); }
    private static boolean faces(Painter p, int d, double x, double y, double z) { double v = d / 2 == 0 ? p.cx - x : d / 2 == 1 ? p.cy - y : p.cz - z; return d % 2 == 1 ? v > 0 : v < 0; }

    /** alpha per chunk, sun = colour and strength of the daylight, fog = colour of the air far away, night 0..1 lights the windows, distance = how far the world is drawn. */
    public static void draw(Painter p, float[] alpha, int sun, int fog, float night, double distance, float gain) {
        if (at == null) return; view = distance; haze = fog; near = .05f; lr = (sun >> 16 & 255) / 255f * 1.5f * gain; lg = (sun >> 8 & 255) / 255f * 1.5f * gain; lb = (sun & 255) / 255f * 1.5f * gain; cx = p.cx; cz = p.cz; all = 1; for (int i = 0; i < CHUNKS; i++) all = Math.min(all, Math.max(alpha[i], band(i % 16 * 16 - 120, i / 16 * 16 - 120)));
        float s0 = p.shade; p.shade = 0; p.pull = 1; if (all > 0) shore(p);
        for (int i = 0; i < faces; i++) {
            float a = alpha[chunk[i]]; int q = i * 12, d = side[i]; if (!faces(p, d, at[q], at[q + 1], at[q + 2]) || a <= 0 && Math.max(Math.max(band(at[q], at[q + 2]), band(at[q + 3], at[q + 5])), Math.max(band(at[q + 6], at[q + 8]), band(at[q + 9], at[q + 11]))) <= .02) continue; float l = LIGHT[d] * (kind[i] == 1 ? .72f : 1);
            boolean solid = true; for (int j = 0; j < 4; j++) { double r = put(p, j, at[q + j * 3], at[q + j * 3 + 1], at[q + j * 3 + 2], 1); float e = Math.max(a, band(at[q + j * 3], at[q + j * 3 + 2])) * (d == 3 ? rim(at[q + j * 3], at[q + j * 3 + 1], at[q + j * 3 + 2]) : 1); solid &= e >= 1; K[j] = shade(color[i * 4 + j], l, r, e); } int w = size[i] & 255, h = size[i] >> 8; float u = (i * 5 & 7) / 8f * (1 - Math.min(1, w / 8f)), v = (i * 3 & 7) / 8f * (1 - Math.min(1, h / 8f)); p.cell(u, v, u + Math.min(1, w / 8f), v + Math.min(1, h / 8f)); flush(p, solid ? SOLID : SOFT, kind[i] == 3 ? WHITE : STONE); p.cell(0, 0, 1, 1);
        }
        for (int i = 0; i < spireColor.length; i++) { float a = there(alpha, spire[i * 5], spire[i * 5 + 1]); if (a > 0) spire(p, i * 5, spireColor[i], a); }
        for (int i = 0; i < trees; i++) { int q = i * 5; float a = there(alpha, tree[q], tree[q + 2]); if (a > 0) tree(p, tree[q], tree[q + 1], tree[q + 2], tree[q + 3], tree[q + 4] + .6, i, a); }
        dial(p, there(alpha, 0, 33), night);
        for (int i = 0; i < panes; i++) {
            int q = i * 5, d = paneSide[i]; double x = pane[q], y = pane[q + 1], z = pane[q + 2], h = pane[q + 3], w = pane[q + 4]; float a = there(alpha, x, z); if (a <= .02 || !faces(p, d, x, y, z)) continue; boolean lit = burns[i] && night > .02f, along = d / 2 == 0; double r = 0;
            for (int j = 0; j < 4; j++) { double o = (j == 1 || j == 2 ? w : -w), v = j >= 2 ? h : -h; r = put(p, j, along ? x : x + o, y + v, along ? z + o : z, .9985); }
            int dark = shade(0xFF2A2E38, 1, r, a * .85f); K[0] = K[1] = K[2] = K[3] = dark; flush(p, SOFT, WHITE);
            if (lit) { float e = a * night * (.8f + .2f * (i * 7 % 5) / 4f); for (int j = 0; j < 4; j++) { X[j * 3] *= .9992f; X[j * 3 + 1] *= .9992f; X[j * 3 + 2] *= .9992f; K[j] = Colors.alpha(j < 2 ? 0xFFFF9C3A : 0xFFFFC868, e); } flush(p, SOFT, WINDOW); }
        }
        p.shade = s0;
    }
    /** The flat ground of the snapshot ends in a square; towards that edge it gives way to the shore below it. */
    private static float rim(double x, double y, double z) { if (y > 69) return 1; double q = Math.max(Math.abs(x), Math.abs(z)); return (float) Math.clamp((124 - q) / 22, 0, 1); }
    private static final double[] OUT = {.8, 1, 1.15, 1.35, 1.6, 1.95, 2.4}; private static final float[] LEFT = {1, .9f, .62f, .36f, .16f, .05f, 0};
    /** The land round the rock goes on for a while and is lost in the haze; without it the rock would float. */
    private static void shore(Painter p) {
        if (p.cy < 63) return; int n = 48; for (int i = 0; i < n; i++) for (int k = 0; k < OUT.length - 1; k++) for (int j = 0; j < 4; j++) {
            double a = (i + (j == 1 || j == 2 ? 1 : 0)) * Math.PI * 2 / n; int o = j < 2 ? k : k + 1; double[] q = ring(a, OUT[o]); double r = put(p, j, q[0], 62.9, q[1], 1.001); // lake to the south-east, grass elsewhere
            double wet = Math.clamp((Math.cos(a - .68) - .42) * 5, 0, 1); K[j] = shade(Colors.mix(Colors.mix(0xFF4B6539, 0xFF59703F, (float) (.5 + .5 * Math.sin(a * 9 + o * 2))), 0xFF35506B, (float) wet), .9f, r, all * LEFT[o]); if (j == 3) flush(p, SOFT, WHITE); }
    }
    /** Square under the rock, where it meets the ground of the snapshot, and further out a round coast with bays. */
    private static double[] ring(double a, double k) { double c = Math.cos(a), s = Math.sin(a), sq = 129 / Math.max(Math.abs(c), Math.abs(s)), round = 150 + 11 * Math.sin(a * 3 + .7) + 7 * Math.sin(a * 7 + 2), u = Math.clamp((k - .8) / .45, 0, 1), r = (sq + (round - sq) * u) * k; return new double[]{c * r, s * r}; }
    /** Steep, a little hollow and flared at the eaves, like a witch's hat. */
    private static void spire(Painter p, int i, int c, float a) {
        double x = spire[i], z = spire[i + 1], y = spire[i + 2], t = spire[i + 3], r = spire[i + 4]; int n = r > 4 ? 12 : 8; double[] hs = {-.4, 1.2, (t - y) * .5, t - y + .8}, rs = {r + 1.1, r, r * .44, .08};
        for (int k = 0; k < n; k++) { double u = k * Math.PI * 2 / n, v = u + Math.PI * 2 / n, m = (u + v) / 2; if (Math.cos(m) * (p.cx - x) + Math.sin(m) * (p.cz - z) < -r * Math.max(0, (p.cy - y) / (t - y))) continue; float l = (float) (.74 + .22 * (Math.cos(m) * -.55 + Math.sin(m) * .83));
            for (int j = 0; j < 3; j++) { double d = put(p, 0, x + Math.cos(u) * rs[j], y + hs[j], z + Math.sin(u) * rs[j], 1); put(p, 1, x + Math.cos(v) * rs[j], y + hs[j], z + Math.sin(v) * rs[j], 1); put(p, 2, x + Math.cos(v) * rs[j + 1], y + hs[j + 1], z + Math.sin(v) * rs[j + 1], 1); put(p, 3, x + Math.cos(u) * rs[j + 1], y + hs[j + 1], z + Math.sin(u) * rs[j + 1], 1); K[0] = K[1] = shade(c, l * (j == 0 ? .8f : 1), d, a); K[2] = K[3] = shade(c, l * 1.05f, d, a); flush(p, a >= 1 ? SOLID : SOFT, STONE); } }
    }
    private static void tree(Painter p, double x, double y, double z, double h, double w, int seed, float a) {
        int c = seed % 3 == 0 ? 0xFF2C4428 : seed % 3 == 1 ? 0xFF35502E : 0xFF263C2A; for (int t = 0; t < 2; t++) { double top = y - t * h * .34, low = y - h * (t == 0 ? .55 : .95), r = w * (t == 0 ? .66 : 1);
            for (int i = 0; i < 5; i++) { double u = i * Math.PI * .4 + seed, v = u + Math.PI * .4, m = (u + v) / 2; if (Math.cos(m) * (p.cx - x) + Math.sin(m) * (p.cz - z) < 0) continue; float l = (float) (.95 + .25 * (Math.cos(m) * -.55 + Math.sin(m) * .83)); double d = put(p, 0, x + Math.cos(u) * r, low, z + Math.sin(u) * r, 1); put(p, 1, x + Math.cos(v) * r, low, z + Math.sin(v) * r, 1); put(p, 2, x, top, z, 1); put(p, 3, x, top, z, 1); K[0] = K[1] = shade(c, l * .75f, d, a); K[2] = K[3] = shade(c, l * 1.15f, d, a); flush(p, a >= 1 ? SOLID : SOFT, WHITE); } }
    }
    /** The clock over the gate, seen from the south: a pale dial, twelve marks and two hands. */
    private static void dial(Painter p, float a, float night) {
        if (a <= 0 || p.cz < 36) return; double x = 0, y = 110.5, z = 36.3; int n = 12; for (int i = 0; i < n; i++) { double u = i * Math.PI / 6, v = u + Math.PI / 6; double d = put(p, 0, x, y, z, .998); put(p, 1, x + Math.cos(u) * 5.6, y + Math.sin(u) * 5.6, z, .998); put(p, 2, x + Math.cos(v) * 5.6, y + Math.sin(v) * 5.6, z, .998); put(p, 3, x, y, z, .998); int c = shade(0xFFC9C3B2, 1, d, a), w = Colors.alpha(0xFFFFE0A0, a); for (int j = 0; j < 4; j++) K[j] = Colors.mix(c, w, night * .8f); flush(p, SOFT, WHITE); }
        for (int i = 0; i < 14; i++) { double u = i < 12 ? i * Math.PI / 6 : i == 12 ? 1.9 : .5, r0 = i < 12 ? 4.4 : 0, r1 = i < 12 ? 5.4 : i == 12 ? 4.2 : 2.8, w = i < 12 ? .3 : .38, c = Math.cos(u), s = Math.sin(u); double d = 0; for (int j = 0; j < 4; j++) { double r = j == 1 || j == 2 ? r1 : r0, o = j >= 2 ? w : -w; d = put(p, j, x + c * r - s * o, y + s * r + c * o, z, .996); } K[0] = K[1] = K[2] = K[3] = shade(0xFF1C1A1C, 1, d, a); flush(p, SOFT, WHITE); }
    }

    // ---- glints
    /** Warm streaks where the lit windows are mirrored in the lake. Drawn for the real castle too. */
    public static void glints(Painter p, float night, float t, Water water) {
        double up = p.cy - LAKE; if (at == null || night < .05f || up < .3 || up > 60) return;
        for (int i = 0; i < panes; i++) { int q = i * 5; double x = pane[q], y = pane[q + 1], z = pane[q + 2]; if (!burns[i] || !faces(p, paneSide[i], x, y, z)) continue; int h = i * 37;
            double k = up / (up + y - LAKE), hx = p.cx + (x - p.cx) * k, hz = p.cz + (z - p.cz) * k; if (!water.at(hx, hz)) continue; double dx = x - p.cx, dz = z - p.cz, l = Math.max(1, Math.hypot(dx, dz)); dx /= l; dz /= l; double w = Math.max(.035, .9 * k), wob = Math.sin(t * .09 + h) * w * .8, len = w * 5 + up * .12; float a = night * (.45f + .25f * (float) Math.sin(t * .13 + h * 1.7));
            p.plane(GLOW, Sprites.GLOW, hx - dz * wob, LAKE + .03, hz + dx * wob, -dz * w, 0, dx * w, dx * len, 0, dz * len, Colors.alpha(0xFFFFA850, a)); }
    }
}
