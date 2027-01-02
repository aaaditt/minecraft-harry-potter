package dev.saga.creatures.client;

import com.geckolib.constant.DataTickets;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.GeoRenderLayer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import dev.saga.core.api.Saga;
import dev.saga.creatures.*;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** One renderer for all: which model, which skin, which bones are left out and how much of it is there comes from the creature. */
final class CreatureRenderer<T extends Creature> extends GeoEntityRenderer<T, CreatureRenderer.State> {
    static final class State extends LivingEntityRenderState implements GeoRenderState {}
    private static final DataTicket<Identifier> MODEL = DataTicket.create("hogwarts_saga_creature_model", Identifier.class), SKIN = DataTicket.create("hogwarts_saga_creature_skin", Identifier.class);
    @SuppressWarnings("rawtypes") private static final DataTicket<List> HIDDEN = DataTicket.create("hogwarts_saga_creature_hidden", List.class);
    /** Look at things with the head; for the others the head is part of the swimming or flying body. */
    private static final Set<String> LOOKS = Set.of("thestral", "centaur", "unicorn", "house_elf", "student", "fang", "owl", "phoenix", "peeves", "ghost");
    private static final Map<String, Boolean> THERE = new HashMap<>(), GLOWS = new HashMap<>();
    private final boolean looks, ghost;

    CreatureRenderer(EntityRendererProvider.Context c, String id) { super(c, new Model<>(id)); looks = LOOKS.contains(id); ghost = id.equals("ghost"); if (ghost) withRenderLayer(new Solid<>(this)); withRenderLayer(new Glow<>(this)); if (id.equals("cornish_pixie")) withRenderLayer(new HatLayer<>(this, c)); shadowRadius = ghost || id.equals("giant_squid") ? 0 : 0.4f; }

    /** A boggart may ask for a boss model that is not there (yet): then it keeps its own body. */
    static String safe(String model) {
        return THERE.computeIfAbsent(model, m -> { var r = Minecraft.getInstance().getResourceManager(); return r.getResource(Saga.id("geckolib/models/entity/" + m + ".geo.json")).isPresent() && r.getResource(Saga.id("geckolib/animations/entity/" + m + ".animation.json")).isPresent() && r.getResource(Saga.id("textures/entity/" + m + ".png")).isPresent(); }) ? model : "boggart";
    }
    /** Not everything glows: without a glow mask there is no second layer. */
    private static final class Glow<T extends Creature> extends AutoGlowingGeoLayer<T, Void, State> {
        /** Iris leaves out GeckoLib's own glowing pipeline; the one for spiders' eyes it knows. */
        private static final boolean IRIS = FabricLoader.getInstance().isModLoaded("iris");
        Glow(GeoEntityRenderer<T, State> r) { super(r); }
        @Override protected RenderType getRenderType(State s) { String skin = s.getOrDefaultGeckolibData(SKIN, Saga.id("none")).getPath(); return GLOWS.computeIfAbsent(skin, k -> Minecraft.getInstance().getResourceManager().getResource(Saga.id("textures/entity/" + k + "_glowmask.png")).isPresent()) ? IRIS ? RenderTypes.eyes(Saga.id("textures/entity/" + skin + "_glowmask.png")) : super.getRenderType(s) : null; }
    }
    /** Writes only depth, before anything see-through is drawn: of a ghost you see the front, never the inside of its skirts or the back of its head. */
    private static final class Solid<T extends Creature> extends GeoRenderLayer<T, Void, State> {
        Solid(GeoEntityRenderer<T, State> r) { super(r); }
        @Override public void submitRenderTask(RenderPassInfo<State> p, SubmitNodeCollector out) { if (!p.willRender()) return; RenderType t = GhostDepth.type(getTextureResource(p.renderState())); if (t != null) renderer.submitRenderTasks(p, out.order(0), t); }
    }
    private static final class Model<T extends Creature> extends DefaultedEntityGeoModel<T> {
        private final Identifier usual;
        Model(String id) { super(Saga.id(id)); usual = Saga.id(id.equals("ghost") ? "ghost_nick" : id); }
        private String name(T e) { return e instanceof Boggart ? safe(e.model()) : e.model(); }
        @Override public Identifier getModelResource(GeoRenderState s) { return buildFormattedModelPath(s.getOrDefaultGeckolibData(MODEL, usual)); }
        @Override public Identifier getTextureResource(GeoRenderState s) { return buildFormattedTexturePath(s.getOrDefaultGeckolibData(SKIN, usual)); }
        @Override public Identifier getAnimationResource(T e) { return buildFormattedAnimationPath(Saga.id(e.model().startsWith("centaur") ? e.skin() : name(e))); }
        Identifier model(T e) { return Saga.id(e.model().startsWith("centaur") ? e.skin() : name(e)); }
        Identifier skin(T e) { return e instanceof Boggart ? Saga.id(name(e)) : Saga.id(e.skin()); }
    }
    @Override public State createRenderState(T e, Void v) { return new State(); }
    @Override public void addRenderData(T e, Void v, State s, float pt) { Model<T> m = (Model<T>) model; s.addGeckolibData(MODEL, m.model(e)); s.addGeckolibData(SKIN, m.skin(e)); s.addGeckolibData(HIDDEN, e.hidden()); }
    /** Who sits on somebody moves with the smooth position of the carrier, not with its own. */
    @Override public void extractRenderState(T e, State s, float pt) {
        super.extractRenderState(e, s, pt); var c = e.carrier(); if (c == null) return; Vec3 at = e.seatOn(c.getPosition(pt), c instanceof LivingEntity l ? Mth.rotLerp(pt, l.yBodyRotO, l.yBodyRot) : c.getYRot()); s.x = at.x; s.y = at.y - (c.isCrouching() ? 0.25 : 0); s.z = at.z;
    }
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) {
        super.adjustModelBonesForRender(p, b); List<?> h = p.getOrDefaultGeckolibData(HIDDEN, List.of()); for (Object n : h) b.ifPresent((String) n, k -> k.skipRender(true).skipChildrenRender(true)); 
        if (looks) { float x = p.getOrDefaultGeckolibData(DataTickets.ENTITY_PITCH, 0f), y = p.getOrDefaultGeckolibData(DataTickets.ENTITY_YAW, 0f); b.ifPresent("head", k -> k.setRotX(k.getRotX() - x * Mth.DEG_TO_RAD).setRotY(k.getRotY() - y * Mth.DEG_TO_RAD)); }
    }
    @Override public RenderType getRenderType(State s, Identifier t) { return ghost ? RenderTypes.entityTranslucent(t) : super.getRenderType(s, t); }
    @Override public int getRenderColor(T e, Void v, float pt) { return ghost ? 0xFFFFFFFF : super.getRenderColor(e, v, pt); }
    /** A ghost lights itself a little, so that it does not go black in a dark corridor. */
    @Override protected int getBlockLightLevel(T e, BlockPos at) { int l = super.getBlockLightLevel(e, at); return ghost ? Math.max(l, 9) : l; }
    @Override protected AABB getBoundingBoxForCulling(T e, float pt) { double r = e instanceof GiantSquid ? 9 : e instanceof Boggart || e instanceof Aragog || e instanceof Thestral ? 4 : 1.2; return e.getBoundingBox().inflate(r); }
}
