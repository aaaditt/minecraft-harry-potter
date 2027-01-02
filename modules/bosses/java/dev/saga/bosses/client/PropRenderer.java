package dev.saga.bosses.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import dev.saga.bosses.entity.Prop;
import dev.saga.core.api.Saga;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.world.phys.AABB;

final class PropRenderer extends GeoEntityRenderer<Prop, PropRenderer.State> {
    static final class State extends EntityRenderState implements GeoRenderState {}
    PropRenderer(EntityRendererProvider.Context c, String id, boolean glow) { super(c, new DefaultedEntityGeoModel<Prop>(Saga.id(id))); if (glow) withRenderLayer(new AutoGlowingGeoLayer<>(this)); shadowRadius = 0.5f; }
    @Override public State createRenderState(Prop e, Void v) { return new State(); }
    private static final DataTicket<Float> SIZE = DataTicket.create("hogwarts_saga_prop_size", Float.class);
    @Override public void addRenderData(Prop e, Void v, State s, float pt) { s.addGeckolibData(SIZE, e.size()); }
    @Override public void scaleModelForRender(RenderPassInfo<State> p, float w, float h) { float s = p.getOrDefaultGeckolibData(SIZE, 1f); super.scaleModelForRender(p, w * s, h * s); }
    @Override protected AABB getBoundingBoxForCulling(Prop e, float pt) { return e.getBoundingBox().inflate(3); }
}
