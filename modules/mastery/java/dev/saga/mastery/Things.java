package dev.saga.mastery;

import com.mojang.serialization.Codec;
import dev.saga.core.api.Creative;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.*;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;

import java.util.*;
import java.util.function.Function;

/** Entities, items and sounds of the classes. */
public final class Things {
    private Things() {}
    public static final EntityType<LessonProp> PROP = entity("lesson_prop", EntityType.Builder.<LessonProp>of(LessonProp::new, MobCategory.MISC).sized(0.6f, 0.6f).noSave().noSummon().fireImmune().clientTrackingRange(12).updateInterval(1));
    public static final EntityType<LessonActor> ACTOR = entity("lesson_actor", EntityType.Builder.<LessonActor>of(LessonActor::new, MobCategory.MISC).sized(0.6f, 1.8f).noSave().noSummon().fireImmune().clientTrackingRange(12).updateInterval(1));
    public static final EntityType<ThrownPlant> THROWN = entity("thrown_plant", EntityType.Builder.<ThrownPlant>of(ThrownPlant::new, MobCategory.MISC).sized(0.3f, 0.3f).noSave().noSummon().clientTrackingRange(6).updateInterval(5));

    /** Marks a lent item; it is taken back at the end of the lesson and never leaves the player's hands. */
    public static final DataComponentType<Boolean> LENT = Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Saga.id("lent"), DataComponentType.<Boolean>builder().persistent(Codec.BOOL).networkSynchronized(ByteBufCodecs.BOOL).build());

    /** On a bottle: the rank of the Healer who carried it. It works for whoever drinks it. */
    public static final DataComponentType<Integer> HEALER = Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Saga.id("healer"), DataComponentType.<Integer>builder().persistent(Codec.INT).networkSynchronized(ByteBufCodecs.VAR_INT).build());

    public static final Item GILLYWEED = item("gillyweed", p -> new Item(p.food(new FoodProperties(1, 0.1f, true), Consumables.defaultFood().consumeSeconds(1.2f)
            .onConsume(new ApplyStatusEffectsConsumeEffect(List.of(new MobEffectInstance(MobEffects.WATER_BREATHING, 4800), new MobEffectInstance(MobEffects.DOLPHINS_GRACE, 4800)))).build()).stacksTo(16)));
    public static final Item MANDRAKE = item("mandrake", p -> new PlantItem(p.stacksTo(3), false));
    public static final Item SNARE_SEED = item("snare_seed", p -> new PlantItem(p.stacksTo(3), true));
    public static final Item EARMUFFS = item("earmuffs", p -> new Item(p.stacksTo(1).equippable(EquipmentSlot.HEAD)));
    public static final Item STAR_CHART = item("star_chart", p -> new StarChartItem(p.stacksTo(1)));

    static final List<String> SOUND_NAMES = List.of("applause", "bark", "beast_alert", "bell", "bludger", "bubble", "clash", "cloth", "coin", "dial", "eat", "fire", "good", "knock", "lash", "mandrake_cry", "mandrake_pull", "miss", "note", "pick", "pulse", "rank_up",
            "ring", "room_turn", "round", "splash", "tell_guard", "tell_open", "tell_step", "tell_ward", "touch", "turn", "vine_creak", "vine_listen", "vine_sleep", "whoosh", "wind", "wings");
    private static final Map<String, SoundEvent> SOUNDS = new HashMap<>();

    /** name as the games use it: "mastery.bell". */
    public static SoundEvent sound(String name) { return SOUNDS.get(name); }
    private static <T extends Entity> EntityType<T> entity(String id, EntityType.Builder<T> b) { var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id(id)); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.build(k)); }
    private static Item item(String id, Function<Item.Properties, Item> f) { var k = ResourceKey.create(Registries.ITEM, Saga.id(id)); return Registry.register(BuiltInRegistries.ITEM, k, f.apply(new Item.Properties().setId(k))); }

    static void init() {
        FabricDefaultAttributeRegistry.register(ACTOR, LessonActor.createMobAttributes());
        for (String s : SOUND_NAMES) { var id = Saga.id("mastery." + s); SOUNDS.put("mastery." + s, Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id))); }
        for (Item i : List.of(GILLYWEED, MANDRAKE, SNARE_SEED)) Creative.add(Creative.Section.PLANTS, i);
        Creative.add(Creative.Section.CLOTHES, EARMUFFS); Creative.add(Creative.Section.STORY, STAR_CHART);
    }
}
