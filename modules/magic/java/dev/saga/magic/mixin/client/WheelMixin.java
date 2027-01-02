package dev.saga.magic.mixin.client;

import dev.saga.magic.client.Animagi;
import net.minecraft.client.MouseHandler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** While something hangs on the wand, the wheel moves it nearer or farther. */
@Mixin(MouseHandler.class)
abstract class WheelMixin {
    @Inject(method = "onScroll", at = @At("HEAD"), cancellable = true)
    private void saga$lift(long window, double dx, double dy, CallbackInfo ci) { if (dy != 0 && Animagi.wheel(dy)) ci.cancel(); }
}
