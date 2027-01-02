package dev.saga.magic.item;

import com.mojang.serialization.Codec;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.map.MapItem;
import dev.saga.magic.post.*;
import dev.saga.magic.potion.SagaPotions;
import dev.saga.magic.quidditch.SnitchItem;
import dev.saga.magic.secret.Cards;
import net.minecraft.core.*;
import net.minecraft.core.component.*;
import net.minecraft.core.registries.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.*;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.*;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;
import net.minecraft.world.item.equipment.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.*;

/** All items of this module that are not blocks. */
public final class MagicItems {
    private MagicItems() {}
    /** Which one of several: card number, bouquet, a caught frog, a broken relic. */
    public static final DataComponentType<Integer> VARIANT = component("variant", Codec.INT, ByteBufCodecs.VAR_INT);
    public static final DataComponentType<Long> WILTS = component("wilts", Codec.LONG, ByteBufCodecs.VAR_LONG);
    /** Letters and brewed bottles carry a small tag. */
    public static final DataComponentType<CompoundTag> INFO = component("info", CompoundTag.CODEC, ByteBufCodecs.TRUSTED_COMPOUND_TAG);
    private static <T> DataComponentType<T> component(String id, Codec<T> c, net.minecraft.network.codec.StreamCodec<? super net.minecraft.network.RegistryFriendlyByteBuf, T> s) { return Registry.register(BuiltInRegistries.DATA_COMPONENT_TYPE, Saga.id(id), DataComponentType.<T>builder().persistent(c).networkSynchronized(s).build()); }

    public static final Item CORE_UNICORN = item("wand_core_unicorn_hair", Noted::new), CORE_DRAGON = item("wand_core_dragon_heartstring", Noted::new), CORE_PHOENIX = item("wand_core_phoenix_feather", Noted::new);
    public static final Item TWIGS = item("broom_twigs", Noted::new), KIT = item("broom_kit", p -> new Used(p.stacksTo(16), (l, u, s) -> { var d = Mag.data(u); long now = l.getServer().overworld().getGameTime(); d.putLong("kit_until", now + 12000); Mag.dirty(u); Mag.say(u, "kit_used"); l.playSound(null, u.blockPosition(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.polish")), net.minecraft.sounds.SoundSource.PLAYERS, 0.9f, 1); return true; }));
    public static final Item SCARF = item("house_scarf", p -> new HouseClothes(p.stacksTo(1).equippable(EquipmentSlot.HEAD), "house_scarf")), ROBE = item("school_robe", p -> new HouseClothes(p.stacksTo(1).component(DataComponents.EQUIPPABLE, HouseClothes.worn("school_robe_0_0_0")), "school_robe")),
            DRESS_ROBE = item("dress_robe", p -> new HouseClothes(p.stacksTo(1).component(DataComponents.EQUIPPABLE, HouseClothes.worn("dress_robe_0")), "dress_robe"));
    public static final Item CLOAK = item("invisibility_cloak", p -> new CloakItem(p.stacksTo(1).rarity(Rarity.EPIC).fireResistant()));
    public static final Item MAP = item("marauders_map", p -> new MapItem(p.stacksTo(1).rarity(Rarity.RARE)));
    public static final Item FROG = item("chocolate_frog", p -> new Frog(food(p, 3, 0.4f, true, 1f)));
    public static final Item CARD = item("frog_card", p -> new Cards.CardItem(p.stacksTo(1)));
    public static final Item BUTTERBEER = item("butterbeer", p -> new Butterbeer(drink(p.stacksTo(16), 4, 0.6f, new MobEffectInstance(MagicEffects.WARMTH, 1200))));
    public static final Item PUMPKIN_JUICE = item("pumpkin_juice", p -> new Noted(drink(p.stacksTo(16), 5, 0.6f)));
    public static final Item BEANS = item("every_flavour_beans", p -> new Beans(food(p.stacksTo(16), 1, 0.2f, true, 0.8f)));
    public static final Item REMEMBRALL = item("remembrall", p -> new Remembrall(p.stacksTo(1)));
    public static final Item DELUMINATOR = item("deluminator", p -> new Used(p.stacksTo(1).rarity(Rarity.RARE), (l, u, s) -> Deluminator.click(l, u)));
    public static final Item QUAFFLE = item("quaffle", p -> new Noted(p.stacksTo(1))), SNITCH = item("golden_snitch", p -> new SnitchItem(p.stacksTo(1).rarity(Rarity.RARE)));
    public static final Item LETTER = item("enchanted_letter", p -> new Letters.LetterItem(p.stacksTo(1), false)), HOWLER = item("howler", p -> new Letters.LetterItem(p.stacksTo(1), true));
    public static final Item EARS = item("extendable_ears", p -> new Used(p.stacksTo(1), Jokes::ears).cooldown(200)), DUNGBOMB = item("dungbomb", p -> new ThrownThing.Thrown(p.stacksTo(16))), DECOY = item("decoy_detonator", p -> new Used(p.stacksTo(16), Jokes::decoy).spent());
    public static final Item COAT = item("dragonhide_coat", p -> new Noted(p.humanoidArmor(new ArmorMaterial(28, Map.of(ArmorType.HELMET, 3, ArmorType.CHESTPLATE, 7, ArmorType.LEGGINGS, 6, ArmorType.BOOTS, 3, ArmorType.BODY, 7), 12, net.minecraft.sounds.SoundEvents.ARMOR_EQUIP_LEATHER, 1, 0.05f, net.minecraft.tags.ItemTags.REPAIRS_LEATHER_ARMOR, asset("dragonhide")), ArmorType.CHESTPLATE).fireResistant()));
    public static final Item TART = item("treacle_tart", p -> new Noted(food(p, 6, 0.6f, false, 1.6f))), PIE = item("shepherds_pie", p -> new Noted(food(p, 8, 0.8f, false, 1.6f))), ROAST = item("sunday_roast", p -> new Noted(food(p, 10, 0.9f, false, 1.6f))),
            TRIFLE = item("sherry_trifle", p -> new Noted(food(p, 6, 0.6f, false, 1.6f))), PORRIDGE = item("porridge", p -> new Noted(food(p, 5, 0.6f, false, 1.6f))), PASTY = item("pumpkin_pasty", p -> new Noted(food(p, 6, 0.7f, false, 1.6f)));
    /** From Orchideous. */
    public static final Item BOUQUET = item("bouquet", p -> new Bouquet(p.stacksTo(1)));

    static ResourceKey<EquipmentAsset> asset(String id) { return ResourceKey.create(EquipmentAssets.ROOT_ID, Saga.id(id)); }
    private static Item.Properties food(Item.Properties p, int n, float sat, boolean always, float seconds) { return p.food(new FoodProperties(n, n * sat, always), Consumables.defaultFood().consumeSeconds(seconds).build()); }
    private static Item.Properties drink(Item.Properties p, int n, float sat, MobEffectInstance... fx) { var c = Consumables.defaultDrink(); if (fx.length > 0) c.onConsume(new ApplyStatusEffectsConsumeEffect(List.of(fx))); return p.food(new FoodProperties(n, n * sat, true), c.build()); }
    public static Item item(String id, Function<Item.Properties, Item> f) { var k = ResourceKey.create(Registries.ITEM, Saga.id(id)); return Registry.register(BuiltInRegistries.ITEM, k, f.apply(new Item.Properties().setId(k))); }
    /** Number that the item model picks its picture by. */
    public static void look(ItemStack s, int n) { if (s.getOrDefault(DataComponents.CUSTOM_MODEL_DATA, CustomModelData.EMPTY).getFloat(0) instanceof Float f && f == n) return; s.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of((float) n), List.of(n > 0), List.of(), List.of())); }
    /** Every tooltip: one line "what it does" from the lang file. */
    static void note(Item i, Consumer<Component> out) { out.accept(Component.translatable(i.getDescriptionId() + ".tip").withStyle(net.minecraft.ChatFormatting.GRAY)); }

    public static class Noted extends Item {
        public Noted(Properties p) { super(p); }
        @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { note(this, out); }
    }
    public interface Use { boolean on(ServerLevel l, ServerPlayer p, ItemStack s); }
    /** One click, one answer on the server. */
    public static class Used extends Noted {
        private final Use use; private boolean spent; private int wait = 20;
        public Used(Properties p, Use u) { super(p); use = u; }
        Used spent() { spent = true; return this; } Used cooldown(int t) { wait = t; return this; }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            if (!(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS; ItemStack s = p.getItemInHand(h); if (p.getCooldowns().isOnCooldown(s)) return InteractionResult.FAIL;
            if (!use.on(sp.level(), sp, s)) return InteractionResult.FAIL; p.getCooldowns().addCooldown(s, wait); if (spent || this == KIT) Mag.spend(sp, s); return InteractionResult.SUCCESS_SERVER;
        }
    }
    static final class Butterbeer extends Noted {
        Butterbeer(Properties p) { super(p); }
        @Override public ItemStack finishUsingItem(ItemStack s, Level l, LivingEntity e) { ItemStack r = super.finishUsingItem(s, l, e); if (e instanceof ServerPlayer p) { SagaEvents.happened(p, "drink.butterbeer"); var b = Markers.path("hogsmeade.broomsticks"); if (Saga.inHogwarts(p) && !b.isEmpty() && b.get(0).closerThan(p.blockPosition(), 18)) Saga.advance(p, "explore/hogsmeade"); } return r; }
    }
    /** The first use lets it hop away; catch it, then eat. */
    static final class Frog extends Noted {
        Frog(Properties p) { super(p); }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            ItemStack s = p.getItemInHand(h); if (s.getOrDefault(VARIANT, 0) == 1) return super.use(l, p, h); if (!(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
            s.shrink(1); Lively.frog(sp); return InteractionResult.SUCCESS_SERVER;
        }
        @Override public ItemStack finishUsingItem(ItemStack s, Level l, LivingEntity e) { ItemStack r = super.finishUsingItem(s, l, e); if (e instanceof ServerPlayer p) { Jokes.warm(p); Cards.draw(p); } return r; }
    }
    static final class Beans extends Noted {
        Beans(Properties p) { super(p); }
        @Override public ItemStack finishUsingItem(ItemStack s, Level l, LivingEntity e) { ItemStack r = super.finishUsingItem(s, l, e); if (e instanceof ServerPlayer p) Jokes.bean(p); return r; }
    }
    static final class Remembrall extends Noted {
        Remembrall(Properties p) { super(p); }
        @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity e, EquipmentSlot slot) { if (e instanceof ServerPlayer p && p.tickCount % 40 == 0) look(s, Jokes.forgotten(p) == null ? 0 : 1); }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) { if (p instanceof ServerPlayer sp) { Component c = Jokes.forgotten(sp); Mag.say(sp, c == null ? Component.translatable("magic.hogwarts_saga.nothing_forgotten") : c); } return InteractionResult.SUCCESS; }
    }
    static final class Bouquet extends Noted {
        Bouquet(Properties p) { super(p); }
        @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity e, EquipmentSlot slot) { if (l.getGameTime() % 40 != 0) return; look(s, s.getOrDefault(VARIANT, 0)); Long w = s.get(WILTS); if (w != null && l.getServer().overworld().getGameTime() > w) s.setCount(0); }
        @Override public InteractionResult interactLivingEntity(ItemStack s, Player p, LivingEntity t, InteractionHand h) {
            if (!(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS; if (t instanceof ServerPlayer o) { Rewards.deliver(o, s.copyWithCount(1)); s.shrink(1); Fx.burst(sp.level(), "petals", Mag.mid(o), 0xFFF08BB4, 1); return InteractionResult.SUCCESS_SERVER; }
            if (Npcs.idOf(t) != null || t instanceof net.minecraft.world.entity.npc.villager.AbstractVillager) { s.shrink(1); Fx.burst(sp.level(), "petals", Mag.mid(t), 0xFFF08BB4, 1); Mag.say(sp, "bouquet_given", t.getDisplayName()); return InteractionResult.SUCCESS_SERVER; } return InteractionResult.PASS;
        }
    }

    public static void init() {
        MagicEffects.init(); MagicEntities.init(); MagicBlocks.init(); CloakItem.init(); Relics.init(); Bench.init();
        for (Item i : List.of(CORE_UNICORN, CORE_DRAGON, CORE_PHOENIX)) Creative.add(Creative.Section.WANDS, i);
        for (Item i : List.of(TWIGS, KIT, QUAFFLE, SNITCH)) Creative.add(Creative.Section.BROOMS, i);
        for (Item i : List.of(SCARF, ROBE, DRESS_ROBE, COAT)) Creative.add(Creative.Section.CLOTHES, i);
        Creative.add(Creative.Section.RELICS, CLOAK);
        for (Item i : List.of(MAP, REMEMBRALL, DELUMINATOR, LETTER, HOWLER, EARS, DUNGBOMB, DECOY, FROG, CARD, BUTTERBEER, PUMPKIN_JUICE, BEANS, TART, PIE, ROAST, TRIFLE, PORRIDGE, PASTY, BOUQUET)) Creative.add(Creative.Section.STORY, i);
        for (var s : dev.saga.magic.spell.SagaSpells.ours()) Creative.add(Creative.Section.SCROLLS, () -> com.magicwizard.item.SpellScrollItem.create(s));
        SagaPotions.items().forEach(i -> Creative.add(Creative.Section.POTIONS, i));
    }
}
