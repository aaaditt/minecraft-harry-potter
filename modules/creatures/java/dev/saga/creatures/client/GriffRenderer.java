package dev.saga.creatures.client;

import com.geckolib.animatable.GeoReplacedEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.constant.DataTickets;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoReplacedEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.util.GeckoLibUtil;
import com.magicwizard.entity.HippogriffEntity;
import dev.saga.core.api.Saga;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/** Our body for the hippogriff of The Four Houses. The animal stays theirs: its trust, its bow, its flight. This only looks at what it does and plays the movement for it. */
final class GriffRenderer extends GeoReplacedEntityRenderer<GriffRenderer.Body, HippogriffEntity, GriffRenderer.State> {
    static final class State extends LivingEntityRenderState implements GeoRenderState {}
    private static final DataTicket<String> DOES = DataTicket.create("hogwarts_saga_griff_does", String.class);
    private static final DataTicket<Float> TILT = DataTicket.create("hogwarts_saga_griff_tilt", Float.class);
    static final class Body implements GeoReplacedEntity {
        private static final Map<String, RawAnimation> PLAY = Stream.of("idle", "walk", "run", "fly", "climb", "glide", "bow", "rear").collect(Collectors.toMap(n -> n, n -> RawAnimation.begin().thenPlay(n)));
        private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
        @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) { c.add(new AnimationController<Body>("base", 5, t -> t.setAndContinue(PLAY.get(t.getDataOrDefault(DOES, "idle"))))); }
        @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }
    }
    GriffRenderer(EntityRendererProvider.Context c) { super(c, new DefaultedEntityGeoModel<>(Saga.id("hippogriff")), new Body()); shadowRadius = .9f; }
    @Override public State createRenderState(Body b, HippogriffEntity e) { return new State(); }
    @Override public void addRenderData(Body b, HippogriffEntity e, State s, float pt) {
        double v = e.getDeltaMovement().y, h = Math.hypot(e.getX() - e.xo, e.getZ() - e.zo); boolean air = e.isFlying() || e.wingOpen(pt) > .5f;
        s.addGeckolibData(DOES, e.rearTicks() > 0 && !air ? "rear" : e.bowTicks() > 0 && !air ? "bow" : air ? v > .05 ? "climb" : h > .35 && (v < -.02 || e.tickCount / 60 % 3 == 0) ? "glide" : "fly" : h > .16 ? "run" : h > .012 ? "walk" : "idle");
        s.addGeckolibData(TILT, air ? e.getViewXRot(pt) * .6f : 0f);
    }
    /** The head follows the eyes; in the air the whole animal points where it flies. */
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) {
        super.adjustModelBonesForRender(p, b); float x = p.getOrDefaultGeckolibData(DataTickets.ENTITY_PITCH, 0f), y = p.getOrDefaultGeckolibData(DataTickets.ENTITY_YAW, 0f), t = p.getOrDefaultGeckolibData(TILT, 0f);
        for (String n : new String[]{"neck", "head"}) b.ifPresent(n, k -> k.setRotX(k.getRotX() - (x - t) * .4f * Mth.DEG_TO_RAD).setRotY(k.getRotY() - Mth.clamp(y, -70, 70) * .45f * Mth.DEG_TO_RAD));
        if (t != 0) b.ifPresent("body", k -> k.setRotX(k.getRotX() - t * Mth.DEG_TO_RAD));
    }
    /** The wings are far wider than the box of the animal. */
    @Override protected AABB getBoundingBoxForCulling(HippogriffEntity e, float pt) { return e.getBoundingBox().inflate(3); }
}
