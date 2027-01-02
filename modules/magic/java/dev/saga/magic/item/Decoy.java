package dev.saga.magic.item;

import dev.saga.magic.*;
import dev.saga.core.api.Fx;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** A little black horn on legs that runs away and makes a noise about it. */
public final class Decoy extends PathfinderMob {
    public static final int LIFE = 240;
    public Decoy(EntityType<? extends Decoy> t, Level l) { super(t, l); }
    public static AttributeSupplier.Builder attributes() { return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 4).add(Attributes.MOVEMENT_SPEED, 0.32); }
    @Override protected void customServerAiStep(ServerLevel l) {
        super.customServerAiStep(l); if (tickCount > LIFE) { Fx.burst(l, "smoke_apparate", Mag.mid(this), 0xFF3A3A3A, 0.6f); discard(); return; }
        if (tickCount % 15 == 1) { double a = random.nextDouble() * Math.PI * 2; getNavigation().moveTo(getX() + Math.cos(a) * 8, getY(), getZ() + Math.sin(a) * 8, 1.4); }
        if (tickCount % 20 == 1) { Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.decoy")), position(), 1, 1); for (LivingEntity e : Mag.near(l, position(), 20, e -> e instanceof Mob && e != this && !Mag.boss(e))) { Mob m = (Mob) e; if (m.getTarget() != null || Mag.person(m)) { if (!Mag.person(m)) m.setTarget(this); m.getNavigation().moveTo(this, 1.1); } } }
    }
    @Override protected boolean shouldDropLoot(ServerLevel l) { return false; }
    @Override protected SoundEvent getHurtSound(DamageSource s) { return SoundEvents.COPPER_BULB_HIT; }
}
