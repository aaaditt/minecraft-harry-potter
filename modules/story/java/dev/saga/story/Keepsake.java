package dev.saga.story;

import dev.saga.story.server.Pockets;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

import java.util.function.*;

/** A thing the story leaves you, with a line under its name. What the ones with a use do is in {@link Pockets}. */
public class Keepsake extends Item {
    public Keepsake(Properties p) { super(p); }
    @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { out.accept(Component.translatable(getDescriptionId().replaceFirst("^item\\.", "tip.")).withStyle(ChatFormatting.GRAY)); }

    private abstract static class Used extends Keepsake {
        private final int wait; private final Consumer<ServerPlayer> use;
        Used(Properties p, int wait, Consumer<ServerPlayer> use) { super(p); this.wait = wait; this.use = use; }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) { if (p instanceof ServerPlayer sp) { p.getCooldowns().addCooldown(p.getItemInHand(h), wait); use.accept(sp); } return InteractionResult.SUCCESS; }
    }
    /** Shows where your friend is. Its cracks follow the story. */
    public static final class Mirror extends Used {
        public Mirror(Properties p) { super(p, 30, Pockets::mirror); }
        @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity e, EquipmentSlot slot) { if (l.getGameTime() % 40 == 7 && e instanceof ServerPlayer p) Pockets.cracks(s, p); }
    }
    public static final class Egg extends Used { public Egg(Properties p) { super(p, 100, Pockets::egg); } }
    public static final class Coin extends Used { public Coin(Properties p) { super(p, 200, Pockets::coin); } }
    public static final class Snitch extends Used { public Snitch(Properties p) { super(p, 60, Pockets::snitch); } }
    public static final class Turner extends Used { public Turner(Properties p) { super(p, 60, Pockets::turner); } }
    /** Hold it for a second and a half. */
    public static final class Stone extends Keepsake {
        public Stone(Properties p) { super(p); }
        @Override public int getUseDuration(ItemStack s, LivingEntity e) { return 30; }
        @Override public ItemUseAnimation getUseAnimation(ItemStack s) { return ItemUseAnimation.BOW; }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) { p.startUsingItem(h); return InteractionResult.CONSUME; }
        @Override public ItemStack finishUsingItem(ItemStack s, Level l, LivingEntity e) { if (e instanceof ServerPlayer p) Pockets.stone(p); return s; }
    }
}
