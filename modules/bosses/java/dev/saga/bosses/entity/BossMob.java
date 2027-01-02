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
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** A body on legs, or floating. `loop` is what it does all the time, `act` a single movement on top of it. */
public class BossMob extends BossBody implements GeoEntity {
    /** Bits of `flags`: the troll holds its club; shown pale and seen through; standing still without breath. Voldemort: robe torn open and wings of smoke; green light under broken skin; nothing left but a man; looks at nobody any more. */
    public static final int ARMED = 1, GHOST = 2, WANDLESS = 4, TORN = 8, CRACKED = 16, SPENT = 32, LIMP = 64;
    /** Single movements; every model has the ones its fight uses (test/BossCheck.java compares the two). */
    public static final String[] ACTS = {"slam", "sweep", "throw", "roar", "pain", "death", "cast", "cast2", "heavy", "quick", "avada", "conjure", "flick", "flee", "fire", "tail", "gust", "stamp", "rise", "strike", "block", "arrive", "change"};
    private static final EntityDataAccessor<String> LOOP = SynchedEntityData.defineId(BossMob.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> FLAGS = SynchedEntityData.defineId(BossMob.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> PACE = SynchedEntityData.defineId(BossMob.class, EntityDataSerializers.FLOAT), SIZE = SynchedEntityData.defineId(BossMob.class, EntityDataSerializers.FLOAT);
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    /** Falls to the ground when it is above it. Floating bodies leave it off. */
    public boolean heavy = true;

    public BossMob(EntityType<? extends BossMob> t, Level l) { super(t, l); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(LOOP, "idle"); b.define(FLAGS, 0); b.define(PACE, 1f); b.define(SIZE, 1f); }
    public String loop() { return entityData.get(LOOP); }
    public void loop(String s) { entityData.set(LOOP, s); }
    public boolean flag(int f) { return (entityData.get(FLAGS) & f) != 0; }
    public void flag(int f, boolean on) { int v = entityData.get(FLAGS); entityData.set(FLAGS, on ? v | f : v & ~f); }
    public void pace(float p) { entityData.set(PACE, p); }
    public float size() { return entityData.get(SIZE); }
    public void size(float s) { entityData.set(SIZE, s); }
    /** One movement, timed by the server's own counter. */
    public void act(String name) { triggerAnim("main", name); }
    public void stopAct() { stopTriggeredAnim("main", null); }

    @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) {
        AnimationController<BossMob> k = new AnimationController<BossMob>("main", 4, s -> { s.controller().setAnimationSpeed(entityData.get(PACE)); return s.setAndContinue(RawAnimation.begin().thenLoop(loop())); });
        for (String a : ACTS) k.triggerableAnim(a, a.equals("death") || a.equals("flee") ? RawAnimation.begin().thenPlayAndHold(a) : RawAnimation.begin().thenPlay(a));
        c.add(k);
    }
    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }
    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 160 * 160; }

    /** Turns at most `most` degrees towards a place. */
    public void face(Vec3 to, float most) { double dx = to.x - getX(), dz = to.z - getZ(); if (dx * dx + dz * dz < 0.01) return; turn((float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90, most); }
    public void turn(float yaw, float most) { float y = Mth.approachDegrees(getYRot(), yaw, most); setYRot(y); setYBodyRot(y); setYHeadRot(y); }
    /** One tick of walking towards a place, stopped by walls. Returns how far away it still is. */
    public double walk(Vec3 to, double speed, float turn) {
        face(to, turn); double dx = to.x - getX(), dz = to.z - getZ(), d = Math.hypot(dx, dz);
        if (d > 0.05) { double s = Math.min(speed, d) / d; move(MoverType.SELF, new Vec3(dx * s, 0, dz * s)); }
        return d;
    }
    public Vec3 forward() { float a = getYRot() * Mth.DEG_TO_RAD; return new Vec3(-Mth.sin(a), 0, Mth.cos(a)); }
    /** A place in front of it: ahead, to its right, above its feet. */
    public Vec3 at(double ahead, double right, double up) { Vec3 f = forward(); return new Vec3(getX() + f.x * ahead - f.z * right, getY() + up, getZ() + f.z * ahead + f.x * right); }
    @Override public void tick() { super.tick(); if (!level().isClientSide() && heavy && !isRemoved() && !onGround()) move(MoverType.SELF, new Vec3(0, -0.35, 0)); else if (!level().isClientSide() && heavy && !isRemoved() && tickCount % 4 == 0) move(MoverType.SELF, new Vec3(0, -0.05, 0)); }
    @Override public float maxUpStep() { return 1.1f; }
}
