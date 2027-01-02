package dev.saga.magic.spell;

import net.minecraft.sounds.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.level.Level;

/** Piertotum Locomotor: a stone knight that steps from its plinth. */
public final class KnightStatue extends Helper {
    public KnightStatue(EntityType<? extends KnightStatue> t, Level l) { super(t, l); }
    public static AttributeSupplier.Builder attributes() { return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 50).add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.ATTACK_DAMAGE, 7).add(Attributes.ARMOR, 10).add(Attributes.KNOCKBACK_RESISTANCE, 0.8).add(Attributes.ATTACK_KNOCKBACK, 0.6).add(Attributes.FOLLOW_RANGE, 24); }
    @Override protected SoundEvent getHurtSound(DamageSource s) { return net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.creature.knight_hit")); }
    @Override protected SoundEvent getDeathSound() { return net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.creature.knight_falls")); }
    @Override protected void playStepSound(net.minecraft.core.BlockPos p, net.minecraft.world.level.block.state.BlockState s) { playSound(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.creature.knight_step")), 0.8f, 0.95f + random.nextFloat() * 0.1f); }
}
