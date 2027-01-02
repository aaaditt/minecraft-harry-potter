package dev.saga.magic.quidditch;

import dev.saga.core.api.SagaState;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.*;

/** A student on a broom. All thinking is done in Game; the entity is only rider, robe and broom. */
public final class MatchBot extends Entity {
    private static final EntityDataAccessor<Integer> HOUSE = SynchedEntityData.defineId(MatchBot.class, EntityDataSerializers.INT), LOOK = SynchedEntityData.defineId(MatchBot.class, EntityDataSerializers.INT), ROLE = SynchedEntityData.defineId(MatchBot.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> DAZED = SynchedEntityData.defineId(MatchBot.class, EntityDataSerializers.BOOLEAN);
    public MatchBot(EntityType<? extends MatchBot> t, Level l) { super(t, l); noPhysics = true; setNoGravity(true); }
    void show(SagaState.House h, int look) { entityData.set(HOUSE, h.ordinal()); entityData.set(LOOK, look); }
    void state(Game.Role r, boolean dazed) { entityData.set(ROLE, r.ordinal()); entityData.set(DAZED, dazed); }
    public SagaState.House house() { return SagaState.House.values()[Math.clamp(entityData.get(HOUSE), 0, 3)]; }
    /** 0 to 9: hair, skin and face. */
    public int look() { return entityData.get(LOOK); }
    public Game.Role role() { return Game.Role.values()[Math.clamp(entityData.get(ROLE), 0, 3)]; }
    public boolean dazed() { return entityData.get(DAZED); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(HOUSE, 0).define(LOOK, 0).define(ROLE, 3).define(DAZED, false); }
    @Override protected InterpolationHandler createInterpolationHandler() { return LinearInterpolationHandler.create(this, 2); }
    @Override public void tick() { super.tick(); if (level().isClientSide()) getInterpolation().interpolate(); else if (!Match.owns(this)) discard(); }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean shouldBeSaved() { return false; }
}
