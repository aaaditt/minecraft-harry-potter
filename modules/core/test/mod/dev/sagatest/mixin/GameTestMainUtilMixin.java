package dev.sagatest.mixin;

import net.minecraft.gametest.framework.GameTestMainUtil;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(GameTestMainUtil.class)
abstract class GameTestMainUtilMixin {
    /** Second run of a restart test: keep the world of the first. */
    @Inject(method = "createOrResetDir", at = @At("HEAD"), cancellable = true)
    private static void test$keep(String dir, CallbackInfo ci) { if (Boolean.getBoolean("sagatest.keep")) ci.cancel(); }
}
