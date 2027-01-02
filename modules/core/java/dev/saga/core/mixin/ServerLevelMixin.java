package dev.saga.core.mixin;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import dev.saga.core.world.Protect;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Snow does not pile up, ice does not melt, copper does not rust and grass does not spread at Hogwarts; only blocks in #hogwarts_saga:grows get random ticks. */
@Mixin(ServerLevel.class)
abstract class ServerLevelMixin {
    @WrapWithCondition(method = "tickChunk", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;randomTick(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/core/BlockPos;Lnet/minecraft/util/RandomSource;)V"))
    private boolean saga$block(BlockState st, ServerLevel l, BlockPos p, RandomSource r) { return !Protect.guarded(l) || st.is(Protect.GROWS); }
    @WrapWithCondition(method = "tickChunk", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/material/FluidState;randomTick(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/core/BlockPos;Lnet/minecraft/util/RandomSource;)V"))
    private boolean saga$fluid(FluidState st, ServerLevel l, BlockPos p, RandomSource r) { return !Protect.guarded(l); }
    @Inject(method = "tickPrecipitation", at = @At("HEAD"), cancellable = true)
    private void saga$weather(BlockPos p, CallbackInfo ci) { if (Protect.guarded((ServerLevel) (Object) this)) ci.cancel(); }
}
