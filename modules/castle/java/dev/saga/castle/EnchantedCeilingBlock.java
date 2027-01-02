package dev.saga.castle;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Slate from outside, the real sky from inside. The model has two faces only, the top and the one that looks down the roof (FACING);
 * the game does not draw faces from behind, so from the hall there is nothing between you and the weather.
 */
final class EnchantedCeilingBlock extends FacingBlock {
    EnchantedCeilingBlock(Properties p) { super(p, 0, 0, 0, 16, 16, 16); }
    @Override protected boolean propagatesSkylightDown(BlockState s) { return true; }
    @Override protected VoxelShape getOcclusionShape(BlockState s) { return Shapes.empty(); }
    @Override protected float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) { return 1; }
    @Override protected VoxelShape getVisualShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return Shapes.empty(); }
    @Override protected boolean skipRendering(BlockState s, BlockState next, Direction d) { return next.is(this) || super.skipRendering(s, next, d); }
}
