package dev.saga.magic.item;

import dev.saga.core.api.Fx;
import dev.saga.magic.Mag;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.*;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.phys.Vec3;

import java.util.UUID;

/** Things that come alive for a moment: a chocolate frog that wants to get away, a Howler that has something to say. */
public final class Lively extends Entity {
    public static final int FROG = 0, HOWLER = 1, CROUCH = 6;
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(Lively.class, EntityDataSerializers.INT), TIME = SynchedEntityData.defineId(Lively.class, EntityDataSerializers.INT);
    private int wait = 16, hops; private boolean grounded = true, done; private UUID owner;
    /** For the picture: stretched in the air, squashed on landing; now and one tick ago. */
    public float leap, leapO, squash, squashO;
    public Lively(EntityType<? extends Lively> t, Level l) { super(t, l); }
    public int kind() { return entityData.get(KIND); }
    /** Frog: ticks until the next leap, if it is near. Howler: how long it shouts. */
    public int time() { return entityData.get(TIME); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(KIND, FROG); b.define(TIME, 99); }
    private static Lively add(ServerLevel l, int kind, Vec3 at, float yaw, int time) { Lively e = new Lively(MagicEntities.LIVELY, l); e.entityData.set(KIND, kind); e.entityData.set(TIME, time); e.snapTo(at.x, at.y, at.z, yaw, 0); l.addFreshEntity(e); return e; }
    static void frog(ServerPlayer p) { Vec3 v = Mag.flat(p.getLookAngle()).yRot((p.getRandom().nextFloat() - 0.5f) * 1.2f); Lively e = add(p.level(), FROG, new Vec3(p.getX(), p.getEyeY() - 0.4, p.getZ()), (float) Math.toDegrees(Math.atan2(-v.x, v.z)), 99); e.owner = p.getUUID(); e.setDeltaMovement(v.scale(0.24).add(0, 0.3, 0)); e.grounded = false; Mag.sound(p.level(), "magic.frog", e.position(), 0.7f, 1); }
    /** Rises from the hand, shouts for so many ticks and burns. */
    public static void howler(ServerPlayer p, int ticks) { Vec3 v = Mag.flat(p.getLookAngle()); Lively e = add(p.level(), HOWLER, p.position().add(v.scale(0.9)).add(0, 1, 0), p.getYRot() + 180, ticks); e.owner = p.getUUID(); e.noPhysics = true; }
    public static final int RISE = 26, BURN = 26;

    @Override public void tick() {
        super.tick(); if (kind() == HOWLER) { howl(); return; }
        leapO = leap; squashO = squash; boolean client = level().isClientSide(); setDeltaMovement(getDeltaMovement().add(0, -0.045, 0)); move(MoverType.SELF, getDeltaMovement()); setDeltaMovement(getDeltaMovement().multiply(onGround() ? 0.3 : 0.98, 0.98, onGround() ? 0.3 : 0.98));
        leap += ((onGround() ? 0 : 1) - leap) * 0.45f; if (onGround() && !grounded) squash = 1; squash *= 0.72f; grounded = onGround(); if (client) return;
        ServerLevel l = (ServerLevel) level(); if (tickCount > 2400 || getY() < l.getMinY() - 20) { give(null); return; } if (!onGround()) { entityData.set(TIME, 99); return; } if (--wait <= CROUCH) entityData.set(TIME, Math.max(0, wait)); if (wait > 0) return;
        Player near = l.getNearestPlayer(this, 7); Vec3 away = near == null ? Vec3.directionFromRotation(0, random.nextFloat() * 360) : Mag.flat(position().subtract(near.position())).yRot((random.nextFloat() - 0.5f) * 1.8f); double strong = Math.max(0.1, 0.25 - hops * 0.012); setYRot((float) Math.toDegrees(Math.atan2(-away.x, away.z))); setDeltaMovement(away.x * strong, 0.3 + strong * 0.4, away.z * strong); needsSync = true;
        hops++; wait = 14 + random.nextInt(16) + hops * 2; Mag.sound(l, "magic.frog", position(), 0.6f, 0.9f + random.nextFloat() * 0.3f);   // it gets tired
    }
    private void howl() {
        if (!(level() instanceof ServerLevel l)) return; int all = time(), t = tickCount; Entity o = owner == null ? null : l.getEntity(owner); double y = Math.min(1, Math.max(0, t - 12) / 14.0) * 0.75 + Math.sin(t * 0.2) * 0.02; if (o != null && t < RISE + all && o.distanceToSqr(this) < 64) { Vec3 v = o.position().subtract(position()); setYRot((float) Math.toDegrees(Math.atan2(-v.x, v.z))); }
        if (t == 12) startY = getY(); if (t > 12) setPos(getX(), startY + y, getZ()); if (t == RISE) Fx.shake(l, position(), 0.5f, 10); if (t > RISE && t < RISE + all && (t - RISE) % 24 == 0) Fx.shake(l, position(), 0.25f, 5);
        if (t == RISE + all) { Fx.burst(l, "web_burn", position().add(0, 0.5, 0), 0xFFE0203A, 1); Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.burning_letter")), position(), 0.9f, 1); } if (t > RISE + all && t % 3 == 0) l.sendParticles(net.minecraft.core.particles.ParticleTypes.ASH, getX(), getY() + 0.5, getZ(), 6, 0.25, 0.25, 0.25, 0.01); if (t > RISE + all + BURN) discard();
    }
    private double startY;
    /** Back to an item: into the hand of whoever caught it, or onto the floor. */
    private void give(Player p) { if (done) return; done = true; ItemStack s = new ItemStack(MagicItems.FROG); s.set(MagicItems.VARIANT, 1); MagicItems.look(s, 1); if (p == null || !p.getInventory().add(s)) level().addFreshEntity(new ItemEntity(level(), getX(), getY(), getZ(), s)); discard(); }
    private boolean caught(Player p) { if (kind() != FROG || tickCount < 6) return false; if (level() instanceof ServerLevel l) { Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.caught")), position(), 0.8f, 1); Mag.sound(l, "magic.frog", position(), 0.5f, 1.4f); give(p); } return true; }
    @Override public InteractionResult interact(Player p, InteractionHand h, Vec3 at) { return caught(p) ? InteractionResult.SUCCESS : InteractionResult.PASS; }
    /** Once it is tired it can simply be walked into. */
    @Override public void playerTouch(Player p) { if (hops >= 3 && !level().isClientSide()) caught(p); }
    @Override public boolean isPickable() { return kind() == FROG; }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return s.getEntity() instanceof Player p && caught(p); }
    /** The server stops, or nobody is near any more: whoever let the frog go has it back in his pocket, if he is there to get it. */
    @Override public void remove(RemovalReason r) {
        if (!done && kind() == FROG && r != RemovalReason.DISCARDED && level() instanceof ServerLevel l && owner != null) { done = true; ServerPlayer p = l.getServer().getPlayerList().getPlayer(owner); ItemStack s = new ItemStack(MagicItems.FROG); s.set(MagicItems.VARIANT, 1); MagicItems.look(s, 1); if (p != null) dev.saga.core.api.Rewards.deliver(p, s); }
        super.remove(r);
    }
    @Override public boolean shouldBeSaved() { return false; }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
}
