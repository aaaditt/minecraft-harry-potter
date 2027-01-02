package dev.saga.core;

import dev.saga.core.api.Creative;
import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemUseAnimation;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

import java.util.function.Consumer;
import java.util.function.Function;

public final class CoreItems {
    private CoreItems() {}
    public static final Item LETTER = item("acceptance_letter", LetterItem::new), PORTKEY = item("portkey", PortkeyItem::new);

    private static Item item(String name, Function<Item.Properties, Item> make) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Saga.id(name));
        return Registry.register(BuiltInRegistries.ITEM, key, make.apply(new Item.Properties().setId(key).stacksTo(1).rarity(Rarity.UNCOMMON)));
    }
    static void init() { Creative.add(Creative.Section.STORY, LETTER); Creative.add(Creative.Section.STORY, PORTKEY); }

    private abstract static class Told extends Item {
        Told(Properties p) { super(p); }
        @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { out.accept(Component.translatable(getDescriptionId() + ".tip").withStyle(net.minecraft.ChatFormatting.GRAY)); }
    }
    private static final class LetterItem extends Told {
        LetterItem(Properties p) { super(p); }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            if (p instanceof ServerPlayer sp) { l.playSound(null, p.blockPosition(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.letter")), SoundSource.PLAYERS, 0.9f, 1); Enrol.open(sp); }
            return InteractionResult.SUCCESS;
        }
    }
    /** An old boot. Hold use for two seconds: to Hogwarts, or back to the exact place you came from. */
    private static final class PortkeyItem extends Told {
        PortkeyItem(Properties p) { super(p); }
        @Override public int getUseDuration(ItemStack s, LivingEntity e) { return 40; }
        @Override public ItemUseAnimation getUseAnimation(ItemStack s) { return ItemUseAnimation.BOW; }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            p.startUsingItem(h);
            if (!l.isClientSide()) l.playSound(null, p.blockPosition(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.portkey")), SoundSource.PLAYERS, 0.9f, 1);
            return InteractionResult.CONSUME;
        }
        @Override public ItemStack finishUsingItem(ItemStack s, Level l, LivingEntity e) { if (e instanceof ServerPlayer p) TravelImpl.toggle(p); return s; }
    }
}
