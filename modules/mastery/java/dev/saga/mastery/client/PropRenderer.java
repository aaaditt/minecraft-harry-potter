package dev.saga.mastery.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.mastery.LessonProp;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.phys.AABB;

/** Lesson props: {@link Draw} says how each looks. */
final class PropRenderer extends EntityRenderer<LessonProp, PropState> {
    PropRenderer(EntityRendererProvider.Context c) { super(c); GameStage.forget(); }
    @Override public PropState createRenderState() { return new PropState(); }
    @Override public void extractRenderState(LessonProp e, PropState s, float pt) { super.extractRenderState(e, s, pt); float age = e.tickCount + pt; s.copy(e, e.getYRot(pt), age, e.stateSince); s.stateBefore = e.stateBefore; s.before = e.kindBefore; s.kindSince = Math.max(0, age - e.kindSince); s.seed = e.getId() * 37 % 997; }
    @Override public void submit(PropState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) { Draw.submit(s, new GameStage(ps, c, cam, s.lightCoords, s.outlineColor)); super.submit(s, ps, c, cam); }
    @Override protected AABB getBoundingBoxForCulling(LessonProp e, float pt) { String k = e.kind(); double r = k.equals("board") ? 8 * e.size() : k.equals("beacon") ? 42 : k.equals("item:orrery") ? 9 : k.startsWith("ribbon") || k.equals("item:rack") || k.equals("item:drape") ? 4 : 1.5 + 2 * e.size(); return super.getBoundingBoxForCulling(e, pt).inflate(r); }
}
