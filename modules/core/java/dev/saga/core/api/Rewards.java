package dev.saga.core.api;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;

/** Named rewards. magic registers items, spells, coins and brooms; anyone may give them. */
public final class Rewards {
    private Rewards() {}
    private static final Map<String, BiConsumer<ServerPlayer, Integer>> REG = new HashMap<>();
    public static void register(String id, BiConsumer<ServerPlayer, Integer> giver) { if (REG.put(id, giver) != null) throw new IllegalStateException("Reward registered twice: " + id); }
    public static boolean exists(String id) { return REG.containsKey(id); }
    /**
     * Ids: "item:&lt;ns:path&gt;", "spell:&lt;id&gt;", "bundle:&lt;name&gt;", "look:&lt;id&gt;" (cosmetic), "knuts", "points". "id*3" gives 3.
     * "points" for a player without a house are kept by the owner and paid at the sorting.
     * Items that do not fit wait in the owl post box; nothing is dropped or lost.
     */
    public static void give(ServerPlayer p, String id) {
        int n = 1, star = id.lastIndexOf('*');
        if (star > 0) { n = Integer.parseInt(id.substring(star + 1)); id = id.substring(0, star); }
        int colon = id.indexOf(':');
        var g = REG.get(id);
        if (g != null) { g.accept(p, n); return; }
        var prefix = colon < 0 ? null : PREFIX.get(id.substring(0, colon));
        if (prefix != null) prefix.give(p, id.substring(colon + 1), n); else Saga.LOG.error("Unknown reward {}", id);
    }
    public static void giveAll(ServerPlayer p, List<String> ids) { ids.forEach(i -> give(p, i)); }

    public interface PrefixGiver {
        void give(ServerPlayer p, String rest, int amount);
        /** False if this id does not exist; used by the check at server start. */
        default boolean knows(String rest) { return true; }
    }
    private static final Map<String, PrefixGiver> PREFIX = new HashMap<>();
    public static void registerPrefix(String prefix, PrefixGiver g) { PREFIX.put(prefix, g); }

    private static final java.util.regex.Pattern FORM = java.util.regex.Pattern.compile("((item|spell|bundle|look):[a-z0-9_:/]+|knuts|points)(\\*[1-9]\\d*)?");
    /** The reward strings that are malformed or that nobody can give. Core runs this over all stages at server start and logs the result. */
    public static List<String> problems(java.util.Collection<String> ids) {
        return ids.stream().filter(s -> {
            if (!FORM.matcher(s).matches()) return true;
            int star = s.lastIndexOf('*'); String id = star > 0 ? s.substring(0, star) : s; int colon = id.indexOf(':');
            if (REG.containsKey(id)) return false;
            var g = colon < 0 ? null : PREFIX.get(id.substring(0, colon));
            return g == null || !g.knows(id.substring(colon + 1));
        }).toList();
    }

    /** Safe delivery used by every module. Core puts the overflow in the player's post box. */
    public interface Delivery { void deliver(ServerPlayer p, ItemStack stack); }
    private static Delivery delivery = (p, s) -> { p.getInventory().placeItemBackInInventory(s, net.minecraft.util.Prediction.SERVER_ONLY); };
    public static void provide(Delivery d) { delivery = d; }
    public static void deliver(ServerPlayer p, ItemStack stack) { delivery.deliver(p, stack); }
}
