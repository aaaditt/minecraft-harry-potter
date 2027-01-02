package dev.saga.magic.secret;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.MagicItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

import java.util.*;
import java.util.function.Consumer;

/** 24 famous wizards. No card comes twice before the album is full. The card itself can be given away; the album page stays. */
public final class Cards {
    private Cards() {}
    public static final int COUNT = 24;
    private static CompoundTag album(ServerPlayer p) { return Mag.sub(Mag.data(p), "cards"); }
    public static int have(ServerPlayer p) { return album(p).size(); }
    public static ItemStack card(int n) { ItemStack s = new ItemStack(MagicItems.CARD); s.set(MagicItems.VARIANT, n); MagicItems.look(s, n); return s; }
    public static void draw(ServerPlayer p) {
        List<Integer> free = new ArrayList<>(); for (int i = 0; i < COUNT; i++) if (!album(p).contains("" + i)) free.add(i); int n = free.isEmpty() ? p.getRandom().nextInt(COUNT) : free.get(p.getRandom().nextInt(free.size())); Rewards.deliver(p, card(n)); add(p, n);
    }
    static void add(ServerPlayer p, int n) {
        if (n < 0 || n >= COUNT || album(p).contains("" + n)) return; album(p).putBoolean("" + n, true); Mag.dirty(p); SagaEvents.happened(p, "card." + (n + 1));   // the album counts from 1
        Dialogue.toast(p, Component.translatable("magic.hogwarts_saga.card_new", have(p), COUNT), Component.translatable("card.hogwarts_saga." + n), "hogwarts_saga:frog_card"); if (have(p) >= COUNT) Saga.advance(p, "secrets/cards");
    }
    public static final class CardItem extends MagicItems.Noted {
        public CardItem(Properties p) { super(p); }
        @Override public Component getName(ItemStack s) { Integer n = s.get(MagicItems.VARIANT); return n == null ? super.getName(s) : Component.translatable("item.hogwarts_saga.frog_card.named", Component.translatable("card.hogwarts_saga." + n)); }
        @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { Integer n = s.get(MagicItems.VARIANT); if (n == null) { super.appendHoverText(s, c, d, out, f); return; } for (int i = 1; i <= 2; i++) out.accept(Component.translatable("card.hogwarts_saga." + n + "." + i).withStyle(net.minecraft.ChatFormatting.GRAY)); }
        /** Cards from a friend count too. */
        @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity e, EquipmentSlot slot) { if (e instanceof ServerPlayer p && p.tickCount % 40 == 0 && s.get(MagicItems.VARIANT) instanceof Integer n) { MagicItems.look(s, n); add(p, n); } }
        /** A blank card, from the creative tab, becomes a real one. */
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) { ItemStack s = p.getItemInHand(h); if (s.has(MagicItems.VARIANT)) return InteractionResult.PASS; if (p instanceof ServerPlayer sp) { s.shrink(1); draw(sp); } return InteractionResult.SUCCESS; }
    }
}
