package dev.saga.mastery.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.mastery.*;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** A thrown mandrake tumbles along its way, kicking; a snare seed spins like a ball and trails its light. */
final class ThrownRenderer extends EntityRenderer<ThrownPlant, PropState> {
    ThrownRenderer(EntityRendererProvider.Context c) { super(c); }
    @Override public PropState createRenderState() { return new PropState(); }
    @Override public void extractRenderState(ThrownPlant e, PropState s, float pt) { super.extractRenderState(e, s, pt); Vec3 v = e.getDeltaMovement(); s.kind = e.getItem().is(Things.SNARE_SEED) ? "snare_seed" : "mandrake"; s.yaw = (float) (Mth.atan2(-v.x, v.z) * Mth.RAD_TO_DEG); s.pitch = (float) (Mth.atan2(v.y, v.horizontalDistance()) * Mth.RAD_TO_DEG); s.seed = e.getId() * 37 % 997; }
    @Override public void submit(PropState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) { draw(s, new GameStage(ps, c, cam, s.lightCoords, s.outlineColor)); super.submit(s, ps, c, cam); }
    static void draw(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks; boolean seed = s.kind.equals("snare_seed"); ps.pushPose(); ps.translate(0, .15f, 0); ps.pushPose(); Draw.turn(ps, 0, 180 - s.yaw, 0);
        if (seed) Draw.turn(ps, -t * 34 % 360, 0, 12 * Mth.sin(t * .4f)); else Draw.turn(ps, -t * 17 % 360, 0, 16 * Mth.sin(t * 1.6f));
        float k = (seed ? .42f : .55f) * (seed ? 1 : 1 + .05f * Mth.sin(t * 2.2f)); ps.scale(k, k, k); g.piece(s.kind, -1, seed); ps.popPose();
        if (seed) { Glow.face(ps, g.cam()); g.light((p, v) -> Glow.disc(p, v, .34f, 0xB8F06A, .35f)); } ps.popPose();
    }
}
