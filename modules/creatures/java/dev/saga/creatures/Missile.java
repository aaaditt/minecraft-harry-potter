package dev.saga.creatures;

import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import dev.saga.core.api.Saga;

/** What Peeves throws: a water balloon that bursts, or a stick of chalk that breaks to dust. Hurts only monsters, and only in the battle. */
public final class Missile extends ThrowableItemProjectile {
    private boolean war;
    public Missile(EntityType<? extends Missile> t, Level l) { super(t, l); }
    Missile(Level l, LivingEntity by, boolean chalk, boolean war) {
        super(Kinds.MISSILE, by, l, looks(chalk)); this.war = war;
    }
    /** Only a picture: a model of ours on an item that is never dropped. */
    private static ItemStack looks(boolean chalk) { ItemStack s = new ItemStack(chalk ? Items.CALCITE : Items.SNOWBALL); s.set(DataComponents.ITEM_MODEL, Saga.id(chalk ? "peeves_chalk" : "peeves_balloon")); return s; }
    public boolean chalk() { return getItem().is(Items.CALCITE); }
    @Override protected Item getDefaultItem() { return Items.SNOWBALL; }
    @Override public boolean shouldBeSaved() { return false; }
    @Override protected boolean canHitEntity(Entity e) { return super.canHitEntity(e) && !(e instanceof Peeves) && (!war || e instanceof Enemy); }
    @Override public void tick() { super.tick(); if (!level().isClientSide() && tickCount > 100) discard(); }
    @Override protected void onHitEntity(EntityHitResult h) { super.onHitEntity(h); if (war && level() instanceof ServerLevel l) h.getEntity().hurtServer(l, damageSources().thrown(this, getOwner()), 3); }
    @Override protected void onHit(HitResult h) {
        super.onHit(h); if (!(level() instanceof ServerLevel l)) return; var at = h.getLocation();
        if (chalk()) { l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.CALCITE.defaultBlockState()), at.x, at.y, at.z, 9, 0.08, 0.08, 0.08, 0.05); l.sendParticles(ParticleTypes.WHITE_ASH, at.x, at.y, at.z, 10, 0.2, 0.2, 0.2, 0.01); l.playSound(null, at.x, at.y, at.z, SoundEvents.CALCITE_BREAK, SoundSource.NEUTRAL, 0.7f, 1.6f); }
        else { l.sendParticles(ParticleTypes.SPLASH, at.x, at.y + 0.1, at.z, 26, 0.3, 0.25, 0.3, 0.1); l.sendParticles(ParticleTypes.FALLING_WATER, at.x, at.y + 0.2, at.z, 10, 0.25, 0.2, 0.25, 0); l.playSound(null, at.x, at.y, at.z, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, SoundSource.NEUTRAL, 0.5f, 1.7f); }
        discard();
    }
}
