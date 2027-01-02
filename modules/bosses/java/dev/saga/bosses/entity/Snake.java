package dev.saga.bosses.entity;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** The entity is the head. Its own yaw stays 0; where the head looks is `yaw` and `pitch`. The body follows on both sides by the same rules (Chain). */
public final class Snake extends BossBody implements GeoEntity {
    public static final int BLIND = 1, HIDDEN = 2;
    public static final String[] ACTS = {"bite", "pain", "death", "blind"};
    private static final EntityDataAccessor<Float> YAW = SynchedEntityData.defineId(Snake.class, EntityDataSerializers.FLOAT), PITCH = SynchedEntityData.defineId(Snake.class, EntityDataSerializers.FLOAT), FLOOR = SynchedEntityData.defineId(Snake.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> FLAGS = SynchedEntityData.defineId(Snake.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<String> LOOP = SynchedEntityData.defineId(Snake.class, EntityDataSerializers.STRING);
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    public final Chain chain; public final double thick; public float yawO, pitchO, yawNow, pitchNow;
    /** Links of the model: how many, where the first one lies behind the head, and how far one lies behind the other (not the step of the chain: a body of short links bends round a person without gaps). */
    public final int links; public final double first, gap;
    private final List<BossPart> parts = new ArrayList<>();

    public Snake(EntityType<? extends Snake> t, Level l) {
        super(t, l); noPhysics = true; boolean big = t == BossEntities.BASILISK, fire = t == BossEntities.FIRE_SNAKE;
        chain = big ? new Chain(28, 1) : fire ? new Chain(18, 0.78125) : new Chain(20, 0.5); thick = big ? 0.56 : fire ? 0.44 : 0.29; links = big ? 26 : fire ? 16 : 30; first = big ? 1.25 : fire ? 0.875 : 0.5; gap = big || fire ? chain.step : 0.3;
    }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(YAW, 0f); b.define(PITCH, 0f); b.define(FLOOR, -64f); b.define(FLAGS, 0); b.define(LOOP, "idle"); }
    public float yaw() { return entityData.get(YAW); }
    public float pitch() { return entityData.get(PITCH); }
    public boolean flag(int f) { return (entityData.get(FLAGS) & f) != 0; }
    public void flag(int f, boolean on) { int v = entityData.get(FLAGS); entityData.set(FLAGS, on ? v | f : v & ~f); if (f == HIDDEN) setInvisible(on); }
    public void loop(String s) { entityData.set(LOOP, s); }
    public void act(String n) { triggerAnim("main", n); }
    public void floor(double y) { entityData.set(FLOOR, (float) y); }
    @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) {
        AnimationController<Snake> k = new AnimationController<Snake>("main", 3, s -> s.setAndContinue(RawAnimation.begin().thenLoop(entityData.get(LOOP))));
        for (String a : ACTS) k.triggerableAnim(a, a.equals("death") ? RawAnimation.begin().thenPlayAndHold(a) : RawAnimation.begin().thenPlay(a));
        c.add(k);
    }
    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }
    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 160 * 160; }

    public Vec3 look() { return direction(yaw(), pitch()); }
    public static Vec3 direction(float yaw, float pitch) { float a = yaw * Mth.DEG_TO_RAD, p = pitch * Mth.DEG_TO_RAD; return new Vec3(-Mth.sin(a) * Mth.cos(p), -Mth.sin(p), Mth.cos(a) * Mth.cos(p)); }
    public void aim(float yaw, float pitch) { entityData.set(YAW, Mth.wrapDegrees(yaw)); entityData.set(PITCH, pitch); }
    /** Turns the head at most `most` degrees towards a place. Returns the angle that is left. */
    public float aimAt(Vec3 to, float most) {
        Vec3 d = to.subtract(position()); float y = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, p = (float) (-Mth.atan2(d.y, Math.hypot(d.x, d.z)) * Mth.RAD_TO_DEG), left = Mth.degreesDifferenceAbs(yaw(), y);
        aim(Mth.approachDegrees(yaw(), y, most), Mth.approach(pitch(), Mth.clamp(p, -60, 60), most)); return Math.max(0, left - most);
    }
    /** Glides to where it looks; height is steered separately, so that the head can stand high over the floor. */
    public void swim(double speed, double height, double lift) { Vec3 f = direction(yaw(), 0); setPos(getX() + f.x * speed, getY() + Mth.clamp(height - getY(), -lift, lift), getZ() + f.z * speed); }
    /** Puts it somewhere at once with the body straight behind it, for instance in a pipe. */
    public void place(Vec3 at, float yaw, float pitch) { snapTo(at.x, at.y, at.z, 0, 0); aim(yaw, pitch); Vec3 d = look(); chain.lay(at.x, at.y, at.z, d.x, d.y, d.z); needsSync = true; parts(); }
    @Override public void tick() {
        super.tick(); if (isRemoved()) return;
        yawO = yawNow; pitchO = pitchNow; yawNow = level().isClientSide() ? Mth.approachDegrees(yawNow, yaw(), Math.max(6, Mth.degreesDifferenceAbs(yawNow, yaw()) * 0.5f)) : yaw(); pitchNow += (pitch() - pitchNow) * 0.5f; if (tickCount < 2) { yawO = yawNow = yaw(); pitchO = pitchNow = pitch(); }
        Vec3 d = direction(yawNow, pitchNow); chain.follow(getX(), getY(), getZ(), d.x, d.y, d.z, entityData.get(FLOOR) + thick);
        if (level() instanceof ServerLevel) parts();
    }
    /** Places to hit along the body: every second link. */
    private void parts() {
        if (!(level() instanceof ServerLevel l) || fight == null) return;
        if (parts.isEmpty()) for (int i = 2; i < chain.n - 2; i += 2) { BossPart p = new BossPart(BossEntities.PART, l); p.bind(fight); p.owner = this; p.what = "body"; p.index = i; p.size((float) thick * 2.3f, (float) thick * 2.1f); p.setPos(chain.x[i], chain.y[i] - thick, chain.z[i]); l.addFreshEntity(p); parts.add(p); fight.keep(p); }
        for (BossPart p : parts) p.setPos(chain.x[p.index], chain.y[p.index] - thick, chain.z[p.index]);
    }
    /** Distance from a place to the body, and the nearest link. */
    public double near(Vec3 p, int from) { double b = 1e9; for (int i = from; i < chain.n; i++) b = Math.min(b, p.distanceToSqr(chain.x[i], chain.y[i], chain.z[i])); return Math.sqrt(b); }
}
