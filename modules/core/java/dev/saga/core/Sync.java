package dev.saga.core;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Subject;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Keeps each client's ClientSaga.Snapshot current: compared twice a second, and at once after story events. Only changes are sent. */
public final class Sync {
    private Sync() {}
    private static final Map<UUID, CompoundTag> SENT = new HashMap<>();
    static void init() {
        SagaTick.every("core", "client copy", 10, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) send(p); });
        SagaEvents.STAGE_CHANGED.register(SagaEvents.STATE, (s, a, b) -> all(s));
        SagaEvents.GOAL_DONE.register(SagaEvents.STATE, (s, a, b) -> all(s));
        SagaEvents.COMPANY_CHANGED.register(SagaEvents.STATE, (p, a, b) -> send(p));
        SagaEvents.RANK_UP.register(SagaEvents.STATE, (p, s, a, b) -> send(p));
        ServerPlayerEvents.JOIN.register(p -> { SENT.remove(p.getUUID()); send(p); });
        ServerPlayerEvents.LEAVE.register(p -> SENT.remove(p.getUUID()));
    }
    static void clear() { SENT.clear(); }
    private static void all(MinecraftServer s) { for (ServerPlayer p : s.getPlayerList().getPlayers()) send(p); }
    private static void send(ServerPlayer p) {
        if (p.connection == null || !ServerPlayNetworking.canSend(p, Net.State.TYPE)) return;
        CompoundTag t = pack(p);
        if (t.equals(SENT.get(p.getUUID()))) return;
        SENT.put(p.getUUID(), t);
        ServerPlayNetworking.send(p, new Net.State(t));
    }

    private interface OfSubject { int get(Subject s); }
    private static int[] ints(OfSubject f) { int[] a = new int[Subject.values().length]; for (Subject s : Subject.values()) a[s.ordinal()] = f.get(s); return a; }
    private static ListTag list(Collection<String> c) { ListTag l = new ListTag(); c.stream().sorted().forEach(x -> l.add(StringTag.valueOf(x))); return l; }
    /** client.ClientSync reads it. The player's own flags carry the prefix "me/". */
    static CompoundTag pack(ServerPlayer p) {
        MinecraftServer s = p.level().getServer(); StateImpl.Tale st = StateImpl.tale(p); PlayerData d = PlayerData.of(p);
        CompoundTag t = new CompoundTag();
        t.putString("stage", st.stage().id());
        if (d.house() != null) t.putString("house", d.house().id());
        int[] pts = new int[4]; for (SagaState.House h : SagaState.House.values()) pts[h.ordinal()] = st.points(h);
        t.putIntArray("points", pts);
        t.put("anchors", list(d.unlocked().stream().map(Anchors::id).toList()));
        t.putIntArray("ranks", ints(x -> Skills.getRank(p, x))); t.putIntArray("xp", ints(x -> Skills.getXp(p, x)));
        t.putIntArray("paths", ints(x -> Skills.getPath(p, x))); t.putIntArray("notes", ints(x -> Skills.getNotes(p, x)));
        List<ServerPlayer> others = s.getPlayerList().getPlayers().stream().filter(o -> o != p).toList();      // the best of all friends in each subject
        if (!others.isEmpty()) t.putIntArray("friend", ints(x -> others.stream().mapToInt(o -> Skills.getRank(o, x)).max().orElse(0)));
        Set<String> flags = new HashSet<>(st.flags()); d.flags().forEach(f -> flags.add("me/" + f));
        t.put("flags", list(flags)); t.put("goals", list(st.goals()));
        if (d.favourite() != null) t.putString("favourite", d.favourite().id());
        return t;
    }
}
