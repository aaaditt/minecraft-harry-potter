package dev.saga.bosses.entity;

import dev.saga.bosses.fight.FightBase;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.function.BiConsumer;

/** A curse in the air. It is a Projectile, so Protego turns it round; then it belongs to the player and hurts the one who sent it. Walls and gravestones stop it. */
public final class Curse extends Projectile {
    private static final EntityDataAccessor<Integer> COLOR = SynchedEntityData.defineId(Curse.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> SIZE = SynchedEntityData.defineId(Curse.class, EntityDataSerializers.FLOAT);
    private FightBase fight; public float damage = 4; private int life = 80; public Vec3 bend; public boolean returned;
    /** Runs instead of the plain damage when a player is hit. */
    public BiConsumer<Curse, ServerPlayer> onHit;
    /** Client: where it has been, newest first. */
    public final double[][] trail = new double[12][];

    public Curse(EntityType<? extends Curse> t, Level l) { super(t, l); noPhysics = true; }
    public void setup(FightBase f, Entity from, Vec3 at, Vec3 speed, int color, float damage, float size) { fight = f; setOwner(from); setPos(at.x, at.y, at.z); setDeltaMovement(speed); entityData.set(COLOR, color); entityData.set(SIZE, size); this.damage = damage; }
    public int color() { return entityData.get(COLOR); }
    public float size() { return entityData.get(SIZE); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(COLOR, 0xFF38E05A); b.define(SIZE, 1f); }
    @Override public boolean isPickable() { return false; }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override public void tick() {
        baseTick(); Vec3 v = getDeltaMovement(), from = position();
        if (level().isClientSide()) {
            System.arraycopy(trail, 0, trail, 1, trail.length - 1); trail[0] = new double[]{getX(), getY() + 0.2, getZ()}; if (v.lengthSqr() > 0) setPos(from.add(v)); return;
        }
        ServerLevel l = (ServerLevel) level(); if (fight == null || !fight.running() || --life < 0) { discard(); return; }
        if (!returned && getOwner() instanceof ServerPlayer p) { returned = true; life = 60; fight.turned(this, p); v = getDeltaMovement(); }
        if (!returned && bend != null) { v = v.add(bend); setDeltaMovement(v); needsSync = true; }
        Vec3 to = from.add(v); HitResult wall = l.clip(new ClipContext(from.add(0, 0.2, 0), to.add(0, 0.2, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)); if (wall.getType() != HitResult.Type.MISS) to = wall.getLocation().subtract(0, 0.2, 0);
        AABB way = new AABB(from, to).inflate(0.45).move(0, 0.2, 0);
        if (returned) { BossBody b = fight.touches(way); if (b != null) { fight.returned(this, b, getOwner() instanceof ServerPlayer p ? p : null); end(l, b.position().add(0, b.getBbHeight() * 0.6, 0)); return; } }
        else for (ServerPlayer p : fight.active()) if (p.getBoundingBox().intersects(way)) {
            if (fight.perfectWard(p, from)) { fight.reflect(this, p); return; }
            if (onHit != null) onHit.accept(this, p); else fight.hurt(p, damage, from); end(l, p.position().add(0, 1, 0)); return;
        }
        if (!returned && fight.stops(way)) { end(l, to); return; }
        setPos(to.x, to.y, to.z); if (wall.getType() != HitResult.Type.MISS) end(l, wall.getLocation());
    }
    private void end(ServerLevel l, Vec3 at) { fight.splash(at, color(), size()); discard(); }
    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 128 * 128; }
}
