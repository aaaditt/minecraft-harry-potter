package dev.saga.forest.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import dev.saga.core.api.Saga;
import dev.saga.forest.WildCar;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

final class CarRenderer extends GeoEntityRenderer<WildCar, CarRenderer.State> {
    static final class State extends EntityRenderState implements GeoRenderState {}
    private static final DataTicket<Float> LOOK = DataTicket.create("hogwarts_saga_car_look", Float.class);
    private static final DataTicket<Boolean> AWAKE = DataTicket.create("hogwarts_saga_car_awake", Boolean.class);

    CarRenderer(EntityRendererProvider.Context c) { super(c, new DefaultedEntityGeoModel<WildCar>(Saga.id("flying_car"))); withRenderLayer(new AutoGlowingGeoLayer<>(this)); }
    @Override public State createRenderState(WildCar e, Void v) { return new State(); }
    @Override public void addRenderData(WildCar e, Void v, State s, float pt) { s.addGeckolibData(LOOK, Mth.lerp(pt, e.lookO, e.look)); s.addGeckolibData(AWAKE, e.awake()); }
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) { float a = -p.getOrDefaultGeckolibData(LOOK, 0f) * Mth.DEG_TO_RAD; b.ifPresent("root", k -> k.setRotY(k.getRotY() + a)); if (!p.getOrDefaultGeckolibData(AWAKE, false)) b.ifPresent("beam", k -> k.setScale(0, 0, 0)); }
    @Override protected AABB getBoundingBoxForCulling(WildCar e, float pt) { return e.getBoundingBox().inflate(8, 2, 8); }
}
