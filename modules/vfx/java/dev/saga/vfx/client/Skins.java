package dev.saga.vfx.client;

import dev.saga.core.api.Saga;
import dev.saga.vfx.engine.V3;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.world.entity.Entity;

/** The real surface of a creature as it is drawn in this frame, for spells that lie on it. A few per frame; the others, and everything outside drawing, get the last one or the figure of boxes. */
final class Skins {
    private Skins() {}
    private static final int PER_FRAME = 6, FACES = 1200;
    private record Known(float[] faces) {}
    private static final Map<Integer, Known> NOW = new HashMap<>(); private static LevelRenderContext ctx; private static int asked; private static boolean broken;
    static void clear() { NOW.clear(); ctx = null; }
    /** A new picture begins. */
    static void frame(LevelRenderContext c, float pt) { NOW.clear(); ctx = c; asked = 0; }
    static void done() { ctx = null; NOW.clear(); }
    static float[] of(Entity e, float pt) {
        Known k = NOW.get(e.getId()); if (k != null) return k.faces; if (ctx == null || broken || asked++ >= PER_FRAME) return null;
        try {
            V3 cam = EntityBody.v(ctx.levelState().cameraRenderState.pos), at = EntityBody.v(e.getPosition(pt)); List<Reflections.Mesh> l = Reflections.record(e, cam, pt, ctx, at); int n = 0; for (Reflections.Mesh m : l) n += (m.n + 1) / 4; int step = 1 + n / FACES; float[] f = new float[(n / step + 1) * 12]; int i = 0, q = 0;
            for (Reflections.Mesh m : l) for (int a = 0; a + 3 <= m.n; a += 4) { if (q++ % step != 0 || i + 12 > f.length) continue; for (int j = 0; j < 4; j++) { int s = (a + j) * 8; f[i++] = (float) (m.v[s] + cam.x()); f[i++] = (float) (m.v[s + 1] + cam.y()); f[i++] = (float) (m.v[s + 2] + cam.z()); } }
            f = i == 0 ? null : java.util.Arrays.copyOf(f, i); NOW.put(e.getId(), new Known(f)); return f;
        } catch (RuntimeException | LinkageError x) { broken = true; Saga.LOG.warn("vfx: the surface of creatures cannot be read here, spells lie on a simple figure instead", x); return null; }
    }
}
