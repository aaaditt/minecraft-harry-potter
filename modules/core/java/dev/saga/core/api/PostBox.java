package dev.saga.core.api;

import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.ItemStack;

import java.util.List;
import java.util.UUID;

/**
 * Things that wait for a player, saved with the world, also while the player is offline. Rewards that do not fit into the inventory come here by
 * themselves (Rewards.deliver) and core hands them over as soon as there is room. Mail (sent by a friend) waits until somebody takes it: magic's owl post box does.
 */
public final class PostBox {
    private PostBox() {}
    public record Parcel(ItemStack stack, boolean mail, String from) {}
    public interface Provider { void add(MinecraftServer s, UUID player, Parcel parcel); List<Parcel> list(MinecraftServer s, UUID player); Parcel take(MinecraftServer s, UUID player, int index); }
    private static Provider impl;
    public static void provide(Provider p) { impl = p; }
    /** from: the sender's name, or "" for rewards. */
    public static void add(MinecraftServer s, UUID player, ItemStack stack, boolean mail, String from) { if (!stack.isEmpty()) impl.add(s, player, new Parcel(stack.copy(), mail, from)); }
    /** A copy, oldest first. */
    public static List<Parcel> list(MinecraftServer s, UUID player) { return impl.list(s, player); }
    /** Removes and returns one entry of {@link #list}; null if it is no longer there. */
    public static Parcel take(MinecraftServer s, UUID player, int index) { return impl.take(s, player, index); }
}
