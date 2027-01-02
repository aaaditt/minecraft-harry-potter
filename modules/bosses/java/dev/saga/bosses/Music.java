package dev.saga.bosses;

import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/** Tells clients which piece to play; an empty name lets it fade. */
public record Music(String track, int fade) implements CustomPacketPayload {
    public static final Type<Music> TYPE = new Type<>(Saga.id("bosses/music"));
    public static final StreamCodec<FriendlyByteBuf, Music> CODEC = StreamCodec.composite(ByteBufCodecs.STRING_UTF8, Music::track, ByteBufCodecs.VAR_INT, Music::fade, Music::new);
    @Override public Type<Music> type() { return TYPE; }
    static void init() { PayloadTypeRegistry.clientboundPlay().register(TYPE, CODEC); }
    public static void play(List<ServerPlayer> to, String track) { send(to, new Music(track, 30)); }
    public static void stop(List<ServerPlayer> to) { send(to, new Music("", 50)); }
    private static void send(List<ServerPlayer> to, Music m) { for (ServerPlayer p : to) if (ServerPlayNetworking.canSend(p, TYPE)) ServerPlayNetworking.send(p, m); }
}
