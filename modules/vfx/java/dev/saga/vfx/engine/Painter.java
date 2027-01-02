package dev.saga.vfx.engine;

import java.util.Arrays;

/**
 * Collects textured quads for one frame, relative to the camera. It knows nothing of the game, so the same drawings can be painted by
 * test/Sheet.java. Three layers: SOLID is matter that hides what is behind it, SOFT covers in part, GLOW adds light. The arrays only grow.
 */
public final class Painter {
    public static final int GLOW = 0, SOFT = 1, SOLID = 2, LAYERS = 3;
    /** Hard limit per layer and frame; further quads are dropped. */
    public static final int MAX_QUADS = 7000;
    /** x y z u v per corner. */
    public final float[][] v = {new float[20 * 256], new float[20 * 256], new float[20 * 256]};
    public final int[][] c = {new int[4 * 256], new int[4 * 256], new int[4 * 256]};
    public final int[] quads = new int[LAYERS];
    /** Surfaces asked for in this frame. */
    final Body[] skinOf = new Body[24]; final Skin[] skin = new Skin[24]; int skins;
    /** Camera position and its axes. */
    public double cx, cy, cz;
    public float rx = 1, ry, rz, ux, uy = 1, uz, fx, fy, fz = 1;
    /** Alpha of wide halos; lower while a shader pack adds its own bloom. */
    public float halo = 1;
    /** Draws everything nearer to the camera by this factor and smaller to match, so that far things stay in front of the fog and the far plane. */
    public float pull = 1;
    /** All alpha is multiplied with this (flash setting, fades). */
    public float fade = 1;

    /** 0..1: how bright the surroundings are. Added light cannot be seen over snow or in the noon sun, so there every shape of light also gets a shade below it. */
    public float shade;
    /** 0..1: light on matter at the camera. */
    public float light = 1;
    private static final int SHADED = 80;

    public void begin(double x, double y, double z) { cx = x; cy = y; cz = z; quads[0] = quads[1] = quads[2] = 0; skins = 0; rim = 0; fade = pull = 1; }
    public void axes(float rx, float ry, float rz, float ux, float uy, float uz, float fx, float fy, float fz) { this.rx = rx; this.ry = ry; this.rz = rz; this.ux = ux; this.uy = uy; this.uz = uz; this.fx = fx; this.fy = fy; this.fz = fz; }

    /** Small cells are 32 px, big ones 64 px of 512; see Sprites. IN keeps neighbours out. */
    private static final float IN = .0006f;
    /** Four corners in order (u0v1, u1v1, u1v0, u0v0), already relative to the camera. */
    public void quad(int layer, int sprite, float ax, float ay, float az, float bx, float by, float bz, float dx, float dy, float dz, float ex, float ey, float ez, int ca, int cb, int cd, int ce) {
        int q = quads[layer]; if (q >= MAX_QUADS || ((ca | cb | cd | ce) >>> 24) == 0) return;
        if (shade > .02f && layer == GLOW && Math.max(Math.max(ca >>> 24, cb >>> 24), Math.max(cd >>> 24, ce >>> 24)) >= SHADED) {
            float g = !pale(ca) ? 0 : Math.min(len(bx - ax, by - ay, bz - az), len(ex - ax, ey - ay, ez - az)) < .14f ? .6f : .16f, mx = (ax + bx + dx + ex) / 4 * g, my = (ay + by + dy + ey) / 4 * g, mz = (az + bz + dz + ez) / 4 * g, k = 1 + g; // white shapes: a dark rim
            quad(SOFT, sprite, ax * k - mx, ay * k - my, az * k - mz, bx * k - mx, by * k - my, bz * k - mz, dx * k - mx, dy * k - my, dz * k - mz, ex * k - mx, ey * k - my, ez * k - mz, under(ca), under(cb), under(cd), under(ce));
        }
        else if (shade > .02f && rim != 0 && layer == SOFT && (sprite == Sprites.BUBBLE || sprite == Sprites.FEATHER)) { ca = tone(ca); cb = tone(cb); cd = tone(cd); ce = tone(ce); }
        if (v[layer].length < (q + 1) * 20) { v[layer] = Arrays.copyOf(v[layer], v[layer].length * 2); c[layer] = Arrays.copyOf(c[layer], c[layer].length * 2); }
        if (pull != 1) { ax *= pull; ay *= pull; az *= pull; bx *= pull; by *= pull; bz *= pull; dx *= pull; dy *= pull; dz *= pull; ex *= pull; ey *= pull; ez *= pull; }
        float s = sprite < 128 ? .0625f : .125f, u0 = sprite < 128 ? (sprite & 15) * s : (sprite & 7) * s, v0 = sprite < 128 ? (sprite >> 4) * s : .5f + (sprite - 128 >> 3) * s, du = s - 2 * IN; u0 += IN; v0 += IN;
        float u1 = u0 + du * tu1, v1 = v0 + du * tv1; u0 += du * tu0; v0 += du * tv0;
        float[] t = v[layer]; int i = q * 20;
        t[i++] = ax; t[i++] = ay; t[i++] = az; t[i++] = u0; t[i++] = v1; t[i++] = bx; t[i++] = by; t[i++] = bz; t[i++] = u1; t[i++] = v1;
        t[i++] = dx; t[i++] = dy; t[i++] = dz; t[i++] = u1; t[i++] = v0; t[i++] = ex; t[i++] = ey; t[i++] = ez; t[i++] = u0; t[i] = v0;
        int[] k = c[layer]; int j = q * 4; k[j++] = a(ca); k[j++] = a(cb); k[j++] = a(cd); k[j] = a(ce); quads[layer] = q + 1;
    }
    private float tu0, tv0, tu1 = 1, tv1 = 1;
    /** The part of the cell that the next quads show; (0, 0, 1, 1) again afterwards. */
    void cell(float u0, float v0, float u1, float v1) { tu0 = u0; tv0 = v0; tu1 = u1; tv1 = v1; }
    /** Like quad, in world coordinates and with only a part of the cell on it: u0 v0 .. u1 v1, each 0..1. */
    public void part(int layer, int sprite, float u0, float v0, float u1, float v1, V3 a, V3 b, V3 d, V3 e, int ca, int cb, int cd, int ce) {
        tu0 = u0; tv0 = v0; tu1 = u1; tv1 = v1; quad(layer, sprite, (float) (a.x() - cx), (float) (a.y() - cy), (float) (a.z() - cz), (float) (b.x() - cx), (float) (b.y() - cy), (float) (b.z() - cz), (float) (d.x() - cx), (float) (d.y() - cy), (float) (d.z() - cz), (float) (e.x() - cx), (float) (e.y() - cy), (float) (e.z() - cz), ca, cb, cd, ce); tu0 = tv0 = 0; tu1 = tv1 = 1;
    }
    private static float len(float x, float y, float z) { return (float) Math.sqrt(x * x + y * y + z * z); }
    private static boolean pale(int c) { int r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255; return Math.min(r, Math.min(g, b)) > 150; }
    /** Colour of the shade below light: the edge colour of the spell that is being drawn, if it has told us, else a darker tone of its own. */
    public int rim;
    private int under(int c) { return Colors.alpha(pale(c) ? c & 0xFF000000 | (rim != 0 ? rim : Colors.mix(Colors.scale(c, .3f), 0x24304E, .5f)) & 0xFFFFFF : rim != 0 ? Colors.mix(Colors.scale(c, .62f), rim, .35f) : Colors.scale(c, .62f), shade * .85f); }
    private int tone(int c) { return c & 0xFF000000 | Colors.mix(c, rim, .6f * shade) & 0xFFFFFF; }
    private int a(int c) { return fade >= 1 ? c : Colors.alpha(c, fade); }

    /** Faces the camera. size is half the width; rot in radians. */
    public void sprite(int layer, int sprite, double x, double y, double z, float size, float rot, int argb) { sprite(layer, sprite, x, y, z, size, size, rot, argb); }
    public void sprite(int layer, int sprite, double x, double y, double z, float w, float h, float rot, int argb) {
        if ((argb >>> 24) == 0 || w <= 0) return;
        float px = (float) (x - cx), py = (float) (y - cy), pz = (float) (z - cz); float s = (float) Math.sin(rot), o = (float) Math.cos(rot);
        float ax = (rx * o + ux * s) * w, ay = (ry * o + uy * s) * w, az = (rz * o + uz * s) * w, bx = (ux * o - rx * s) * h, by = (uy * o - ry * s) * h, bz = (uz * o - rz * s) * h;
        quad(layer, sprite, px - ax - bx, py - ay - by, pz - az - bz, px + ax - bx, py + ay - by, pz + az - bz, px + ax + bx, py + ay + by, pz + az + bz, px - ax + bx, py - ay + by, pz - az + bz, argb, argb, argb, argb);
    }
    private static final float[] SOFTLY = {1, .955f, .83f, .66f, .475f, .305f, .17f, .075f, 0};
    /** A large soft patch that faces the eye, made of corners instead of a picture: no steps close up, and it thins out towards the floor instead of being cut off by it (floor NaN: no floor). */
    public void haze(int layer, double x, double y, double z, float w, float h, double floor, int argb) {
        if ((argb >>> 24) == 0 || w <= 0) return; float px = (float) (x - cx), py = (float) (y - cy), pz = (float) (z - cz), g = (float) (floor - cy); int n = 24, rings = SOFTLY.length - 1;
        for (int i = 0; i < n; i++) { float c0 = (float) Math.cos(i * Math.PI * 2 / n), s0 = (float) Math.sin(i * Math.PI * 2 / n), c1 = (float) Math.cos((i + 1) * Math.PI * 2 / n), s1 = (float) Math.sin((i + 1) * Math.PI * 2 / n);
            for (int k = 0; k < rings; k++) { float q = k / (float) rings, r = (k + 1) / (float) rings; tu0 = tv0 = .4f; tu1 = tv1 = .6f;
                float a = c0 * q * w, b = s0 * q * h, d = c1 * q * w, e = s1 * q * h, l = c1 * r * w, m = s1 * r * h, o = c0 * r * w, v = s0 * r * h, ya = py + ry * a + uy * b, yb = py + ry * d + uy * e, yc = py + ry * l + uy * m, yd = py + ry * o + uy * v;
                quad(layer, Sprites.WHITE, px + rx * a + ux * b, ya, pz + rz * a + uz * b, px + rx * d + ux * e, yb, pz + rz * d + uz * e, px + rx * l + ux * m, yc, pz + rz * l + uz * m, px + rx * o + ux * v, yd, pz + rz * o + uz * v,
                        Colors.alpha(argb, SOFTLY[k] * above(ya - g)), Colors.alpha(argb, SOFTLY[k] * above(yb - g)), Colors.alpha(argb, SOFTLY[k + 1] * above(yc - g)), Colors.alpha(argb, SOFTLY[k + 1] * above(yd - g))); } }
        tu0 = tv0 = 0; tu1 = tv1 = 1;
    }
    private static float above(float d) { if (d != d) return 1; d = Math.clamp(d / 1.5f, 0, 1); return d * d * (3 - 2 * d); }
    /** Lies in the plane of the two half axes u (right) and w (up). */
    public void plane(int layer, int sprite, double x, double y, double z, double ax, double ay, double az, double bx, double by, double bz, int argb) {
        float px = (float) (x - cx), py = (float) (y - cy), pz = (float) (z - cz), a1 = (float) ax, a2 = (float) ay, a3 = (float) az, b1 = (float) bx, b2 = (float) by, b3 = (float) bz;
        quad(layer, sprite, px - a1 - b1, py - a2 - b2, pz - a3 - b3, px + a1 - b1, py + a2 - b2, pz + a3 - b3, px + a1 + b1, py + a2 + b2, pz + a3 + b3, px - a1 + b1, py - a2 + b2, pz - a3 + b3, argb, argb, argb, argb);
    }
    /** Flat on the ground, turned by rot. */
    public void ground(int layer, int sprite, double x, double y, double z, float size, float rot, int argb) {
        double s = Math.sin(rot) * size, o = Math.cos(rot) * size; plane(layer, sprite, x, y, z, o, 0, s, s, 0, -o, argb);
    }
    /** A strip from a to b that turns its face to the camera. Widths are half widths. */
    public void line(int layer, int sprite, double ax, double ay, double az, double bx, double by, double bz, float wa, float wb, int ca, int cb) {
        double dx = bx - ax, dy = by - ay, dz = bz - az, mx = cx - (ax + bx) / 2, my = cy - (ay + by) / 2, mz = cz - (az + bz) / 2;
        double sx = dy * mz - dz * my, sy = dz * mx - dx * mz, sz = dx * my - dy * mx, l = Math.sqrt(sx * sx + sy * sy + sz * sz); if (l < 1e-9) return; sx /= l; sy /= l; sz /= l;
        float x = (float) (ax - cx), y = (float) (ay - cy), z = (float) (az - cz), X = (float) (bx - cx), Y = (float) (by - cy), Z = (float) (bz - cz), a = (float) sx, b = (float) sy, c = (float) sz;
        // upright sprites (tip at the top of the cell) point from a to b
        if (sprite == Sprites.ICE || sprite == Sprites.SHARD || sprite == Sprites.NEEDLE) quad(layer, sprite, x - a * wa, y - b * wa, z - c * wa, x + a * wa, y + b * wa, z + c * wa, X + a * wb, Y + b * wb, Z + c * wb, X - a * wb, Y - b * wb, Z - c * wb, ca, ca, cb, cb);
        else quad(layer, sprite, x - a * wa, y - b * wa, z - c * wa, X - a * wb, Y - b * wb, Z - c * wb, X + a * wb, Y + b * wb, Z + c * wb, x + a * wa, y + b * wa, z + c * wa, ca, cb, cb, ca);
    }
    /** Three layers that read as light: faint halo, colour, white core. */
    public void beam(double ax, double ay, double az, double bx, double by, double bz, float w, Colors c, float alpha) { beam(ax, ay, az, bx, by, bz, w, w, c, alpha, alpha); }
    /** With its own width and strength at each end: a loose end goes to nothing instead of stopping in a square. */
    public void beam(double ax, double ay, double az, double bx, double by, double bz, float w, float v, Colors c, float alpha, float beta) {
        float x = .22f * halo; line(GLOW, Sprites.STREAK, ax, ay, az, bx, by, bz, w * 5, v * 5, Colors.alpha(c.main, x * alpha), Colors.alpha(c.main, x * beta)); line(GLOW, Sprites.STREAK, ax, ay, az, bx, by, bz, w * 1.9f, v * 1.9f, Colors.alpha(c.main, .85f * alpha), Colors.alpha(c.main, .85f * beta)); line(GLOW, Sprites.STREAK, ax, ay, az, bx, by, bz, w * .7f, v * .7f, Colors.alpha(c.core, alpha), Colors.alpha(c.core, beta));
    }
    /** Ring of strips in the plane of the unit axes a and b; soft across its width. */
    public void ring(int layer, double x, double y, double z, V3 a, V3 b, double radius, float width, int argb, int parts, double from, double to) {
        double px = 0, py = 0, pz = 0;
        for (int i = 0; i <= parts; i++) {
            double t = from + (to - from) * i / parts, s = Math.sin(t) * radius, o = Math.cos(t) * radius, qx = x + a.x() * o + b.x() * s, qy = y + a.y() * o + b.y() * s, qz = z + a.z() * o + b.z() * s;
            if (i > 0) line(layer, Sprites.STREAK, px, py, pz, qx, qy, qz, width, width, argb, argb); px = qx; py = qy; pz = qz;
        }
    }
    public void ring(double x, double y, double z, V3 a, V3 b, double radius, float width, int argb) { ring(GLOW, x, y, z, a, b, radius, width, argb, 20, 0, Math.PI * 2); }
    /** Soft light with a bright middle. */
    public void glow(double x, double y, double z, float size, Colors c, float alpha) {
        sprite(GLOW, Sprites.GLOW, x, y, z, size * 2.4f, 0, Colors.alpha(c.main, .3f * alpha * halo)); sprite(GLOW, Sprites.GLOW, x, y, z, size, 0, Colors.alpha(c.main, .9f * alpha)); sprite(GLOW, Sprites.GLOW, x, y, z, size * .45f, 0, Colors.alpha(c.core, alpha));
    }
}
