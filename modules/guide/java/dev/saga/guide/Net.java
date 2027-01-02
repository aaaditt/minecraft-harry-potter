package dev.saga.guide;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Every packet of this module. Client to server packets carry inputs only; the server checks each one. */
public final class Net {
    private Net() {}

    // ---- server to client
    /** pick is the index the player chose for the compass, -1 for "nearest". side may be null. */
    public record Goals(List<Objective> list, int pick, Objective side) implements CustomPacketPayload {
        public static final Type<Goals> TYPE = named("objectives");
        public Type<Goals> type() { return TYPE; }
    }
    public record Talk(int session, int entity, List<Dialogue.Line> lines, List<Component> choices) implements CustomPacketPayload {
        public static final Type<Talk> TYPE = named("dialogue");
        public Type<Talk> type() { return TYPE; }
    }
    public record Subtitle(Dialogue.Line line, int ticks) implements CustomPacketPayload {
        public static final Type<Subtitle> TYPE = named("subtitle");
        public Type<Subtitle> type() { return TYPE; }
    }
    /** chapter above 0: the big chapter card, texts unused. */
    public record Card(int chapter, Component small, Component large) implements CustomPacketPayload {
        public static final Type<Card> TYPE = named("card");
        public Type<Card> type() { return TYPE; }
    }
    public record Toast(Component title, Component text, String icon) implements CustomPacketPayload {
        public static final Type<Toast> TYPE = named("toast");
        public Type<Toast> type() { return TYPE; }
    }
    /** ticks 0 takes the prompt with this id away. */
    public record Ask(int id, Component question, int ticks) implements CustomPacketPayload {
        public static final Type<Ask> TYPE = named("ask");
        public Type<Ask> type() { return TYPE; }
    }
    /** entity -1: a place. */
    public record Ping(Vec3 at, int entity, Component name, int color) implements CustomPacketPayload {
        public static final Type<Ping> TYPE = named("ping");
        public Type<Ping> type() { return TYPE; }
    }
    /** The personal pages of the journal, see {@link JournalData}. */
    public record Journal(CompoundTag tag) implements CustomPacketPayload {
        public static final Type<Journal> TYPE = named("journal");
        public Type<Journal> type() { return TYPE; }
    }

    // ---- client to server
    public record Answer(int session, int choice) implements CustomPacketPayload {
        public static final Type<Answer> TYPE = named("answer");
        public Type<Answer> type() { return TYPE; }
    }
    public record AskAnswer(int id, boolean yes) implements CustomPacketPayload {
        public static final Type<AskAnswer> TYPE = named("ask_answer");
        public Type<AskAnswer> type() { return TYPE; }
    }
    /** A button in the menu. Names are in {@link Actions}. */
    public record Action(String action, String arg) implements CustomPacketPayload {
        public static final Type<Action> TYPE = named("action");
        public Type<Action> type() { return TYPE; }
    }

    private static <T extends CustomPacketPayload> CustomPacketPayload.Type<T> named(String name) { return new CustomPacketPayload.Type<>(Saga.id("guide/" + name)); }

    public static void register() {
        var out = PayloadTypeRegistry.clientboundPlay();
        out.register(Goals.TYPE, StreamCodec.of((b, p) -> {
            b.writeVarInt(p.list.size()); p.list.forEach(o -> objective(b, o));
            b.writeVarInt(p.pick + 1); b.writeBoolean(p.side != null); if (p.side != null) objective(b, p.side);
        }, b -> {
            int n = Math.min(b.readVarInt(), 8); List<Objective> l = new ArrayList<>();
            for (int i = 0; i < n; i++) l.add(objective(b));
            return new Goals(l, b.readVarInt() - 1, b.readBoolean() ? objective(b) : null);
        }));
        out.register(Talk.TYPE, StreamCodec.of((b, p) -> {
            b.writeVarInt(p.session); b.writeVarInt(p.entity + 1);
            b.writeVarInt(p.lines.size()); p.lines.forEach(l -> line(b, l));
            b.writeVarInt(p.choices.size()); p.choices.forEach(c -> text(b, c));
        }, b -> {
            int s = b.readVarInt(), e = b.readVarInt() - 1;
            List<Dialogue.Line> l = new ArrayList<>(); for (int i = b.readVarInt(); i > 0; i--) l.add(line(b));
            List<Component> c = new ArrayList<>(); for (int i = b.readVarInt(); i > 0; i--) c.add(text(b));
            return new Talk(s, e, l, c);
        }));
        out.register(Subtitle.TYPE, StreamCodec.of((b, p) -> { line(b, p.line); b.writeVarInt(p.ticks); }, b -> new Subtitle(line(b), b.readVarInt())));
        out.register(Card.TYPE, StreamCodec.of((b, p) -> { b.writeVarInt(p.chapter); text(b, p.small); text(b, p.large); }, b -> new Card(b.readVarInt(), text(b), text(b))));
        out.register(Toast.TYPE, StreamCodec.of((b, p) -> { text(b, p.title); text(b, p.text); b.writeUtf(p.icon); }, b -> new Toast(text(b), text(b), b.readUtf())));
        out.register(Ask.TYPE, StreamCodec.of((b, p) -> { b.writeVarInt(p.id); text(b, p.question); b.writeVarInt(p.ticks); }, b -> new Ask(b.readVarInt(), text(b), b.readVarInt())));
        out.register(Ping.TYPE, StreamCodec.of((b, p) -> { b.writeDouble(p.at.x); b.writeDouble(p.at.y); b.writeDouble(p.at.z); b.writeVarInt(p.entity + 1); text(b, p.name); b.writeInt(p.color); },
                b -> new Ping(new Vec3(b.readDouble(), b.readDouble(), b.readDouble()), b.readVarInt() - 1, text(b), b.readInt())));
        out.register(Journal.TYPE, StreamCodec.of((b, p) -> b.writeNbt(p.tag), b -> { CompoundTag t = b.readNbt(); return new Journal(t == null ? new CompoundTag() : t); }));

        var in = PayloadTypeRegistry.serverboundPlay();
        in.register(Answer.TYPE, StreamCodec.of((b, p) -> { b.writeVarInt(p.session); b.writeVarInt(p.choice); }, b -> new Answer(b.readVarInt(), b.readVarInt())));
        in.register(AskAnswer.TYPE, StreamCodec.of((b, p) -> { b.writeVarInt(p.id); b.writeBoolean(p.yes); }, b -> new AskAnswer(b.readVarInt(), b.readBoolean())));
        in.register(Action.TYPE, StreamCodec.of((b, p) -> { b.writeUtf(p.action, 32); b.writeUtf(p.arg, 64); }, b -> new Action(b.readUtf(32), b.readUtf(64))));
    }

    static void send(ServerPlayer p, CustomPacketPayload payload) { if (ServerPlayNetworking.canSend(p, payload.type())) ServerPlayNetworking.send(p, payload); }

    private static void text(RegistryFriendlyByteBuf b, Component c) { ComponentSerialization.TRUSTED_STREAM_CODEC.encode(b, c == null ? Component.empty() : c); }
    private static Component text(RegistryFriendlyByteBuf b) { return ComponentSerialization.TRUSTED_STREAM_CODEC.decode(b); }
    private static void line(RegistryFriendlyByteBuf b, Dialogue.Line l) { text(b, l.speaker()); text(b, l.text()); b.writeUtf(l.mood() == null ? "neutral" : l.mood()); }
    private static Dialogue.Line line(RegistryFriendlyByteBuf b) { return new Dialogue.Line(text(b), text(b), b.readUtf()); }
    private static void objective(RegistryFriendlyByteBuf b, Objective o) {
        text(b, o.text());
        b.writeBoolean(o.where() != null); if (o.where() != null) text(b, o.where());
        b.writeBoolean(o.target() != null); if (o.target() != null) b.writeBlockPos(o.target());
        b.writeVarInt(Math.max(0, o.done())); b.writeVarInt(Math.max(0, o.goal()));
    }
    private static Objective objective(RegistryFriendlyByteBuf b) {
        Component t = text(b), w = b.readBoolean() ? text(b) : null; BlockPos p = b.readBoolean() ? b.readBlockPos() : null;
        return new Objective(t, w, p, b.readVarInt(), b.readVarInt());
    }
}
