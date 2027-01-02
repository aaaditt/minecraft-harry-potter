package dev.saga.forest;

import dev.saga.core.api.Creative;
import dev.saga.core.api.Saga;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.function.Function;

/** The light of the forest, and the blocks its puzzles are made of. Light levels are the same as in gen/world.py, where the paths are checked. */
public final class ForestBlocks {
    private ForestBlocks() {}
    public static final BooleanProperty LIT = BlockStateProperties.LIT, TIP = BlockStateProperties.TIP, FIXED = BooleanProperty.create("fixed"), TURNING = BooleanProperty.create("turning"), HANGING = BlockStateProperties.HANGING;
    public static final IntegerProperty STAR = IntegerProperty.create("star", 0, 3), RUNE = IntegerProperty.create("rune", 0, 5), KIND = IntegerProperty.create("kind", 0, 5);
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;

    public static final Block PALE_MUSHROOM = block("pale_mushroom", p -> new Plant(p, Block.column(11, 0, 11), ParticleTypes.WHITE_ASH, 9), plant(MapColor.SAND, SoundType.FUNGUS, 13));
    public static final Block MOON_BLOOM = block("moon_bloom", p -> new Plant(p, Block.column(11, 0, 14), ParticleTypes.END_ROD, 60), plant(MapColor.ICE, SoundType.AZALEA, 7));
    public static final Block GLOOM_FERN = block("gloom_fern", p -> new Plant(p, Block.column(13, 0, 13), ParticleTypes.GLOW, 30), plant(MapColor.WARPED_NYLIUM, SoundType.GRASS, 4));
    public static final Block LANTERN_MOSS = block("lantern_moss", LanternMoss::new, plant(MapColor.EMERALD, SoundType.MOSS_CARPET, 9));
    public static final Block BURNT_RUNE = block("burnt_rune", BurntRune::new, plant(MapColor.COLOR_ORANGE, SoundType.NETHER_WART, 4));
    public static final Block WEB_LAMP = block("web_lamp", p -> new WebLamp(p), plant(MapColor.COLOR_LIGHT_GREEN, SoundType.COBWEB, 11));
    public static final Block STAR_STONE = block("star_stone", StarStone::new, BlockBehaviour.Properties.of().mapColor(MapColor.DEEPSLATE).sound(SoundType.LODESTONE).strength(3).noOcclusion().lightLevel(s -> s.getValue(LIT) ? 9 : 4));
    public static final Block WILLOW_KNOT = block("willow_knot", Knot::new, BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).sound(SoundType.WOOD).strength(-1, 3600000).noOcclusion().noLootTable().pushReaction(PushReaction.IMMOVEABLE).lightLevel(s -> s.getValue(LIT) ? 7 : 2));
    public static final Block UNSEEN_BRIDGE = block("unseen_bridge", UnseenBridge::new, BlockBehaviour.Properties.of().sound(SoundType.GLASS).strength(-1, 3600000).noOcclusion().noLootTable().noTerrainParticles().pushReaction(PushReaction.IMMOVEABLE));

    /** Low growth and finds. All of them are solid models; those with a KIND have six shapes each, see gen/art.py. */
    public static final Block BRACKEN = block("bracken", p -> new Plant(p, Block.column(13, 0, 13), null, 1), plant(MapColor.PLANT, SoundType.GRASS, 0));
    public static final Block ROOT_TANGLE = prop("root_tangle", Block.column(14, 0, 6), MapColor.WOOD, SoundType.ROOTS, 0);
    public static final Block SHELF_FUNGUS = prop("shelf_fungus", Block.box(2, 1, 9, 14, 15, 16), MapColor.WOOD, SoundType.FUNGUS, 0);
    public static final Block BROKEN_BROOM = prop("broken_broom", Block.column(14, 0, 5), MapColor.WOOD, SoundType.BAMBOO, 0);
    public static final Block EGG_SAC = prop("egg_sac", Block.column(14, 0, 9), MapColor.SAND, SoundType.HONEY_BLOCK, 3);
    public static final Block COCOON = block("cocoon", p -> new Prop(p, Block.column(13, 0, 8)), solid(MapColor.WOOL, SoundType.COBWEB));
    public static final Block OLD_BONES = prop("old_bones", Block.column(12, 0, 5), MapColor.SAND, SoundType.BONE_BLOCK, 0);
    public static final Block GIANT_MARBLE = block("giant_marble", p -> new Prop(p, Shapes.block()), solid(MapColor.ICE, SoundType.GLASS));
    public static final Block HERMIT_SCRAPS = block("hermit_scraps", p -> new Prop(p, Block.column(12, 0, 4)), plant(MapColor.SAND, SoundType.LEAF_LITTER, 0).lightLevel(s -> s.getValue(KIND) == 3 ? 12 : 0));
    public static final Block FOREST_TRACE = prop("forest_trace", Block.column(14, 0, 2), MapColor.DIRT, SoundType.LEAF_LITTER, 0);
    public static final Block STAR_LINE = block("star_line", p -> new StarLine(p), plant(MapColor.ICE, SoundType.TUFF, 0).noLootTable().lightLevel(s -> s.getValue(LIT) ? 5 : 0));
    public static final Block MOONBEAM = block("moonbeam", Moonbeam::new, BlockBehaviour.Properties.of().lightLevel(s -> s.getValue(LIT) ? 13 : 0).sound(SoundType.EMPTY).noCollision().strength(-1, 3600000).noOcclusion().noLootTable().noTerrainParticles().pushReaction(PushReaction.IMMOVEABLE));

    private static Block prop(String id, VoxelShape s, MapColor c, SoundType t, int light) { return block(id, p -> new Prop(p, s), plant(c, t, light)); }
    private static BlockBehaviour.Properties solid(MapColor c, SoundType s) { return BlockBehaviour.Properties.of().mapColor(c).sound(s).strength(1).noOcclusion(); }
    private static BlockBehaviour.Properties plant(MapColor c, SoundType s, int light) { return BlockBehaviour.Properties.of().mapColor(c).sound(s).noCollision().instabreak().noOcclusion().pushReaction(PushReaction.POPPED).lightLevel(st -> light); }
    private static Block block(String id, Function<BlockBehaviour.Properties, Block> make, BlockBehaviour.Properties p) { var k = ResourceKey.create(Registries.BLOCK, Saga.id(id)); return Registry.register(BuiltInRegistries.BLOCK, k, make.apply(p.setId(k))); }
    static void init() {
        for (Block b : new Block[]{PALE_MUSHROOM, MOON_BLOOM, GLOOM_FERN, LANTERN_MOSS, WEB_LAMP, STAR_STONE, BURNT_RUNE, BRACKEN, ROOT_TANGLE, SHELF_FUNGUS, BROKEN_BROOM, EGG_SAC, COCOON, OLD_BONES, GIANT_MARBLE, HERMIT_SCRAPS, FOREST_TRACE}) {
            var k = ResourceKey.create(Registries.ITEM, BuiltInRegistries.BLOCK.getKey(b)); Item i = Registry.register(BuiltInRegistries.ITEM, k, new BlockItem(b, new Item.Properties().setId(k).useBlockDescriptionPrefix()));
            Creative.add(b instanceof Prop && b != ROOT_TANGLE && b != SHELF_FUNGUS || b == STAR_STONE || b == BURNT_RUNE || b == WEB_LAMP ? Creative.Section.FURNITURE : Creative.Section.PLANTS, i);
        }
    }

    private static class Shaped extends Block {
        final VoxelShape shape;
        Shaped(Properties p, VoxelShape s) { super(p); shape = s; }
        @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shape; }
        @Override protected boolean propagatesSkylightDown(BlockState s) { return true; }
    }
    /** Looks to one side and comes in six kinds. Needs nothing to hold on to, so the map may lean it anywhere. */
    private static class Prop extends Shaped {
        Prop(Properties p, VoxelShape s) { super(p, s); registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(KIND, 0)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING, KIND); }
        @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return this == SHELF_FUNGUS ? SHELF.get(s.getValue(FACING)) : shape; }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) {
            Direction d = c.getClickedFace(); return defaultBlockState().setValue(FACING, d.getAxis().isHorizontal() ? d : c.getHorizontalDirection().getOpposite()).setValue(KIND, c.getLevel().getRandom().nextInt(6));
        }
    }
    private static final class StarLine extends Prop {
        StarLine(Properties p) { super(p, Block.column(16, 0, 0.5)); registerDefaultState(defaultBlockState().setValue(LIT, false)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { super.createBlockStateDefinition(b); b.add(LIT); }
    }
    private static final java.util.Map<Direction, VoxelShape> SHELF = java.util.Map.of(Direction.NORTH, Block.box(2, 1, 9, 14, 15, 16), Direction.SOUTH, Block.box(2, 1, 0, 14, 15, 7), Direction.WEST, Block.box(9, 1, 2, 16, 15, 14), Direction.EAST, Block.box(0, 1, 2, 7, 15, 14));
    /** One block of a shaft of moonlight. Nobody can touch it; the lit piece near the ground carries the light. */
    private static final class Moonbeam extends Shaped {
        Moonbeam(Properties p) { super(p, Shapes.empty()); registerDefaultState(stateDefinition.any().setValue(LIT, false)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(LIT); }
        @Override protected boolean canBeReplaced(BlockState s, BlockPlaceContext c) { return true; }
    }
    private static final class WebLamp extends Shaped {
        WebLamp(Properties p) { super(p, Block.column(8, 1, 12)); registerDefaultState(stateDefinition.any().setValue(HANGING, false)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(HANGING); }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(HANGING, c.getClickedFace() == Direction.DOWN); }
    }
    /** Stands on anything you can stand on; breathes a little light. */
    private static class Plant extends Shaped {
        final ParticleOptions breath; final int every;
        Plant(Properties p, VoxelShape s, ParticleOptions breath, int every) { super(p, s); this.breath = breath; this.every = every; }
        @Override protected boolean canSurvive(BlockState s, LevelReader l, BlockPos p) { return !l.getBlockState(p.below()).getCollisionShape(l, p.below()).isEmpty(); }
        @Override protected BlockState updateShape(BlockState s, LevelReader l, ScheduledTickAccess t, BlockPos p, Direction d, BlockPos q, BlockState o, RandomSource r) { return d == Direction.DOWN && !canSurvive(s, l, p) ? Blocks.AIR.defaultBlockState() : s; }
        @Override public void animateTick(BlockState s, Level l, BlockPos p, RandomSource r) {
            if (breath != null && r.nextInt(every) == 0) l.addParticle(breath, p.getX() + r.nextDouble(), p.getY() + 0.4 + r.nextDouble() * 0.7, p.getZ() + r.nextDouble(), 0, 0.006, 0);
        }
    }
    private static final class LanternMoss extends Shaped {
        LanternMoss(Properties p) { super(p, Block.column(14, 0, 16)); registerDefaultState(stateDefinition.any().setValue(TIP, true)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(TIP); }
        @Override protected boolean canSurvive(BlockState s, LevelReader l, BlockPos p) { BlockState up = l.getBlockState(p.above()); return !up.isAir() && up.getFluidState().isEmpty(); }
        @Override protected BlockState updateShape(BlockState s, LevelReader l, ScheduledTickAccess t, BlockPos p, Direction d, BlockPos q, BlockState o, RandomSource r) {
            return d == Direction.UP && !canSurvive(s, l, p) ? Blocks.AIR.defaultBlockState() : d == Direction.DOWN ? s.setValue(TIP, !o.is(this)) : s;
        }
        @Override public void animateTick(BlockState s, Level l, BlockPos p, RandomSource r) { if (s.getValue(TIP) && r.nextInt(40) == 0) l.addParticle(ParticleTypes.GLOW, p.getX() + r.nextDouble(), p.getY() + 0.2, p.getZ() + r.nextDouble(), 0, -0.01, 0); }
    }
    private static final class BurntRune extends Plant {
        BurntRune(Properties p) { super(p, Block.column(14, 0, 1), ParticleTypes.SMOKE, 50); registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(RUNE, 0)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING, RUNE); }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(FACING, c.getHorizontalDirection()).setValue(RUNE, c.getLevel().getRandom().nextInt(6)); }
    }
    /** Turns through four signs. The three in the centaur circle are watched by {@link Stars}; anywhere else it is an ornament. */
    private static final class StarStone extends Block {
        private static final VoxelShape DRUM = Block.column(14, 0, 15);
        StarStone(Properties p) { super(p); registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(TURNING, false).setValue(STAR, 0).setValue(LIT, false).setValue(FIXED, false)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING, STAR, LIT, FIXED, TURNING); }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite()); }
        @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return s.getValue(FIXED) ? Shapes.block() : DRUM; }
        /** Three ticks half way round, then the next sign is in front. */
        @Override protected void tick(BlockState s, ServerLevel l, BlockPos p, RandomSource r) { if (s.getValue(TURNING)) Stars.settle(l, p, s); }
        @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos p, Player who, BlockHitResult h) {
            if (s.getValue(FIXED)) return InteractionResult.PASS;
            if (l instanceof ServerLevel sl && who instanceof ServerPlayer sp) { if (s.getValue(LIT)) Stars.again(sl, p, sp); else Stars.turn(sl, p, s, sp); }
            return InteractionResult.SUCCESS;
        }
    }
    private static final class Knot extends Shaped {
        Knot(Properties p) { super(p, Shapes.block()); registerDefaultState(stateDefinition.any().setValue(FACING, Direction.SOUTH).setValue(LIT, false)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING, LIT); }
        @Override public void animateTick(BlockState s, Level l, BlockPos p, RandomSource r) {
            if (r.nextInt(s.getValue(LIT) ? 4 : 12) != 0) return; Direction d = s.getValue(FACING);
            l.addParticle(ParticleTypes.WAX_ON, p.getX() + 0.5 + d.getStepX() * 0.75 + r.nextGaussian() * 0.15, p.getY() + 0.5 + r.nextGaussian() * 0.15, p.getZ() + 0.5 + d.getStepZ() * 0.75 + r.nextGaussian() * 0.15, 0, 0, 0);
        }
        @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos p, Player who, BlockHitResult h) { if (who instanceof ServerPlayer sp) Willow.press(sp, p); return InteractionResult.SUCCESS; }
    }
    /** Nothing to see and nothing to aim at, but it carries whoever trusts the reflection. */
    private static final class UnseenBridge extends Block {
        private static final VoxelShape PLANK = Block.box(0, 0, 0, 16, 2, 16);
        UnseenBridge(Properties p) { super(p); }
        @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return Shapes.empty(); }
        @Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return PLANK; }
        @Override protected RenderShape getRenderShape(BlockState s) { return RenderShape.INVISIBLE; }
        @Override protected boolean propagatesSkylightDown(BlockState s) { return true; }
        @Override public void stepOn(Level l, BlockPos p, BlockState s, Entity e) {
            if (l.isClientSide() && l.getRandom().nextInt(4) == 0) l.addParticle(ParticleTypes.GLOW, e.getX() + l.getRandom().nextGaussian() * 0.3, p.getY() + 0.15, e.getZ() + l.getRandom().nextGaussian() * 0.3, 0, 0, 0);
        }
    }
}
