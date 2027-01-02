package dev.saga.vfx;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.minecraft.core.BlockPos;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.world.phys.Vec3;

/** Packets of the Fx API. All are small and fire-and-forget; only Scene is answered. */
public final class Net {
    private Net() {}
    private static final int NAME = 64;
    private static <T extends CustomPacketPayload> CustomPacketPayload.Type<T> type(String s) { return new CustomPacketPayload.Type<>(Saga.id("vfx/" + s)); }
    private static void pos(RegistryFriendlyByteBuf b, Vec3 v) { b.writeDouble(v.x); b.writeDouble(v.y); b.writeDouble(v.z); }
    private static Vec3 pos(RegistryFriendlyByteBuf b) { return new Vec3(b.readDouble(), b.readDouble(), b.readDouble()); }

    public record Burst(String effect, Vec3 at, int argb, float scale) implements CustomPacketPayload {
        public static final Type<Burst> TYPE = Net.type("burst");
        static final StreamCodec<RegistryFriendlyByteBuf, Burst> CODEC = StreamCodec.of((b, p) -> { b.writeUtf(p.effect, NAME); pos(b, p.at); b.writeInt(p.argb); b.writeFloat(p.scale); }, b -> new Burst(b.readUtf(NAME), pos(b), b.readInt(), b.readFloat()));
        public Type<Burst> type() { return TYPE; }
    }
    public record Trail(String spell, int entity, int rank, int argb) implements CustomPacketPayload {
        public static final Type<Trail> TYPE = Net.type("trail");
        static final StreamCodec<RegistryFriendlyByteBuf, Trail> CODEC = StreamCodec.of((b, p) -> { b.writeUtf(p.spell, NAME); b.writeVarInt(p.entity); b.writeByte(p.rank); b.writeInt(p.argb); }, b -> new Trail(b.readUtf(NAME), b.readVarInt(), b.readByte(), b.readInt()));
        public Type<Trail> type() { return TYPE; }
    }
    public record Beam(String effect, Vec3 from, Vec3 to, int argb, int ticks) implements CustomPacketPayload {
        public static final Type<Beam> TYPE = Net.type("beam");
        static final StreamCodec<RegistryFriendlyByteBuf, Beam> CODEC = StreamCodec.of((b, p) -> { b.writeUtf(p.effect, NAME); pos(b, p.from); pos(b, p.to); b.writeInt(p.argb); b.writeVarInt(p.ticks); }, b -> new Beam(b.readUtf(NAME), pos(b), pos(b), b.readInt(), b.readVarInt()));
        public Type<Beam> type() { return TYPE; }
    }
    /** ticks 0 ends it. */
    public record Attach(int entity, String effect, int ticks) implements CustomPacketPayload {
        public static final Type<Attach> TYPE = Net.type("attach");
        static final StreamCodec<RegistryFriendlyByteBuf, Attach> CODEC = StreamCodec.of((b, p) -> { b.writeVarInt(p.entity); b.writeUtf(p.effect, NAME); b.writeVarInt(p.ticks); }, b -> new Attach(b.readVarInt(), b.readUtf(NAME), b.readVarInt()));
        public Type<Attach> type() { return TYPE; }
    }
    public record Shake(Vec3 at, float strength, float radius) implements CustomPacketPayload {
        public static final Type<Shake> TYPE = Net.type("shake");
        static final StreamCodec<RegistryFriendlyByteBuf, Shake> CODEC = StreamCodec.of((b, p) -> { pos(b, p.at); b.writeFloat(p.strength); b.writeFloat(p.radius); }, b -> new Shake(pos(b), b.readFloat(), b.readFloat()));
        public Type<Shake> type() { return TYPE; }
    }
    /** ticks 0 ends it. */
    public record ScreenFx(String effect, int ticks) implements CustomPacketPayload {
        public static final Type<ScreenFx> TYPE = Net.type("screen");
        static final StreamCodec<RegistryFriendlyByteBuf, ScreenFx> CODEC = StreamCodec.of((b, p) -> { b.writeUtf(p.effect, NAME); b.writeVarInt(p.ticks); }, b -> new ScreenFx(b.readUtf(NAME), b.readVarInt()));
        public Type<ScreenFx> type() { return TYPE; }
    }
    /** age = ticks since the mood began, pieces = how much of the dark mark is left. */
    public record Sky(String mood, int fade, int age, float pieces) implements CustomPacketPayload {
        public static final Type<Sky> TYPE = Net.type("sky");
        static final StreamCodec<RegistryFriendlyByteBuf, Sky> CODEC = StreamCodec.of((b, p) -> { b.writeUtf(p.mood, NAME); b.writeVarInt(p.fade); b.writeVarInt(p.age); b.writeFloat(p.pieces); }, b -> new Sky(b.readUtf(NAME), b.readVarInt(), b.readVarInt(), b.readFloat()));
        public Type<Sky> type() { return TYPE; }
    }
    public record Reflect(int entity, List<BlockPos> pools, int ticks) implements CustomPacketPayload {
        public static final Type<Reflect> TYPE = Net.type("reflect");
        static final StreamCodec<RegistryFriendlyByteBuf, Reflect> CODEC = StreamCodec.of((b, p) -> { b.writeVarInt(p.entity); b.writeVarInt(p.pools.size()); for (BlockPos q : p.pools) b.writeBlockPos(q); b.writeVarInt(p.ticks); },
            b -> { int e = b.readVarInt(), n = Math.min(b.readVarInt(), 64); List<BlockPos> l = new ArrayList<>(n); for (int i = 0; i < n; i++) l.add(b.readBlockPos()); return new Reflect(e, l, b.readVarInt()); });
        public Type<Reflect> type() { return TYPE; }
    }
    /** An empty path ends the scene with this id. */
    public record Scene(int id, List<Fx.CamKey> path) implements CustomPacketPayload {
        public static final Type<Scene> TYPE = Net.type("scene");
        static final StreamCodec<RegistryFriendlyByteBuf, Scene> CODEC = StreamCodec.of((b, p) -> { b.writeVarInt(p.id); b.writeVarInt(p.path.size()); for (Fx.CamKey k : p.path) { pos(b, k.pos()); b.writeFloat(k.yaw()); b.writeFloat(k.pitch()); b.writeVarInt(k.ticks()); } },
            b -> { int id = b.readVarInt(), n = Math.min(b.readVarInt(), 128); List<Fx.CamKey> l = new ArrayList<>(n); for (int i = 0; i < n; i++) l.add(new Fx.CamKey(pos(b), b.readFloat(), b.readFloat(), b.readVarInt())); return new Scene(id, l); });
        public Type<Scene> type() { return TYPE; }
    }
    /** Client to server: this player has seen or skipped the scene. */
    public record SceneOver(int id) implements CustomPacketPayload {
        public static final Type<SceneOver> TYPE = Net.type("scene_over");
        static final StreamCodec<RegistryFriendlyByteBuf, SceneOver> CODEC = StreamCodec.of((b, p) -> b.writeVarInt(p.id), b -> new SceneOver(b.readVarInt()));
        public Type<SceneOver> type() { return TYPE; }
    }
    /** a = the player, b = the rival. */
    public record Struggle(int a, int b, float balance, boolean active) implements CustomPacketPayload {
        public static final Type<Struggle> TYPE = Net.type("struggle");
        static final StreamCodec<RegistryFriendlyByteBuf, Struggle> CODEC = StreamCodec.of((b, p) -> { b.writeVarInt(p.a); b.writeVarInt(p.b); b.writeFloat(p.balance); b.writeBoolean(p.active); }, b -> new Struggle(b.readVarInt(), b.readVarInt(), b.readFloat(), b.readBoolean()));
        public Type<Struggle> type() { return TYPE; }
    }

    static void register() {
        var s = PayloadTypeRegistry.clientboundPlay();
        s.register(Burst.TYPE, Burst.CODEC); s.register(Trail.TYPE, Trail.CODEC); s.register(Beam.TYPE, Beam.CODEC); s.register(Attach.TYPE, Attach.CODEC); s.register(Shake.TYPE, Shake.CODEC); s.register(ScreenFx.TYPE, ScreenFx.CODEC);
        s.register(Sky.TYPE, Sky.CODEC); s.register(Reflect.TYPE, Reflect.CODEC); s.register(Scene.TYPE, Scene.CODEC); s.register(Struggle.TYPE, Struggle.CODEC);
        PayloadTypeRegistry.serverboundPlay().register(SceneOver.TYPE, SceneOver.CODEC);
    }
}
