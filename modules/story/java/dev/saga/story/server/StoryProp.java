package dev.saga.story.server;

import com.magicwizard.item.ModItems;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.phys.Vec3;

/** A thing in a scene: something to touch, a light, a boat. Never saved; Stagehand makes it again when somebody comes near. */
public class StoryProp extends Entity {
    private static final EntityDataAccessor<String> MODEL = SynchedEntityData.defineId(StoryProp.class, EntityDataSerializers.STRING), LABEL = SynchedEntityData.defineId(StoryProp.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> COLOR = SynchedEntityData.defineId(StoryProp.class, EntityDataSerializers.INT), FLAGS = SynchedEntityData.defineId(StoryProp.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> SIZE = SynchedEntityData.defineId(StoryProp.class, EntityDataSerializers.FLOAT);
    public static final int USABLE = 1, LIT = 2, SPELL = 4, SEAT = 8, AJAR = 16;
    String id = "";
    /** People and things of a story are there for those who play it together; friends in another chapter have their own. */
    int company;
    @Override public boolean broadcastToPlayer(ServerPlayer p) { return dev.saga.core.api.Company.of(p) == company; }
    /** Client only: where a living thing looks (head first, the body follows), when it last moved or was touched, and the creature that lends it its body. */
    public float body, bodyO, head, headO; public int movedAt = -99, touchedAt = -99; public Entity puppet; private Vec3 was;
    /** Client only: how far a gate is open, 0 to 1. */
    public float swing, swingO; private boolean swung;

    public StoryProp(EntityType<? extends StoryProp> t, Level l) { super(t, l); noPhysics = true; setNoGravity(true); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(MODEL, "none").define(LABEL, "").define(COLOR, -1).define(FLAGS, 0).define(SIZE, 1f); }
    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> k) { super.onSyncedDataUpdated(k); if (SIZE.equals(k) || MODEL.equals(k)) refreshDimensions(); }
    /** The box a click finds: never smaller than a hand, so that small things are easy to touch. */
    @Override public EntityDimensions getDimensions(Pose p) { float s = Math.clamp(size() * .9f, .55f, 2.2f); return EntityDimensions.fixed(s, Math.clamp(s * Props.tall(model()), .4f, 2.8f)); }
    /** Things that float have their place in the middle, things that stand have it below. */
    @Override protected net.minecraft.world.phys.AABB makeBoundingBox(Vec3 v) {
        if (model().equals("gate")) { boolean x = Math.abs(net.minecraft.util.Mth.sin(getYRot() * (float) Math.PI / 180)) > .7f; double a = x ? .3 : 2.1, b = x ? 2.1 : .3; return new net.minecraft.world.phys.AABB(v.x - a, v.y, v.z - b, v.x + a, v.y + 4.3, v.z + b); }
        return super.makeBoundingBox(Props.fromBelow(model()) || model().equals("boat") ? v : v.add(0, -getDimensions(getPose()).height() / 2, 0));
    }
    @Override protected InterpolationHandler createInterpolationHandler() { return LinearInterpolationHandler.create(this, 3); }
    @Override public void tick() { super.tick(); if (level().isClientSide()) { getInterpolation().interpolate(); if (Props.kind(model()) == Props.Kind.ALIVE) live(); else if (model().equals("gate")) swing(); } }
    /** The leaves open fast and come to rest slowly; one that finds the gate open already does not see it move. */
    private void swing() { float want = has(LIT) || has(AJAR) ? 1 : 0; if (!swung) { swung = true; swing = swingO = want; } swingO = swing; swing += (want - swing) * .16f; if (Math.abs(want - swing) < .004f) swing = want; }
    /** Looks where it goes, or at the nearest player. */
    private void live() {
        if (was == null) { body = bodyO = head = headO = getYRot(); was = position(); } bodyO = body; headO = head; Vec3 d = position().subtract(was); was = position(); boolean moves = d.horizontalDistanceSqr() > .0004; if (moves) movedAt = tickCount; float want = body;
        if (moves) want = (float) Math.toDegrees(Math.atan2(-d.x, d.z)); else if (tickCount - movedAt > 10) { Player p = level().getNearestPlayer(this, 9); if (p != null) { Vec3 q = p.position().subtract(position()); want = (float) Math.toDegrees(Math.atan2(-q.x, q.z)); } }
        head = net.minecraft.util.Mth.approachDegrees(head, want, moves ? 24 : 8); float off = net.minecraft.util.Mth.wrapDegrees(head - body); if (moves || Math.abs(off) > 38) body = net.minecraft.util.Mth.approachDegrees(body, head, moves ? 20 : 5);
        if (puppet instanceof LivingEntity e) { e.tickCount = tickCount; e.walkAnimation.update((float) Math.min(1, d.horizontalDistance() * 4), .4f, 1); }
    }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean shouldBeSaved() { return false; }
    @Override public boolean isPickable() { return has(USABLE); }
    @Override protected boolean canAddPassenger(Entity e) { return getPassengers().isEmpty(); }
    @Override public Vec3 getPassengerRidingPosition(Entity e) { return position().add(0, .1, 0); }
    @Override public InteractionResult interact(Player p, InteractionHand hand, Vec3 at) {
        if (hand != InteractionHand.MAIN_HAND || !has(USABLE)) return InteractionResult.PASS;
        if (level().isClientSide()) touchedAt = tickCount;
        boolean wand = ModItems.isWand(p.getMainHandItem());
        if (wand && has(SPELL)) return InteractionResult.PASS;                   // the click casts
        if (p instanceof ServerPlayer sp) { dev.saga.core.api.Fx.burst(sp.level(), "dust", getBoundingBox().getCenter(), 0xFFD8C8A8, .35f); level().playSound(null, getX(), getY(), getZ(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(model().equals("brick") ? "score.grounds.brick" : "score.castle.prop")), net.minecraft.sounds.SoundSource.PLAYERS, .8f, 1); Director.use(sp, id); }
        return InteractionResult.SUCCESS;
    }
    public String model() { return entityData.get(MODEL); }
    public String label() { return entityData.get(LABEL); }
    public int color() { return entityData.get(COLOR); }
    public float size() { return entityData.get(SIZE); }
    public boolean has(int flag) { return (entityData.get(FLAGS) & flag) != 0; }
    void show(String model, String label, int color, float size, int flags) { entityData.set(MODEL, model); entityData.set(LABEL, label == null ? "" : label); entityData.set(COLOR, color); entityData.set(SIZE, size); entityData.set(FLAGS, flags); }
}
