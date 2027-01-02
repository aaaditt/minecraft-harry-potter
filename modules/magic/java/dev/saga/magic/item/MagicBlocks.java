package dev.saga.magic.item;

import dev.saga.core.api.*;
import dev.saga.magic.post.Post;
import dev.saga.magic.quidditch.Lobby;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.*;

import java.util.function.*;

public final class MagicBlocks {
    private MagicBlocks() {}
    /** A block that faces the player and answers a click on the server. */
    public static class Furniture extends HorizontalDirectionalBlock {
        private final BiConsumer<ServerPlayer, BlockPos> use; private final VoxelShape shape;
        Furniture(Properties p, VoxelShape shape, BiConsumer<ServerPlayer, BlockPos> use) { super(p); this.use = use; this.shape = shape; registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(FACING); }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite()); }
        @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shape; }
        @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult h) { if (use == null) return InteractionResult.PASS; if (p instanceof ServerPlayer sp) use.accept(sp, pos); return InteractionResult.SUCCESS; }
    }
    /** The cup wears the colours of the house that won it. 0 = nobody yet. */
    public static final class Cup extends Furniture {
        public static final IntegerProperty HOUSE = IntegerProperty.create("house", 0, 4);
        Cup(Properties p) { super(p, Block.box(4, 0, 4, 12, 14, 12), null); registerDefaultState(defaultBlockState().setValue(HOUSE, 0)); }
        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { super.createBlockStateDefinition(b); b.add(HOUSE); }
    }
    public static final Block HOUSE_CUP = block("house_cup", Cup::new, p -> p.strength(1).sound(SoundType.METAL).noOcclusion().lightLevel(s -> 6), true);
    public static final Block BENCH = block("wandmakers_bench", p -> new Furniture(p, Block.box(0, 0, 0, 16, 14, 16), Bench::open), p -> p.strength(2).sound(SoundType.WOOD).noOcclusion(), true);
    public static final Block CRATE = block("quidditch_crate", p -> new Furniture(p, Block.box(1, 0, 3, 15, 10, 13), Lobby::open), p -> p.strength(2).sound(SoundType.WOOD).noOcclusion(), true);
    public static final Block POST_BOX = block("owl_post_box", p -> new Furniture(p, Shapes.or(Block.box(6, 0, 6, 10, 6, 10), Block.box(2, 6, 3, 14, 16, 13)), Post::open), p -> p.strength(2).sound(SoundType.WOOD).noOcclusion(), true);
    /** What a lantern becomes when the Deluminator has taken its light. */
    public static final Block DARK_LANTERN = block("dark_lantern", LanternBlock::new, p -> p.strength(3.5f).sound(SoundType.LANTERN).noOcclusion(), false);

    private static Block block(String id, Function<BlockBehaviour.Properties, Block> f, UnaryOperator<BlockBehaviour.Properties> u, boolean item) {
        var k = ResourceKey.create(Registries.BLOCK, Saga.id(id)); Block b = Registry.register(BuiltInRegistries.BLOCK, k, f.apply(u.apply(BlockBehaviour.Properties.of()).setId(k)));
        if (item) { var i = ResourceKey.create(Registries.ITEM, Saga.id(id)); Registry.register(BuiltInRegistries.ITEM, i, new BlockItem(b, new Item.Properties().setId(i).useBlockDescriptionPrefix())); } return b;
    }
    public static ItemStack cup(SagaState.House h) { ItemStack s = new ItemStack(HOUSE_CUP); int n = h == null ? 0 : h.ordinal() + 1; s.set(net.minecraft.core.component.DataComponents.BLOCK_STATE, BlockItemStateProperties.EMPTY.with(Cup.HOUSE, n)); MagicItems.look(s, n); return s; }
    static void init() { Creative.add(Creative.Section.FURNITURE, HOUSE_CUP); Creative.add(Creative.Section.WANDS, BENCH); Creative.add(Creative.Section.BROOMS, CRATE); Creative.add(Creative.Section.FURNITURE, POST_BOX); }
}
