package dev.saga.bosses.entity;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.util.GeckoLibUtil;
import dev.saga.bosses.fight.FightBase;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

import java.util.function.Consumer;

/** A thing in flight or lying about: club, chandelier, barrel, egg, roast, cup, diary, phoenix, and the chain of the dragon. Flies along a curve the fight has worked out; `landed` runs once. */
public final class Prop extends Entity implements GeoEntity {
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private FightBase fight; public Vec3 speed = Vec3.ZERO; public double gravity; public double floor = -999; public float spin; private Consumer<Prop> landed; private Vec3 roll; private boolean rolling;
    private static final EntityDataAccessor<String> LOOP = SynchedEntityData.defineId(Prop.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Float> SIZE = SynchedEntityData.defineId(Prop.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> TARGET = SynchedEntityData.defineId(Prop.class, EntityDataSerializers.INT);
    public Prop(EntityType<? extends Prop> t, Level l) { super(t, l); noPhysics = true; }
    public void bind(FightBase f) { fight = f; }
    /** What it does all the time: a loop of its model. */
    public Prop loop(String s) { if (!loop().equals(s)) entityData.set(LOOP, s); return this; }
    public String loop() { return entityData.get(LOOP); }
    /** How large it is drawn; for the chain: how many blocks of it there are. */
    public Prop size(float s) { entityData.set(SIZE, s); return this; }
    public float size() { return entityData.get(SIZE); }
    /** The body at the other end of the chain. */
    public Prop target(Entity e) { entityData.set(TARGET, e.getId()); return this; }
    public int target() { return entityData.get(TARGET); }
    /** Client: how much it rattles, 0 to 1. */
    public float rattle;
    /** Moves it to a place and turns it the way it went. */
    public void fly(Vec3 to, float most) { double dx = to.x - getX(), dz = to.z - getZ(); setPos(to); if (dx * dx + dz * dz > 1e-4) setYRot(Mth.approachDegrees(getYRot(), (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90, most)); needsSync = true; }
    /** Thrown so that it comes down on `to` after `ticks`. */
    public void toss(Vec3 to, int ticks, double gravity, Consumer<Prop> landed) {
        this.gravity = gravity; floor = to.y; this.landed = landed; Vec3 d = to.subtract(position()); double up = d.y / ticks + gravity * (ticks + 1) / 2; speed = new Vec3(d.x / ticks, up, d.z / ticks);
    }
    /** Falls and then rolls on in a direction until it lies still. Its model needs a loop `roll`. */
    public void tumble(double floor, double gravity, Vec3 roll) { this.floor = floor; this.gravity = gravity; this.roll = roll; }
    public void drop(double floor, double gravity, Consumer<Prop> landed) { this.floor = floor; this.gravity = gravity; this.landed = landed; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(LOOP, "idle"); b.define(SIZE, 1f); b.define(TARGET, -1); }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override public void tick() {
        super.tick(); if (level().isClientSide()) return;
        if (fight == null || !fight.running()) { discard(); return; }
        if (rolling) { roll = roll.scale(0.93); setPos(getX() + roll.x, floor, getZ() + roll.z); needsSync = true; if (roll.lengthSqr() < 4e-4) { rolling = false; roll = null; loop("idle"); } return; }
        if (gravity > 0 || speed.lengthSqr() > 0) {
            speed = speed.add(0, -gravity, 0); Vec3 p = position().add(speed); boolean down = p.y <= floor && speed.y < 0;
            setPos(p.x, down ? floor : p.y, p.z); setYRot(getYRot() + spin); needsSync = true;
            if (down && roll != null) { speed = Vec3.ZERO; gravity = 0; spin = 0; rolling = true; loop("roll"); return; }
            if (down) { speed = Vec3.ZERO; gravity = 0; spin = 0; Consumer<Prop> c = landed; landed = null; if (c != null) c.accept(this); }
        }
    }
    @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) { c.add(new AnimationController<Prop>("main", 5, s -> s.setAndContinue(RawAnimation.begin().thenLoop(loop())))); }
    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }
}
