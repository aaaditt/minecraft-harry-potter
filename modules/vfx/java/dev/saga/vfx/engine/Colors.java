package dev.saga.vfx.engine;

/** Main, core and edge colour of an effect, plus colour helpers. All values are ARGB. */
public final class Colors {
    public final int main, core, edge;
    public Colors(int main, int core, int edge) { this.main = main | 0xFF000000; this.core = core | 0xFF000000; this.edge = edge | 0xFF000000; }
    public static Colors of(int argb) { return new Colors(argb, mix(argb, 0xFFFFFFFF, .75f), scale(argb, .42f)); }

    public static int alpha(int argb, float f) { int a = Math.round((argb >>> 24) * f); return (a < 0 ? 0 : Math.min(a, 255)) << 24 | argb & 0xFFFFFF; }
    public static int scale(int argb, float f) { return argb & 0xFF000000 | c(argb >> 16, f) << 16 | c(argb >> 8, f) << 8 | c(argb, f); }
    private static int c(int v, float f) { return Math.clamp(Math.round((v & 255) * f), 0, 255); }
    public static int mix(int a, int b, float t) {
        t = Math.clamp(t, 0, 1); int r = 0;
        for (int s = 0; s < 32; s += 8) r |= Math.round((a >>> s & 255) + ((b >>> s & 255) - (a >>> s & 255)) * t) << s;
        return r;
    }
}
