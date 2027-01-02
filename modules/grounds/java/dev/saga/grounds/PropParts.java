package dev.saga.grounds;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/** What the client's renderer needs to know about a {@link MovingProp}. */
public record PropParts(String kind, int look, Direction facing) {
    public static PropParts of(BlockState s) { return s.getBlock() instanceof MovingProp b ? new PropParts(b.row.kind(), b.look(s), s.getValue(HorizontalDirectionalBlock.FACING)) : new PropParts("", 0, Direction.NORTH); }
    public static BlockState state(Block b, Direction f, int look) { return ((GroundsProp) b).look(b.defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, f), look); }
    @SuppressWarnings("unchecked") public static BlockEntityType<net.minecraft.world.level.block.entity.BlockEntity> type() { return (BlockEntityType<net.minecraft.world.level.block.entity.BlockEntity>) (BlockEntityType<?>) MovingProp.type(); }
}
