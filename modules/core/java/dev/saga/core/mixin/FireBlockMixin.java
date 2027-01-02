package dev.saga.core.mixin;

import dev.saga.core.world.Protect;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.FireBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Fire that somebody lights goes out by itself after about two seconds and never spreads. Hearths of the map were placed without a tick and burn on. */
@Mixin(FireBlock.class)
abstract class FireBlockMixin {
    @Inject(method = "tick", at = @At("HEAD"), cancellable = true)
    private void saga$goOut(BlockState st, ServerLevel level, BlockPos pos, RandomSource r, CallbackInfo ci) { if (Protect.guarded(level)) { level.removeBlock(pos, false); ci.cancel(); } }
}
