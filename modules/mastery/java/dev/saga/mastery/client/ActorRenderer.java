package dev.saga.mastery.client;

import com.magicwizard.entity.BroomType;
import com.magicwizard.item.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.mastery.LessonActor;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.item.*;

/** Shades, rivals, patients, class mates, riders ({@link Folk}) and things to cast at. */
final class ActorRenderer extends EntityRenderer<LessonActor, PropState> {
    private final ItemModelResolver items;
    ActorRenderer(EntityRendererProvider.Context c) { super(c); items = c.getItemModelResolver(); shadowRadius = .35f; GameStage.forget(); Folk.forget(); }
    @Override public PropState createRenderState() { return new PropState(); }
    @Override public void extractRenderState(LessonActor e, PropState s, float pt) {
        super.extractRenderState(e, s, pt); s.copy(e, e.getYRot(pt), e.tickCount + pt, e.stateSince); s.stateBefore = e.stateBefore; s.seed = e.getId() * 37 % 997; s.item.clear();
        if (s.kind.startsWith("rider:")) items.updateForNonLiving(s.item, new ItemStack(ModItems.BROOMS.get(BroomType.NIMBUS_2000)), ItemDisplayContext.NONE, e);
    }
    @Override protected float getShadowRadius(PropState s) { return s.kind.endsWith("shade") || s.kind.startsWith("rider:") ? 0 : super.getShadowRadius(s); }
    @Override public void submit(PropState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) {
        Stage g = new GameStage(ps, c, cam, s.lightCoords, s.outlineColor);
        if (s.kind.startsWith("target:")) Draw.item(s, g); else Folk.draw(s, g);
        if (!s.item.isEmpty()) { ps.pushPose(); ps.translate(0, .55f, 0); ps.rotate(Axis.YP.rotationDegrees(90 - s.yaw)); ps.scale(1.6f, 1.6f, 1.6f); s.item.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, 0); ps.popPose(); }
        super.submit(s, ps, c, cam);
    }
}
