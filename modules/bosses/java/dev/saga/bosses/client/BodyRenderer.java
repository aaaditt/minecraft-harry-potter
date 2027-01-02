package dev.saga.bosses.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import dev.saga.bosses.entity.BossMob;
import dev.saga.core.api.Saga;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.world.phys.AABB;

/** Bodies on legs, or floating. */
final class BodyRenderer extends GeoEntityRenderer<BossMob, BodyRenderer.State> {
    static final class State extends LivingEntityRenderState implements GeoRenderState {}
    private static final DataTicket<Integer> FLAGS = DataTicket.create("hogwarts_saga_boss_flags", Integer.class); private static final DataTicket<Float> SIZE = DataTicket.create("hogwarts_saga_boss_size", Float.class);
    private final boolean light, club; private final double room;
    BodyRenderer(EntityRendererProvider.Context c, String id, boolean glow, double room) {
        super(c, new DefaultedEntityGeoModel<BossMob>(Saga.id(id))); if (glow) withRenderLayer(new AutoGlowingGeoLayer<>(this)); light = id.equals("silver_stag"); club = id.equals("troll"); this.room = room; shadowRadius = light ? 0 : (float) Math.min(2, room * 0.4);
    }
    @Override public State createRenderState(BossMob e, Void v) { return new State(); }
    @Override public void addRenderData(BossMob e, Void v, State s, float pt) { s.addGeckolibData(FLAGS, (club && !e.flag(BossMob.ARMED) ? 1 : 0)); s.addGeckolibData(SIZE, e.size()); }
    @Override public void scaleModelForRender(RenderPassInfo<State> p, float w, float h) { float s = p.getOrDefaultGeckolibData(SIZE, 1f); super.scaleModelForRender(p, w * s, h * s); }
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) { if (p.getOrDefaultGeckolibData(FLAGS, 0) != 0) b.ifPresent("club", k -> k.skipRender(true).skipChildrenRender(true)); }
    @Override public RenderType getRenderType(State s, Identifier texture) { return light ? RenderTypes.entityTranslucentEmissive(texture) : super.getRenderType(s, texture); }
    @Override protected int getBlockLightLevel(BossMob e, BlockPos p) { return light ? 15 : Math.max(3, super.getBlockLightLevel(e, p.above())); }
    @Override protected AABB getBoundingBoxForCulling(BossMob e, float pt) { return e.getBoundingBox().inflate(room, room * 0.6, room); }
}
