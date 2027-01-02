package dev.saga.magic.post;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.*;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.*;
import net.minecraft.world.item.ItemStack;

import java.util.*;

/** Owl post: letters and up to nine stacks to anybody who has played here. Core's PostBox keeps what waits; this is the counter. */
public final class Post {
    private Post() {}
    private static final int MAX = 9, WAITING = 54; private static final Map<UUID, BlockPos> OPEN = new HashMap<>();

    /** Everybody the server has seen in Hogwarts, by id. */
    private static CompoundTag people(MinecraftServer s) { return Mag.sub(Mag.world(s), "people"); }
    public static void open(ServerPlayer p, BlockPos at) {
        OPEN.put(p.getUUID(), at); MinecraftServer s = p.level().getServer(); CompoundTag t = new CompoundTag(); ListTag who = new ListTag(); CompoundTag all = people(s); for (String id : all.keySet()) if (!id.equals(p.getStringUUID()) || p.hasInfiniteMaterials()) { CompoundTag c = new CompoundTag(); c.putString("id", id); c.putString("name", all.getStringOr(id, "?")); who.add(c); } t.put("people", who);
        ListTag wait = new ListTag(); var ops = p.registryAccess().createSerializationContext(NbtOps.INSTANCE); for (PostBox.Parcel x : PostBox.list(s, p.getUUID())) { if (wait.size() >= WAITING) break; CompoundTag c = new CompoundTag(); ItemStack.CODEC.encodeStart(ops, x.stack()).result().ifPresent(i -> c.put("item", i)); c.putString("from", x.from()); wait.add(c); } t.put("waiting", wait); Net.send(p, "post", t);
    }
    private static boolean near(ServerPlayer p) { BlockPos b = OPEN.get(p.getUUID()); return b != null && b.closerToCenterThan(p.position(), 8); }
    public static void init() {
        Letters.init();
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.JOIN.register((h, x, s) -> { people(s).putString(h.player.getStringUUID(), h.player.getGameProfile().name()); SagaState.get(s).setDirty(); });
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> OPEN.remove(h.player.getUUID()));
        // the counter of the post office in the village works like a box, also without one there
        UseBlockCallback.EVENT.register((pl, l, h, hit) -> { if (h != InteractionHand.MAIN_HAND || !(pl instanceof ServerPlayer p) || !Saga.inHogwarts(p) || !pl.getMainHandItem().isEmpty()) return InteractionResult.PASS; var m = Markers.path("hogsmeade.post"); if (m.isEmpty() || !m.get(0).closerThan(hit.getBlockPos(), 2.5) || hit.getBlockPos().getY() < m.get(0).getY() || l.getBlockState(hit.getBlockPos()).getBlock() instanceof net.minecraft.world.level.block.DoorBlock) return InteractionResult.PASS; open(p, hit.getBlockPos()); return InteractionResult.SUCCESS_SERVER; });
        Net.on("post_take", (p, t) -> { if (!near(p)) return; PostBox.Parcel x = PostBox.take(p.level().getServer(), p.getUUID(), t.getIntOr("index", -1)); if (x != null) Rewards.deliver(p, x.stack()); open(p, OPEN.get(p.getUUID())); });
        Net.on("post_send", (p, t) -> {
            if (!near(p)) return; MinecraftServer s = p.level().getServer(); String to = t.getStringOr("to", ""), text = Letters.clean(t.getStringOr("text", ""), Letters.LENGTH); if (!people(s).contains(to)) return; UUID u; try { u = UUID.fromString(to); } catch (IllegalArgumentException e) { return; }
            int[] slots = t.getIntArray("slots").orElse(new int[0]); if (slots.length > MAX || slots.length == 0 && text.isEmpty()) { Mag.say(p, "post_nothing"); return; } if (PostBox.list(s, u).size() + slots.length >= WAITING) { Mag.say(p, "post_full"); return; }
            String me = p.getGameProfile().name(); Set<Integer> seen = new HashSet<>(); List<ItemStack> go = new ArrayList<>(); for (int i : slots) { if (i < 0 || i >= 36 || !seen.add(i)) return; ItemStack x = p.getInventory().getItem(i); if (!x.isEmpty()) go.add(x); }
            if (!text.isEmpty()) {   // paper for the letter: a letter from the bags if there is one, else a plain note
                int k = -1; for (int i = 0; i < 36; i++) if (!seen.contains(i) && p.getInventory().getItem(i).is(MagicItems.LETTER) && !Letters.info(p.getInventory().getItem(i)).getBooleanOr("sealed", false)) k = i; ItemStack paper = k < 0 ? new ItemStack(MagicItems.LETTER) : p.getInventory().getItem(k).split(1); PostBox.add(s, u, seal(paper, text, me), true, me);
            }
            for (ItemStack x : go) { ItemStack y = x.copy(); x.setCount(0); if (y.getItem() instanceof Letters.LetterItem) y = seal(y, Letters.info(y).getStringOr("text", ""), me); PostBox.add(s, u, y, true, me); }
            Mag.sound(p.level(), "magic.owl", p.position(), 1, 0.8f); Fx.burst(p.level(), "feather_light", p.getEyePosition().add(0, 1, 0), 0xFFF3E3B3, 1.4f); Mag.say(p, "post_sent", people(s).getStringOr(to, "?")); SagaEvents.happened(p, "post.sent"); Saga.advance(p, "secrets/post");
            ServerPlayer o = s.getPlayerList().getPlayer(u); if (o != null) { Dialogue.toast(o, Component.translatable("magic.hogwarts_saga.post_came"), Component.literal(me), "hogwarts_saga:enchanted_letter"); Mag.sound(o.level(), "magic.owl", o.position(), 1, 0.8f); } open(p, OPEN.get(p.getUUID()));
        });
    }
    private static ItemStack seal(ItemStack s, String text, String from) { CompoundTag i = Letters.info(s); if (i.getBooleanOr("sealed", false)) return s; i.putString("text", text); i.putString("from", from); i.putBoolean("sealed", true); s.set(MagicItems.INFO, i); return s; }
}
