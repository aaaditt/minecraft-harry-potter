package dev.saga.castle;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/** Hangs flat on a wall and falls when the wall is gone. Used for house banners and, as a base, for portraits. */
class WallClothBlock extends FacingBlock {
    WallClothBlock(Properties p) { this(p, 0, 0, 14, 16, 16, 16); }
    WallClothBlock(Properties p, double... shape) { super(p, shape); }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) {
        for (Direction d : c.getNearestLookingDirections()) if (d.getAxis().isHorizontal()) {
            BlockState s = defaultBlockState().setValue(FACING, d.getOpposite());
            if (s.canSurvive(c.getLevel(), c.getClickedPos())) return s;
        }
        return null;
    }
    @Override protected boolean canSurvive(BlockState s, LevelReader l, BlockPos p) { Direction back = s.getValue(FACING).getOpposite(); return l.getBlockState(p.relative(back)).isSolid(); }
    @Override protected BlockState updateShape(BlockState s, LevelReader l, ScheduledTickAccess t, BlockPos p, Direction d, BlockPos np, BlockState ns, RandomSource r) {
        return d == s.getValue(FACING).getOpposite() && !s.canSurvive(l, p) ? Blocks.AIR.defaultBlockState() : super.updateShape(s, l, t, p, d, np, ns, r);
    }
}
