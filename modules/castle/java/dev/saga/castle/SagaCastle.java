package dev.saga.castle;

import dev.saga.core.api.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.Function;

/** The castle's own blocks, its moving parts, and the event for stepping into a house's common room. The building itself is data (gen/ writes it, core places it). */
public final class SagaCastle {
    private SagaCastle() {}
    /** Contents of a player's school trunk; every trunk opens the same one. Kept after death. */
    static final AttachmentType<ItemContainerContents> TRUNK_ITEMS = AttachmentRegistry.create(Saga.id("school_trunk"), b -> b.persistent(ItemContainerContents.CODEC).copyOnDeath());

    public static final Block PENSIEVE = block("pensieve", PensieveBlock::new, BlockBehaviour.Properties.of().strength(2.5f).sound(SoundType.STONE).noOcclusion().lightLevel(s -> 9));
    public static final Block FLOATING_CANDLE = block("floating_candle", FloatingCandleBlock::new, BlockBehaviour.Properties.of().instabreak().sound(SoundType.CANDLE).noOcclusion().noCollision().lightLevel(s -> 15));
    public static final Block ENCHANTED_CEILING = block("enchanted_ceiling", EnchantedCeilingBlock::new, BlockBehaviour.Properties.of().strength(1.5f).sound(SoundType.DEEPSLATE_TILES).noOcclusion());
    public static final Block PORTRAIT = block("portrait", PortraitBlock::new, BlockBehaviour.Properties.of().strength(0.6f).sound(SoundType.WOOD).noOcclusion().noCollision());
    public static final Block TRUNK = block("school_trunk", TrunkBlock::new, BlockBehaviour.Properties.of().strength(2f).sound(SoundType.WOOD).noOcclusion());
    /** Only the castle has these; there is no item, so nobody can wall himself in with one. */
    public static final Block HOUSE_DOOR = plain("house_door", HouseDoorBlock::new, BlockBehaviour.Properties.of().strength(-1, 3600000).sound(SoundType.WOOD).noOcclusion().noLootTable());
    /** All furniture by id, from {@link PropTable}. */
    public static final Map<String, Block> PROPS = new LinkedHashMap<>();
    public static final Map<SagaState.House, Block> BANNERS = new EnumMap<>(SagaState.House.class);

    private static Block plain(String id, Function<BlockBehaviour.Properties, Block> make, BlockBehaviour.Properties p) {
        var bk = ResourceKey.create(Registries.BLOCK, Saga.id(id)); return Registry.register(BuiltInRegistries.BLOCK, bk, make.apply(p.setId(bk)));
    }
    private static Block block(String id, Function<BlockBehaviour.Properties, Block> make, BlockBehaviour.Properties p) {
        var bk = ResourceKey.create(Registries.BLOCK, Saga.id(id)); var ik = ResourceKey.create(Registries.ITEM, Saga.id(id));
        Block b = Registry.register(BuiltInRegistries.BLOCK, bk, make.apply(p.setId(bk)));
        Item i = Registry.register(BuiltInRegistries.ITEM, ik, new BlockItem(b, new Item.Properties().setId(ik).useBlockDescriptionPrefix()));
        Creative.add(Creative.Section.FURNITURE, i);
        return b;
    }

    public static void init() {
        for (SagaState.House h : SagaState.House.values())
            BANNERS.put(h, block("house_banner_" + h.name().toLowerCase(Locale.ROOT), WallClothBlock::new, BlockBehaviour.Properties.of().strength(0.5f).sound(SoundType.WOOL).noOcclusion().noCollision()));
        for (PropTable.Row r : PropTable.ROWS) {
            var p = BlockBehaviour.Properties.of().strength(r.solid() ? 1.5f : 0.6f).sound(switch (r.sound()) { case "metal" -> SoundType.METAL; case "stone" -> SoundType.STONE; case "wool" -> SoundType.WOOL; case "glass" -> SoundType.GLASS; default -> SoundType.WOOD; }).noOcclusion().lightLevel(s -> r.light()).isSuffocating((s, l, q) -> false);
            PROPS.put(r.id(), block(r.id(), q -> new PropBlock(q, r), p));
        }
        SagaTick.every("castle", "movers", 10, Movers::tick);
        SagaTick.every("castle", "doors", 2, Movers::doors);
        SagaTick.every("castle", "common_rooms", 20, SagaCastle::commonRooms);
        SagaTick.every("castle", "portraits", 10, Portraits::tick);
        SagaTick.every("castle", "odd_stair", 20, MovingCastle::oddStair);
        SagaTick.every("castle", "blank_wall", 5, MovingCastle::blankWall);
        SagaTick.every("castle", "hourglasses", 40, MovingCastle::hourglasses);
        ServerPlayConnectionEvents.DISCONNECT.register((h, server) -> { HouseDoors.left(h.player.getUUID()); MovingCastle.left(h.player.getUUID()); Movers.left(h.player.getUUID()); });
        ServerLifecycleEvents.SERVER_STARTING.register(s -> { MovingCastle.reset(); Movers.clear(); });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { MovingCastle.closeWall(s); Movers.clear(); });
    }

    private static final Map<UUID, Anchors> INSIDE = new HashMap<>();
    private static final List<Anchors> ROOMS = List.of(Anchors.GRYFFINDOR, Anchors.HUFFLEPUFF, Anchors.RAVENCLAW, Anchors.SLYTHERIN);
    /** Once a second: tells the other modules when a player steps into a common room. */
    private static void commonRooms(MinecraftServer server) {
        Set<UUID> online = new HashSet<>();
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            online.add(p.getUUID());
            Anchors now = null;
            if (p.level().dimension().identifier().equals(Saga.id("hogwarts"))) {
                Vec3 v = p.position();
                for (Anchors a : ROOMS) if (Math.abs(v.y - a.y) < 6 && v.subtract(a.x + 0.5, v.y, a.z + 0.5).horizontalDistanceSqr() <= 100) now = a;
            }
            Anchors before = now == null ? INSIDE.remove(p.getUUID()) : INSIDE.put(p.getUUID(), now);
            if (now != null && now != before) { SagaEvents.happened(p, "common_room." + now.id()); Saga.advance(p, "houses/common_rooms", now.id()); }
        }
        INSIDE.keySet().retainAll(online);
    }
}
