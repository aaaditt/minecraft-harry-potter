package dev.saga.grounds;

import dev.saga.core.api.Creative;
import dev.saga.core.api.Saga;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;

/** The night outside the train: eight blocks wide, two high, always passing. Blocks placed side by side continue the picture. */
public final class TrainWindow extends Block {
    public static final IntegerProperty PHASE = IntegerProperty.create("phase", 0, 7);
    /** south: this window is in the south wall, so its north face is the one seen. */
    public static final BooleanProperty UPPER = BooleanProperty.create("upper"), SOUTH = BooleanProperty.create("south");
    public static final Block BLOCK = make();

    private TrainWindow(Properties p) { super(p); registerDefaultState(stateDefinition.any().setValue(PHASE, 0).setValue(UPPER, false).setValue(SOUTH, false)); }
    private static Block make() {
        var k = ResourceKey.create(Registries.BLOCK, Saga.id("train_window"));
        return Registry.register(BuiltInRegistries.BLOCK, k, new TrainWindow(BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).sound(SoundType.GLASS).strength(1).noOcclusion().lightLevel(s -> 4).setId(k)));
    }
    static void init() {
        var k = ResourceKey.create(Registries.ITEM, Saga.id("train_window"));
        Creative.add(Creative.Section.FURNITURE, Registry.register(BuiltInRegistries.ITEM, k, new BlockItem(BLOCK, new Item.Properties().setId(k).useBlockDescriptionPrefix())));
    }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(PHASE, UPPER, SOUTH); }
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) {
        BlockState below = c.getLevel().getBlockState(c.getClickedPos().below());
        return defaultBlockState().setValue(PHASE, Math.floorMod(c.getClickedPos().getX(), 8)).setValue(UPPER, below.is(this) && !below.getValue(UPPER)).setValue(SOUTH, c.getHorizontalDirection() == Direction.SOUTH);
    }
}
