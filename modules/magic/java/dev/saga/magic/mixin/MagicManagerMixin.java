package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import com.llamalad7.mixinextras.sugar.Local;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.magic.MagicManager;
import com.magicwizard.spell.Spell;
import dev.saga.magic.*;
import net.minecraft.server.level.ServerPlayer;

/** Gate, caster context and cooldown of every cast with a wand. */
@Mixin(value = MagicManager.class, remap = false)
abstract class MagicManagerMixin {
    @WrapMethod(method = "castSelected")
    private static void saga$gate(ServerPlayer player, Operation<Void> original) { Hooks.cast(player, () -> CastContext.with(player, () -> original.call(player))); }
    @ModifyExpressionValue(method = "castSelected", at = @At(value = "INVOKE", target = "Lcom/magicwizard/spell/Spell;cooldownTicks()I"))
    private static int saga$cooldown(int ticks, ServerPlayer player, @Local Spell spell) { return Hooks.cooldown(player, spell.id(), ticks); }
    @Inject(method = "learn", at = @At("RETURN"))
    private static void saga$learned(ServerPlayer player, Spell spell, CallbackInfoReturnable<Boolean> cir) { if (cir.getReturnValueZ()) dev.saga.magic.input.Wands.known(player); }
}
