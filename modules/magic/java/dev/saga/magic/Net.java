package dev.saga.magic;

import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.networking.v1.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;
import java.util.function.BiConsumer;

/** Two small packets, each with an operation name and a tag. Everything a client sends is checked again by the handler. */
public final class Net {
    private Net() {}
    public record ToServer(String op, CompoundTag tag) implements CustomPacketPayload {
        public static final Type<ToServer> TYPE = new Type<>(Saga.id("magic_c2s"));
        static final StreamCodec<RegistryFriendlyByteBuf, ToServer> CODEC = StreamCodec.of((b, v) -> { b.writeUtf(v.op, 24); b.writeNbt(v.tag); }, b -> new ToServer(b.readUtf(24), read(b)));
        @Override public Type<ToServer> type() { return TYPE; }
    }
    public record ToClient(String op, CompoundTag tag) implements CustomPacketPayload {
        public static final Type<ToClient> TYPE = new Type<>(Saga.id("magic_s2c"));
        static final StreamCodec<RegistryFriendlyByteBuf, ToClient> CODEC = StreamCodec.of((b, v) -> { b.writeUtf(v.op, 24); b.writeNbt(v.tag); }, b -> new ToClient(b.readUtf(24), read(b)));
        @Override public Type<ToClient> type() { return TYPE; }
    }
    private static CompoundTag read(FriendlyByteBuf b) { CompoundTag t = b.readNbt(); return t == null ? new CompoundTag() : t; }

    private static final Map<String, BiConsumer<ServerPlayer, CompoundTag>> SERVER = new HashMap<>();
    /** Server side handler for an operation; runs on the server thread. */
    public static void on(String op, BiConsumer<ServerPlayer, CompoundTag> h) { if (SERVER.put(op, h) != null) throw new IllegalStateException("handler twice: " + op); }
    public static void send(ServerPlayer p, String op, CompoundTag tag) { if (ServerPlayNetworking.canSend(p, ToClient.TYPE)) ServerPlayNetworking.send(p, new ToClient(op, tag)); }
    public static void send(ServerPlayer p, String op) { send(p, op, new CompoundTag()); }
    static void init() {
        PayloadTypeRegistry.serverboundPlay().register(ToServer.TYPE, ToServer.CODEC);
        PayloadTypeRegistry.clientboundPlay().register(ToClient.TYPE, ToClient.CODEC);
        ServerPlayNetworking.registerGlobalReceiver(ToServer.TYPE, (m, ctx) -> { var h = SERVER.get(m.op()); if (h != null && ctx.player().isAlive()) h.accept(ctx.player(), m.tag()); });
    }
}
