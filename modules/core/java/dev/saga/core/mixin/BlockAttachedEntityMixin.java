package dev.saga.core.mixin;

import dev.saga.core.world.Protect;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.BlockAttachedEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Paintings and item frames survive arrows and explosions. */
@Mixin(BlockAttachedEntity.class)
abstract class BlockAttachedEntityMixin {
    @Inject(method = "hurtServer", at = @At("HEAD"), cancellable = true)
    private void saga$spare(ServerLevel l, DamageSource s, float amount, CallbackInfoReturnable<Boolean> cir) { if (Protect.spared((Entity) (Object) this, s.getEntity())) cir.setReturnValue(false); }
}
