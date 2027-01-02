package dev.saga.castle;

import dev.saga.core.api.SagaState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** One piece of the picture, barrel stack, knocker door or bare wall that guards a common room: three wide, four high. The ritual is in {@link HouseDoors}. */
final class HouseDoorBlock extends FacingBlock {
    static final IntegerProperty HOUSE = IntegerProperty.create("house", 0, 3), PART = IntegerProperty.create("part", 0, 11);     // part = column (from the viewer's left) + 3 * row (from the floor)
    static final BooleanProperty OPEN = BooleanProperty.create("open");
    HouseDoorBlock(Properties p) { super(p, 0, 0, 0, 16, 16, 16); registerDefaultState(defaultBlockState().setValue(HOUSE, 0).setValue(PART, 0).setValue(OPEN, false)); }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { super.createBlockStateDefinition(b); b.add(HOUSE, PART, OPEN); }
    @Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return s.getValue(OPEN) ? Shapes.empty() : Shapes.block(); }
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return s.getValue(OPEN) ? Shapes.empty() : Shapes.block(); }
    @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
        if (p instanceof ServerPlayer sp && l instanceof ServerLevel sl && !s.getValue(OPEN)) HouseDoors.knock(sl, pos, s, sp);
        return InteractionResult.SUCCESS;
    }
    /** An opened door shuts itself, but never on somebody; this also mends a door that was open when the server stopped. */
    @Override protected void tick(BlockState s, ServerLevel l, BlockPos pos, RandomSource r) { if (s.getValue(OPEN)) HouseDoors.shut(l, pos, s); }
    /** The piece at the viewer's lower left. */
    static BlockPos corner(BlockPos pos, BlockState s) {
        int part = s.getValue(PART); Direction right = s.getValue(FACING).getCounterClockWise();
        return pos.relative(right, -(part % 3)).below(part / 3);
    }
    static SagaState.House house(BlockState s) { return SagaState.House.values()[s.getValue(HOUSE)]; }
}
