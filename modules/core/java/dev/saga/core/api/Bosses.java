package dev.saga.core.api;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** Boss registry. bosses registers seven starters; story, the rematch menu and /saga admin start them. */
public final class Bosses {
    private Bosses() {}
    /** Spawns the fight at its marker. Returns null if it cannot start now. */
    @FunctionalInterface public interface Starter { Fight start(ServerLevel level, List<ServerPlayer> players); }
    /** A running fight. Results arrive through SagaEvents.BOSS_DEFEATED and BOSS_FAILED. */
    public interface Fight {
        BossId id();
        boolean running();
        /** Removes everything the fight created. Fires no event. */
        void abort();
        /** Players may join late, up to the last phase. */
        void join(ServerPlayer p);
        List<ServerPlayer> players();
    }
    private static final Map<BossId, Starter> STARTERS = new EnumMap<>(BossId.class);
    private static final Map<BossId, Fight> RUNNING = new EnumMap<>(BossId.class);

    public static void register(BossId id, Starter s) { if (STARTERS.put(id, s) != null) throw new IllegalStateException("Boss registered twice: " + id); }
    public static boolean registered(BossId id) { return STARTERS.containsKey(id); }
    /** One fight per boss at a time: a running one is joined instead. */
    public static Fight start(BossId id, ServerLevel level, List<ServerPlayer> players) {
        Fight f = running(id);
        if (f != null) { players.forEach(f::join); return f; }
        Starter s = STARTERS.get(id);
        if (s == null) { Saga.LOG.error("Boss {} is not registered", id); return null; }
        f = s.start(level, players);
        if (f != null) RUNNING.put(id, f);
        return f;
    }
    public static Fight running(BossId id) { Fight f = RUNNING.get(id); return f != null && f.running() ? f : null; }
    public static Fight fightOf(ServerPlayer p) {
        for (BossId id : BossId.values()) { Fight f = running(id); if (f != null && f.players().contains(p)) return f; }
        return null;
    }
    /** Ambient work (students, creatures) pauses near a fight. */
    public static boolean near(net.minecraft.core.BlockPos pos, int blocks) {
        for (BossId id : BossId.values()) if (running(id) != null && Markers.pos(id.marker, id.anchor).closerThan(pos, blocks)) return true;
        return false;
    }
    /** Server stopping. */
    public static void abortAll() { for (Fight f : List.copyOf(RUNNING.values())) if (f.running()) f.abort(); RUNNING.clear(); }
}
