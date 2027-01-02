package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.spell.*;
import dev.saga.magic.*;
import net.minecraft.server.level.ServerPlayer;

/** Rank changes the numbers of a spell only while its caster is known. */
@Mixin(value = Spell.class, remap = false)
abstract class SpellStatsMixin {
    @Shadow public abstract String id();
    @ModifyReturnValue(method = "stats", at = @At("RETURN"))
    private SpellStats saga$scale(SpellStats s) { ServerPlayer p = CastContext.caster(); return p == null || s.values().isEmpty() ? s : Hooks.scale(p, id(), s); }
}
