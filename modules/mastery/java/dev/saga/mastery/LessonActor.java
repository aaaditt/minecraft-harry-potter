package dev.saga.mastery;

import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;

import java.util.UUID;

/** A figure or target in a lesson. It is alive, so that real spells accept it, but nothing can hurt or push it. "actor:&lt;look&gt;", "rider:&lt;look&gt;", "target:&lt;model&gt;". */
public class LessonActor extends PathfinderMob implements Shown {
    static final EntityDataAccessor<String> KIND = SynchedEntityData.defineId(LessonActor.class, EntityDataSerializers.STRING);
    static final EntityDataAccessor<Integer> COLOR = SynchedEntityData.defineId(LessonActor.class, EntityDataSerializers.INT), STATE = SynchedEntityData.defineId(LessonActor.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Float> SIZE = SynchedEntityData.defineId(LessonActor.class, EntityDataSerializers.FLOAT);
    private UUID viewer; public int stateSince, stateBefore; private int stateNow;

    public LessonActor(EntityType<? extends LessonActor> t, Level l) { super(t, l); setNoAi(true); setNoGravity(true); setSilent(true); setPersistenceRequired(); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(KIND, "actor:dummy").define(COLOR, -1).define(STATE, 0).define(SIZE, 1f); }
    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> k) { super.onSyncedDataUpdated(k); if (STATE.equals(k)) { stateSince = tickCount; stateBefore = stateNow; stateNow = state(); } }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override public boolean isPushable() { return false; }
    @Override protected void pushEntities() {}
    @Override public boolean shouldBeSaved() { return false; }
    @Override public boolean broadcastToPlayer(ServerPlayer p) { return (viewer == null || viewer.equals(p.getUUID())) && (audience == null || audience.test(p)); }
    private java.util.function.Predicate<ServerPlayer> audience;
    @Override public void audience(java.util.function.Predicate<ServerPlayer> who) { audience = who; }

    public String kind() { return entityData.get(KIND); }
    public int color() { return entityData.get(COLOR); }
    public int state() { return entityData.get(STATE); }
    public float size() { return entityData.get(SIZE); }
    public void kind(String k) { entityData.set(KIND, k); }
    public void color(int c) { entityData.set(COLOR, c); }
    public void state(int s) { entityData.set(STATE, s); }
    public void size(float s) { entityData.set(SIZE, s); }
    public void viewer(UUID u) { viewer = u; }
}
