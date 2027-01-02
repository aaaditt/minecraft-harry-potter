package dev.saga.castle;

import dev.saga.core.api.Protection;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Furniture and small things (see {@link PropTable}). Sneak and use one to change its look. Full dishes can be eaten from and fill up again; telescopes show what is far away. */
final class PropBlock extends FacingBlock {
    private final PropTable.Row row;
    /** Null when there is only one look. */
    private final IntegerProperty variant;
    PropBlock(Properties p, PropTable.Row row) {
        this.row = row; this.variant = row.looks() > 1 ? IntegerProperty.create("variant", 0, row.looks() - 1) : null;       // the block's states are built inside super()
        super(p, row.shape());
        if (variant != null) registerDefaultState(defaultBlockState().setValue(variant, 0));
    }
    private boolean food() { return row.id().equals("platter") || row.id().equals("place_setting"); }
    BlockState look(int n) { return variant == null ? defaultBlockState() : defaultBlockState().setValue(variant, n); }
    BlockState look(BlockState s, int n) { return variant == null || s.getValue(variant) == n ? s : s.setValue(variant, n); }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { super.createBlockStateDefinition(b); if (variant != null) b.add(variant); }
    @Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return row.solid() ? getShape(s, l, p, c) : Shapes.empty(); }
    @Override protected VoxelShape getOcclusionShape(BlockState s) { return Shapes.empty(); }
    @Override protected boolean propagatesSkylightDown(BlockState s) { return true; }
    @Override protected boolean skipRendering(BlockState s, BlockState next, Direction d) { return next.is(this) && row.id().endsWith("glass") || super.skipRendering(s, next, d); }
    @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
        if (p.isSecondaryUseActive() && p.mayBuild() && variant != null) {
            if (l instanceof ServerLevel sl) { if (!p.mayInteract(sl, pos)) return InteractionResult.PASS; sl.setBlock(pos, s.cycle(variant), 3); }
            return InteractionResult.SUCCESS;
        }
        if (row.id().equals("telescope")) {                               // looking through it: a strong, short slowness narrows the view
            if (p instanceof ServerPlayer) { p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 70, 9, true, false, false)); l.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.telescope")), SoundSource.BLOCKS, 0.9f, 1); }
            return InteractionResult.SUCCESS;
        }
        if (food() && s.getValue(variant) > 0 && p.canEat(false)) {
            if (l instanceof ServerLevel sl) {
                p.getFoodData().eat(5, 0.6f); sl.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.eat")), SoundSource.PLAYERS, 0.8f, 1);
                Protection.bypass(() -> sl.setBlock(pos, s.setValue(variant, 0), 2 | 16)); sl.scheduleTick(pos, this, 1200);
            }
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.PASS;
    }
    /** The dish fills itself again, always with the same meal at the same place. */
    @Override protected void tick(BlockState s, ServerLevel l, BlockPos pos, RandomSource r) {
        if (food() && s.getValue(variant) == 0) { Protection.bypass(() -> l.setBlock(pos, s.setValue(variant, 1 + Math.floorMod(pos.getX() * 5 + pos.getZ() * 3, row.looks() - 1)), 2 | 16)); l.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.feast")), SoundSource.BLOCKS, 0.5f, 1); }
    }
}
