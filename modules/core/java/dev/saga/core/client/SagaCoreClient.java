package dev.saga.core.client;

import dev.saga.core.Net;
import dev.saga.core.api.SagaModules;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.SagaKeys;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.nbt.CompoundTag;

/** Client entrypoint. */
public final class SagaCoreClient {
    private SagaCoreClient() {}
    public static void initClient() {
        SagaKeys.init();
        ClientPlayNetworking.registerGlobalReceiver(Net.State.TYPE, (m, c) -> ClientSaga.accept(ClientSync.unpack(m.tag())));
        ClientPlayNetworking.registerGlobalReceiver(Net.OpenLetter.TYPE, (m, c) -> c.client().gui.setScreen(new LetterScreen(m.signed(), m.inside())));
        ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> mc.execute(() -> { ClientSaga.setCinematic(false); ClientSaga.accept(ClientSync.unpack(new CompoundTag())); }));   // nothing of the last world stays
        SagaModules.initClientAll();
        PlainGuide.initIfAlone();
    }
    /** See Net.Act. */
    static void act(String what) { if (ClientPlayNetworking.canSend(Net.Act.TYPE)) ClientPlayNetworking.send(new Net.Act(what)); }
}
