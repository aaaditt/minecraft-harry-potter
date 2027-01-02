package dev.saga.bosses.entity;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.level.Level;

/** An invisible place to hit: a coil of a snake, the neck of a dragon, the chain of a chandelier. */
public final class BossPart extends BossBody {
    private static final EntityDataAccessor<Float> W = SynchedEntityData.defineId(BossPart.class, EntityDataSerializers.FLOAT), H = SynchedEntityData.defineId(BossPart.class, EntityDataSerializers.FLOAT);
    /** The body it belongs to, or null for a thing in the room. */
    public BossBody owner;
    /** What it is, for the fight. */
    public String what = ""; public int index;
    public BossPart(EntityType<? extends BossPart> t, Level l) { super(t, l); noPhysics = true; setInvisible(true); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(W, 1f); b.define(H, 1f); }
    public BossPart size(float w, float h) { entityData.set(W, w); entityData.set(H, h); refreshDimensions(); return this; }
    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> k) { super.onSyncedDataUpdated(k); if (W.equals(k) || H.equals(k)) refreshDimensions(); }
    @Override protected EntityDimensions getDefaultDimensions(Pose p) { return EntityDimensions.fixed(entityData.get(W), entityData.get(H)); }
    @Override public void tick() { if (!level().isClientSide() && owner != null && owner.isRemoved()) { discard(); return; } super.tick(); }
}
