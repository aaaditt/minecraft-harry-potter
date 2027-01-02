package dev.saga.core;

import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.world.MapPlacer;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

/** Reading and signing the acceptance letter. */
final class Enrol {
    private Enrol() {}
    static void open(ServerPlayer p) {
        boolean signed = PlayerData.of(p).flag("letter_signed");
        if (ServerPlayNetworking.canSend(p, Net.OpenLetter.TYPE)) ServerPlayNetworking.send(p, new Net.OpenLetter(signed, Saga.inHogwarts(p)));
        else p.sendSystemMessage(Component.translatable("hogwarts_saga.core.letter.body", p.getName()));
    }
    /** The button under the letter. The client only says that it was pressed. */
    static void answer(ServerPlayer p) {
        if (!holdsLetter(p)) return;
        PlayerData d = PlayerData.of(p); MinecraftServer s = p.level().getServer();
        if (d.flag("letter_signed")) { TravelImpl.toggle(p); return; }
        sign(p);
        // story moves on by itself when it hears "letter.signed"; without story core does
        SagaState st = SagaState.get(p);
        if (st.stage() == Stage.C1_LETTER) st.setStage(Stage.C1_WAND);
        if (!Saga.inHogwarts(p) && !TravelImpl.travelling(p)) TravelImpl.enter(p);
    }
    static void sign(ServerPlayer p) {
        PlayerData d = PlayerData.of(p);
        if (d.flag("letter_signed")) return;
        d.setFlag("letter_signed", true);
        MapPlacer.start(p.level().getServer());
        SagaEvents.happened(p, "letter.signed");
    }
    private static boolean holdsLetter(ServerPlayer p) { return p.getMainHandItem().is(CoreItems.LETTER) || p.getOffhandItem().is(CoreItems.LETTER); }
}
