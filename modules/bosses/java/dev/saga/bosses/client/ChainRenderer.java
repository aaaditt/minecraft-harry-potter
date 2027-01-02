package dev.saga.bosses.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import dev.saga.bosses.entity.Chain;
import dev.saga.bosses.entity.Prop;
import dev.saga.bosses.entity.Slack;
import dev.saga.core.api.Saga;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** The chain of the dragon: a stake, and links laid from its ring to the collar. It lies in the sand while there is enough of it, hangs, and rattles when it is pulled tight. */
final class ChainRenderer extends GeoEntityRenderer<Prop, ChainRenderer.State> {
    static final class State extends EntityRenderState implements GeoRenderState {}
    private static final DataTicket<float[]> LINKS = DataTicket.create("hogwarts_saga_chain_links", float[].class);
    static final int N = 36;
    ChainRenderer(EntityRendererProvider.Context c) { super(c, new DefaultedEntityGeoModel<Prop>(Saga.id("prop_chain"))); shadowRadius = 0; }
    @Override public State createRenderState(Prop e, Void v) { return new State(); }
    @Override public void addRenderData(Prop e, Void v, State s, float pt) {
        Entity d = e.level().getEntity(e.target()); Vec3 p = e.getPosition(pt), end;
        if (d == null) end = new Vec3(3, 0.1, 0); else { float a = Mth.rotLerp(pt, d.yRotO, d.getYRot()) * Mth.DEG_TO_RAD; end = d.getPosition(pt).subtract(p).add(-Mth.sin(a) * 2.8, 2.3, Mth.cos(a) * 2.8); }
        double[] line = new double[(N + 1) * 3]; double tight = Slack.lay(0, 0.4, 0, end.x, end.y, end.z, Math.max(4, e.size()), N, line); e.rattle = Mth.approach(e.rattle, tight > 0.93 ? 1 : 0, 0.02f); float t = e.tickCount + pt; float[] all = new float[N * 5], one = new float[5];
        for (int i = 0; i < N; i++) {
            int o = i * 3; double shake = e.rattle * 0.045 * Math.sin(t * 1.9 + i * 1.7) * Math.sin(Math.PI * i / N), x = line[o], y = line[o + 1] + shake, z = line[o + 2]; Chain.pose((x + line[o + 3]) / 2, (y + line[o + 4]) / 2, (z + line[o + 5]) / 2, line[o + 3] - x, line[o + 4] - y, line[o + 5] - z, 0, one); System.arraycopy(one, 0, all, i * 5, 5);
        }
        s.addGeckolibData(LINKS, all);
    }
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) {
        float[] a = p.getOrDefaultGeckolibData(LINKS, new float[0]); for (int i = 0; i * 5 < a.length; i++) { int o = i * 5; b.ifPresent("link" + i, k -> k.setRotX(a[o]).setRotY(a[o + 1]).setTranslation(a[o + 2], a[o + 3], a[o + 4])); }
    }
    @Override protected AABB getBoundingBoxForCulling(Prop e, float pt) { return e.getBoundingBox().inflate(32, 6, 32); }
}
