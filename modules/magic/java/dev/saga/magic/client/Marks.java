package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.*;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.client.rendering.v1.level.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.*;
import net.minecraft.nbt.*;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Light drawn into the world: what Revelio shows, the fiery signs of Flagrate, the trail of Point Me, the crowd. All with the vanilla additive type, so shader packs know it. */
final class Marks {
    private Marks() {}
    private static List<BlockPos> shown = List.of(); private static long from, until; private static double range; private static Vec3 centre = Vec3.ZERO;
    private record Sign(String level, Vec3 at, int face, int color, int shape, long until) {}
    private static List<Sign> signs = List.of();
    static int light(BlockPos p) { ClientLevel l = Minecraft.getInstance().level; return l == null ? 15728880 : l.getBrightness(LightLayer.BLOCK, p) << 4 | l.getBrightness(LightLayer.SKY, p) << 20; }
    private static long now() { return Minecraft.getInstance().level.getGameTime(); }
    static void reveal(CompoundTag t) { shown = Arrays.stream(t.getLongArray("at").orElse(new long[0])).mapToObj(BlockPos::of).toList(); from = now(); until = from + t.getIntOr("ticks", 100); range = t.getDoubleOr("range", 16); centre = Minecraft.getInstance().player.position(); }
    static void needle(CompoundTag t) { Hud.needle = Arrays.stream(t.getLongArray("at").orElse(new long[0])).mapToObj(BlockPos::of).toList(); Hud.needleTill = now() + t.getIntOr("ticks", 100); Hud.distance = t.getBooleanOr("distance", false); Hud.trail = t.getBooleanOr("trail", false); Hud.needleColor = t.getStringOr("kind", "").equals("secret") ? 0xFF3FD7DE : 0xFFFFE9B0; }
    static void signs(CompoundTag t) {
        List<Sign> l = new ArrayList<>(); ListTag s = t.getListOrEmpty("signs"); long shift = now() - t.getLongOr("now", 0);
        for (int i = 0; i < s.size(); i++) { CompoundTag c = s.getCompoundOrEmpty(i); l.add(new Sign(c.getStringOr("level", ""), new Vec3(c.getDoubleOr("x", 0), c.getDoubleOr("y", 0), c.getDoubleOr("z", 0)), c.getIntOr("face", 1), c.getIntOr("color", -1), c.getIntOr("shape", 0), c.getLongOr("until", 0) + shift)); } signs = l;
    }
    static void clear() { shown = List.of(); signs = List.of(); }

    static void init() {
        LevelRenderEvents.COLLECT_SUBMITS.register(c -> {
            Minecraft mc = Minecraft.getInstance(); if (mc.level == null || mc.player == null) return; float pt = mc.getDeltaTracker().getGameTimeDeltaPartialTick(false); Vec3 cam = c.levelState().cameraRenderState.pos; long t = now(); float time = t + pt; String here = mc.level.dimension().identifier().toString(); Quidditch.crowd(c, pt);
            boolean reveal = t < until && !shown.isEmpty(), trail = Hud.trail && Hud.needleTill > t && !Hud.needle.isEmpty(); if (!reveal && !trail && signs.isEmpty()) return;
            PoseStack ps = c.poseStack(); ps.pushPose(); ps.translate(-cam.x, -cam.y, -cam.z); c.submitNodeCollector().submitCustomGeometry(ps, RenderTypes.lightning(), (p, v) -> {
                if (reveal) for (BlockPos b : shown) { float wave = (float) ((time - from) / 12 - Math.sqrt(b.distToCenterSqr(centre)) / Math.max(4, range)); float a = Math.clamp(wave * 3, 0, 1) * Math.clamp((until - time) / 20, 0, 1) * (0.75f + 0.25f * (float) Math.sin(time * 0.25)); if (a > 0) box(p, v, b, 0x3FD7DE, a); }
                if (trail) path(p, v, mc.player.getPosition(pt), Vec3.atCenterOf(Hud.needle.getFirst()), time);
                for (Sign s : signs) if (s.until > t && s.level.equals(here) && cam.distanceToSqr(s.at) < 96 * 96) sign(p, v, s, time);
            }); ps.popPose();
        });
    }
    private static void quad(PoseStack.Pose p, VertexConsumer v, Vec3 a, Vec3 b, Vec3 c, Vec3 d, int ca, int cb) { Vec3[] q = {a, b, c, d}; int[] k = {ca, ca, cb, cb}; for (int i = 0; i < 4; i++) v.addVertex(p, (float) q[i].x, (float) q[i].y, (float) q[i].z).setColor(k[i]); for (int i = 3; i >= 0; i--) v.addVertex(p, (float) q[i].x, (float) q[i].y, (float) q[i].z).setColor(k[i]); }
    private static int col(int rgb, float a) { return Math.clamp((int) (a * 255), 0, 255) << 24 | rgb & 0xFFFFFF; }
    /** Frames on all sides and a thin light above. */
    private static void box(PoseStack.Pose p, VertexConsumer v, BlockPos b, int rgb, float a) {
        double o = 0.02, w = 0.07; int on = col(rgb, a), off = col(rgb, a * 0.15f);
        for (Direction d : Direction.values()) { Vec3 n = new Vec3(d.getStepX(), d.getStepY(), d.getStepZ()), s = d.getAxis() == Direction.Axis.Y ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0), u = n.cross(s), m = Vec3.atCenterOf(b).add(n.scale(0.5 + o)); for (int i = 0; i < 4; i++) { Vec3 e = i < 2 ? s.scale(i == 0 ? 0.5 : -0.5) : u.scale(i == 2 ? 0.5 : -0.5), f = i < 2 ? u : s, in = e.scale(1 - 2 * w * 2); quad(p, v, m.add(e).add(f.scale(0.5)), m.add(e).subtract(f.scale(0.5)), m.add(in).subtract(f.scale(0.5 - w)), m.add(in).add(f.scale(0.5 - w)), on, off); } }
        Vec3 t = Vec3.atCenterOf(b).add(0, 0.55, 0); for (Vec3 s : new Vec3[]{new Vec3(0.05, 0, 0), new Vec3(0, 0, 0.05)}) quad(p, v, t.add(s), t.subtract(s), t.subtract(s).add(0, 1.6, 0), t.add(s).add(0, 1.6, 0), col(rgb, a * 0.8f), col(rgb, 0));
    }
    private static void path(PoseStack.Pose p, VertexConsumer v, Vec3 me, Vec3 to, float time) { Vec3 d = to.subtract(me); double n = Math.min(14, d.length()); d = d.normalize(); Vec3 s = new Vec3(-d.z, 0, d.x).normalize().scale(0.09); for (double k = 1.5 + time * 0.06 % 1; k < n; k += 1) { float a = (float) (Math.min(1, k - 1.4) * Math.min(1, (n - k) / 2)) * 0.8f; Vec3 c = me.add(d.scale(k)).add(0, 0.25, 0), f = d.scale(0.28); quad(p, v, c.add(s), c.subtract(s), c.add(f), c.add(f), col(Hud.needleColor, a), col(Hud.needleColor, 0)); } }
    /** Points in the plane of the wall, -1 to 1: arrow, cross, circle, eye. */
    private static final float[][][] SHAPES = {{{0, -0.9f, 0, 0.9f}, {0, 0.9f, -0.5f, 0.3f}, {0, 0.9f, 0.5f, 0.3f}}, {{-0.7f, -0.7f, 0.7f, 0.7f}, {-0.7f, 0.7f, 0.7f, -0.7f}}, ring(12, 0.75f, 0.75f), eye()};
    private static float[][] ring(int n, float rx, float ry) { float[][] r = new float[n][]; for (int i = 0; i < n; i++) { double a = i * 2 * Math.PI / n, b = (i + 1) * 2 * Math.PI / n; r[i] = new float[]{(float) Math.cos(a) * rx, (float) Math.sin(a) * ry, (float) Math.cos(b) * rx, (float) Math.sin(b) * ry}; } return r; }
    private static float[][] eye() { List<float[]> l = new ArrayList<>(List.of(ring(12, 0.85f, 0.45f))); l.addAll(List.of(ring(8, 0.22f, 0.22f))); return l.toArray(new float[0][]); }
    private static void sign(PoseStack.Pose p, VertexConsumer v, Sign s, float time) {
        Direction d = Direction.from3DDataValue(s.face); Vec3 n = new Vec3(d.getStepX(), d.getStepY(), d.getStepZ()), up = d.getAxis() == Direction.Axis.Y ? new Vec3(0, 0, -1) : new Vec3(0, 1, 0), right = up.cross(n); Vec3 m = s.at.add(n.scale(0.03)); float k = 0.55f; int i = 0;
        for (float[] l : SHAPES[Math.floorMod(s.shape, SHAPES.length)]) { Vec3 a = m.add(right.scale(l[0] * k)).add(up.scale(l[1] * k)), b = m.add(right.scale(l[2] * k)).add(up.scale(l[3] * k)), dir = b.subtract(a).normalize(), side = dir.cross(n); float fl = 0.8f + 0.2f * (float) Math.sin(time * 0.4 + i++ * 1.7); for (int q = 0; q < 3; q++) { double w = q == 0 ? 0.03 : q == 1 ? 0.075 : 0.18; int c = q == 0 ? col(0xFFFFFF, fl) : col(s.color, q == 1 ? 0.8f * fl : 0.22f * fl); Vec3 x = side.scale(w), e = n.scale(0.003 * (3 - q)); quad(p, v, a.add(x).add(e), a.subtract(x).add(e), b.subtract(x).add(e), b.add(x).add(e), c, c); } }
    }
}
