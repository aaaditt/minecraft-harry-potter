package dev.saga.castle;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;

import java.util.Locale;

/** Thirty-two original pictures in raised frames. The first sixteen are people who follow people with their heads and sleep at night ({@link Portraits}); blinking is in the texture. */
final class PortraitBlock extends WallClothBlock {
    enum Pose implements StringRepresentable { AHEAD, LEFT, RIGHT, ASLEEP; @Override public String getSerializedName() { return name().toLowerCase(Locale.ROOT); } }
    static final IntegerProperty PICTURE = IntegerProperty.create("picture", 0, 31);
    static final EnumProperty<Pose> POSE = EnumProperty.create("pose", Pose.class);
    PortraitBlock(Properties p) { super(p, 0, 0, 13.5, 16, 16, 16); registerDefaultState(defaultBlockState().setValue(PICTURE, 0).setValue(POSE, Pose.AHEAD)); }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { super.createBlockStateDefinition(b); b.add(PICTURE, POSE); }
    @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
        if (!p.isSecondaryUseActive() || !p.mayBuild()) return InteractionResult.PASS;
        if (l instanceof ServerLevel sl) {
            if (!p.mayInteract(sl, pos)) return InteractionResult.PASS;
            sl.setBlock(pos, s.cycle(PICTURE), 3);
        }
        return InteractionResult.SUCCESS;
    }
    /** The pose that looks at a point, seen from the front: LEFT is the viewer's left. */
    static Pose towards(BlockState s, BlockPos pos, double x, double z, boolean night) {
        double dx = x - pos.getX() - 0.5, dz = z - pos.getZ() - 0.5;
        if (night && dx * dx + dz * dz > 7) return Pose.ASLEEP;
        Direction f = s.getValue(FACING), left = f.getClockWise();          // somebody who faces the picture looks along -f; his left is f turned clockwise
        double side = dx * left.getStepX() + dz * left.getStepZ(), front = Math.max(0.6, dx * f.getStepX() + dz * f.getStepZ());
        return side > front * 0.55 ? Pose.LEFT : side < -front * 0.55 ? Pose.RIGHT : Pose.AHEAD;
    }
}
