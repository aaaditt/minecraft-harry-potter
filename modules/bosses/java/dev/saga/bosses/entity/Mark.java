package dev.saga.bosses.entity;

import net.minecraft.core.BlockPos;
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

import java.util.HashMap;
import java.util.Map;

/** The sign on the ground before a blow. It fills up until the blow falls, then flashes. Drawn by us, so it is there even without the effects module. */
public final class Mark extends Entity {
    public enum Shape { CIRCLE, LINE, CONE, RING }
    /** What the sign asks for. It is told by colour and pattern of the edge alone; the fill may show the element (fire, venom, curse). Pale and unbroken: step aside. Blue bricks: ward. Gold teeth: strike. Green-white dots with arrows that rise: come here. */
    public enum Sense {
        STEP(0xFFF3EBD2), WARD(0xFF5AA0F0), STRIKE(0xFFF2C14E), GOAL(0xFFB6F5DC);
        public final int color; Sense(int c) { color = c; }
    }
    private static final EntityDataAccessor<Integer> SHAPE = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.INT), LIFE = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.INT), COLOR = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.INT), SENSE = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> A = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.FLOAT), B = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.FLOAT), YAW = SynchedEntityData.defineId(Mark.class, EntityDataSerializers.FLOAT);
    public Mark(EntityType<? extends Mark> t, Level l) { super(t, l); noPhysics = true; }
    /** a: radius or length; b: width of a line, or half the angle of a cone in degrees, or the inner radius of a ring. */
    public Mark set(Shape s, float a, float b, float yaw, int life, int color) { entityData.set(SHAPE, s.ordinal()); entityData.set(A, a); entityData.set(B, b); entityData.set(YAW, yaw); entityData.set(LIFE, life); entityData.set(COLOR, color); return this; }
    public Mark sense(Sense s) { entityData.set(SENSE, s.ordinal()); return this; }
    public Sense sense() { return Sense.values()[Math.floorMod(entityData.get(SENSE), 4)]; }
    /** Goes along under a body, on the ground at height y. */
    public Mark follow(Entity e, double y) { followed = e; ground = y; return this; }
    private Entity followed; private double ground;
    public Shape shape() { return Shape.values()[Math.floorMod(entityData.get(SHAPE), 4)]; }
    public float a() { return entityData.get(A); }
    public float b() { return entityData.get(B); }
    public float yaw() { return entityData.get(YAW); }
    public void yaw(float y) { entityData.set(YAW, y); }
    public int life() { return Math.max(1, entityData.get(LIFE)); }
    public int color() { return entityData.get(COLOR); }
    private final Map<Long, Float> heights = new HashMap<>();
    /** Client: height of the ground at a place of the sign, relative to it, so that it lies on uneven ground too. */
    public float ground(double x, double z) {
        int bx = Mth.floor(getX() + x), bz = Mth.floor(getZ() + z); return heights.computeIfAbsent(BlockPos.asLong(bx, 0, bz), k -> {
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(); int y = Mth.floor(getY() + 0.1);
            for (int d = 2; d >= -3; d--) { p.set(bx, y + d, bz); var s = level().getBlockState(p).getCollisionShape(level(), p); if (!s.isEmpty()) { if (d == 2) return 0f; double top = y + d + s.max(net.minecraft.core.Direction.Axis.Y) + 0.06 - getY(); return top > 1.6 ? 0f : (float) top; } }
            return 0f; });
    }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(SHAPE, 0); b.define(LIFE, 20); b.define(SENSE, 0); b.define(COLOR, 0xFFE9E2CC); b.define(A, 1f); b.define(B, 1f); b.define(YAW, 0f); }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override public void tick() { super.tick(); if (level().isClientSide()) { if (xOld != getX() || zOld != getZ()) heights.clear(); return; } if (followed != null && !followed.isRemoved()) setPos(followed.getX(), ground, followed.getZ()); if (tickCount > life() + 6) discard(); }
    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 96 * 96; }
}
