package dev.saga.magic.spell;

import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.level.Level;

/** Serpensortia. */
public final class ConjuredSerpent extends Helper {
    private boolean poison;
    public ConjuredSerpent(EntityType<? extends ConjuredSerpent> t, Level l) { super(t, l); }
    void serve(ServerPlayer p, boolean poison) { serve(p); this.poison = poison; }
    public static AttributeSupplier.Builder attributes() { return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 14).add(Attributes.MOVEMENT_SPEED, 0.34).add(Attributes.ATTACK_DAMAGE, 3).add(Attributes.FOLLOW_RANGE, 24); }
    @Override public boolean doHurtTarget(ServerLevel l, Entity e) { boolean ok = super.doHurtTarget(l, e); if (ok && poison && e instanceof LivingEntity t) t.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0), this); return ok; }
    @Override protected SoundEvent getAmbientSound() { return net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.creature.serpent")); }
}
