package dev.saga.grounds;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;

/** A prop that may stand in the lake. */
final class WetProp extends GroundsProp implements SimpleWaterloggedBlock {
    WetProp(Properties p, PropTable.Row row) { super(p, row); registerDefaultState(defaultBlockState().setValue(BlockStateProperties.WATERLOGGED, false)); }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { super.createBlockStateDefinition(b); b.add(BlockStateProperties.WATERLOGGED); }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return super.getStateForPlacement(c).setValue(BlockStateProperties.WATERLOGGED, c.getLevel().getFluidState(c.getClickedPos()).is(Fluids.WATER)); }
    @Override protected FluidState getFluidState(BlockState s) { return s.getValue(BlockStateProperties.WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(s); }
    @Override protected BlockState updateShape(BlockState s, LevelReader l, ScheduledTickAccess t, BlockPos p, Direction d, BlockPos q, BlockState n, RandomSource r) {
        if (s.getValue(BlockStateProperties.WATERLOGGED)) t.scheduleTick(p, Fluids.WATER, Fluids.WATER.getTickDelay(l));
        return super.updateShape(s, l, t, p, d, q, n, r);
    }
}
