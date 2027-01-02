package dev.saga.bosses.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.saga.bosses.entity.Mark;
import dev.saga.bosses.entity.Patch;
import dev.saga.core.api.Saga;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

/**
 * A sign on the ground. The edge says what to do (colour and pattern of Mark.Sense), the fill only what it is made of, and how soon: it grows until the blow falls.
 * The edge has a dark line on both sides, so that it is read on snow, grass and black stone. Blended, not added, so that it can be seen at noon too.
 */
final class MarkRenderer extends EntityRenderer<Mark, MarkRenderer.State> {
    static final class State extends EntityRenderState { float[] p = {}; int nu, nv, fill; float full, fade, time, reach, turn; Mark.Sense sense = Mark.Sense.STEP; Mark.Shape shape = Mark.Shape.CIRCLE; }
    private static final RenderType TYPE = RenderTypes.entityTranslucentEmissive(Saga.id("textures/entity/boss_mark.png"));
    /** How far the edge reaches inwards, in blocks. */
    private static float wide(Mark.Sense s) { return s == Mark.Sense.STEP ? 0.5f : 0.75f; }
    MarkRenderer(EntityRendererProvider.Context c) { super(c); }
    @Override public State createRenderState() { return new State(); }
    @Override public void extractRenderState(Mark e, State s, float pt) {
        super.extractRenderState(e, s, pt); double a = e.a(), b = e.b(); s.shape = e.shape(); s.sense = e.sense(); s.nu = Patch.across(s.shape, a, b); s.nv = Patch.along(s.shape, a, b); s.fill = e.color(); float t = e.tickCount + pt; s.time = t; s.full = Math.min(1, t / e.life()); s.fade = Math.min(1, t / 3) * (t > e.life() ? Math.max(0, 1 - (t - e.life()) / 6) : 1); s.reach = (float) a;
        // dots, bricks and teeth go round slowly; the edge of a danger stands still
        s.turn = s.sense == Mark.Sense.STEP || s.shape == Mark.Shape.LINE || s.shape == Mark.Shape.CONE ? 0 : t * (s.sense == Mark.Sense.GOAL ? 0.03f : 0.06f) % 1;
        s.p = new float[(s.nu + 1) * (s.nv + 1) * 3]; double[] o = new double[2]; int k = 0;
        for (int v = 0; v <= s.nv; v++) for (int u = 0; u <= s.nu; u++) { Patch.at(s.shape, a, b, e.yaw(), (u + s.turn) / s.nu, v / (double) s.nv, o); s.p[k++] = (float) o[0]; s.p[k++] = e.ground(o[0], o[1]); s.p[k++] = (float) o[1]; }
    }
    @Override public void submit(State s, PoseStack stack, SubmitNodeCollector out, CameraRenderState cam) {
        if (s.fade <= 0.01f || s.p.length == 0) return; float eye = (float) Math.atan2(cam.pos.x - s.x, cam.pos.z - s.z);
        out.submitCustomGeometry(stack, TYPE, (pose, c) -> {
            int w = s.nu + 1; boolean goal = s.sense == Mark.Sense.GOAL; float reach = s.full * s.nv, last = s.full > 0.85f && !goal ? 0.12f : 0; int soft = shade(s.fill, 0.15f * s.fade), full = shade(s.fill, (0.20f + 0.16f * s.full + last) * s.fade);
            for (int v = 0; v < s.nv; v++) for (int u = 0; u < s.nu; u++) { float in = goal ? 0 : Math.clamp(reach - v, 0, 1); if (in > 0) quad(pose, c, s.p, v * w + u, w, 0, in, full, 0.004f); if (in < 1 && !goal) quad(pose, c, s.p, v * w + u, w, in, 1, soft, 0); }
            int edge = shade(s.sense.color, 0.97f * s.fade); boolean line = s.shape == Mark.Shape.LINE, cone = s.shape == Mark.Shape.CONE;
            for (int u = 0; u < s.nu; u++) { band(pose, c, s, s.nv * w + u, s.nv * w + u + 1, -w, edge); if (line || s.shape == Mark.Shape.RING && s.sense == Mark.Sense.STEP) band(pose, c, s, u, u + 1, w, edge); }
            if (line || cone) for (int v = 0; v < s.nv; v++) { band(pose, c, s, v * w, v * w + w, 1, edge); band(pose, c, s, v * w + w - 1, v * w + w + w - 1, -1, edge); }
            if (goal) arrows(pose, c, s, eye);
        });
        super.submit(s, stack, out, cam);
    }
    /** One piece of the edge between two points of the grid, laid inwards (towards the point `in` steps further). */
    private static void band(PoseStack.Pose pose, VertexConsumer c, State s, int i, int j, int in, int col) {
        float[] p = s.p; int a = i * 3, b = j * 3, d = (j + in) * 3, e = (i + in) * 3; double long_ = Math.hypot(p[b] - p[a], p[b + 2] - p[a + 2]); if (long_ < 1e-3) return; float wide = Math.min(wide(s.sense), s.reach * 0.4f);
        double ld = Math.max(1e-3, Math.hypot(p[d] - p[b], p[d + 2] - p[b + 2])), le = Math.max(1e-3, Math.hypot(p[e] - p[a], p[e + 2] - p[a + 2])); float kd = (float) (wide / ld), ke = (float) (wide / le); if (kd > 1) kd = 1; if (ke > 1) ke = 1;
        int n = Math.max(1, (int) Math.round(long_ / 0.55)); float u0 = s.sense.ordinal() % 2 == 0 ? 0.5f : 0.75f, v0 = s.sense.ordinal() < 2 ? 0 : 0.25f, y = 0.014f;
        for (int k = 0; k < n; k++) {
            float f = k / (float) n, g = (k + 1) / (float) n, ax = mix(p[a], p[b], f), ay = mix(p[a + 1], p[b + 1], f), az = mix(p[a + 2], p[b + 2], f), bx = mix(p[a], p[b], g), by = mix(p[a + 1], p[b + 1], g), bz = mix(p[a + 2], p[b + 2], g);
            float ex = mix(p[a] + (p[e] - p[a]) * ke, p[b] + (p[d] - p[b]) * kd, f), ez = mix(p[a + 2] + (p[e + 2] - p[a + 2]) * ke, p[b + 2] + (p[d + 2] - p[b + 2]) * kd, f), dx = mix(p[a] + (p[e] - p[a]) * ke, p[b] + (p[d] - p[b]) * kd, g), dz = mix(p[a + 2] + (p[e + 2] - p[a + 2]) * ke, p[b + 2] + (p[d + 2] - p[b + 2]) * kd, g);
            put(pose, c, ax, ay + y, az, col, u0, v0); put(pose, c, bx, by + y, bz, col, u0 + 0.25f, v0); put(pose, c, dx, by + y, dz, col, u0 + 0.25f, v0 + 0.25f); put(pose, c, ex, ay + y, ez, col, u0, v0 + 0.25f);
        }
    }
    /** Three arrows that climb out of the middle of a place to go to; they look at whoever looks at them. */
    private static void arrows(PoseStack.Pose pose, VertexConsumer c, State s, float eye) {
        float rx = Mth.cos(eye), rz = -Mth.sin(eye), h = Math.min(0.8f, 0.32f + s.reach * 0.12f);
        for (int i = 0; i < 3; i++) { float k = (s.time / 40f + i / 3f) % 1, y = 1.1f + k * 1.7f, a = Mth.sin(k * Mth.PI) * s.fade; int col = shade(s.sense.color, a); put(pose, c, -rx * h, y + h * 1.6f, -rz * h, col, 0, 0.5f); put(pose, c, -rx * h, y, -rz * h, col, 0, 0.75f); put(pose, c, rx * h, y, rz * h, col, 0.25f, 0.75f); put(pose, c, rx * h, y + h * 1.6f, rz * h, col, 0.25f, 0.5f); }
    }
    static int shade(int rgb, float a) { return Math.clamp((int) (a * 255), 0, 255) << 24 | rgb & 0xFFFFFF; }
    /** Cell of the grid between v0 and v1 (0..1 inside the cell). */
    private static void quad(PoseStack.Pose pose, VertexConsumer c, float[] p, int i, int w, float v0, float v1, int col, float lift) {
        int a = i * 3, b = (i + 1) * 3, d = (i + w) * 3, e = (i + w + 1) * 3;
        put(pose, c, mix(p[a], p[d], v0), mix(p[a + 1], p[d + 1], v0) + lift, mix(p[a + 2], p[d + 2], v0), col, 0, v0 / 2); put(pose, c, mix(p[a], p[d], v1), mix(p[a + 1], p[d + 1], v1) + lift, mix(p[a + 2], p[d + 2], v1), col, 0, v1 / 2);
        put(pose, c, mix(p[b], p[e], v1), mix(p[b + 1], p[e + 1], v1) + lift, mix(p[b + 2], p[e + 2], v1), col, 0.5f, v1 / 2); put(pose, c, mix(p[b], p[e], v0), mix(p[b + 1], p[e + 1], v0) + lift, mix(p[b + 2], p[e + 2], v0), col, 0.5f, v0 / 2);
    }
    private static float mix(float a, float b, float k) { return a + (b - a) * k; }
    private static void put(PoseStack.Pose pose, VertexConsumer c, float x, float y, float z, int col, float u, float v) { c.addVertex(pose, x, y, z).setColor(col).setUv(u, v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(0xF000F0).setNormal(pose, 0, 1, 0); }
    @Override protected AABB getBoundingBoxForCulling(Mark e, float pt) { return e.getBoundingBox().inflate(e.a() + 1, 3, e.a() + 1); }
}
