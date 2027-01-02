package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.wandmaker.CeremonyRegistry;

/** Four questions instead of seven, unless the world has its own ceremony. */
@Mixin(value = CeremonyRegistry.class, remap = false)
abstract class CeremonyRegistryMixin {
    @ModifyReturnValue(method = "playable", at = @At("RETURN"))
    private static CeremonyRegistry.Playable saga$four(CeremonyRegistry.Playable p) { return p != null && p.random() && p.count() == 7 ? new CeremonyRegistry.Playable(p.questions(), true, 4) : p; }
}
