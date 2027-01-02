package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.spell.PatronusSpell;
import dev.saga.magic.patronus.Patronuses;
import net.minecraft.server.level.*;

/** Your own animal instead of the house's. */
@Mixin(value = PatronusSpell.class, remap = false)
abstract class PatronusSpellMixin {
    @Inject(method = "cast", at = @At("HEAD"), cancellable = true)
    private void saga$own(ServerLevel l, ServerPlayer p, CallbackInfoReturnable<Boolean> cir) { cir.setReturnValue(Patronuses.cast(l, p)); }
}
