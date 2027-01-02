package dev.saga.magic.quidditch;

import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.*;

/** Quaffle, Bludger or Snitch. The match moves it; this only shows where it is. */
public final class MatchBall extends Entity {
    public static final int QUAFFLE = 0, BLUDGER = 1, SNITCH = 2;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(MatchBall.class, EntityDataSerializers.INT);
    public MatchBall(EntityType<? extends MatchBall> t, Level l) { super(t, l); noPhysics = true; setNoGravity(true); }
    public int kind() { return entityData.get(KIND); }
    void kind(int k) { entityData.set(KIND, k); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(KIND, QUAFFLE); }
    @Override protected InterpolationHandler createInterpolationHandler() { return LinearInterpolationHandler.create(this, 2); }
    @Override public void tick() { super.tick(); if (level().isClientSide()) getInterpolation().interpolate(); else if (!Match.owns(this)) discard(); }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean shouldBeSaved() { return false; }
}
