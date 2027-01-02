package dev.saga.core.api;

import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;

/** Ids, logging, the Hogwarts dimension and advancements. */
public final class Saga {
    private Saga() {}
    public static final String MOD_ID = "hogwarts_saga";
    public static final Logger LOG = LoggerFactory.getLogger("Hogwarts Saga");
    public static final ResourceKey<Level> HOGWARTS = ResourceKey.create(Registries.DIMENSION, id("hogwarts"));

    public static Identifier id(String path) { return Identifier.fromNamespaceAndPath(MOD_ID, path); }

    /** Null only if another datapack removed the dimension. */
    public static ServerLevel hogwarts(MinecraftServer server) { return server.getLevel(HOGWARTS); }
    public static boolean inHogwarts(ServerPlayer p) { return p.level().dimension() == HOGWARTS; }

    /** The party: everyone in Hogwarts who is not a spectator. Story beats, bosses and shared rewards use this list. */
    public static List<ServerPlayer> party(MinecraftServer server) {
        return server.getPlayerList().getPlayers().stream().filter(p -> inHogwarts(p) && !p.isSpectator()).toList();
    }

    /** Completes one criterion of hogwarts_saga:&lt;advancement&gt;. Returns true if this call changed something. */
    public static boolean advance(ServerPlayer p, String advancement, String criterion) {
        AdvancementHolder a = p.level().getServer().getAdvancements().get(id(advancement));
        if (a == null) { LOG.error("Unknown advancement {}", advancement); return false; }
        if (!a.value().criteria().containsKey(criterion)) { LOG.error("Advancement {} has no criterion {}", advancement, criterion); return false; }
        return p.getAdvancements().award(a, criterion);
    }
    /** Same with the default criterion name "done". */
    public static boolean advance(ServerPlayer p, String advancement) { return advance(p, advancement, "done"); }
    public static boolean has(ServerPlayer p, String advancement) {
        AdvancementHolder a = p.level().getServer().getAdvancements().get(id(advancement));
        return a != null && p.getAdvancements().getOrStartProgress(a).isDone();
    }
}
