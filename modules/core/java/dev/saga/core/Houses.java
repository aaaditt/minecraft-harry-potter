package dev.saga.core;

import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.server.level.ServerPlayer;

/** The advancements core answers for: story/root, houses/root and the two point marks. */
final class Houses {
    private Houses() {}
    static void init() {
        ServerPlayerEvents.JOIN.register(p -> { award(p, "story/root"); check(p); });
        SagaEvents.HOUSE_CHOSEN.register(SagaEvents.REWARD, (p, house) -> check(p));
        SagaEvents.POINTS_CHANGED.register(SagaEvents.REWARD, (server, house, before, after, why) -> { for (ServerPlayer p : server.getPlayerList().getPlayers()) if (PlayerData.of(p).house() == house) check(p); });
    }
    private static void check(ServerPlayer p) {
        SagaState.House h = PlayerData.of(p).house(); if (h == null) return;
        int n = SagaState.get(p).points(h);
        award(p, "houses/root"); if (n >= 100) award(p, "houses/first_100"); if (n >= 300) award(p, "houses/first_300");
    }
    private static void award(ServerPlayer p, String id) { if (p.level().getServer().getAdvancements().get(Saga.id(id)) != null) Saga.advance(p, id); }
}
