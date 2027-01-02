package dev.saga.story;

import com.mojang.serialization.Codec;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;

/** Medals are pinned to the left side of the chest and need no slot. Everybody sees them. */
public final class Medals {
    private Medals() {}
    /** "order_medal", "duelling_medal", both with a comma between, or nothing. */
    public static final AttachmentType<String> WORN = AttachmentRegistry.create(Saga.id("medals"), b -> b.persistent(Codec.STRING).copyOnDeath().syncWith(ByteBufCodecs.STRING_UTF8, AttachmentSyncPredicate.all()));
    static void init() {}
    private static String id(Item i) { return BuiltInRegistries.ITEM.getKey(i).getPath(); }
    private static boolean carries(Player p, String id) { var v = p.getInventory(); for (int i = 0; i < v.getContainerSize(); i++) if (id(v.getItem(i).getItem()).equals(id)) return true; return false; }
    /** Takes off what is no longer in the pockets. */
    private static String real(Player p, String worn) { StringBuilder s = new StringBuilder(); for (String m : worn.split(",")) if (!m.isEmpty() && carries(p, m)) s.append(s.isEmpty() ? "" : ",").append(m); return s.toString(); }

    public static final class Medal extends Keepsake {
        public Medal(Properties p) { super(p); }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            if (p instanceof ServerPlayer sp) {
                String me = id(this), now = sp.getAttachedOrElse(WORN, ""); boolean on = java.util.List.of(now.split(",")).contains(me); StringBuilder s = new StringBuilder(); for (String m : now.split(",")) if (!m.isEmpty() && !m.equals(me)) s.append(s.isEmpty() ? "" : ",").append(m);
                if (!on) s.append(s.isEmpty() ? "" : ",").append(me); sp.setAttached(WORN, s.toString()); sp.getCooldowns().addCooldown(sp.getItemInHand(h), 10);
                l.playSound(null, sp.getX(), sp.getY() + 1.2, sp.getZ(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.medal")), net.minecraft.sounds.SoundSource.PLAYERS, .9f, 1); dev.saga.core.api.Dialogue.toast(sp, getName(sp.getItemInHand(h)), Component.translatable("story.hogwarts_saga.medal." + (on ? "off" : "on")), "hogwarts_saga:" + me);
            }
            return InteractionResult.SUCCESS;
        }
    }
    /** Every second, for every player: a medal that was given away is taken off. */
    static void tick(ServerPlayer p) { String now = p.getAttachedOrElse(WORN, ""); if (now.isEmpty()) return; String want = real(p, now); if (!want.equals(now)) p.setAttached(WORN, want); }
}
