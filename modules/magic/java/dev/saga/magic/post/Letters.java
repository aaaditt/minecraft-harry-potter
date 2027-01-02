package dev.saga.magic.post;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.MagicItems;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

import java.util.List;
import java.util.function.Consumer;

/** Paper, and paper that shouts. */
public final class Letters {
    private Letters() {}
    public static final int LENGTH = 400;
    static String clean(String s, int n) { s = net.minecraft.util.StringUtil.filterText(s, true).strip(); return s.substring(0, Math.min(n, s.length())); }
    static CompoundTag info(ItemStack s) { return s.getOrDefault(MagicItems.INFO, new CompoundTag()).copy(); }

    public static final class LetterItem extends MagicItems.Noted {
        final boolean howler;
        public LetterItem(Properties p, boolean howler) { super(p); this.howler = howler; }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            if (!(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS; ItemStack s = p.getItemInHand(h); CompoundTag t = info(s); boolean sealed = t.getBooleanOr("sealed", false);
            if (sealed && howler) { shout(sp, t); s.shrink(1); return InteractionResult.SUCCESS_SERVER; }
            CompoundTag out = t.copy(); out.putBoolean("howler", howler); out.putInt("hand", h.ordinal()); Net.send(sp, "letter", out); return InteractionResult.SUCCESS_SERVER;
        }
        @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { CompoundTag t = info(s); if (!t.getStringOr("from", "").isEmpty()) out.accept(Component.translatable("magic.hogwarts_saga.letter_from", t.getStringOr("from", "")).withStyle(net.minecraft.ChatFormatting.GRAY)); else super.appendHoverText(s, c, d, out, f); }
    }
    /** Everybody within 40 blocks hears it, in capitals. Then it burns. */
    static void shout(ServerPlayer p, CompoundTag t) {
        ServerLevel l = p.level(); String text = t.getStringOr("text", "").toUpperCase(java.util.Locale.ROOT); if (text.isEmpty()) text = "..."; List<ServerPlayer> to = l.players().stream().filter(x -> x.distanceTo(p) < 40).toList(); Dialogue.card(to, Component.translatable("magic.hogwarts_saga.howler_from", t.getStringOr("from", "?")), Component.literal(text.length() > 60 ? text.substring(0, 60) + "..." : text));
        Dialogue.subtitle(to, new Dialogue.Line(Component.literal(t.getStringOr("from", "?")), Component.literal(text), "stern"), 100 + text.length()); Mag.sound(l, "magic.howler", p.position(), 1.4f, 1); dev.saga.magic.item.Lively.howler(p, Math.min(260, 70 + text.length()));
    }
    static void init() {
        Net.on("write", (p, t) -> { InteractionHand h = t.getIntOr("hand", 0) == 0 ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND; ItemStack s = p.getItemInHand(h); if (!(s.getItem() instanceof LetterItem)) return; CompoundTag i = info(s); if (i.getBooleanOr("sealed", false)) return; i.putString("text", clean(t.getStringOr("text", ""), LENGTH)); i.putString("from", p.getGameProfile().name()); s.set(MagicItems.INFO, i); });
    }
}
