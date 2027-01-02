package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.potion.*;
import dev.saga.magic.potion.SagaPotions;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;

/** FH forgets earlier mistakes after a right turn, so every message to the brewer is counted instead. */
@Mixin(value = CauldronService.class, remap = false)
abstract class CauldronServiceMixin {
    @Inject(method = "send", at = @At("HEAD"))
    private static void saga$turn(ServerPlayer p, BlockPos pos, PotionRecipe recipe, int done, int strikes, int fault, int status, CallbackInfo ci) { SagaPotions.turned(p, pos, recipe, done, fault, status); }
    @Inject(method = "start", at = @At("HEAD"), cancellable = true)
    private static void saga$allowed(ServerPlayer p, BlockPos pos, String recipe, CallbackInfo ci) { if (!SagaPotions.mayBrew(p, recipe)) ci.cancel(); }
}
