package dev.saga.castle;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A block with a front; the shape is given for facing north and turned for the other sides. */
abstract class FacingBlock extends HorizontalDirectionalBlock {
    private final double[] north;
    FacingBlock(Properties p, double... north) { super(p); this.north = north; registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH)); }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING); }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite()); }
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        double[] a = north;
        return switch (s.getValue(FACING)) {
            case SOUTH -> box(16 - a[3], a[1], 16 - a[5], 16 - a[0], a[4], 16 - a[2]);
            case EAST -> box(16 - a[5], a[1], a[0], 16 - a[2], a[4], a[3]);
            case WEST -> box(a[2], a[1], 16 - a[3], a[5], a[4], 16 - a[0]);
            default -> box(a[0], a[1], a[2], a[3], a[4], a[5]);
        };
    }
}
