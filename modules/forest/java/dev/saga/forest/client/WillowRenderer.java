package dev.saga.forest.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import dev.saga.core.api.Saga;
import dev.saga.forest.Reach;
import dev.saga.forest.WhompingWillow;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

final class WillowRenderer extends GeoEntityRenderer<WhompingWillow, WillowRenderer.State> {
    static final class State extends EntityRenderState implements GeoRenderState {}
    private static final DataTicket<float[]> TURNS = DataTicket.create("hogwarts_saga_willow_turns", float[].class);
    private static final DataTicket<Float> FACE = DataTicket.create("hogwarts_saga_willow_face", Float.class);
    private static final DataTicket<WhompingWillow> TREE = DataTicket.create("hogwarts_saga_willow_tree", WhompingWillow.class);
    private static final String[][] LEAVES = new String[Reach.BRANCHES * 5][];
    static {
        for (int i = 0; i < Reach.BRANCHES; i++) for (int s = 0; s < 5; s++) { LEAVES[i * 5 + s] = new String[s == 4 ? 2 : s == 0 ? 0 : s < 3 ? 4 : 3]; for (int k = 0; k < LEAVES[i * 5 + s].length; k++) LEAVES[i * 5 + s][k] = s == 4 ? "hang_f" + i + "_" + k : "hang_b" + i + "_" + s + "_" + k; }
    }

    WillowRenderer(EntityRendererProvider.Context c) { super(c, new DefaultedEntityGeoModel<WhompingWillow>(Saga.id("whomping_willow"))); }
    @Override public State createRenderState(WhompingWillow e, Void v) { return new State(); }
    @Override public void addRenderData(WhompingWillow e, Void v, State s, float pt) {
        float[] t = new float[Reach.BRANCHES]; for (int i = 0; i < t.length; i++) t[i] = Mth.lerp(pt, e.before[i], e.shown[i]);
        s.addGeckolibData(TURNS, t); s.addGeckolibData(FACE, Mth.lerp(pt, e.faceBefore, e.face)); s.addGeckolibData(TREE, e);
    }
    /** Bones turn the other way round than angles seen from above; proved by test/WillowCheck.java. */
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) {
        float[] t = p.getOrDefaultGeckolibData(TURNS, new float[Reach.BRANCHES]);
        float f = -p.getOrDefaultGeckolibData(FACE, 0f) * Mth.DEG_TO_RAD; b.ifPresent("crown", k -> k.setRotY(k.getRotY() + f));
        for (int i = 0; i < t.length; i++) { float a = -t[i] * Mth.DEG_TO_RAD - f; b.ifPresent("aim" + i, k -> k.setRotY(a)); }      // the crown looks round, the branches stay where the server strikes
        WhompingWillow e = p.getGeckolibData(TREE); if (e != null) leaves(e, b);
    }
    /** Leaves hang down whatever the branch does: each part turns its strands back by as much as all joints before it have bent, a little late and with a swing. On the ground they fold. */
    private static void leaves(WhompingWillow e, BoneSnapshots b) {
        long now = System.nanoTime(); float dt = Math.min(0.05f, (now - e.hung) / 1e9f); boolean first = e.hung == 0; if (now != e.hung) e.hung = now;
        for (int i = 0; i < Reach.BRANCHES; i++) {
            float sum = 0, shoulder = 0;
            for (int s = 0; s < 5; s++) {
                float z = b.get(s == 4 ? "fist" + i : "b" + i + "_" + s).map(k -> k.getRotZ()).orElse(0f); sum += z; if (s == 0) shoulder = Math.abs(z);
                int n = i * 5 + s; float want = -sum;
                if (first) e.hang[n] = want;
                else { e.swing[n] += ((want - e.hang[n]) * 55 - e.swing[n] * 6) * dt; e.hang[n] += e.swing[n] * dt; }
                float a = Mth.clamp(e.hang[n], want - 0.9f, want + 0.9f), fold = 1 - 0.78f * Mth.clamp((shoulder - 1.05f) / 0.6f, 0, 1);
                for (String l : LEAVES[n]) b.ifPresent(l, k -> { k.setRotZ(a); k.setScaleY(fold); });
            }
        }
    }
    @Override protected AABB getBoundingBoxForCulling(WhompingWillow e, float pt) { return new AABB(e.getX() - 15, e.getY() - 1, e.getZ() - 15, e.getX() + 15, e.getY() + 19, e.getZ() + 15); }
    /** The middle of the trunk stands inside blocks; take the light of the air above the root mound's edge. */
    @Override protected int getBlockLightLevel(WhompingWillow e, BlockPos p) { return super.getBlockLightLevel(e, p.offset(0, 9, 0)); }
    @Override protected int getSkyLightLevel(WhompingWillow e, BlockPos p) { return super.getSkyLightLevel(e, p.offset(0, 9, 0)); }
}
