package dev.saga.story.client;

import com.magicwizard.entity.WizardEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.story.server.*;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.rendertype.*;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.core.*;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.*;

import java.util.*;

/** People and enemies. */
final class FigureRenderer<T extends WizardEntity> extends LivingEntityRenderer<T, FigureState, FigureModel> {
    /** Built when somebody is first seen; both renderers share them, as only one figure is posed at a time. */
    private static final Map<String, FigureModel> MODELS = new HashMap<>();
    private final Map<Entity, Sway> sways = new WeakHashMap<>();
    FigureRenderer(EntityRendererProvider.Context c) { super(c, model(Bodies.look(Bodies.NOBODY)), .4f); }
    private static FigureModel model(Bodies.Look l) { return MODELS.computeIfAbsent(l.id(), k -> { FigureModel m = Bodies.model(l); return m != null ? m : Bodies.model(Bodies.look(Bodies.NOBODY)); }); }
    @Override public FigureState createRenderState() { return new FigureState(); }
    @Override public void extractRenderState(T e, FigureState s, float pt) {
        s.look = Bodies.look(e instanceof SagaNpc n ? n.who() : e instanceof StoryFoe f ? mask(f) : ""); super.extractRenderState(e, s, pt);
        s.act = e instanceof SagaNpc n ? n.act() : 0; s.since = e instanceof SagaNpc n ? e.tickCount + pt - n.poseSince : 99; s.talk = e instanceof SagaNpc n ? n.talk() : 0; s.stone = s.act == 6 ? 0 : -1;
        if (e instanceof SagaNpc n && s.act != 6 && n.poseWas == 6 && s.look.stone() && s.since < THAW) { s.stone = 1 + (int) (s.since / THAW * 5); s.act = 6; } else if (e instanceof SagaNpc n && n.poseWas == 6 && s.look.stone()) s.since -= THAW; s.seed = e.getUUID().hashCode() & 0xFFFF;
        s.armed = e instanceof StoryFoe && !s.look.ghost() && !s.look.id().equals("shade"); s.aim = s.armed ? e.isAggressive() ? 1 : .55f : 0; s.swing = e.getSwingAnimation(pt);
        s.flying = RIDERS.contains(s.look.id()) && s.act == 0 && !e.onGround() && under(e, 0, 3) >= 3; s.drop = s.act == 1 ? under(e, s.look.px(s.look.hip()) / 16 * .55f + .25f, 1) * 16 : 0;
        Sway w = sways.computeIfAbsent(e, k -> new Sway()); w.follow(e); w.read(s.sway, pt);
    }
    /** Ticks in which the colour comes back. */
    private static final int THAW = 50;
    /** The masks of a crowd. */
    private static String mask(StoryFoe f) { int n = Math.floorMod(f.getUUID().hashCode(), 4); return f.who().equals("eater") && n > 0 ? "eater_" + (n + 1) : f.who(); }
    private static final Set<String> RIDERS = Set.of("caspian", "bram", "rival_a", "rival_b");
    /** Free blocks below a point `ahead` of the body, at most `most`. */
    private static float under(LivingEntity e, float ahead, int most) {
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD; double x = e.getX() - Mth.sin(yaw) * ahead, z = e.getZ() + Mth.cos(yaw) * ahead, y = e.getY() + .01; var pos = new BlockPos.MutableBlockPos();
        for (int i = 0; i <= most; i++) { pos.set(Mth.floor(x), Mth.floor(y) - i, Mth.floor(z)); var shape = e.level().getBlockState(pos).getCollisionShape(e.level(), pos); if (shape.isEmpty()) continue; double top = pos.getY() + shape.max(Direction.Axis.Y); return (float) Mth.clamp(y - top, 0, most); }
        return most;
    }
    @Override public void submit(FigureState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) { model = model(s.look); super.submit(s, ps, c, cam); }
    @Override public Identifier getTextureLocation(FigureState s) { return s.look.skin(s.stone); }
    /** Ghosts give a little light of their own. */
    @Override protected int getBlockLightLevel(T e, BlockPos p) { return Bodies.look(e instanceof SagaNpc n ? n.who() : "").ghost() ? Math.max(11, super.getBlockLightLevel(e, p)) : super.getBlockLightLevel(e, p); }
    @Override protected RenderType getRenderType(FigureState s, boolean visible, boolean see, boolean glow) { return visible && s.ghost() ? RenderTypes.entityTranslucent(s.look.skin()) : super.getRenderType(s, visible, see, glow); }
    @Override protected int getModelTint(FigureState s) { return s.act == 6 && !s.look.stone() ? 0xFF8E9296 : s.ghost() ? switch (s.look.id()) { case "doe" -> 0xD8FFFFFF; case "shade" -> 0xF0FFFFFF; default -> 0xB4E4F2FF; } : super.getModelTint(s); }
    @Override protected float getShadowRadius(FigureState s) { return s.ghost() || s.look == null ? 0 : Math.max(.25f, s.boundingBoxWidth * .62f); }
    /** The name of whoever you look at, from as far as you would start talking. */
    @Override protected boolean shouldShowName(T e, double d) {
        if (!(e instanceof SagaNpc) || d > 144) return false; if (e == entityRenderDispatcher.crosshairPickEntity) return true; var cam = entityRenderDispatcher.camera; if (cam == null) return false;
        Vec3 to = e.getEyePosition().subtract(cam.position()); return to.lengthSqr() > .01 && to.normalize().dot(new Vec3(cam.forwardVector())) > .985;
    }
    /** Somebody who lies down is longer than the box. */
    @Override protected AABB getBoundingBoxForCulling(T e, float pt) { return super.getBoundingBoxForCulling(e, pt).inflate(e instanceof SagaNpc n && n.act() == 3 ? 1.6 : 1); }
}
