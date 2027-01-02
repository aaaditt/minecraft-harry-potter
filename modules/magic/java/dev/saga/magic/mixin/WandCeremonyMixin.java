package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.entity.WizardEntity;
import dev.saga.core.api.SagaEvents;
import net.minecraft.server.level.ServerPlayer;
import com.magicwizard.wandmaker.WandCeremony;

@Mixin(value = WandCeremony.class, remap = false)
abstract class WandCeremonyMixin {
    @Inject(method = "finish", at = @At("TAIL"))
    private static void saga$chosen(ServerPlayer p, WizardEntity maker, String wand, CallbackInfo ci) { SagaEvents.WAND_CHOSEN.invoker().on(p, wand); }
}
