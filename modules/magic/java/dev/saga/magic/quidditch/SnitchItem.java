package dev.saga.magic.quidditch;

import dev.saga.magic.Mag;
import dev.saga.magic.item.MagicItems;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

import java.util.function.Consumer;

/** The trophy of the first win. It remembers how fast its owner caught a Snitch. */
public final class SnitchItem extends MagicItems.Noted {
    public SnitchItem(Properties p) { super(p); }
    @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity e, EquipmentSlot slot) { if (e instanceof ServerPlayer p && p.tickCount % 40 == 0) { int best = Mag.data(p).getIntOr("snitch_best", 0); if (best > 0 && s.getOrDefault(MagicItems.VARIANT, 0) != best) s.set(MagicItems.VARIANT, best); } }
    @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { super.appendHoverText(s, c, d, out, f); Integer n = s.get(MagicItems.VARIANT); out.accept((n == null ? Component.translatable("magic.hogwarts_saga.snitch_never") : Component.translatable("magic.hogwarts_saga.snitch_best", n)).withStyle(net.minecraft.ChatFormatting.GOLD)); }
    @Override public InteractionResult use(Level l, Player p, InteractionHand h) { if (p instanceof ServerPlayer sp) Mag.sound(sp.level(), "mastery.wings", p.position(), 0.6f, 1.4f); return InteractionResult.SUCCESS; }
}
