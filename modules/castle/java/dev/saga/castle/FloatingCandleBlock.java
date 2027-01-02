package dev.saga.castle;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A wax candle that hangs in the air by itself. */
final class FloatingCandleBlock extends Block {
    static final net.minecraft.world.level.block.state.properties.IntegerProperty LENGTH = net.minecraft.world.level.block.state.properties.IntegerProperty.create("length", 0, 2);
    private static final VoxelShape SHAPE = box(6.5, 0, 6.5, 9.5, 14, 9.5);
    FloatingCandleBlock(Properties p) { super(p); registerDefaultState(stateDefinition.any().setValue(LENGTH, 2)); }
    @Override protected void createBlockStateDefinition(net.minecraft.world.level.block.state.StateDefinition.Builder<Block, BlockState> b) { b.add(LENGTH); }
    @Override public BlockState getStateForPlacement(net.minecraft.world.item.context.BlockPlaceContext c) { return defaultBlockState().setValue(LENGTH, c.getLevel().getRandom().nextInt(3)); }
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return SHAPE; }
    @Override protected boolean propagatesSkylightDown(BlockState s) { return true; }
    @Override public void animateTick(BlockState s, Level l, BlockPos p, RandomSource r) {
        if (r.nextInt(12) == 0) l.addParticle(ParticleTypes.SMALL_FLAME, p.getX() + 0.5, p.getY() + 0.82, p.getZ() + 0.5, 0, 0.002, 0);
    }
}
