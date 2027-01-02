package dev.saga.forest;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LightBlock;
import java.util.Objects;
import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/** A small old saloon that ran away and went wild. It sleeps until somebody feeds it; then its lights follow you, and once it comes when spiders have you. */
public final class WildCar extends Entity implements GeoEntity {
    private static final EntityDataAccessor<Boolean> AWAKE = SynchedEntityData.defineId(WildCar.class, EntityDataSerializers.BOOLEAN);
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private int awake, coughed, life = -1; private Vec3 to;
    /** Client: how far it has turned towards the nearest person. */
    public float look, lookO;
    private final BlockPos[] beams = new BlockPos[2];

    public WildCar(EntityType<? extends WildCar> t, Level l) { super(t, l); noPhysics = true; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(AWAKE, false); }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean isPickable() { return true; }
    @Override public boolean isPushable() { return false; }
    @Override public boolean canBeCollidedWith(Entity e) { return life < 0; }
    public boolean awake() { return entityData.get(AWAKE); }

    @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) {
        RawAnimation sleep = RawAnimation.begin().thenLoop("sleep"), up = RawAnimation.begin().thenLoop("awake");
        c.add(new AnimationController<WildCar>("base", 6, s -> s.setAndContinue(awake() ? up : sleep)));
        c.add(new AnimationController<WildCar>("action", 2, s -> PlayState.STOP).triggerableAnim("wake", RawAnimation.begin().thenPlay("wake")).triggerableAnim("cough", RawAnimation.begin().thenPlay("cough")));
    }
    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }

    @Override public void tick() {
        super.tick();
        if (level().isClientSide()) { clientTick(); return; }
        if (life > 0) { if (to != null) setPos(position().lerp(to, 0.16)); if (--life == 0) discard(); return; }
        if (awake > 0 && --awake == 0) entityData.set(AWAKE, false);
        if (coughed > 0) coughed--;
    }
    private void clientTick() {
        lookO = look; Player p = awake() ? level().getNearestPlayer(this, 16) : null; float want = 0;
        if (p != null) want = Mth.clamp(Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(p.getZ() - getZ(), p.getX() - getX())) - 90 - getYRot()), -55, 55);
        look += (want - look) * 0.08f;
        if (tickCount % 8 == 0) shine(awake());
        if (!awake()) return;
        var r = level().getRandom(); double a = Math.toRadians(getYRot() + look), fx = -Math.sin(a), fz = Math.cos(a);
        if (r.nextInt(4) == 0) level().addParticle(ParticleTypes.SMOKE, getX() - fx * 2.2, getY() + 0.4, getZ() - fz * 2.2, -fx * 0.03, 0.02, -fz * 0.03);
        if (r.nextInt(3) == 0) { double d = 2.5 + r.nextDouble() * 6; level().addParticle(ParticleTypes.WHITE_ASH, getX() + fx * d + r.nextGaussian() * 0.12 * d, getY() + 0.9 + r.nextGaussian() * 0.08 * d, getZ() + fz * d + r.nextGaussian() * 0.12 * d, 0, 0, 0); }      // dust in the headlights
    }

    /** Client only: two light blocks in front of the lamps, in this player's copy of the world. The server never hears of them, so nothing can stay behind in the map. */
    private void shine(boolean on) {
        double a = Math.toRadians(getYRot() + look);
        for (int k = 0; k < 2; k++) {
            double d = 3.6 + 3.2 * k; BlockPos want = on ? BlockPos.containing(getX() - Math.sin(a) * d, getY() + 0.9, getZ() + Math.cos(a) * d) : null;
            if (Objects.equals(want, beams[k])) continue;
            if (beams[k] != null && level().getBlockState(beams[k]).is(Blocks.LIGHT)) level().setBlock(beams[k], Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
            beams[k] = null;
            if (want != null && level().getBlockState(want).isAir()) { level().setBlock(want, Blocks.LIGHT.defaultBlockState().setValue(LightBlock.LEVEL, 13 - 2 * k), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE); beams[k] = want; }
        }
    }
    @Override public void onClientRemoval() { shine(false); super.onClientRemoval(); }

    @Override public InteractionResult interact(Player who, InteractionHand hand, Vec3 at) {
        if (life >= 0) return InteractionResult.PASS;
        ItemStack s = who.getItemInHand(hand); boolean food = s.has(DataComponents.COOKING_FUEL);
        if (!food && hand == InteractionHand.OFF_HAND) return InteractionResult.PASS;
        if (!(who instanceof ServerPlayer p) || !(level() instanceof ServerLevel l)) return InteractionResult.SUCCESS;
        if (food) {
            if (!awake()) triggerAnim("action", "wake");
            s.consume(1, p); awake = 2400; entityData.set(AWAKE, true);
            ForestSounds.play(l, position(), ForestSounds.ENGINE, SoundSource.NEUTRAL, 1, 1); Car.fed(p);
        } else if (coughed == 0) { coughed = 30; triggerAnim("action", "cough"); ForestSounds.play(l, position(), awake() ? ForestSounds.HORN : ForestSounds.COUGH, SoundSource.NEUTRAL, 1, 1); if (!awake()) Car.hint(p); }
        return InteractionResult.SUCCESS;
    }
    /** Hitting it only makes it hoot. */
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { if (coughed == 0 && s.getEntity() instanceof Player) { coughed = 30; ForestSounds.play(l, position(), ForestSounds.HORN, SoundSource.NEUTRAL, 1, 0.9f); } return false; }

    /** A second body for the rescue: drives up to the player and is gone after `ticks`. */
    void drive(Vec3 target, int ticks) { to = target; life = ticks; awake = ticks + 1; entityData.set(AWAKE, true); }
}
