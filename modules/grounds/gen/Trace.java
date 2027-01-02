import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.stream.IntStream;

/** The slow part of render.py: walks rays through the block grid on all processor cores. Reads one scene file, then "march in out" lines from standard input. Same rules as Scene.march. */
public final class Trace {
    static int nx, ny, nz, ns; static short[] A; static byte[] D, tex; static int[] off, bt; static float[] box, mat, sh, cross; static byte[] nf, tilt;
    static ByteBuffer map(String f) throws IOException { try (FileChannel c = FileChannel.open(Path.of(f))) { ByteBuffer b = ByteBuffer.allocate((int) c.size()).order(ByteOrder.LITTLE_ENDIAN); while (b.hasRemaining() && c.read(b) >= 0); return b.flip().order(ByteOrder.LITTLE_ENDIAN); } }
    static float[] fl(ByteBuffer b, int n) { float[] r = new float[n]; b.asFloatBuffer().get(r); b.position(b.position() + 4 * n); return r; }
    static int[] in(ByteBuffer b, int n) { int[] r = new int[n]; b.asIntBuffer().get(r); b.position(b.position() + 4 * n); return r; }
    static byte[] by(ByteBuffer b, int n) { byte[] r = new byte[n]; b.get(r); return r; }
    public static void main(String[] a) throws Exception {
        ByteBuffer b = map(a[0]); nx = b.getInt(); ny = b.getInt(); nz = b.getInt(); ns = b.getInt(); int nbox = b.getInt(), nt = b.getInt();
        A = new short[nx * ny * nz]; b.asShortBuffer().get(A); b.position(b.position() + 2 * A.length); D = by(b, A.length); off = in(b, ns + 1); box = fl(b, nbox * 6); bt = in(b, nbox * 6); mat = fl(b, nbox * 9); sh = fl(b, nbox * 3); cross = fl(b, ns * 3); nf = by(b, nbox * 6); tilt = by(b, nbox); tex = by(b, nt * 4096);
        System.out.println("ready"); System.out.flush();
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in)); String l;
        while ((l = in.readLine()) != null) {
            String[] q = l.split("\\|"); ByteBuffer r = map(q[0]); int n = r.getInt(); boolean any = r.getInt() != 0; float tmax = r.getFloat(); float[] lo = fl(r, 3), hi = fl(r, 3), o = fl(r, n * 3), d = fl(r, n * 3);
            ByteBuffer out = ByteBuffer.allocate(n * 24).order(ByteOrder.LITTLE_ENDIAN); int step = 2048;
            IntStream.range(0, (n + step - 1) / step).parallel().forEach(k -> { double[] w = new double[16]; for (int i = k * step; i < Math.min(n, (k + 1) * step); i++) ray(i, o, d, lo, hi, tmax, any, out, w); });
            try (FileChannel c = FileChannel.open(Path.of(q[1]), StandardOpenOption.CREATE, StandardOpenOption.WRITE, StandardOpenOption.TRUNCATE_EXISTING)) { while (out.hasRemaining()) c.write(out); }
            System.out.println("done"); System.out.flush();
        }
    }
    static double nz(double v) { return Math.abs(v) < 1e-6 ? 1e-6 : v; }
    static void ray(int i, float[] o, float[] dd, float[] lo, float[] hi, float tmax, boolean any, ByteBuffer out, double[] w) {
        double ox = o[3 * i], oy = o[3 * i + 1], oz = o[3 * i + 2], dx = nz(dd[3 * i]), dy = nz(dd[3 * i + 1]), dz = nz(dd[3 * i + 2]), ix = 1 / dx, iy = 1 / dy, iz = 1 / dz;
        double t0 = Math.max(0, Math.max(Math.min((lo[0] - ox) * ix, (hi[0] - ox) * ix), Math.max(Math.min((lo[1] - oy) * iy, (hi[1] - oy) * iy), Math.min((lo[2] - oz) * iz, (hi[2] - oz) * iz)))) + 1e-3;
        double t1 = Math.min(tmax, Math.min(Math.max((lo[0] - ox) * ix, (hi[0] - ox) * ix), Math.min(Math.max((lo[1] - oy) * iy, (hi[1] - oy) * iy), Math.max((lo[2] - oz) * iz, (hi[2] - oz) * iz))));
        double t = t0, past = -1, T = Double.POSITIVE_INFINITY; int F = 0, last = -1, id = 0; double r = 1, g = 1, b = 1; boolean first = true;
        march:
        for (int step = 0; step < 3000 && t < t1; step++) {
            int cx = Math.clamp((int) Math.floor(ox + dx * t), 0, nx - 1), cy = Math.clamp((int) Math.floor(oy + dy * t), 0, ny - 1), cz = Math.clamp((int) Math.floor(oz + dz * t), 0, nz - 1), at = (cx * ny + cy) * nz + cz, D_ = D[at];
            double tn = Math.min((cx + (dx > 0 ? 1 : 0) - ox) * ix, Math.min((cy + (dy > 0 ? 1 : 0) - oy) * iy, (cz + (dz > 0 ? 1 : 0) - oz) * iz)) + 1e-3; if (D_ > 1) tn = Math.max(tn, t + D_ - 1);
            if (D_ == 0) {
                int k = A[at] & 0xffff; double rx = ox - cx, ry = oy - cy, rz = oz - cz;
                for (int guard = 0; guard < 64; guard++) {
                    double best = Double.POSITIVE_INFINITY; int bf = 0, btx = -1, px = 0; double from = Math.max(first ? 0 : t - .02, past);
                    for (int q = off[k]; q < off[k + 1]; q++) {
                        double ax = rx, ay = ry, az = rz, ex = dx, ey = dy, ez = dz; int m = q * 9;
                        if (tilt[q] != 0) {
                            ax = mat[m] * rx + mat[m + 1] * ry + mat[m + 2] * rz + sh[q * 3]; ay = mat[m + 3] * rx + mat[m + 4] * ry + mat[m + 5] * rz + sh[q * 3 + 1]; az = mat[m + 6] * rx + mat[m + 7] * ry + mat[m + 8] * rz + sh[q * 3 + 2];
                            ex = nz(mat[m] * dx + mat[m + 1] * dy + mat[m + 2] * dz); ey = nz(mat[m + 3] * dx + mat[m + 4] * dy + mat[m + 5] * dz); ez = nz(mat[m + 6] * dx + mat[m + 7] * dy + mat[m + 8] * dz);
                        }
                        int B = q * 6; double nX = (box[B] - ax) / ex, fX = (box[B + 3] - ax) / ex, nY = (box[B + 1] - ay) / ey, fY = (box[B + 4] - ay) / ey, nZ = (box[B + 2] - az) / ez, fZ = (box[B + 5] - az) / ez, s;
                        if (nX > fX) { s = nX; nX = fX; fX = s; } if (nY > fY) { s = nY; nY = fY; fY = s; } if (nZ > fZ) { s = nZ; nZ = fZ; fZ = s; }
                        int axis = nX >= nY && nX >= nZ ? 0 : nY >= nZ ? 1 : 2; double tt = axis == 0 ? nX : axis == 1 ? nY : nZ;
                        if (tt > Math.min(fX, Math.min(fY, fZ)) + 1e-5 || tt <= from || tt >= best || tt <= 0 || tt >= tn + .02) continue;
                        int f = axis * 2 + ((axis == 0 ? ex : axis == 1 ? ey : ez) < 0 ? 1 : 0), tx = bt[B + f]; if (tx < 0) continue;
                        double hx = (ax + ex * tt - box[B]) / Math.max(box[B + 3] - box[B], 1e-4), hy = (ay + ey * tt - box[B + 1]) / Math.max(box[B + 4] - box[B + 1], 1e-4), hz = (az + ez * tt - box[B + 2]) / Math.max(box[B + 5] - box[B + 2], 1e-4);
                        double u = c01(axis == 0 ? hz : hx), v = c01(axis == 1 ? hz : 1 - c01(hy)); if (f == 4 || f == 1) u = .9999 - u; int p = tx * 4096 + ((int) (Math.max(v, 0) * 32) * 32 + (int) (Math.max(u, 0) * 32)) * 4;
                        if ((tex[p + 3] & 255) <= 25) continue;
                        best = tt; bf = nf[B + f]; btx = tx; px = p;
                    }
                    if (cross[k * 3] >= 0) for (int sg = 0; sg < 2; sg++) {
                        double den = nz(dx + (sg == 1 ? dz : -dz)), tt = (sg - (rx + (sg == 1 ? rz : -rz))) / den, hx = rx + dx * tt, hy = ry + dy * tt, hz = rz + dz * tt; if (hx < 0 || hx >= 1 || hy < 0 || hy >= 1 || hz < 0 || hz >= 1 || tt >= best || tt <= 0 || tt <= past) continue;
                        int p = (int) cross[k * 3] * 4096 + ((int) (c01(1 - hy) * 32) * 32 + (int) (hx * 32)) * 4; if ((tex[p + 3] & 255) <= 76) continue; best = tt; bf = 3; btx = (int) cross[k * 3]; px = p | 3; px -= 3;
                    }
                    if (best == Double.POSITIVE_INFINITY) break;
                    double al = (tex[px + 3] & 255) / 255.0, R = (tex[px] & 255) / 255.0, G = (tex[px + 1] & 255) / 255.0, U = (tex[px + 2] & 255) / 255.0;
                    if (al < .95 && !(cross[k * 3] >= 0 && btx == (int) cross[k * 3])) {
                        if (!any && last != btx) { r *= (1 - al + al * R) * .92; g *= (1 - al + al * G) * .92; b *= (1 - al + al * U) * .92; }
                        last = btx; past = best + .0015; continue;
                    }
                    T = best; F = bf; id = k; if (!any) { r *= R; g *= G; b *= U; } break march;
                }
            }
            t = tn; first = false;
        }
        int q = i * 24; out.putFloat(q, (float) T); out.putInt(q + 4, F); out.putInt(q + 8, id); out.putFloat(q + 12, (float) r); out.putFloat(q + 16, (float) g); out.putFloat(q + 20, (float) b);
    }
    static double c01(double v) { return v < 0 ? 0 : v > .9999 ? .9999 : v; }
}
