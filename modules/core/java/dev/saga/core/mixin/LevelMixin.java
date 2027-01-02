package dev.saga.core.mixin;

import dev.saga.core.world.Protect;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Mobs cannot break blocks at Hogwarts, whatever the game rule says elsewhere. */
@Mixin(Level.class)
abstract class LevelMixin {
    @Inject(method = "destroyBlock", at = @At("HEAD"), cancellable = true)
    private void saga$mobs(BlockPos pos, boolean drop, Entity breaker, int limit, CallbackInfoReturnable<Boolean> cir) { if (breaker instanceof Mob && Protect.guarded((Level) (Object) this)) cir.setReturnValue(false); }
}
