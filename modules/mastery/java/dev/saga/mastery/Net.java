package dev.saga.mastery;

import dev.saga.core.api.*;
import net.fabricmc.fabric.api.networking.v1.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.*;
import net.minecraft.network.codec.*;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** The skill screen's data, one way, and its few buttons, the other way. The client never says "I passed". */
public final class Net {
    private Net() {}
    /** open: subject ordinal to show, -1 just new numbers, -2 the overview. */
    public record State(CompoundTag tag, int open) implements CustomPacketPayload {
        public static final Type<State> TYPE = new Type<>(Saga.id("mastery/state"));
        public static final StreamCodec<RegistryFriendlyByteBuf, State> CODEC = StreamCodec.composite(ByteBufCodecs.COMPOUND_TAG, State::tag, ByteBufCodecs.INT, State::open, State::new);
        @Override public Type<State> type() { return TYPE; }
    }
    /** The slip at the top of the screen while a class runs. subject -1: it is over. */
    public record Strip(int subject, Component title, int part, int parts, int progress, int lives, int allowed) implements CustomPacketPayload {
        public static final Type<Strip> TYPE = new Type<>(Saga.id("mastery/strip")); public static final Strip NONE = new Strip(-1, Component.empty(), 0, 0, 0, -1, 0);
        public static final StreamCodec<RegistryFriendlyByteBuf, Strip> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Strip::subject, ComponentSerialization.TRUSTED_STREAM_CODEC, Strip::title, ByteBufCodecs.VAR_INT, Strip::part, ByteBufCodecs.VAR_INT, Strip::parts, ByteBufCodecs.VAR_INT, Strip::progress, ByteBufCodecs.VAR_INT, Strip::lives, ByteBufCodecs.VAR_INT, Strip::allowed, Strip::new);
        @Override public Type<Strip> type() { return TYPE; }
    }
    static void strip(ServerPlayer p, Strip s) { if (ServerPlayNetworking.canSend(p, Strip.TYPE)) ServerPlayNetworking.send(p, s); }
    public enum Do { REFRESH, BEGIN, TRACK, TRAVEL, PATH, LEAVE }
    public record Action(int what, int subject, int arg) implements CustomPacketPayload {
        public static final Type<Action> TYPE = new Type<>(Saga.id("mastery/action"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Action> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Action::what, ByteBufCodecs.VAR_INT, Action::subject, ByteBufCodecs.VAR_INT, Action::arg, Action::new);
        @Override public Type<Action> type() { return TYPE; }
    }
    private static final Set<UUID> DIRTY = new HashSet<>(); private static final Map<UUID, Integer> LAST = new HashMap<>(); private static final Map<UUID, int[]> GAIN = new HashMap<>();

    static void init() {
        PayloadTypeRegistry.clientboundPlay().register(State.TYPE, State.CODEC); PayloadTypeRegistry.clientboundPlay().register(Strip.TYPE, Strip.CODEC); PayloadTypeRegistry.serverboundPlay().register(Action.TYPE, Action.CODEC);
        ServerPlayNetworking.registerGlobalReceiver(Action.TYPE, (a, ctx) -> act(ctx.player(), a));
    }
    private static void act(ServerPlayer p, Action a) {
        int now = p.level().getServer().getTickCount(); if (a.what < 0 || a.what >= Do.values().length || a.subject < 0 || a.subject >= Subject.values().length) return;
        Do d = Do.values()[a.what]; Subject s = Subject.values()[a.subject]; if (d != Do.REFRESH) { if (now - LAST.getOrDefault(p.getUUID(), -99) < 5) return; LAST.put(p.getUUID(), now); }
        switch (d) {
            case REFRESH -> dirty(p);
            case BEGIN -> { int n = a.arg; if (n < 1 || n > 14 || n > 3 && n < 12) return; if (!here(p, s)) { p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.no.place", s.place.title())); return; } if (Data.of(p).get(s).opened) Teachers.begin(p, s, n); }
            case TRACK -> { if (!Saga.inHogwarts(p)) p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.no.away")); else if (Sessions.of(p) == null) { var r = Sessions.room(p, Lessons.get(s.id() + "_1"))[0]; Objectives.track(p, new Objectives.Objective(Component.translatable("mastery.hogwarts_saga.go", Teachers.name(p, s)), s.place.title(), net.minecraft.core.BlockPos.containing(Sessions.vec(r)), 0, 0)); } }
            case TRAVEL -> { if (Sessions.of(p) == null) Travel.to(p, s.place); }
            case PATH -> SkillsImpl.I.choosePath(p, s, a.arg);
            case LEAVE -> Sessions.leave(p, "left");
        }
    }
    /** Close enough to the classroom to begin from the screen. */
    static boolean here(ServerPlayer p, Subject s) { var d = Lessons.get(s.id() + "_1"); return d != null && Saga.inHogwarts(p) && Sessions.room(p, d)[0].dist(Sessions.v(p.position())) < Math.min(60, d.radius + 14); }

    static void dirty(ServerPlayer p) { DIRTY.add(p.getUUID()); }
    static void gained(ServerPlayer p, Subject s, int amount) { int[] g = GAIN.computeIfAbsent(p.getUUID(), u -> new int[9]); g[s.ordinal()] += amount; }
    static void open(ServerPlayer p, Subject s, int delay) { Teachers.later(p, delay, () -> { if (ServerPlayNetworking.canSend(p, State.TYPE) && Sessions.of(p) == null) ServerPlayNetworking.send(p, new State(tag(p), s == null ? -2 : s.ordinal())); }); }
    /** Every ten ticks: at most one packet; gains of two seconds are shown as one line. */
    static void flush(MinecraftServer server) {
        for (UUID u : List.copyOf(DIRTY)) { ServerPlayer p = server.getPlayerList().getPlayer(u); if (p != null && ServerPlayNetworking.canSend(p, State.TYPE)) ServerPlayNetworking.send(p, new State(tag(p), -1)); } DIRTY.clear();
        if (server.getTickCount() % 40 < 10) { for (var e : GAIN.entrySet()) { ServerPlayer p = server.getPlayerList().getPlayer(e.getKey()); if (p != null) for (Subject s : Subject.values()) { int n = e.getValue()[s.ordinal()]; if (n >= 5) Dialogue.toast(p, Component.translatable("mastery.hogwarts_saga.gain", n, s.title()), Component.translatable("mastery.hogwarts_saga.total", Skills.getXp(p, s), Skills.getRank(p, s) < 4 ? Xp.NEED[Skills.getRank(p, s) + 1] : Xp.NEED[4]), SkillsImpl.icon(s)); } } GAIN.clear(); }
    }
    static void forget(ServerPlayer p) { DIRTY.remove(p.getUUID()); LAST.remove(p.getUUID()); GAIN.remove(p.getUUID()); }
    static void clear() { DIRTY.clear(); LAST.clear(); GAIN.clear(); }

    private static CompoundTag tag(ServerPlayer p) {
        CompoundTag t = new CompoundTag(); Data d = Data.of(p); var st = SagaState.get(p); int n = 9; int[] rank = new int[n], xp = new int[n], path = new int[n], notes = new int[n], next = new int[n], why = new int[n], when = new int[n], grade = new int[n * 3], here = new int[n];
        List<String> mates = new ArrayList<>(); List<Integer> theirs = new ArrayList<>(); for (ServerPlayer q : p.level().getServer().getPlayerList().getPlayers()) if (q != p && mates.size() < 7) { mates.add(q.getGameProfile().name()); for (Subject s : Subject.values()) theirs.add(Skills.getRank(q, s)); }
        for (Subject s : Subject.values()) {
            int i = s.ordinal(); var x = d.get(s); rank[i] = x.rank; xp[i] = x.xp; path[i] = x.path; notes[i] = x.notes; for (int k = 0; k < 3; k++) grade[i * 3 + k] = x.grade[k + 1]; here[i] = here(p, s) ? 1 : 0;
            int go = Teachers.next(p, s); next[i] = go; int ln = 0; for (int k = 3; k > 0; k--) if (!x.passed(k)) ln = k;
            // Nothing can start now: say what is missing, the lesson before the exam.
            if (go == 0 && x.rank < 4) { int r = Math.max(2, x.rank + 1); boolean lesson = ln > 0 && ln <= Math.max(1, x.rank + 1); Xp.Why w = lesson ? SkillsImpl.I.lesson(p, s, ln) : SkillsImpl.I.exam(p, s, r); if (!lesson && w == Xp.Why.LESSON_BEFORE) w = SkillsImpl.I.lesson(p, s, r); why[i] = w.ordinal(); when[i] = lesson ? 0 : w == Xp.Why.XP ? Xp.NEED[r] - x.xp : r; }
        }
        t.putIntArray("rank", rank); t.putIntArray("xp", xp); t.putIntArray("path", path); t.putIntArray("notes", notes); t.putIntArray("next", next); t.putIntArray("why", why); t.putIntArray("when", when); t.putIntArray("grade", grade); t.putIntArray("here", here);
        t.putInt("masteries", d.masteries()); t.putBoolean("free", SkillsImpl.free(p)); t.putString("mates", String.join("\n", mates)); t.putIntArray("mate_ranks", theirs.stream().mapToInt(Integer::intValue).toArray()); t.putBoolean("busy", Sessions.of(p) != null); t.putInt("chapter", st.chapter()); t.putString("defence", Teachers.id(p, Subject.DEFENCE)); t.putInt("fav", st.player(p).favourite() == null ? -1 : st.player(p).favourite().ordinal());
        return t;
    }
}
