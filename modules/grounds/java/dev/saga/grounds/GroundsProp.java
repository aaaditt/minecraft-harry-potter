package dev.saga.grounds;

import dev.saga.core.api.Protection;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** One of the modelled things of the village, station, pitch, graveyard and lake (see {@link PropTable}). Large ones stand in several blocks, each of which carries its own piece of the model. */
class GroundsProp extends HorizontalDirectionalBlock {
    final PropTable.Row row;
    /** Look, or piece of a large model. Null when there is only one. */
    private final IntegerProperty variant;
    private final VoxelShape[][] shapes;

    GroundsProp(Properties p, PropTable.Row row) {
        this.row = row; variant = row.looks() > 1 ? IntegerProperty.create("variant", 0, row.looks() - 1) : null; shapes = new VoxelShape[4][row.mask() == null ? 1 : row.looks()];       // the block's states are built inside super()
        super(p);
        BlockState s = stateDefinition.any().setValue(FACING, Direction.NORTH);
        if (variant != null) s = s.setValue(variant, 0);
        registerDefaultState(row.lit() ? s.setValue(BlockStateProperties.LIT, true) : s);
    }

    int look(BlockState s) { return variant == null ? 0 : s.getValue(variant); }
    BlockState look(BlockState s, int n) { return variant == null ? s : s.setValue(variant, n); }
    int glow(BlockState s) { return row.lit() && !s.getValue(BlockStateProperties.LIT) ? 0 : row.glow() == null ? row.light() : row.glow()[look(s)]; }
    boolean is(String kind) { return row.kind().equals(kind); }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING); if (variant != null) b.add(variant); if (row.lit()) b.add(BlockStateProperties.LIT); }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite()); }

    // ---- shape
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        int n = row.mask() == null ? 0 : look(s); VoxelShape[] q = shapes[s.getValue(FACING).get2DDataValue()];
        return q[n] != null ? q[n] : (q[n] = shape(s.getValue(FACING), n));
    }
    private VoxelShape shape(Direction f, int n) {
        if (row.mask() == null) { double[] a = row.shape(); return a.length == 0 ? Shapes.block() : turned(f, a[0], a[1], a[2], a[3], a[4], a[5]); }
        VoxelShape out = Shapes.empty(); int m = row.mask()[n];
        for (int i = 0; i < 8; i++) if ((m >> i & 1) == 1) { int x = (i & 1) * 8, y = (i >> 1 & 1) * 8, z = (i >> 2) * 8; out = Shapes.or(out, turned(f, x, y, z, x + 8, y + 8, z + 8)); }
        return out.isEmpty() ? box(5, 5, 5, 11, 11, 11) : out;                // pieces without a body of their own can still be pointed at
    }
    private static VoxelShape turned(Direction f, double x0, double y0, double z0, double x1, double y1, double z1) {
        return switch (f) {
            case SOUTH -> box(16 - x1, y0, 16 - z1, 16 - x0, y1, 16 - z0);
            case EAST -> box(16 - z1, y0, x0, 16 - z0, y1, x1);
            case WEST -> box(z0, y0, 16 - x1, z1, y1, 16 - x0);
            default -> box(x0, y0, z0, x1, y1, z1);
        };
    }
    @Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        if (!row.solid() || is("door") && look(s) >= row.looks() / 2 || row.mask() != null && row.mask()[look(s)] == 0) return Shapes.empty();
        return getShape(s, l, p, c);
    }
    @Override protected VoxelShape getOcclusionShape(BlockState s) { return Shapes.empty(); }
    @Override protected boolean propagatesSkylightDown(BlockState s) { return true; }

    // ---- large models
    private static BlockPos turn(Direction f, int x, int y, int z) {
        return switch (f) { case SOUTH -> new BlockPos(-x, y, -z); case EAST -> new BlockPos(-z, y, x); case WEST -> new BlockPos(z, y, -x); default -> new BlockPos(x, y, z); };
    }
    /** Every piece that belongs to the same model as this one, with the state it should have. */
    private void pieces(BlockPos pos, BlockState s, BiConsumer<BlockPos, BlockState> each) {
        int[] a = row.at(); int k = look(s) * 4; Direction f = s.getValue(FACING); BlockPos zero = pos.subtract(turn(f, a[k + 1], a[k + 2], a[k + 3]));
        for (int i = 0; i < a.length; i += 4) if (a[i] == a[k]) each.accept(zero.offset(turn(f, a[i + 1], a[i + 2], a[i + 3])), look(s, i / 4));
    }
    private static BlockState wet(Level l, BlockPos p, BlockState s) { return s.hasProperty(BlockStateProperties.WATERLOGGED) ? s.setValue(BlockStateProperties.WATERLOGGED, l.getFluidState(p).is(net.minecraft.world.level.material.Fluids.WATER)) : s; }
    @Override public void setPlacedBy(Level l, BlockPos pos, BlockState s, LivingEntity who, ItemStack with) {
        if (row.at() == null || l.isClientSide()) return;
        int[] a = row.at(); Direction f = s.getValue(FACING); BlockState first = null;
        for (int i = 0; i < a.length && a[i] == 0; i += 4) {                   // the block that was placed is the model's origin
            BlockPos p = pos.offset(turn(f, a[i + 1], a[i + 2], a[i + 3]));
            if (p.equals(pos)) first = look(s, i / 4); else if (l.getBlockState(p).canBeReplaced() && l.isInWorldBounds(p)) l.setBlock(p, wet(l, p, look(s, i / 4)), 3);
        }
        l.setBlock(pos, first != null ? first : net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 3);
    }
    @Override public BlockState playerWillDestroy(Level l, BlockPos pos, BlockState s, Player p) {
        if (row.at() != null && !l.isClientSide()) pieces(pos, s, (q, t) -> { if (q.equals(pos)) return; BlockState now = l.getBlockState(q); if (now.is(this) && look(now) == look(t) && now.getValue(FACING) == t.getValue(FACING)) l.setBlock(q, l.getFluidState(q).createLegacyBlock(), 3); });
        return super.playerWillDestroy(l, pos, s, p);
    }

    // ---- use
    @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
        if (is("door")) {
            if (l instanceof ServerLevel sl) {
                int half = row.looks() / 2; boolean open = look(s) < half;
                Protection.bypass(() -> pieces(pos, s, (q, t) -> { if (sl.getBlockState(q).equals(t)) sl.setBlock(q, look(t, (look(t) + half) % row.looks()), 2 | 16); }));
                sl.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(open ? "score.grounds.hut_door" : "score.grounds.hut_shut")), SoundSource.BLOCKS, 1, 1);
            }
            return InteractionResult.SUCCESS;
        }
        if (p.isSecondaryUseActive() && p.mayBuild() && variant != null && row.at() == null) {
            if (l instanceof ServerLevel sl) { if (!p.mayInteract(sl, pos)) return InteractionResult.PASS; sl.setBlock(pos, s.cycle(variant), 3); }
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.PASS;
    }

    // ---- small signs of life, on the player's side only
    @Override public void animateTick(BlockState s, Level l, BlockPos pos, RandomSource r) {
        double x = pos.getX() + 0.5, y = pos.getY(), z = pos.getZ() + 0.5;
        if (is("owl") && r.nextInt(90) == 0) l.playLocalSound(x, y, z, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.place.owl_rustle")), SoundSource.BLOCKS, 0.5f, 0.94f + r.nextFloat() * 0.12f, false);
        if (is("fire")) { l.addParticle(ParticleTypes.LARGE_SMOKE, x + r.nextDouble() - 0.5, y + 1.3, z + r.nextDouble() - 0.5, 0, 0.03, 0); if (r.nextInt(20) == 0) l.playLocalSound(x, y, z, SoundEvents.CAMPFIRE_CRACKLE, SoundSource.BLOCKS, 0.6f, 0.9f, false); }
    }
}
