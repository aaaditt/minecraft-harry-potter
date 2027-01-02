package dev.saga.core;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.saga.core.api.PostBox;
import dev.saga.core.api.Rewards;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaTick;
import dev.saga.core.compat.WheelGuard;
import net.minecraft.core.UUIDUtil;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Storage behind {@link PostBox} and the safe delivery of rewards. */
final class PostData extends SavedData implements PostBox.Provider {
    private static final Codec<PostBox.Parcel> PARCEL = RecordCodecBuilder.create(i -> i.group(ItemStack.CODEC.fieldOf("stack").forGetter(PostBox.Parcel::stack),
            Codec.BOOL.optionalFieldOf("mail", false).forGetter(PostBox.Parcel::mail), Codec.STRING.optionalFieldOf("from", "").forGetter(PostBox.Parcel::from)).apply(i, PostBox.Parcel::new));
    private static final Codec<PostData> CODEC = Codec.unboundedMap(UUIDUtil.STRING_CODEC, PARCEL.listOf()).xmap(PostData::new, d -> Map.copyOf(d.boxes));
    private static final SavedDataType<PostData> TYPE = new SavedDataType<>(Saga.id("post"), () -> new PostData(Map.of()), CODEC, DataFixTypes.SAVED_DATA_COMMAND_STORAGE);
    private final Map<UUID, List<PostBox.Parcel>> boxes = new HashMap<>();
    private PostData(Map<UUID, List<PostBox.Parcel>> m) { m.forEach((k, v) -> boxes.put(k, new ArrayList<>(v))); }
    private static PostData of(MinecraftServer s) { return s.getDataStorage().computeIfAbsent(TYPE); }

    static void init() {
        PostBox.provide(new PostBox.Provider() {
            public void add(MinecraftServer s, UUID p, PostBox.Parcel x) { of(s).add(s, p, x); }
            public List<PostBox.Parcel> list(MinecraftServer s, UUID p) { return of(s).list(s, p); }
            public PostBox.Parcel take(MinecraftServer s, UUID p, int i) { return of(s).take(s, p, i); }
        });
        Rewards.provide(PostData::deliver);
        // Until magic registers its own, plain items can be given by id.
        Rewards.registerPrefix("item", new Rewards.PrefixGiver() {
            public void give(ServerPlayer p, String rest, int n) {
                var item = item(rest); if (item == null) { Saga.LOG.error("Unknown item in a reward: {}", rest); return; }
                for (int max = new ItemStack(item).getMaxStackSize(); n > 0; n -= max) deliver(p, new ItemStack(item, Math.min(n, max)));
            }
            public boolean knows(String rest) { return item(rest) != null; }
            private net.minecraft.world.item.Item item(String id) { var k = net.minecraft.resources.Identifier.tryParse(id); return k == null ? null : net.minecraft.core.registries.BuiltInRegistries.ITEM.getOptional(k).orElse(null); }
        });
        SagaTick.every("core", "waiting rewards", 100, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) handOver(p); });
    }
    /** Puts the stack into the inventory; what does not fit waits in the post box. Never drops, never replaces. */
    static void deliver(ServerPlayer p, ItemStack given) {
        WheelGuard.close(p);                                            // HPWW's open wheel would overwrite the hotbar
        ItemStack stack = given.copy();
        put(p, stack);
        if (stack.isEmpty()) return;
        PostBox.add(p.level().getServer(), p.getUUID(), stack, false, "");
        p.sendSystemMessage(Component.translatable("hogwarts_saga.core.reward.waits", stack.getHoverName()));
    }
    private static void put(ServerPlayer p, ItemStack stack) {
        var inv = p.getInventory();
        for (int before = -1; !stack.isEmpty() && stack.getCount() != before; ) {
            before = stack.getCount();
            // Inventory.add in creative swallows what does not fit, so look for room first
            if (inv.getSlotWithRemainingSpace(stack) < 0 && inv.getFreeSlot() < 0) return;
            inv.add(stack);
        }
    }
    private static void handOver(ServerPlayer p) {
        PostData d = of(p.level().getServer()); List<PostBox.Parcel> box = d.boxes.get(p.getUUID());
        if (box == null || !p.isAlive() || WheelGuard.open(p)) return;
        boolean moved = false;
        for (int i = 0; i < box.size(); i++) {
            if (box.get(i).mail()) continue;
            ItemStack s = box.get(i).stack().copy(); int had = s.getCount();
            put(p, s);
            if (s.getCount() == had) continue;
            moved = true;
            if (s.isEmpty()) box.remove(i--); else box.set(i, new PostBox.Parcel(s, false, ""));
        }
        if (box.isEmpty()) d.boxes.remove(p.getUUID());
        if (moved) { d.setDirty(); p.sendSystemMessage(Component.translatable("hogwarts_saga.core.reward.arrived")); }
    }

    @Override public void add(MinecraftServer s, UUID p, PostBox.Parcel x) { boxes.computeIfAbsent(p, k -> new ArrayList<>()).add(x); setDirty(); }
    @Override public List<PostBox.Parcel> list(MinecraftServer s, UUID p) { return boxes.getOrDefault(p, List.of()).stream().map(x -> new PostBox.Parcel(x.stack().copy(), x.mail(), x.from())).toList(); }
    @Override public PostBox.Parcel take(MinecraftServer s, UUID p, int i) {
        List<PostBox.Parcel> b = boxes.get(p); if (b == null || i < 0 || i >= b.size()) return null;
        PostBox.Parcel x = b.remove(i); if (b.isEmpty()) boxes.remove(p); setDirty(); return x;
    }
}
