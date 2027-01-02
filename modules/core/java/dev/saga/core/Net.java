package dev.saga.core;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.core.api.Travel;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Core's payloads: hogwarts_saga:core/... */
public final class Net {
    private Net() {}
    public record State(CompoundTag tag) implements CustomPacketPayload {
        public static final Type<State> TYPE = new Type<>(Saga.id("core/state"));
        static final StreamCodec<RegistryFriendlyByteBuf, State> CODEC = StreamCodec.composite(ByteBufCodecs.COMPOUND_TAG, State::tag, State::new);
        @Override public Type<State> type() { return TYPE; }
    }
    public record OpenLetter(boolean signed, boolean inside) implements CustomPacketPayload {
        public static final Type<OpenLetter> TYPE = new Type<>(Saga.id("core/open_letter"));
        static final StreamCodec<RegistryFriendlyByteBuf, OpenLetter> CODEC = StreamCodec.composite(ByteBufCodecs.BOOL, OpenLetter::signed, ByteBufCodecs.BOOL, OpenLetter::inside, OpenLetter::new);
        @Override public Type<OpenLetter> type() { return TYPE; }
    }
    /** what: "letter" (the button on the letter), "leave", or an anchor id to travel to. The server decides whether it happens. */
    public record Act(String what) implements CustomPacketPayload {
        public static final Type<Act> TYPE = new Type<>(Saga.id("core/act"));
        static final StreamCodec<RegistryFriendlyByteBuf, Act> CODEC = StreamCodec.composite(ByteBufCodecs.stringUtf8(40), Act::what, Act::new);
        @Override public Type<Act> type() { return TYPE; }
    }

    static void init() {
        PayloadTypeRegistry.clientboundPlay().register(State.TYPE, State.CODEC);
        PayloadTypeRegistry.clientboundPlay().register(OpenLetter.TYPE, OpenLetter.CODEC);
        PayloadTypeRegistry.serverboundPlay().register(Act.TYPE, Act.CODEC);
        ServerPlayNetworking.registerGlobalReceiver(Act.TYPE, (a, c) -> {
            var p = c.player(); int now = p.level().getServer().getTickCount();
            if (!p.isAlive() || p.isSpectator() || now - PlayerData.lastAct(p) < 5) return;
            PlayerData.lastAct(p, now);
            if (a.what.equals("letter")) Enrol.answer(p);
            else if (a.what.equals("leave")) Travel.leave(p);
            else { Anchors to = Anchors.byId(a.what); if (to != null) Travel.to(p, to); }
        });
    }
}
