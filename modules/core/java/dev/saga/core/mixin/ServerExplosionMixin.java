package dev.saga.core.mixin;

import dev.saga.core.world.Protect;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ServerExplosion;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.List;

/** Explosions hurt at Hogwarts, but break nothing and start no fire. */
@Mixin(ServerExplosion.class)
abstract class ServerExplosionMixin {
    @Shadow @Final private ServerLevel level;
    @Inject(method = {"interactWithBlocks", "createFire"}, at = @At("HEAD"), cancellable = true, require = 2)
    private void saga$spare(List<BlockPos> blocks, CallbackInfo ci) { if (Protect.guarded(level)) ci.cancel(); }
}
