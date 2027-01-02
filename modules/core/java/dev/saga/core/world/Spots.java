package dev.saga.core.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/** Places where a player can stand. */
public final class Spots {
    private Spots() {}
    public static boolean standable(ServerLevel l, BlockPos p) {
        var under = l.getBlockState(p.below());
        return free(l, p) && free(l, p.above()) && (under.isFaceSturdy(l, p.below(), Direction.UP) || under.getCollisionShape(l, p.below()).max(Direction.Axis.Y) >= 0.5) && !under.is(Blocks.MAGMA_BLOCK) && !under.is(Blocks.CACTUS);
    }
    private static boolean free(ServerLevel l, BlockPos p) {
        var s = l.getBlockState(p);
        return s.getCollisionShape(l, p).isEmpty() && !s.getFluidState().is(FluidTags.LAVA) && !s.getFluidState().is(FluidTags.WATER) && !s.is(net.minecraft.tags.BlockTags.FIRE);
    }
    /** The wished place if it is good, else the nearest good one within 6 blocks, else the ground below the sky. */
    public static Vec3 near(ServerLevel l, BlockPos wish) {
        // a missing chunk looks like a hole down to the void, so load what is not there yet (already built, so this only reads)
        for (int x = wish.getX() - 6 >> 4; x <= wish.getX() + 6 >> 4; x++) for (int z = wish.getZ() - 6 >> 4; z <= wish.getZ() + 6 >> 4; z++) l.getChunk(x, z);
        for (int r = 0; r <= 6; r++) for (int dy : new int[]{0, 1, -1, 2, -2, 3, -3}) for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
            if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue;
            BlockPos p = wish.offset(dx, dy, dz);
            if (standable(l, p)) return Vec3.atBottomCenterOf(p);
        }
        return Vec3.atBottomCenterOf(l.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, wish));
    }
}
