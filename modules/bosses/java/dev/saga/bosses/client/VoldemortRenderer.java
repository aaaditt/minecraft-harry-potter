package dev.saga.bosses.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.BoneSnapshots;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import dev.saga.bosses.entity.BossMob;
import dev.saga.core.api.Saga;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** He looks at whoever is nearest, always, with the head before the body, and hardly ever blinks. Three models and four paintings, chosen by the flags of the body. */
final class VoldemortRenderer extends GeoEntityRenderer<BossMob, VoldemortRenderer.State> {
    static final class State extends LivingEntityRenderState implements GeoRenderState {}
    private static final DataTicket<Integer> FLAGS = DataTicket.create("hogwarts_saga_voldemort_flags", Integer.class);
    /** yaw and pitch of the head, tilt, blink 0..1, ticks, speed ahead, distance to the camera, size. */
    private static final DataTicket<float[]> LIVE = DataTicket.create("hogwarts_saga_voldemort_live", float[].class);
    private static final float[] STILL = {0, 0, 0, 0, 0, 0, 8, 1};
    private static Identifier paint(String n) { return Saga.id("textures/entity/" + n + ".png"); }
    private static final Identifier CALM = paint("voldemort"), TORN = paint("voldemort_torn"), CRACKED = paint("voldemort_cracked"), MAN = paint("voldemort_man");
    private static final class Model extends DefaultedEntityGeoModel<BossMob> {
        private final Identifier torn = buildFormattedModelPath(Saga.id("voldemort_torn")), man = buildFormattedModelPath(Saga.id("voldemort_man")); Model() { super(Saga.id("voldemort")); }
        @Override public Identifier getModelResource(GeoRenderState s) { int f = s.getOrDefaultGeckolibData(FLAGS, 0); return (f & BossMob.SPENT) != 0 ? man : (f & BossMob.TORN) != 0 ? torn : super.getModelResource(s); }
        @Override public Identifier getTextureResource(GeoRenderState s) { return look(s.getOrDefaultGeckolibData(FLAGS, 0)); }
    }
    private static Identifier look(int f) { return (f & BossMob.SPENT) != 0 ? MAN : (f & BossMob.TORN) == 0 ? CALM : (f & BossMob.CRACKED) != 0 ? CRACKED : TORN; }
    /** What one of him was doing a moment ago. */
    private static final class Gaze { float at = -1, yaw, pitch, speed; }
    private static final Map<BossMob, Gaze> GAZE = new WeakHashMap<>();

    VoldemortRenderer(EntityRendererProvider.Context c) { super(c, new Model()); withRenderLayer(new AutoGlowingGeoLayer<>(this)); shadowRadius = 0; } // his shadow is drawn by vfx, and is not where it should be
    @Override public State createRenderState(BossMob e, Void v) { return new State(); }
    @Override public Identifier getTextureLocation(State s) { return look(s.getOrDefaultGeckolibData(FLAGS, 0)); }
    @Override public void addRenderData(BossMob e, Void v, State s, float pt) {
        int f = (e.flag(BossMob.WANDLESS) ? BossMob.WANDLESS : 0) | (e.flag(BossMob.TORN) ? BossMob.TORN : 0) | (e.flag(BossMob.CRACKED) ? BossMob.CRACKED : 0) | (e.flag(BossMob.SPENT) ? BossMob.SPENT : 0) | (e.flag(BossMob.LIMP) ? BossMob.LIMP : 0); s.addGeckolibData(FLAGS, f);
        Gaze g = GAZE.computeIfAbsent(e, k -> new Gaze()); float t = e.tickCount + pt, dt = g.at < 0 || t < g.at || t - g.at > 20 ? 20 : t - g.at; g.at = t; Vec3 p = e.getPosition(pt); float body = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot), wy = 0, wp = 0; boolean spent = (f & BossMob.SPENT) != 0;
        Player q = (f & BossMob.LIMP) != 0 ? null : e.level().getNearestPlayer(e, 40);
        if (q != null) { Vec3 to = q.getEyePosition(pt).subtract(p.x, p.y + 2.45 * e.size(), p.z); double flat = Math.hypot(to.x, to.z); wy = Mth.clamp(Mth.wrapDegrees((float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90 - body), spent ? -30 : -78, spent ? 30 : 78); wp = Mth.clamp((float) (-Mth.atan2(to.y, flat) * Mth.RAD_TO_DEG), -30, spent ? 20 : 42); }
        float k = 1 - (float) Math.pow(spent ? .93 : .84, dt); g.yaw += (wy - g.yaw) * k; g.pitch += (wp - g.pitch) * k; Vec3 went = new Vec3(e.getX() - e.xOld, 0, e.getZ() - e.zOld); float ahead = (float) went.dot(e.forward()); if (went.lengthSqr() > 4) ahead = 0; g.speed += (Mth.clamp(ahead, -.3f, .45f) - g.speed) * (1 - (float) Math.pow(.86, dt));
        float slow = t * .021f + e.getId(), tilt = spent ? 0 : 9 * Mth.sin(slow) * Math.max(0, Mth.sin(slow * .37f + 1)), blink = blink(e.tickCount % 233 + pt - 200); Vec3 cam = Minecraft.getInstance().gameRenderer.mainCamera().position();
        s.addGeckolibData(LIVE, new float[]{g.yaw, g.pitch, tilt, spent ? Math.max(blink, blink(e.tickCount % 71 + pt - 50)) : blink, t, g.speed, (float) cam.distanceTo(p.add(0, 2, 0)), e.size()});
    }
    /** Closed for a moment, one lid just after the other: about once in twelve seconds. */
    private static float blink(float t) { return t < 0 || t > 6 ? 0 : t < 2 ? t / 2 : t < 3 ? 1 : (6 - t) / 3; }
    @Override public void scaleModelForRender(RenderPassInfo<State> p, float w, float h) { float s = p.getOrDefaultGeckolibData(LIVE, STILL)[7]; super.scaleModelForRender(p, w * s, h * s); }
    @Override public void adjustModelBonesForRender(RenderPassInfo<State> p, BoneSnapshots b) {
        int f = p.getOrDefaultGeckolibData(FLAGS, 0); float[] a = p.getOrDefaultGeckolibData(LIVE, STILL); float yaw = a[0] * Mth.DEG_TO_RAD, pitch = a[1] * Mth.DEG_TO_RAD, tilt = a[2] * Mth.DEG_TO_RAD; boolean spent = (f & BossMob.SPENT) != 0;
        if ((f & BossMob.WANDLESS) != 0) b.ifPresent("wand", k -> k.skipRender(true).skipChildrenRender(true));
        b.ifPresent("neck", k -> k.setRotX(k.getRotX() - pitch * .35f).setRotY(k.getRotY() - yaw * .38f)); b.ifPresent("head", k -> k.setRotX(k.getRotX() - pitch * .65f).setRotY(k.getRotY() - yaw * .62f).setRotZ(k.getRotZ() + tilt));
        float close = (spent ? 1.5f : 1) + a[3] * 1.7f; // an old man's lids are heavy
        for (String l : LIDS) b.ifPresent(l, k -> k.setScaleY(close));
        // from far away two red points are all there is: the light round his eyes grows with the distance, so that it stays about as wide on the screen
        float far = Mth.clamp((a[6] - 5) / 25, 0, 1); b.ifPresent("gaze", k -> { if (spent || a[3] > .6f) k.skipRender(true); else k.setScale(.85f + far * .7f, .85f + far * 1.5f, 1); });
        float[] flare = {0}; b.ifPresent("flare", k -> flare[0] = Math.abs(k.getTranslateX())); Cloth.move(b, a[4], spent ? .10f : 1 + flare[0] / 40, flare[0], spent ? a[5] * .3f : a[5]);
    }
    private static final String[] LIDS = {"lid_r", "lid_l"};
    @Override protected int getBlockLightLevel(BossMob e, BlockPos p) { return Math.max(e.flag(BossMob.SPENT) ? 6 : 13, super.getBlockLightLevel(e, p.above())); /* never quite dark: a pale face and folds in the robe, whatever happens to the lamps */ }
    @Override protected AABB getBoundingBoxForCulling(BossMob e, float pt) { return e.getBoundingBox().inflate(e.flag(BossMob.TORN) ? 3.2 : 1.5, 1.6, e.flag(BossMob.TORN) ? 3.2 : 1.5); }
}
