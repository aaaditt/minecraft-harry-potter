package dev.saga.bosses.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import dev.saga.bosses.entity.Chain;
import dev.saga.bosses.entity.Snake;
import dev.saga.core.api.Saga;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Lays every link of the model on the path of the body; the head turns by itself. */
final class SnakeRenderer extends GeoEntityRenderer<Snake, SnakeRenderer.State> {
    static final class State extends LivingEntityRenderState implements GeoRenderState {}
    private static final DataTicket<float[]> LINKS = DataTicket.create("hogwarts_saga_snake_links", float[].class); private static final DataTicket<Boolean> BLIND = DataTicket.create("hogwarts_saga_snake_blind", Boolean.class);
    private final boolean fire, big;
    SnakeRenderer(EntityRendererProvider.Context c, String id) { super(c, new DefaultedEntityGeoModel<Snake>(Saga.id(id))); withRenderLayer(new AutoGlowingGeoLayer<>(this)); fire = id.equals("fire_snake"); big = id.equals("basilisk"); }
    @Override public State createRenderState(Snake e, Void v) { return new State(); }
    @Override protected float calculateYRot(Snake e, float head, float pt) { return 0; }
    @Override public void addRenderData(Snake e, Void v, State s, float pt) {
        float[] all = new float[5 * (e.links + 1)], one = new float[5]; double[] at = new double[6]; Vec3 p = e.getPosition(pt), f = Snake.direction(Mth.rotLerp(pt, e.yawO, e.yawNow), Mth.lerp(pt, e.pitchO, e.pitchNow));
        Chain.pose(0, 0, 0, -f.x, -f.y, -f.z, 0, one); System.arraycopy(one, 0, all, 0, 5);
        for (int i = 0; i < e.links; i++) { double d = e.first + i * e.gap; e.chain.sample(d, pt, at); Chain.pose(at[0] - p.x, at[1] - p.y, at[2] - p.z, at[3], at[4], at[5], d * 16, one); System.arraycopy(one, 0, all, 5 * (i + 1), 5); }
        s.addGeckolibData(LINKS, all); s.addGeckolibData(BLIND, e.flag(Snake.BLIND));
    }
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) {
        float[] a = p.getOrDefaultGeckolibData(LINKS, new float[0]); if (big && !p.getOrDefaultGeckolibData(BLIND, false)) b.ifPresent("scars", k -> k.skipRender(true).skipChildrenRender(true));
        for (int i = 0; i * 5 < a.length; i++) { int o = i * 5; boolean head = i == 0; b.ifPresent(head ? "head" : "seg" + (i - 1), k -> { k.setRotX((head ? k.getRotX() : 0) + a[o]).setRotY((head ? k.getRotY() : 0) + a[o + 1]); if (!head) k.setTranslation(a[o + 2], a[o + 3], a[o + 4]); }); }
    }
    @Override protected int getBlockLightLevel(Snake e, BlockPos p) { return fire ? 15 : Math.max(3, super.getBlockLightLevel(e, p.above())); }
    @Override protected AABB getBoundingBoxForCulling(Snake e, float pt) { return e.getBoundingBox().inflate(e.chain.n * e.chain.step); }
}
