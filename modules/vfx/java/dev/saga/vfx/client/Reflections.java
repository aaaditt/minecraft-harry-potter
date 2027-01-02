package dev.saga.vfx.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.saga.core.api.Saga;
import dev.saga.vfx.Net;
import dev.saga.vfx.engine.Colors;
import dev.saga.vfx.engine.Painter;
import dev.saga.vfx.engine.Sprites;
import dev.saga.vfx.engine.V3;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.Model;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/**
 * Mirrored entities in dark pools. The entity's own geometry is recorded, mirrored about the water, laid onto the surface as the eye would see it and cut at the
 * edge of the pool. Needs no second pass over the world, so it costs about as much as one more entity per pool. If anything goes wrong, a glyph shows place and facing.
 */
final class Reflections {
    private Reflections() {}
    private record Shown(int entity, List<BlockPos> pools, long until) {}
    private static final Map<Integer, Shown> SHOWN = new HashMap<>();
    private static final double HALF = 2.5, RANGE = 24;
    private static boolean plain; private static int empty;

    static void clear() { SHOWN.clear(); PAST.clear(); }
    static void set(Net.Reflect m) { Minecraft mc = Minecraft.getInstance(); if (mc.level == null) return; if (m.ticks() <= 0) SHOWN.remove(m.entity()); else SHOWN.put(m.entity(), new Shown(m.entity(), m.pools(), mc.level.getGameTime() + m.ticks())); }
    static void tick(ClientLevel l) { if (!SHOWN.isEmpty()) SHOWN.values().removeIf(s -> l.getGameTime() > s.until); remember(l); }
    private static double surface(ClientLevel l, BlockPos p) { var f = l.getFluidState(p); return p.getY() + (f.isEmpty() ? l.getBlockState(p).isAir() ? 0 : 1 : f.getHeight(l, p)); }

    // ---- recording
    /** One recorded surface: x y z u v nx ny nz per vertex, relative to the camera; color, light, overlay beside it. */
    static final class Mesh implements VertexConsumer {
        final RenderType type; float[] v = new float[8 * 512]; int[] c = new int[3 * 512]; int n = -1; Mesh(RenderType t) { type = t; }
        @Override public VertexConsumer addVertex(float x, float y, float z) { n++; if ((n + 1) * 8 > v.length) { v = java.util.Arrays.copyOf(v, v.length * 2); c = java.util.Arrays.copyOf(c, c.length * 2); } int i = n * 8; v[i] = x; v[i + 1] = y; v[i + 2] = z; v[i + 6] = 1; c[n * 3] = -1; c[n * 3 + 1] = 0; c[n * 3 + 2] = 0xA0000; return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { return setColor(a << 24 | r << 16 | g << 8 | b); }
        @Override public VertexConsumer setColor(int argb) { c[n * 3] = argb; return this; }
        @Override public VertexConsumer setUv(float a, float b) { v[n * 8 + 3] = a; v[n * 8 + 4] = b; return this; }
        @Override public VertexConsumer setUv1(int a, int b) { c[n * 3 + 2] = a & 0xFFFF | b << 16; return this; }
        @Override public VertexConsumer setUv2(int a, int b) { c[n * 3 + 1] = a & 0xFFFF | b << 16; return this; }
        @Override public VertexConsumer setUv3(float a, float b) { return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { v[n * 8 + 5] = x; v[n * 8 + 6] = y; v[n * 8 + 7] = z; return this; }
        @Override public VertexConsumer setLineWidth(float w) { return this; }
    }
    private static final int MAX_VERTICES = 72000;
    /** Stands in for the game's collector and keeps the vertices of models and custom geometry; name tags, shadows and flames are left out. */
    @SuppressWarnings({"unchecked", "rawtypes"})
    static List<Mesh> record(Entity e, V3 cam, float pt, LevelRenderContext ctx, V3 at) {
        List<Mesh> out = new ArrayList<>(); SubmitNodeCollector[] self = new SubmitNodeCollector[1];
        InvocationHandler h = (proxy, m, a) -> {
            if (m.getDeclaringClass() == Object.class) return switch (m.getName()) { case "hashCode" -> System.identityHashCode(proxy); case "equals" -> proxy == a[0]; default -> "saga recorder"; };
            if (m.getName().equals("order")) return self[0];
            if (m.getName().equals("submitModel") && a.length == 9 && a[0] instanceof Model model && a[3] instanceof RenderType t) { model.setupAnim(a[1]); Mesh x = new Mesh(t); model.renderToBuffer((PoseStack) a[2], x, (Integer) a[4], (Integer) a[5], (Integer) a[6]); out.add(x); return null; }
            if (m.getName().equals("submitCustomGeometry") && a[1] instanceof RenderType t) { Mesh x = new Mesh(t); ((SubmitNodeCollector.CustomGeometryRenderer) a[2]).render(((PoseStack) a[0]).last(), x); out.add(x); return null; }
            if (m.isDefault()) try { return InvocationHandler.invokeDefault(proxy, m, a); } catch (InvocationTargetException x) { throw x.getCause(); }
            return m.getReturnType().isInstance(proxy) ? proxy : null;
        };
        self[0] = (SubmitNodeCollector) Proxy.newProxyInstance(Reflections.class.getClassLoader(), new Class<?>[]{SubmitNodeCollector.class}, h);
        var d = Minecraft.getInstance().getEntityRenderDispatcher(); var s = d.extractEntity(e, pt); d.submit(s, ctx.levelState().cameraRenderState, at.x() - cam.x(), at.y() - cam.y(), at.z() - cam.z(), new PoseStack(), self[0]);
        out.removeIf(x -> x.n < 3 || x.type.format().getVertexSize() == 0 || !x.type.primitiveTopology().name().equals("QUADS")); return out;
    }

    // ---- drawing
    static void draw(LevelRenderContext ctx, float pt) {
        if (SHOWN.isEmpty() && !hasMirrors()) return; Minecraft mc = Minecraft.getInstance(); ClientLevel l = mc.level; V3 cam = EntityBody.v(ctx.levelState().cameraRenderState.pos);
        try {
            if (!plain) for (Shown s : SHOWN.values()) {
                Entity e = l.getEntity(s.entity); if (e == null || e.isInvisible()) continue; Map<Double, List<BlockPos>> levels = new HashMap<>(); // one recording serves all pools
                for (BlockPos p : s.pools) if (p.distToCenterSqr(cam.x(), cam.y(), cam.z()) < RANGE * RANGE) { double y = surface(l, p); if (cam.y() > y + .05) levels.computeIfAbsent(y, k -> new ArrayList<>()).add(p); }
                if (levels.isEmpty()) continue; List<Mesh> mesh = record(e, cam, pt, ctx, EntityBody.v(e.getPosition(pt))); int total = 0; for (Mesh m : mesh) total += m.n + 1; if (total == 0) { if (++empty > 40) { plain = true; Saga.LOG.warn("vfx: {} leaves nothing to mirror, showing signs instead", e.getType()); } continue; } if (total > MAX_VERTICES) { plain = true; Saga.LOG.warn("vfx: {} has {} vertices, too many to mirror, showing signs instead", e.getType(), total); break; } empty = 0; float t = l.getGameTime() % 24000 + pt;
                for (Mesh m : mesh) ctx.submitNodeCollector().submitCustomGeometry(ctx.poseStack(), m.type, (pose, out) -> levels.forEach((y, list) -> { for (BlockPos p : list) pool(pose, out, m, cam, y - cam.y(), p.getX() + .5 - cam.x(), p.getZ() + .5 - cam.z(), t); }));
            }
            mirrors(ctx, cam, pt);
        } catch (RuntimeException | LinkageError x) { plain = true; Saga.LOG.warn("vfx: mirrored pictures are not possible here, showing signs instead", x); }
    }
    private static final int STRIDE = 8;
    /** w = height of the water, x and z = middle of the pool; all relative to the eye, which is the origin. */
    static void pool(PoseStack.Pose pose, VertexConsumer out, Mesh m, V3 cam, double w, double px, double pz, float t) {
        float[] a = new float[STRIDE * 12], b = new float[STRIDE * 12];
        for (int q = 0; q + 3 <= m.n; q += 4) {
            int s0 = q * 8; double y0 = 2 * w - m.v[s0 + 1]; if (y0 < w) { double k0 = w / y0; if (Math.abs(m.v[s0] * k0 - px) > HALF + 1.5 || Math.abs(m.v[s0 + 2] * k0 - pz) > HALF + 1.5) continue; } // far from this pool
            boolean ok = true; int n = 4;
            for (int i = 0; i < 4; i++) {
                int s = (q + i) * 8, d = i * STRIDE; double x = m.v[s], y = 2 * w - m.v[s + 1], z = m.v[s + 2]; if (y > w - .01) { ok = false; break; } // was below the water
                double k = w / y, deep = Math.sqrt(x * x + y * y + z * z); k *= 1 - .012 / (1 + deep * .25); // nearer parts lie a hair higher, which keeps their order
                double rx = x * k, rz = z * k, wx = rx + cam.x(), wz = rz + cam.z(); a[d] = (float) (rx + Math.sin(wz * 5 + t * .13) * .035); a[d + 1] = (float) (y * k); a[d + 2] = (float) (rz + Math.sin(wx * 6 + t * .11) * .035); a[d + 3] = m.v[s + 3]; a[d + 4] = m.v[s + 4]; a[d + 5] = m.v[s + 5]; a[d + 6] = -m.v[s + 6]; a[d + 7] = m.v[s + 7];
            }
            if (!ok) continue; int col = m.c[q * 3]; col = Colors.mix(Colors.scale(col, .62f), col & 0xFF000000 | 0x24465A, .25f);
            for (int e = 0; e < 4 && n > 0; e++) { n = cut(a, n, b, e < 2 ? 0 : 2, e % 2 == 0 ? 1 : -1, (e < 2 ? px : pz)); float[] h = a; a = b; b = h; }
            for (int i = 1; i + 1 < n; i++) { put(pose, out, a, 0, col, m.c, q); put(pose, out, a, i, col, m.c, q); put(pose, out, a, i + 1, col, m.c, q); put(pose, out, a, i + 1, col, m.c, q); }
            // mirroring turns every face round; both sides are written so that culled types show too
            for (int i = 1; i + 1 < n; i++) { put(pose, out, a, 0, col, m.c, q); put(pose, out, a, i + 1, col, m.c, q); put(pose, out, a, i, col, m.c, q); put(pose, out, a, i, col, m.c, q); }
        }
    }
    private static void put(PoseStack.Pose pose, VertexConsumer out, float[] a, int i, int col, int[] c, int q) { int s = i * STRIDE; out.addVertex(pose, a[s], a[s + 1], a[s + 2]).setColor(col).setUv(a[s + 3], a[s + 4]).setOverlay(c[q * 3 + 2]).setLight(c[q * 3 + 1]).setNormal(pose, a[s + 5], a[s + 6], a[s + 7]); }
    /** Keeps the part with sign * (value - middle) at most HALF. Package-private for the test. */
    static int cut(float[] in, int n, float[] out, int axis, int sign, double middle) {
        int m = 0; for (int i = 0; i < n; i++) { int p = i * STRIDE, q = (i + 1) % n * STRIDE; double a = HALF - sign * (in[p + axis] - middle), b = HALF - sign * (in[q + axis] - middle); if (a >= 0) { System.arraycopy(in, p, out, m++ * STRIDE, STRIDE); } if (a >= 0 != b >= 0) { float k = (float) (a / (a - b)); int d = m++ * STRIDE; for (int j = 0; j < STRIDE; j++) out[d + j] = in[p + j] + (in[q + j] - in[p + j]) * k; } } return m;
    }

    /** The stand-in: an eye and a coil that slide over the pool under the entity's mirrored place. */
    static void glyphs(Painter p, float pt) {
        if (!plain || SHOWN.isEmpty()) return; ClientLevel l = Minecraft.getInstance().level;
        for (Shown s : SHOWN.values()) { Entity e = l.getEntity(s.entity); if (e == null) continue; V3 a = EntityBody.v(e.getPosition(pt)), look = EntityBody.v(e.getViewVector(pt));
            for (BlockPos b : s.pools) { V3 c = new V3(b.getX() + .5, surface(l, b), b.getZ() + .5); if (c.sub(new V3(p.cx, p.cy, p.cz)).len() > RANGE) continue; double y = 2 * c.y() - a.y() - e.getEyeHeight(), k = (p.cy - c.y()) / Math.max(.01, p.cy - y), x = p.cx + (a.x() - p.cx) * k, z = p.cz + (a.z() - p.cz) * k; if (Math.abs(x - c.x()) > 2.2 || Math.abs(z - c.z()) > 2.2) continue; float r = (float) Math.atan2(look.x(), -look.z());
                p.ground(Painter.GLOW, Sprites.COIL, x, c.y() + .02, z, .8f, r, 0xB06FBFA8); p.ground(Painter.GLOW, Sprites.EYE, x + look.x() * .7, c.y() + .03, z + look.z() * .7, .4f, r, 0xFFE8D060); } }
    }

    // ---- late mirrors: attach "late_mirror" to any entity standing in front of a wall, looking out of the glass
    private record Pose(Vec3 at, float yaw, float pitch, float head) {}
    private static final ArrayDeque<Pose> PAST = new ArrayDeque<>(); private static final int LATE = 10;
    private static boolean hasMirrors() { return Effects.with("late_mirror").iterator().hasNext(); }
    private static void remember(ClientLevel l) { var p = Minecraft.getInstance().player; if (p == null || !hasMirrors()) { PAST.clear(); return; } PAST.addLast(new Pose(p.position(), p.yBodyRot, p.getXRot(), p.getYHeadRot())); while (PAST.size() > LATE + 1) PAST.removeFirst(); }
    /** The viewer, half a second late, mirrored behind a glass of 2 by 3 blocks; what lies outside the frame is not drawn. */
    private static void mirrors(LevelRenderContext ctx, V3 cam, float pt) {
        var p = Minecraft.getInstance().player; if (p == null || PAST.size() <= LATE) return; Iterator<Pose> i = PAST.iterator(); Pose a = i.next(), b = i.next();
        for (Entity g : Effects.with("late_mirror")) {
            Vec3 n = Vec3.directionFromRotation(0, g.getYRot()); V3 q = EntityBody.v(g.position()), f = EntityBody.v(n); double eye = cam.sub(q).dot(f); if (eye < .1 || eye > 12) continue;
            Vec3 now = a.at.lerp(b.at, pt); float body = p.yBodyRot, bodyO = p.yBodyRotO, head = p.yHeadRot, headO = p.yHeadRotO, x = p.getXRot(), xO = p.xRotO; List<Mesh> mesh;
            try { p.yBodyRot = p.yBodyRotO = a.yaw; p.yHeadRot = p.yHeadRotO = a.head; p.setXRot(a.pitch); p.xRotO = a.pitch; mesh = record(p, cam, pt, ctx, EntityBody.v(now)); } finally { p.yBodyRot = body; p.yBodyRotO = bodyO; p.yHeadRot = head; p.yHeadRotO = headO; p.setXRot(x); p.xRotO = xO; }
            V3 side = f.side(), o = q.sub(cam); for (Mesh m : mesh) ctx.submitNodeCollector().submitCustomGeometry(ctx.poseStack(), m.type, (pose, out) -> glass(pose, out, m, o, f, side));
        }
    }
    private static void glass(PoseStack.Pose pose, VertexConsumer out, Mesh m, V3 o, V3 f, V3 side) {
        float[] a = new float[STRIDE * 4];
        for (int q = 0; q + 3 <= m.n; q += 4) { boolean ok = true;
            for (int i = 0; i < 4 && ok; i++) { int s = (q + i) * 8, d = i * STRIDE; V3 v = new V3(m.v[s], m.v[s + 1], m.v[s + 2]); double h = v.sub(o).dot(f); if (h < .02) { ok = false; break; } V3 r = v.sub(f.mul(2 * h)); double k = o.dot(f) / r.dot(f), deep = r.len(); k *= 1 - .01 / (1 + deep * .3); V3 w = r.mul(k), c = w.sub(o); if (Math.abs(c.dot(side)) > 1 || c.y() < 0 || c.y() > 3) ok = false; System.arraycopy(m.v, s, a, d, 8); a[d] = (float) w.x(); a[d + 1] = (float) w.y(); a[d + 2] = (float) w.z(); }
            if (!ok) continue; int col = Colors.scale(m.c[q * 3], .8f); for (int i = 0; i < 4; i++) put(pose, out, a, i, col, m.c, q); for (int i = 3; i >= 0; i--) put(pose, out, a, i, col, m.c, q); }
    }
}
