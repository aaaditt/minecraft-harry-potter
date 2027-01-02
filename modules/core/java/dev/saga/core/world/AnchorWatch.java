package dev.saga.core.world;

import dev.saga.core.PlayerData;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaTick;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Notices who walks into which place, unlocks it for travel, and keeps hunger away at school. */
final class AnchorWatch {
    private AnchorWatch() {}
    private static final Map<UUID, Set<Anchors>> INSIDE = new HashMap<>();
    static void init() {
        SagaTick.every("core", "places", 10, AnchorWatch::tick);
        ServerPlayerEvents.LEAVE.register(p -> INSIDE.remove(p.getUUID()));
    }
    private static void tick(MinecraftServer s) {
        for (ServerPlayer p : Saga.party(s)) {
            if (p.getFoodData().getFoodLevel() < 6) p.getFoodData().setFoodLevel(6);
            Set<Anchors> in = EnumSet.noneOf(Anchors.class), was = INSIDE.getOrDefault(p.getUUID(), Set.of());
            for (Anchors a : Anchors.values()) if (a.contains(p.position())) in.add(a);
            INSIDE.put(p.getUUID(), in);
            for (Anchors a : in) if (!was.contains(a)) {
                PlayerData d = PlayerData.of(p); boolean first = !d.unlocked().contains(a);
                if (first) { d.unlock(a); explore(p, d.unlocked().size()); }
                SagaEvents.ANCHOR_REACHED.invoker().on(p, a, first);
            }
        }
    }
    static void explore(ServerPlayer p, int n) {
        if (n >= 5) award(p, "explore/root");
        if (n >= 15) award(p, "explore/fifteen");
        if (n >= Anchors.values().length) award(p, "explore/all");
    }
    static void award(ServerPlayer p, String id) { if (p.level().getServer().getAdvancements().get(Saga.id(id)) != null) Saga.advance(p, id); }
}
