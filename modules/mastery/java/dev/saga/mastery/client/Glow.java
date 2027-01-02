package dev.saga.mastery.client;

import com.mojang.blaze3d.vertex.*;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;

/** Light without textures: quads of the vanilla additive type, so shader packs know them. Every shape has a core, a colour and a faint halo. */
final class Glow {
    private Glow() {}
    interface Shape { void draw(PoseStack.Pose p, VertexConsumer v); }
    static void submit(PoseStack ps, SubmitNodeCollector c, Shape s) { c.submitCustomGeometry(ps, RenderTypes.lightning(), s::draw); }
    static int alpha(int rgb, float a) { return Math.clamp((int) (a * 255), 0, 255) << 24 | rgb & 0xFFFFFF; }
    static void v(PoseStack.Pose p, VertexConsumer v, float x, float y, float z, int c) { v.addVertex(p, x, y, z).setColor(c); }
    /** Both sides, because the light is seen from everywhere. */
    static void quad(PoseStack.Pose p, VertexConsumer v, float[] a, float[] b, float[] c, float[] d, int ca, int cb, int cc, int cd) {
        v(p, v, a[0], a[1], a[2], ca); v(p, v, b[0], b[1], b[2], cb); v(p, v, c[0], c[1], c[2], cc); v(p, v, d[0], d[1], d[2], cd);
        v(p, v, d[0], d[1], d[2], cd); v(p, v, c[0], c[1], c[2], cc); v(p, v, b[0], b[1], b[2], cb); v(p, v, a[0], a[1], a[2], ca);
    }
    /** Soft disc in the xy plane: bright middle, clear edge. */
    static void disc(PoseStack.Pose p, VertexConsumer v, float r, int rgb, float a) {
        int mid = alpha(rgb, a), out = alpha(rgb, 0); int n = 12; for (int i = 0; i < n; i += 2) { double k = Math.PI * 2 * i / n, l = Math.PI * 2 * (i + 1) / n, m = Math.PI * 2 * (i + 2) / n; quad(p, v, new float[]{0, 0, 0}, at(k, r), at(l, r), at(m, r), mid, out, out, out); }
    }
    private static float[] at(double k, float r) { return new float[]{(float) Math.cos(k) * r, (float) Math.sin(k) * r, 0}; }
    /** Ring in the xy plane with soft edges. */
    static void ring(PoseStack.Pose p, VertexConsumer v, float r, float thick, int rgb, float a) {
        int n = 36, on = alpha(rgb, a), off = alpha(rgb, 0); for (int i = 0; i < n; i++) { double k = Math.PI * 2 * i / n, l = Math.PI * 2 * (i + 1) / n; quad(p, v, at(k, r - thick), at(l, r - thick), at(l, r), at(k, r), off, off, on, on); quad(p, v, at(k, r), at(l, r), at(l, r + thick), at(k, r + thick), on, on, off, off); }
    }
    static void star(PoseStack.Pose p, VertexConsumer v, float r, int rgb, float a) {
        int mid = alpha(rgb, a), out = alpha(rgb, 0); float t = r * 0.09f; for (int i = 0; i < 4; i++) { double k = Math.PI / 2 * i, l = k + Math.PI / 4; quad(p, v, new float[]{0, 0, 0}, new float[]{(float) Math.cos(l) * t * 1.6f, (float) Math.sin(l) * t * 1.6f, 0}, at(k, r), new float[]{(float) Math.cos(k - Math.PI / 4) * t * 1.6f, (float) Math.sin(k - Math.PI / 4) * t * 1.6f, 0}, mid, mid, out, mid); } disc(p, v, r * 0.35f, 0xFFFFFF, a);
    }
    static void face(PoseStack ps, CameraRenderState cam) { ps.rotate(cam.orientation); }
    static void flat(PoseStack ps) { ps.rotate(Axis.XP.rotationDegrees(90)); }
}
