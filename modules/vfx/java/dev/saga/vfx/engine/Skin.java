package dev.saga.vfx.engine;

/** The surface of a body at this moment, so that a spell can lie on it, creep over it or come off it. Where the real surface is not known, a figure of boxes stands in. */
public final class Skin {
    private final float[] q; private final int n; private final double[] sum; private V3[] outs; public final V3 foot; public final double h, w;
    public Skin(Body b, float pt) {
        foot = b.at(pt); h = b.height(); w = b.width(); float[] s = b.skin(pt); if (s == null || s.length < 12) s = figure(foot, w, h, b.look(pt)); q = s; n = s.length / 12; sum = new double[n + 1];
        for (int i = 0; i < n; i++) { int k = i * 12; double ux = q[k + 6] - q[k], uy = q[k + 7] - q[k + 1], uz = q[k + 8] - q[k + 2], vx = q[k + 9] - q[k + 3], vy = q[k + 10] - q[k + 4], vz = q[k + 11] - q[k + 5], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; sum[i + 1] = sum[i] + Math.sqrt(x * x + y * y + z * z); }
    }
    /** The same surface for all effects of one frame. */
    public static Skin of(Painter p, Body b, float pt) { for (int i = 0; i < p.skins; i++) if (p.skinOf[i] == b) return p.skin[i]; Skin s = new Skin(b, pt); if (p.skins < p.skin.length) { p.skinOf[p.skins] = b; p.skin[p.skins++] = s; } return s; }
    public int faces() { return n; }
    /** A point of the surface and its outward direction; u 0..1 chooses the face by its size, a and b the place on it. The same numbers stay on the same part of the body while it moves. */
    public record Spot(V3 at, V3 out) {}
    public Spot spot(double u, double a, double b) {
        double t = u * sum[n]; int lo = 0, hi = n - 1; while (lo < hi) { int m = (lo + hi) >>> 1; if (sum[m + 1] < t) lo = m + 1; else hi = m; }
        V3 p = c(lo, 0).lerp(c(lo, 1), a).lerp(c(lo, 3).lerp(c(lo, 2), a), b); return new Spot(p, out(lo));
    }
    private V3 c(int f, int k) { int i = f * 12 + k * 3; return new V3(q[i], q[i + 1], q[i + 2]); }
    private V3 out(int f) { V3 a = c(f, 0), b = c(f, 1), d = c(f, 2), e = c(f, 3), m = d.sub(a).cross(e.sub(b)).norm(), mid = a.lerp(d, .5); V3 axis = new V3(mid.x() - foot.x(), 0, mid.z() - foot.z()); if (Math.abs(m.y()) < .8 ? m.dot(axis) < 0 : m.y() < 0 != mid.y() < foot.y() + h * .35) m = m.mul(-1); return m; }

    public interface Film { int at(V3 p, double height, float rim); }
    /** The whole surface once more as light, grow blocks outside it and moved by off; the colour is asked per corner. */
    public void film(Painter p, int layer, double grow, double scale, V3 off, Film film) {
        if (outs == null) { outs = new V3[n]; for (int i = 0; i < n; i++) outs[i] = out(i); }
        for (int i = 0; i < n; i++) { V3 m = outs[i]; V3[] k = new V3[4]; int[] col = new int[4]; int any = 0; V3 mid = foot.add(0, h * .5, 0);
            for (int j = 0; j < 4; j++) { V3 v = c(i, j); if (scale != 1) v = mid.add(v.sub(mid).mul(scale)); k[j] = v.add(m.mul(grow)).add(off); V3 o = v.sub(mid).norm().add(m).norm(); col[j] = film.at(v, (v.y() - foot.y()) / h, Solid.rim(p, k[j], o)); any |= col[j]; }
            if (any >>> 24 != 0) p.part(layer, Sprites.WHITE, .4f, .4f, .6f, .6f, k[0], k[1], k[2], k[3], col[0], col[1], col[2], col[3]); }
    }
    /** A crust of matter over the part of the body below height top (0..1). */
    public void crust(Painter p, int sprite, double grow, double top, int color, float alpha) {
        for (int i = 0; i < n; i++) { V3 a = c(i, 0), b = c(i, 1), d = c(i, 2), e = c(i, 3); double lim = foot.y() + top * h, lo = Math.min(Math.min(a.y(), b.y()), Math.min(d.y(), e.y())); if (lo > lim) continue; V3 m = out(i), g = m.mul(grow); V3[] k = {a, b, d, e}; for (int j = 0; j < 4; j++) { V3 v = k[j]; if (v.y() > lim) v = new V3(v.x(), lim, v.z()); k[j] = v.add(g); }
            Solid.face(p, sprite, k[0], k[1], k[2], k[3], k[0].lerp(k[2], .5).sub(m), Colors.alpha(color | 0xFF000000, alpha), true); }
    }

    private static float[] figure(V3 o, double w, double h, V3 look) {
        V3 f = new V3(look.x(), 0, look.z()).norm(), s = f.side(); double[][] b = {{0, .875, .23, .125, .22}, {0, .56, .24, .19, .13}, {-.35, .56, .1, .19, .11}, {.35, .56, .1, .19, .11}, {-.12, .185, .11, .185, .12}, {.12, .185, .11, .185, .12}}; float[] r = new float[b.length * 72]; int i = 0; w = Math.max(w, h * .3) / .6;
        for (double[] x : b) { double[][] cs = {{-1, -1, -1}, {1, -1, -1}, {1, 1, -1}, {-1, 1, -1}, {-1, -1, 1}, {1, -1, 1}, {1, 1, 1}, {-1, 1, 1}}; int[][] fs = {{0, 1, 2, 3}, {5, 4, 7, 6}, {4, 0, 3, 7}, {1, 5, 6, 2}, {3, 2, 6, 7}, {4, 5, 1, 0}};
            for (int[] q : fs) for (int c : q) { double a = (x[0] + cs[c][0] * x[2]) * w, d = cs[c][2] * x[4] * w; r[i++] = (float) (o.x() + s.x() * a + f.x() * d); r[i++] = (float) (o.y() + (x[1] + cs[c][1] * x[3]) * h); r[i++] = (float) (o.z() + s.z() * a + f.z() * d); } }
        return r;
    }
    public static float[] stand(V3 o, double w, double h, V3 look) { return figure(o, w, h, look); }
}
