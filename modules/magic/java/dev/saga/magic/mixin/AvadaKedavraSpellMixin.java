package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import com.magicwizard.spell.*;
import dev.saga.magic.spell.Guards;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.*;

/** A raised ward or Protego stops the curse of another player, too, as it does in the last fight. */
@Mixin(value = AvadaKedavraSpell.class, remap = false)
abstract class AvadaKedavraSpellMixin {
    @WrapOperation(method = "cast", at = @At(value = "INVOKE", target = "Lcom/magicwizard/spell/SpellRules;canAffect(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/entity/LivingEntity;Lcom/magicwizard/spell/Spell;)Z"))
    private boolean saga$stopped(Entity caster, LivingEntity target, Spell spell, Operation<Boolean> original) { return original.call(caster, target, spell) && !(target instanceof ServerPlayer p && caster instanceof LivingEntity by && Guards.stopsCurse(p, by)); }
}
