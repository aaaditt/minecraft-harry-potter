package dev.saga.story;

import com.magicwizard.entity.WizardEntity;
import dev.saga.core.api.*;
import dev.saga.story.server.*;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.*;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;

import java.util.List;
import java.util.function.Function;

/** Entities, keepsakes and sounds of the story. */
public final class Things {
    private Things() {}
    public static final EntityType<SagaNpc> PERSON = entity("person", EntityType.Builder.<SagaNpc>of(SagaNpc::new, MobCategory.MISC).sized(.6f, 1.9f).eyeHeight(1.68f).noSave().noSummon().fireImmune().clientTrackingRange(6).updateInterval(2));
    public static final EntityType<StoryFoe> FOE = entity("story_foe", EntityType.Builder.<StoryFoe>of(StoryFoe::new, MobCategory.MISC).sized(.6f, 1.9f).eyeHeight(1.68f).noSave().noSummon().clientTrackingRange(6).updateInterval(2));
    public static final EntityType<StoryProp> PROP = entity("story_prop", EntityType.Builder.<StoryProp>of(StoryProp::new, MobCategory.MISC).sized(.8f, .8f).noSave().noSummon().fireImmune().clientTrackingRange(7).updateInterval(1));

    public static final Item MIRROR = item("mirror_shard", Keepsake.Mirror::new), EGG = item("golden_egg", Keepsake.Egg::new), COIN = item("da_coin", Keepsake.Coin::new), DUEL_MEDAL = item("duelling_medal", Medals.Medal::new),
            ORDER_MEDAL = item("order_medal", Medals.Medal::new), TURNER = item("time_turner", Keepsake.Turner::new), SLIP = item("goblet_slip", Keepsake::new),
            RESTORATIVE = item("mandrake_restorative", Keepsake::new), SNITCH = item("sealed_snitch", Keepsake.Snitch::new), STONE = item("resurrection_stone", Keepsake.Stone::new);
    public static final Block FRAME = block("mirror_frame"); public static final Item FRAME_ITEM = item("mirror_frame", p -> new BlockItem(FRAME, p.useBlockDescriptionPrefix().overrideDescription("item.hogwarts_saga.mirror_frame")));

    private static <T extends Entity> EntityType<T> entity(String id, EntityType.Builder<T> b) { var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id(id)); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.build(k)); }
    private static Item item(String id, Function<Item.Properties, Item> f) { var k = ResourceKey.create(Registries.ITEM, Saga.id(id)); return Registry.register(BuiltInRegistries.ITEM, k, f.apply(new Item.Properties().setId(k).stacksTo(1).rarity(Rarity.UNCOMMON))); }
    private static Block block(String id) { var k = ResourceKey.create(Registries.BLOCK, Saga.id(id)); return Registry.register(BuiltInRegistries.BLOCK, k, new FrameBlock(BlockBehaviour.Properties.of().setId(k).strength(.4f).sound(SoundType.WOOD).noOcclusion())); }

    static void init() {
        Medals.init(); net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.END_SERVER_TICK.register(s -> { if (s.getTickCount() % 20 == 11) s.getPlayerList().getPlayers().forEach(Medals::tick); });
        FabricDefaultAttributeRegistry.register(PERSON, WizardEntity.createAttributes()); FabricDefaultAttributeRegistry.register(FOE, WizardEntity.createAttributes());
        for (String s : List.of("story.waltz", "story.egg", "story.egg_song")) { var id = Saga.id(s); Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id)); }
        for (Item i : List.of(MIRROR, FRAME_ITEM, EGG, COIN, DUEL_MEDAL, ORDER_MEDAL, TURNER, SLIP, RESTORATIVE, SNITCH, STONE)) Creative.add(Creative.Section.STORY, i);
    }
}
