package dev.saga.magic.item;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.TempBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.*;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

/** Click: the lamps within twelve blocks give up their light. Click again: they get it back; else after five minutes. */
final class Deluminator {
    private Deluminator() {}
    private static BlockState dark(BlockState s) {
        if (s.getLightEmission() < 5) return null; Block b = s.getBlock();
        if (b instanceof LanternBlock) return MagicBlocks.DARK_LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, s.getValue(LanternBlock.HANGING)).setValue(LanternBlock.WATERLOGGED, s.getValue(LanternBlock.WATERLOGGED));
        if (b instanceof WallTorchBlock) return Blocks.REDSTONE_WALL_TORCH.defaultBlockState().setValue(RedstoneWallTorchBlock.FACING, s.getValue(WallTorchBlock.FACING)).setValue(BlockStateProperties.LIT, false); if (b instanceof TorchBlock) return Blocks.REDSTONE_TORCH.defaultBlockState().setValue(BlockStateProperties.LIT, false);
        if (s.hasProperty(BlockStateProperties.LIT) && s.getValue(BlockStateProperties.LIT) && !(b instanceof BaseFireBlock)) return s.setValue(BlockStateProperties.LIT, false); return null;
    }
    static boolean click(ServerLevel l, ServerPlayer p) {
        BlockPos c = p.blockPosition(); Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.deluminator")), p.position(), 0.9f, 1); int back = TempBlocks.restore(l, c, 16, "delum"); if (back > 0) { Fx.burst(l, "sparkle", Mag.tip(p), 0xFFFFE9B0, 1.2f); return true; }
        int n = 0; for (BlockPos b : BlockPos.betweenClosed(c.offset(-12, -6, -12), c.offset(12, 8, 12))) { BlockState d = dark(l.getBlockState(b)); if (d == null || n >= 80 || !Mag.mayChange(p, b)) continue; BlockPos at = b.immutable(); if (TempBlocks.put(l, at, d, 6000, "delum") && n++ < 12) Fx.beam(l, "thread", Vec3.atCenterOf(at), Mag.tip(p), 0xFFFFE9B0, 12); }
        if (n == 0) Mag.say(p, "no_lamps"); return n > 0;
    }
}
