package dev.saga.grounds.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.core.api.Saga;
import dev.saga.grounds.Carriage;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

final class CarriageRenderer extends EntityRenderer<Carriage, CarriageRenderer.State> {
    static final class State extends EntityRenderState { float yaw, roll; }
    private static final Identifier SKIN = Saga.id("textures/entity/carriage.png"); private static final int BRIGHT = 0xF000F0;
    private final CarriageModel body, lamps;
    CarriageRenderer(EntityRendererProvider.Context c) { super(c); body = new CarriageModel(c.bakeLayer(CarriageModel.BODY)); lamps = new CarriageModel(c.bakeLayer(CarriageModel.LAMPS)); shadowRadius = 1.4f; }
    @Override public State createRenderState() { return new State(); }
    @Override public void extractRenderState(Carriage e, State s, float pt) { super.extractRenderState(e, s, pt); s.yaw = e.getYRot(pt); s.roll = Mth.lerp(pt, e.rollOld, e.roll); }
    /** The shafts reach four blocks ahead of the box. */
    @Override protected AABB getBoundingBoxForCulling(Carriage e, float pt) { return super.getBoundingBoxForCulling(e, pt).inflate(3.2, .3, 3.2); }
    @Override public void submit(State s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) {
        ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw)); ps.scale(-1, -1, 1); ps.translate(0, -1.501f, 0);
        c.submitModel(body, s, ps, RenderTypes.entityCutout(SKIN), s.lightCoords, OverlayTexture.NO_OVERLAY, s.outlineColor);
        c.submitModel(lamps, s, ps, RenderTypes.entityCutout(SKIN), BRIGHT, OverlayTexture.NO_OVERLAY, s.outlineColor);
        ps.popPose(); super.submit(s, ps, c, cam);
    }
}
