package dev.saga.magic.mixin.client;

import dev.saga.magic.client.Animagi;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Under the cloak, and with paws, there is no hand to see. */
@Mixin(GameRenderer.class)
abstract class HandMixin {
    @Inject(method = "renderItemInHand", at = @At("HEAD"), cancellable = true)
    private void saga$noHand(CallbackInfo ci) { if (Animagi.noHands()) ci.cancel(); }
}
