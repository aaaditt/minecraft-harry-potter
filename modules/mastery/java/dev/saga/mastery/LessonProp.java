package dev.saga.mastery;

import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.phys.Vec3;

import java.util.UUID;
import java.util.function.Consumer;

/** A thing in a lesson: "item:&lt;model&gt;", orb, ring, star, mark, smoke, fire, beacon, board. Drawn by PropRenderer, never saved. */
public class LessonProp extends Entity implements Shown {
    static final EntityDataAccessor<String> KIND = SynchedEntityData.defineId(LessonProp.class, EntityDataSerializers.STRING);
    static final EntityDataAccessor<Integer> COLOR = SynchedEntityData.defineId(LessonProp.class, EntityDataSerializers.INT), STATE = SynchedEntityData.defineId(LessonProp.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Float> SCALE = SynchedEntityData.defineId(LessonProp.class, EntityDataSerializers.FLOAT);
    private UUID viewer; private Consumer<ServerPlayer> use;
    /** Client: when the state last changed, for soft movement. */
    public int stateSince, stateBefore, kindSince = -99; public String kindBefore = ""; private int stateNow; private String kindNow = "";
    /** Set when a lesson puts the thing away: it shrinks into light for a moment before it is gone. */
    public static final int LEAVING = 99, LEAVE_TICKS = 6;

    public LessonProp(EntityType<? extends LessonProp> t, Level l) { super(t, l); noPhysics = true; setNoGravity(true); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(KIND, "orb").define(COLOR, -1).define(STATE, 0).define(SCALE, 1f); }
    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> k) { super.onSyncedDataUpdated(k); if (STATE.equals(k)) { stateSince = tickCount; stateBefore = stateNow; stateNow = state(); } else if (KIND.equals(k) && !kind().equals(kindNow)) { kindBefore = kindNow; kindNow = kind(); if (!kindBefore.isEmpty()) kindSince = tickCount; } }
    @Override protected InterpolationHandler createInterpolationHandler() { return LinearInterpolationHandler.create(this, 2); }
    @Override public void tick() { super.tick(); if (level().isClientSide()) getInterpolation().interpolate(); else if (near > 0 && tickCount % 10 == 0) setCustomNameVisible(level().getNearestPlayer(this, near) != null); }
    private double near;
    /** The name shows only while somebody stands within this many blocks. */
    void nameWithin(double blocks) { near = blocks; }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean broadcastToPlayer(ServerPlayer p) { return (viewer == null || viewer.equals(p.getUUID())) && (audience == null || audience.test(p)); }
    private java.util.function.Predicate<ServerPlayer> audience;
    @Override public void audience(java.util.function.Predicate<ServerPlayer> who) { audience = who; }
    @Override public boolean isPickable() { return use != null || level().isClientSide() && state() == USABLE; }
    @Override public InteractionResult interact(Player p, InteractionHand hand, Vec3 at) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        if (p instanceof ServerPlayer sp && use != null) use.accept(sp);
        return use != null || state() == USABLE ? InteractionResult.SUCCESS : InteractionResult.PASS;
    }
    /** State of props that can be used by hand outside lessons (the quill, the garden bed). */
    public static final int USABLE = 100;
    public void onUse(Consumer<ServerPlayer> c) { use = c; state(USABLE); }

    public String kind() { return entityData.get(KIND); }
    public int color() { return entityData.get(COLOR); }
    public int state() { return entityData.get(STATE); }
    public float size() { return entityData.get(SCALE); }
    public void kind(String k) { entityData.set(KIND, k); }
    public void color(int c) { entityData.set(COLOR, c); }
    public void state(int s) { entityData.set(STATE, s); }
    public void size(float s) { entityData.set(SCALE, s); }
    public void viewer(UUID u) { viewer = u; }
}
