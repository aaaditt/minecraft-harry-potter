package dev.saga.grounds.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.grounds.Props;
import dev.saga.grounds.PropParts;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.BlockModelRenderState;
import net.minecraft.client.renderer.block.BlockModelResolver;
import net.minecraft.client.renderer.block.model.BlockDisplayContext;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.Vec3;

/** Draws the moving part of a sign, flag or clock with the ordinary block models, turned by the time of day and the world's clock. Far away the parts hang still. */
final class MovingPropRenderer implements BlockEntityRenderer<BlockEntity, MovingPropRenderer.State> {
    static final class State extends BlockEntityRenderState {
        final BlockModelRenderState[] parts = {new BlockModelRenderState(), new BlockModelRenderState(), new BlockModelRenderState(), new BlockModelRenderState(), new BlockModelRenderState(), new BlockModelRenderState()};
        String kind = ""; int count; float turn, time, seed, hour, minute; boolean still;
    }
    private static final int NEAR = 24 * 24;
    private final BlockModelResolver models; private final BlockDisplayContext plain = BlockDisplayContext.create();
    MovingPropRenderer(BlockEntityRendererProvider.Context c) { models = c.blockModelResolver(); }

    @Override public State createRenderState() { return new State(); }
    @Override public int getViewDistance() { return 128; }
    @Override public boolean shouldRenderOffScreen() { return true; }          // a flag reaches three blocks from its pole
    @Override public void extractRenderState(BlockEntity e, State s, float part, Vec3 eye, ModelFeatureRenderer.CrumblingOverlay crack) {
        BlockEntityRenderState.extractBase(e, s, crack);
        var p = PropParts.of(e.getBlockState()); s.kind = p.kind(); s.count = 0; s.turn = -p.facing().toYRot() + 180;
        var l = e.getLevel(); var at = e.getBlockPos(); if (l == null) return;
        s.still = eye.distanceToSqr(at.getX() + 0.5, at.getY() + 0.5, at.getZ() + 0.5) > (p.kind().equals("flag") ? NEAR * 16 : NEAR);
        s.time = l.getGameTime() % 72000 + part; s.seed = (at.getX() * 31 + at.getZ() * 17 & 255) / 40f;
        long day = Math.floorMod(l.getDefaultClockTime() + 6000, 24000L); s.hour = day % 12000 / 12000f * 360; s.minute = day % 1000 / 1000f * 360;
        switch (p.kind()) {
            case "sign" -> add(s, "shop_sign_body", p.look());
            case "flag" -> { for (int i = 0; i < 6; i++) add(s, "house_flag_cloth", p.look() * 6 + i); }
            case "clock" -> { add(s, "clock_hand", 0); add(s, "clock_hand", 1); }
            default -> { }
        }
    }
    private void add(State s, String id, int look) { models.update(s.parts[s.count++], PropParts.state(Props.get(id), Direction.NORTH, look), plain); }

    @Override public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState cam) {
        if (s.count == 0) return;
        ps.pushPose(); ps.translate(0.5f, 0, 0.5f); ps.rotate(Axis.YP.rotationDegrees(s.turn)); ps.translate(-0.5f, 0, -0.5f);
        switch (s.kind) {
            case "sign" -> { about(ps, 0.5f, 13 / 16f, 0.5f, Axis.ZP.rotationDegrees(s.still ? 0 : (float) (Math.sin(s.time * 0.045 + s.seed) * 3.2 + Math.sin(s.time * 0.019 + s.seed * 2) * 2.2))); draw(s, 0, ps, out); }
            case "clock" -> { for (int i = 0; i < 2; i++) { ps.pushPose(); about(ps, 0.5f, 0.5f, 0.5f, Axis.ZP.rotationDegrees(i == 0 ? s.hour : s.minute)); if (i == 1) ps.translate(0, 0, -0.03f); draw(s, i, ps, out); ps.popPose(); } }
            case "flag" -> {                                               // six strips hang on each other; the wave runs out and grows towards the free end
                ps.translate(0.5f, 0, 0.5f);
                for (int i = 0; i < 6; i++) {
                    double w = s.still ? 0.3 * Math.sin(i * 1.1) : Math.sin(s.time * 0.16 + s.seed - i * 1.05) * (0.1 + i * 0.075);
                    ps.pushPose(); ps.rotate(Axis.YP.rotation((float) w)); ps.translate(-0.5f, 0, -0.5f); draw(s, i, ps, out); ps.popPose();
                    float d = 7.3f / 16; ps.translate((float) (Math.cos(w) * d), i * -0.012f, (float) (-Math.sin(w) * d));
                }
            }
            default -> { }
        }
        ps.popPose();
    }
    private static void about(PoseStack ps, float x, float y, float z, org.joml.Quaternionf q) { ps.translate(x, y, z); ps.rotate(q); ps.translate(-x, -y, -z); }
    private static void draw(State s, int i, PoseStack ps, SubmitNodeCollector out) { s.parts[i].submit(ps, out, s.lightCoords, OverlayTexture.NO_OVERLAY, 0); }
}
