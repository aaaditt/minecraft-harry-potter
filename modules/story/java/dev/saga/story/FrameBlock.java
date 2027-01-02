package dev.saga.story;

import net.minecraft.core.*;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.phys.shapes.*;

/** The empty mirror frame on a wall. */
public class FrameBlock extends HorizontalDirectionalBlock {
    private static final VoxelShape N = Block.box(2, 0, 14, 14, 16, 16), S = Block.box(2, 0, 0, 14, 16, 2), W = Block.box(14, 0, 2, 16, 16, 14), E = Block.box(0, 0, 2, 2, 16, 14);
    public FrameBlock(Properties p) { super(p); registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH)); }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING); }
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return switch (s.getValue(FACING)) { case SOUTH -> S; case WEST -> W; case EAST -> E; default -> N; }; }
    @Override protected boolean canSurvive(BlockState s, LevelReader l, BlockPos p) { Direction d = s.getValue(FACING); return l.getBlockState(p.relative(d.getOpposite())).isFaceSturdy(l, p.relative(d.getOpposite()), d); }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) { for (Direction d : c.getNearestLookingDirections()) if (d.getAxis().isHorizontal()) { BlockState s = defaultBlockState().setValue(FACING, d.getOpposite()); if (canSurvive(s, c.getLevel(), c.getClickedPos())) return s; } return null; }
}
