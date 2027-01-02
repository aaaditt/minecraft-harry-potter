package dev.saga.creatures;

import dev.saga.core.api.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/** Nobody is sent this horse before the tower in chapter 5; afterwards it is simply there. Fed raw meat it carries you: faster in the air than a hippogriff, slower to turn. */
public final class Thestral extends Creature {
    static final double TOP = 1.0;
    private static final EntityDataAccessor<Boolean> FLYING = SynchedEntityData.defineId(Thestral.class, EntityDataSerializers.BOOLEAN), TRUSTED = SynchedEntityData.defineId(Thestral.class, EntityDataSerializers.BOOLEAN);
    private double air; private long since; private String friend = "";
    /** The carriage it pulls, or null. */
    Entity harness;

    public Thestral(EntityType<? extends Thestral> t, Level l) { super(t, l); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(FLYING, false); b.define(TRUSTED, false); }
    @Override protected void addAdditionalSaveData(ValueOutput o) { super.addAdditionalSaveData(o); o.putString("friend", friend); }
    @Override protected void readAdditionalSaveData(ValueInput i) { super.readAdditionalSaveData(i); friend = i.getStringOr("friend", ""); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(1, new PanicGoal(this, 1.6)); goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7, 0.0005f)); goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 10)); goalSelector.addGoal(7, new RandomLookAroundGoal(this)); }
    @Override protected String[] acts() { return new String[]{"rear", "eat"}; }
    @Override protected String walk(double v) { return v > 0.2 ? "run" : "walk"; }
    public boolean flying() { return entityData.get(FLYING); }

    /** Who has watched the tower can see it. */
    static boolean sees(ServerPlayer p) { var s = SagaState.get(p); return s.player(p).rewarded("c5_tower") || Skills.getRank(p, Subject.CREATURES) >= Skills.ADEPT; }
    @Override public boolean broadcastToPlayer(ServerPlayer p) { return super.broadcastToPlayer(p) && sees(p); }
    boolean trusts(Player p) { return friend.equals(p.getUUID().toString()) || p instanceof ServerPlayer s && Bonds.friends(s, "thestral"); }

    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (!(who instanceof ServerPlayer p) || !(level() instanceof ServerLevel l)) return hand == InteractionHand.MAIN_HAND ? InteractionResult.SUCCESS : InteractionResult.PASS;
        if (hand != InteractionHand.MAIN_HAND || harness != null || scene() || !sees(p)) return InteractionResult.PASS;
        ItemStack s = p.getItemInHand(hand);
        if (s.is(ItemTags.MEAT)) {
            s.consume(1, p); heal(8); act("eat"); sound(CreatureSounds.SNORT, 1, 0.8f); Bonds.fed(p, "thestral"); friend = p.getUUID().toString();
            if (Bonds.friend(p, "thestral", this)) Bonds.say(p, "thestral", "thestral.friend", "neutral", 100); return InteractionResult.SUCCESS;
        }
        if (!trusts(p)) { act("rear"); sound(CreatureSounds.THESTRAL, 1, 1); Bonds.say(p, "thestral", "thestral.shy", "neutral", 80); return InteractionResult.SUCCESS; }
        if (!isVehicle()) p.startRiding(this); return InteractionResult.SUCCESS;
    }
    /** While somebody rides, vanilla leaves the server's AI step out; so this is a tick of its own. */
    private void reins(ServerLevel l) {
        if (harness != null) {
            if (harness.isRemoved()) { discard(); return; }
            double a = Math.toRadians(harness.getYRot()); getNavigation().stop(); double dx = harness.getX() - Math.sin(a) * 3.1, dz = harness.getZ() + Math.cos(a) * 3.1; setPos(dx, harness.getY(), dz); setYRot(harness.getYRot()); yBodyRot = getYRot(); setYHeadRot(getYRot()); return;
        }
        ServerPlayer r = getFirstPassenger() instanceof ServerPlayer p && trusts(p) ? p : null; entityData.set(TRUSTED, r != null); boolean jump = r != null && r.getLastClientInput().jump(); long now = l.getGameTime();
        if (!flying() && jump && !Bosses.near(blockPosition(), 0)) { entityData.set(FLYING, true); since = now; sound(CreatureSounds.FLAP, 1.2f, 0.9f); }
        else if (flying() && (r == null || onGround() && now - since > 12 && !jump || isInWater())) entityData.set(FLYING, false);
        setNoGravity(flying()); if (flying() && every(20)) sound(CreatureSounds.FLAP, 0.7f, 0.9f + random.nextFloat() * 0.2f);
    }
    @Override protected void think(ServerLevel l) { if (harness == null && chance(700)) sound(CreatureSounds.THESTRAL, 0.6f, 1); }
    @Override public void tick() { super.tick(); if (level() instanceof ServerLevel l) { if (!isRemoved()) reins(l); return; } if (!flying() && base().isEmpty() && random.nextInt(60) == 0) level().addParticle(ParticleTypes.CLOUD, getX() + getLookAngle().x * 1.4, getY() + 2, getZ() + getLookAngle().z * 1.4, 0, 0.01, 0); }
    @Override protected String idle() { return "idle"; }
    @Override public void registerControllers(com.geckolib.animatable.manager.AnimatableManager.ControllerRegistrar c) {
        super.registerControllers(c); c.add(new com.geckolib.animation.AnimationController<Thestral>("air", 8, s -> flying() ? s.setAndContinue(loop(getDeltaMovement().y < -0.12 ? "glide" : "fly")) : com.geckolib.animation.object.PlayState.STOP));
    }

    /** Whoever lets go in the air floats down, as from a broom. */
    @Override protected void removePassenger(Entity e) { super.removePassenger(e); if (!level().isClientSide() && flying() && e instanceof ServerPlayer p && !p.isRemoved()) p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOW_FALLING, 400, 0, false, false)); }

    // ---- riding: the rider's own client moves it, like FH's hippogriff
    @Override public LivingEntity getControllingPassenger() { return getFirstPassenger() instanceof Player p && (level().isClientSide() ? entityData.get(TRUSTED) : trusts(p)) ? p : super.getControllingPassenger(); }
    @Override protected void tickRidden(Player p, Vec3 in) { super.tickRidden(p, in); setRot(p.getYRot(), 0); yRotO = yBodyRot = yHeadRot = getYRot(); if (onGround() && p.isJumping() && !flying()) { air = 0.2; setDeltaMovement(getDeltaMovement().add(0, 0.5, 0)); } }
    @Override protected Vec3 getRiddenInput(Player p, Vec3 in) { return new Vec3(p.xxa * 0.4, 0, p.zza <= 0 ? p.zza * 0.25 : p.zza); }
    @Override protected float getRiddenSpeed(Player p) { return (float) getAttributeValue(Attributes.MOVEMENT_SPEED) * 1.15f; }
    @Override public void travel(Vec3 in) {
        if (!flying() || !(getControllingPassenger() instanceof Player p)) { air = 0; super.travel(in); return; }
        double want = p.zza > 0 ? TOP : p.zza < 0 ? 0 : 0.3; float pitch = Mth.clamp(p.getXRot(), -45, 50); want *= 1 + pitch / 160; air = Mth.approach((float) air, (float) want, want > air ? 0.018f : 0.03f);
        Vec3 look = Vec3.directionFromRotation(pitch, p.getYRot()), v = look.scale(air).add(0, p.isJumping() ? 0.22 : p.zza == 0 ? -0.05 : 0, 0); if (getY() > 250 && v.y > 0) v = new Vec3(v.x, 0, v.z);
        setDeltaMovement(getDeltaMovement().lerp(v, 0.14)); move(MoverType.SELF, getDeltaMovement()); if (horizontalCollision) air *= 0.6;
    }
    @Override public boolean causeFallDamage(double d, float m, net.minecraft.world.damagesource.DamageSource s) { return false; }
}
