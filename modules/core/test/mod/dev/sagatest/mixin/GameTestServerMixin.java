package dev.sagatest.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import dev.sagatest.SagaTest;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.WorldLoader;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.function.BooleanSupplier;

@Mixin(GameTestServer.class)
abstract class GameTestServerMixin {
    /** The test server leaves datapack dimensions out; we need Hogwarts. */
    @ModifyExpressionValue(method = "lambda$create$1", at = @At(value = "INVOKE", target = "Lnet/minecraft/core/MappedRegistry;freeze()Lnet/minecraft/core/Registry;"))
    private static Registry<?> test$dimensions(Registry<?> none, @Local(argsOnly = true) WorldLoader.DataLoadContext c) { return c.datapackDimensions().lookupOrThrow(Registries.LEVEL_STEM); }

    @Inject(method = "getMaxPlayers", at = @At("HEAD"), cancellable = true)
    private void test$room(org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<Integer> cir) { cir.setReturnValue(8); }

    @Inject(method = "tickServer", at = @At(value = "INVOKE", target = "Lnet/minecraft/gametest/framework/GameTestServer;haveTestsStarted()Z"), cancellable = true)
    private void test$ours(BooleanSupplier time, CallbackInfo ci) { SagaTest.tick((MinecraftServer) (Object) this); ci.cancel(); }
}
