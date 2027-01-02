package dev.saga.bosses.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.saga.bosses.entity.Curse;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * A curse in the air, as a solid thing: a long crystal that turns about its way, a shell of light round it, a hot thread behind it and torn smoke about that.
 * The killing curse has a form of its own: a jagged bolt with side branches, twice as long, and it throws green light on the ground below it.
 */
final class CurseRenderer extends EntityRenderer<Curse, CurseRenderer.State> {
    private static final int KILL = 0x38FF6A;
    static final class State extends EntityRenderState { Vec3[] path = {}; int color, seed; float size, spin, ground; boolean kill; }
    CurseRenderer(EntityRendererProvider.Context c) { super(c); }
    @Override public State createRenderState() { return new State(); }
    @Override public void extractRenderState(Curse e, State s, float pt) {
        super.extractRenderState(e, s, pt); s.color = e.color() & 0xFFFFFF; s.kill = s.color == KILL; s.size = s.kill ? 1.5f : e.size(); s.spin = e.tickCount + pt; s.seed = e.getId() * 31; Vec3 at = e.getPosition(pt); int n = 0; while (n < e.trail.length && e.trail[n] != null) n++; if (!s.kill) n = Math.min(n, 8);
        s.path = new Vec3[n + 1]; s.path[0] = new Vec3(0, 0.2, 0); for (int i = 0; i < n; i++) s.path[i + 1] = new Vec3(e.trail[i][0] - at.x, e.trail[i][1] - at.y, e.trail[i][2] - at.z);
        s.ground = -1; if (s.kill) { HitResult h = e.level().clip(new ClipContext(at.add(0, 0.2, 0), at.add(0, -5, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, e)); if (h.getType() != HitResult.Type.MISS) s.ground = (float) (at.y - h.getLocation().y); }
    }
    @Override public void submit(State s, PoseStack stack, SubmitNodeCollector out, CameraRenderState cam) {
        int n = s.path.length; Vec3 h = s.path[0], way = n > 1 ? h.subtract(s.path[n - 1]) : new Vec3(0, 0, 1); Vec3 d = way.lengthSqr() < 1e-6 ? new Vec3(0, 0, 1) : way.normalize();
        Vec3 r = d.cross(new Vec3(0, 1, 0)); Vec3 x = r.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : r.normalize(), y = x.cross(d);
        // torn smoke: small tumbling lumps, dark, they swell and thin out behind the curse
        out.submitCustomGeometry(stack, RenderTypes.debugQuads(), (pose, c) -> {
            for (int i = 1; i < n; i++) for (int k = 0; k < 2; k++) {
                int q = (int) Math.floor(s.spin) - i; double a = hash(s.seed, q, k) * 6.28, o = (0.10 + 0.035 * i) * s.size; float w = (0.07f + 0.02f * i) * s.size * (0.6f + (float) hash(s.seed, q, k + 5)), fade = 1 - i / (float) n;
                Vec3 m = s.path[i].add(x.scale(Math.cos(a) * o)).add(y.scale(Math.sin(a) * o)); double t = a + s.spin * 0.12; Vec3 u = x.scale(Math.cos(t)).add(d.scale(Math.sin(t))), v = d.scale(Math.cos(t)).subtract(x.scale(Math.sin(t)));
                box(pose, c, m, u.scale(w), y.scale(w), v.scale(w * 1.7), dark(s.color, k == 0 ? 0.20f : 0.36f), fade * 0.55f);
            }
        });
        out.submitCustomGeometry(stack, RenderTypes.lightning(), (pose, c) -> {
            Vec3[] p = s.kill ? jag(s, x, y, 0) : s.path;
            tube(pose, c, p, x, y, 0.13f * s.size, s.color, 0.34f); tube(pose, c, p, x, y, 0.05f * s.size, mix(s.color, 0.7f), 0.95f);
            if (s.kill) {
                tube(pose, c, jag(s, x, y, 9), x, y, 0.055f, s.color, 0.8f);
                for (int i = 1; i < n - 1; i += 2) { int q = (int) (s.spin / 2) + i * 7; double a = hash(s.seed, q, 3) * 6.28, l = 0.7 + 0.9 * hash(s.seed, q, 4); Vec3 o = x.scale(Math.cos(a)).add(y.scale(Math.sin(a))), b = p[i].add(o.scale(l * 0.5)).subtract(d.scale(0.12)), e = p[i].add(o.scale(l)).subtract(d.scale(0.5 * l)).add(y.scale(0.14)); tube(pose, c, new Vec3[]{p[i], b, e}, d, o.cross(d), 0.055f, mix(s.color, 0.45f), 0.9f); }
            }
            double t = s.spin * (s.kill ? 0.9 : 0.55), w = 0.10 * s.size, l = (s.kill ? 0.62 : 0.34) * s.size;
            gem(pose, c, h, turn(x, y, t).scale(w), turn(x, y, t + Math.PI / 2).scale(w), d.scale(l), 0xFFFFFF, 1); gem(pose, c, h, turn(x, y, -t * 0.6).scale(w * 2.1), turn(x, y, -t * 0.6 + Math.PI / 2).scale(w * 2.1), d.scale(l * 1.35), s.color, 0.5f);
            // splinters that circle the head
            for (int k = 0; k < 3; k++) { double a = -t * 0.8 + k * 2.094; Vec3 o = turn(x, y, a); gem(pose, c, h.add(o.scale(0.24 * s.size)).subtract(d.scale(0.12 * k * s.size)), o.scale(0.035 * s.size), d.cross(o).scale(0.035 * s.size), d.scale(0.15 * s.size), mix(s.color, 0.4f), 0.9f); }
            if (s.ground >= 0) { float f = 0.5f * (1 - s.ground / 5); Vec3 m = new Vec3(0, 0.03 - s.ground, 0); for (int ring = 0; ring < 2; ring++) for (int k = 0; k < 10; k++) { double a = k * Math.PI / 5, b = a + Math.PI / 5, R = ring == 0 ? 2.6 : 1.1; Vec3 A = m.add(Math.cos(a) * R, ring * 0.01, Math.sin(a) * R), B = m.add(Math.cos(b) * R, ring * 0.01, Math.sin(b) * R); v(pose, c, m, s.color, f); v(pose, c, B, s.color, 0); v(pose, c, A, s.color, 0); v(pose, c, m, s.color, f); } }
        });
        super.submit(s, stack, out, cam);
    }
    private static Vec3 turn(Vec3 x, Vec3 y, double a) { return x.scale(Math.cos(a)).add(y.scale(Math.sin(a))); }
    private static double hash(int seed, int a, int b) { int h = seed * 374761393 + a * 668265263 + b * 1274126177; h = (h ^ h >>> 13) * 1274126177; return ((h ^ h >>> 16) & 0xFFFF) / 65536.0; }
    private static int mix(int c, float w) { int r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255; return (int) (r + (255 - r) * w) << 16 | (int) (g + (255 - g) * w) << 8 | (int) (b + (255 - b) * w); }
    private static int dark(int c, float k) { return (int) ((c >> 16 & 255) * k) << 16 | (int) ((c >> 8 & 255) * k) << 8 | (int) ((c & 255) * k); }
    /** The way it came, broken into a bolt. It jumps to a new shape every second tick. */
    private static Vec3[] jag(State s, Vec3 x, Vec3 y, int salt) { Vec3[] p = s.path.clone(); int q = (int) (s.spin / 2); for (int i = 1; i < p.length; i++) { double k = salt == 0 ? 0.42 : 0.62; p[i] = p[i].add(x.scale((hash(s.seed, q + i, 1 + salt) - 0.5) * 2 * k)).add(y.scale((hash(s.seed, q + i, 2 + salt) - 0.5) * 2 * k)); } return p; }
    /** A three sided, pointed thread along a path. */
    private static void tube(PoseStack.Pose pose, VertexConsumer c, Vec3[] p, Vec3 x, Vec3 y, float w, int rgb, float a) {
        int n = p.length; for (int i = 1; i < n; i++) { float f = 1 - (i - 1) / (float) (n - 1), g = 1 - i / (float) (n - 1); for (int k = 0; k < 3; k++) { Vec3 o = turn(x, y, k * 2.094), q = turn(x, y, (k + 1) * 2.094); both(pose, c, p[i - 1].add(o.scale(w * f)), p[i - 1].add(q.scale(w * f)), p[i].add(q.scale(w * g)), p[i].add(o.scale(w * g)), rgb, a * f, a * g); } }
    }
    /** Eight faces round a centre: half axes x, y and the long one z. */
    private static void gem(PoseStack.Pose pose, VertexConsumer c, Vec3 m, Vec3 x, Vec3 y, Vec3 z, int rgb, float a) { Vec3[] r = {m.add(x), m.add(y), m.subtract(x), m.subtract(y)}; for (int k = 0; k < 4; k++) for (int e = -1; e <= 1; e += 2) { Vec3 t = m.add(z.scale(e < 0 ? -1.6 : 1)); both(pose, c, r[k], r[(k + 1) % 4], t, t, rgb, a, a * 0.7f); } }
    private static void box(PoseStack.Pose pose, VertexConsumer c, Vec3 m, Vec3 x, Vec3 y, Vec3 z, int rgb, float a) { Vec3[] v = {x, y, z}; for (int k = 0; k < 3; k++) for (int e = -1; e <= 1; e += 2) { Vec3 o = m.add(v[k].scale(e)), u = v[(k + 1) % 3], w = v[(k + 2) % 3].scale(e); v(pose, c, o.subtract(u).subtract(w), rgb, a); v(pose, c, o.add(u).subtract(w), rgb, a); v(pose, c, o.add(u).add(w), rgb, a); v(pose, c, o.subtract(u).add(w), rgb, a); } }
    private static void both(PoseStack.Pose pose, VertexConsumer c, Vec3 a, Vec3 b, Vec3 d, Vec3 e, int rgb, float f, float g) { v(pose, c, a, rgb, f); v(pose, c, b, rgb, f); v(pose, c, d, rgb, g); v(pose, c, e, rgb, g); v(pose, c, e, rgb, g); v(pose, c, d, rgb, g); v(pose, c, b, rgb, f); v(pose, c, a, rgb, f); }
    private static void v(PoseStack.Pose pose, VertexConsumer c, Vec3 p, int rgb, float a) { c.addVertex(pose, (float) p.x, (float) p.y, (float) p.z).setColor(MarkRenderer.shade(rgb, a)); }
    @Override protected AABB getBoundingBoxForCulling(Curse e, float pt) { return e.getBoundingBox().inflate(e.trail.length * 1.8); }
}
