package dev.saga.magic.item;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;

import java.util.*;

/** Hold use: nobody sees you, bosses excepted. Thirty seconds of it, coming back at half that speed. */
public final class CloakItem extends MagicItems.Noted {
    public static final int FULL = 600;
    /** Known to every client that sees the player, so that body, clothes and held things vanish together. */
    @SuppressWarnings("UnstableApiUsage") public static final AttachmentType<Boolean> HIDDEN = AttachmentRegistry.create(Saga.id("cloaked"), b -> b.syncWith(ByteBufCodecs.BOOL, AttachmentSyncPredicate.all()));
    private static final Map<UUID, Float> LEFT = new HashMap<>();
    public CloakItem(Properties p) { super(p); }
    public static boolean hidden(Player p) { return Boolean.TRUE.equals(p.getAttached(HIDDEN)); }
    @Override public int getUseDuration(ItemStack s, LivingEntity e) { return 72000; }
    @Override public ItemUseAnimation getUseAnimation(ItemStack s) { return ItemUseAnimation.BLOCK; }
    @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
        if (p instanceof ServerPlayer sp) { if (Bosses.fightOf(sp) != null) { Mag.say(sp, "cloak_boss"); return InteractionResult.FAIL; } if (LEFT.getOrDefault(p.getUUID(), (float) FULL) < 40) { Mag.say(sp, "cloak_empty"); return InteractionResult.FAIL; } }
        p.startUsingItem(h); return InteractionResult.CONSUME;
    }
    static void init() {
        SagaTick.every("magic", "cloak", 1, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) tick(p); });
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { LEFT.remove(h.player.getUUID()); show(h.player); });
    }
    private static void show(ServerPlayer p) { if (!hidden(p)) return; p.removeAttached(HIDDEN); p.setInvisible(p.hasEffect(net.minecraft.world.effect.MobEffects.INVISIBILITY)); Fx.burst(p.level(), "glass_ripple", Mag.mid(p), 0xFFC8D2F0, 1); }
    private static void tick(ServerPlayer p) {
        boolean on = p.isUsingItem() && p.getUseItem().getItem() instanceof CloakItem && Bosses.fightOf(p) == null; float left = LEFT.getOrDefault(p.getUUID(), (float) FULL); if (!on && left >= FULL && !hidden(p)) return;
        left = Math.clamp(left + (on ? -1 : 0.5f), 0, FULL); LEFT.put(p.getUUID(), left); if (on && left <= 0) { p.releaseUsingItem(); Mag.say(p, "cloak_empty"); on = false; }
        if (on && !hidden(p)) { p.setAttached(HIDDEN, true); p.setInvisible(true); Fx.burst(p.level(), "glass_ripple", Mag.mid(p), 0xFFC8D2F0, 1); } else if (!on) show(p); if (on && !p.isInvisible()) p.setInvisible(true);
        if (p.tickCount % 10 == 0) { CompoundTag t = new CompoundTag(); t.putFloat("left", left / FULL); Net.send(p, "cloak", t); if (on) for (LivingEntity e : Mag.near(p.level(), p.position(), 32, e -> e instanceof Mob m && m.getTarget() == p && !Mag.boss(e))) ((Mob) e).setTarget(null); }
    }
}
