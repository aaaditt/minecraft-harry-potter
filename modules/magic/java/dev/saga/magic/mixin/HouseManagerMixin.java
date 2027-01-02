package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.house.*;
import dev.saga.core.api.*;
import net.minecraft.server.level.ServerPlayer;

@Mixin(value = HouseManager.class, remap = false)
abstract class HouseManagerMixin {
    @Inject(method = "set", at = @At("TAIL"))
    private static void saga$sorted(ServerPlayer p, House h, CallbackInfo ci) { SagaState.House s = SagaState.House.byId(h.id()); if (s != null) SagaEvents.HOUSE_CHOSEN.invoker().on(p, s); }
}
