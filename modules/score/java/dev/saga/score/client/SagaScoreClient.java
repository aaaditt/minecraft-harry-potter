package dev.saga.score.client;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;

public final class SagaScoreClient {
    private SagaScoreClient() {}
    public static void initClient() {
        ClientTickEvents.END_CLIENT_TICK.register(mc -> { Orchestra.tick(mc); Ears.tick(mc); Pages.tick(mc); });
        ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> mc.execute(() -> { Orchestra.leave(); Ears.reset(); Pages.reset(); }));
    }
}
