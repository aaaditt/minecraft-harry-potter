package dev.saga.creatures.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.creatures.Missile;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;

/** The balloon wobbles and tumbles slowly, the chalk spins end over end. Vanilla's renderer for thrown things would turn both flat to the camera. */
final class MissileRenderer extends EntityRenderer<Missile, MissileRenderer.State> {
    static final class State extends EntityRenderState { final ItemStackRenderState item = new ItemStackRenderState(); boolean chalk; float yaw; }
    private final ItemModelResolver items;
    MissileRenderer(EntityRendererProvider.Context c) { super(c); items = c.getItemModelResolver(); shadowRadius = 0.12f; }
    @Override public State createRenderState() { return new State(); }
    @Override public void extractRenderState(Missile e, State s, float pt) { super.extractRenderState(e, s, pt); s.chalk = e.chalk(); var v = e.getDeltaMovement(); s.yaw = (float) Math.toDegrees(Mth.atan2(v.x, v.z)); items.updateForNonLiving(s.item, e.getItem(), ItemDisplayContext.NONE, e); }
    @Override public void submit(State s, PoseStack p, SubmitNodeCollector c, CameraRenderState cam) {
        p.pushPose(); p.translate(0, 0.125f, 0); p.rotate(Axis.YP.rotationDegrees(s.yaw)); p.rotate(Axis.XP.rotationDegrees(s.ageInTicks * (s.chalk ? 42 : 13)));
        float k = s.chalk ? 0.6f : 0.52f, w = s.chalk ? 0 : 0.14f * Mth.sin(s.ageInTicks * 1.9f); p.scale(k * (1 + w), k * (1 - w), k * (1 + w)); s.item.submit(p, c, s.lightCoords, OverlayTexture.NO_OVERLAY, s.outlineColor); p.popPose(); super.submit(s, p, c, cam);
    }
}
