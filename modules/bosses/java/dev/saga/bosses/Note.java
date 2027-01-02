package dev.saga.bosses;

import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;

/** One short line of help during a fight, under the boss bar. The action bar belongs to Four Houses. live: a count that changes while something is held. */
public record Note(Component text, int ticks, boolean live) implements CustomPacketPayload {
    public static final Type<Note> TYPE = new Type<>(Saga.id("bosses/note"));
    public static final StreamCodec<RegistryFriendlyByteBuf, Note> CODEC = StreamCodec.composite(ComponentSerialization.STREAM_CODEC, Note::text, ByteBufCodecs.VAR_INT, Note::ticks, ByteBufCodecs.BOOL, Note::live, Note::new);
    @Override public Type<Note> type() { return TYPE; }
    static void init() { PayloadTypeRegistry.clientboundPlay().register(TYPE, CODEC); }
    public static void show(ServerPlayer p, Component text) { send(p, new Note(text, 110, false)); }
    public static void live(ServerPlayer p, Component text) { send(p, new Note(text, 16, true)); }
    private static void send(ServerPlayer p, Note n) { if (ServerPlayNetworking.canSend(p, TYPE)) ServerPlayNetworking.send(p, n); }
}
