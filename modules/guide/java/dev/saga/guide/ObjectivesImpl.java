package dev.saga.guide;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Objectives;
import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * Keeps the task lines of each player. The story module normally sets them. If it has not said anything for the current stage, the guide
 * fills in the stage's own line, so that a player is never without a next step.
 */
final class ObjectivesImpl implements Objectives.Provider {
    /** How long a deliberately empty list is respected (quiet scenes) before the stage's own line comes back. */
    static final int QUIET_TICKS = 1200;
    static final int MAX = 4;

    private static final class Entry { List<Objective> list = List.of(); int pick = -1; Objective side; String sideId = ""; Stage stage; boolean own, sent; int quietSince; }
    private final Map<UUID, Entry> entries = new HashMap<>();

    private Entry entry(ServerPlayer p) { return entries.computeIfAbsent(p.getUUID(), k -> new Entry()); }

    @Override public void set(ServerPlayer p, List<Objective> now) {
        Entry e = entry(p); List<Objective> list = List.copyOf(now.size() > MAX ? now.subList(0, MAX) : now); Stage stage = SagaState.get(p).stage();
        boolean same = e.stage == stage && !e.own && list.equals(e.list);
        // The choice survives progress inside the same list of tasks, not a new list.
        if (e.stage != stage || list.size() != e.list.size() || (e.pick >= 0 && !Objects.equals(target(list, e.pick), target(e.list, e.pick)))) e.pick = -1;
        e.list = list; e.stage = stage; e.own = false; e.quietSince = p.level().getServer().getTickCount();
        if (!same) send(p);
    }
    private static BlockPos target(List<Objective> l, int i) { return i < l.size() ? l.get(i).target() : null; }

    /** The task the needle follows comes first (same rule as client State.active), so Point Me and others can take the head of the list. */
    @Override public List<Objective> get(ServerPlayer p) {
        Entry e = entry(p); int first = -1; double d = Double.MAX_VALUE;
        if (e.pick >= 0 && e.pick < e.list.size() && !finished(e.list.get(e.pick))) first = e.pick;
        else for (int i = 0; i < e.list.size(); i++) {
            Objective o = e.list.get(i); if (finished(o)) continue;
            double q = o.target() == null ? 1e18 : square(o.target().getX() + .5 - p.getX()) + square(o.target().getZ() + .5 - p.getZ());
            if (q < d) { d = q; first = i; }
        }
        if (first <= 0) return e.list;
        List<Objective> l = new ArrayList<>(e.list); l.add(0, l.remove(first)); return l;
    }
    private static boolean finished(Objective o) { return o.goal() > 0 && o.done() >= o.goal(); }
    private static double square(double v) { return v * v; }
    @Override public void track(ServerPlayer p, Objective side) { Entry e = entry(p); e.sideId = ""; if (!Objects.equals(e.side, side)) { e.side = side; send(p); } }

    /** Side quest from the journal; a second call with the same id switches it off. */
    void trackQuest(ServerPlayer p, StageInfo.Quest q) {
        Entry e = entry(p); boolean off = e.sideId.equals(q.id());
        track(p, off ? null : new Objective(q.title(), StageInfo.place(q.near()), Markers.pos(q.marker(), q.near()), 0, 0));
        entry(p).sideId = off ? "" : q.id();
    }
    void questDone(ServerPlayer p, String id) { if (entry(p).sideId.equals(id)) track(p, null); }
    String quest(ServerPlayer p) { return entry(p).sideId; }

    void pick(ServerPlayer p, int index) {
        Entry e = entry(p); if (index < -1 || index >= e.list.size()) return;
        e.pick = index; send(p);
    }
    /** A client may not have announced its channels yet while it joins; check() tries again until it has. */
    void send(ServerPlayer p) { Entry e = entry(p); e.sent = ServerPlayNetworking.canSend(p, Net.Goals.TYPE); if (e.sent) Net.send(p, new Net.Goals(e.list, e.pick, e.side)); }
    void forget(ServerPlayer p) { entries.remove(p.getUUID()); }
    void clear() { entries.clear(); }

    /** Every 20 ticks, and after a stage or goal changed. */
    void check(MinecraftServer server) {
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            Stage stage = SagaState.get(p).stage();
            Entry e = entry(p); if (!e.sent) send(p);
            boolean quiet = !e.own && e.list.isEmpty() && e.stage == stage && server.getTickCount() - e.quietSince < QUIET_TICKS;
            if (e.stage == stage && !e.own && !e.list.isEmpty() || quiet) continue;
            // An explorer sees what he has taken on himself, and otherwise nothing.
            List<Objective> d = StoryMode.follows(p) ? defaults(SagaState.get(p), stage) : List.of();
            if (e.own && e.stage == stage && d.equals(e.list)) continue;
            if (e.stage != stage) e.pick = -1;
            e.list = d; e.stage = stage; e.own = true; send(p);
        }
    }

    /** The lines written in design/stages.json, with ticks from the saved state. */
    static List<Objective> defaults(SagaState st, Stage s) {
        StageInfo.Info i = StageInfo.of(s); Anchors near = s.anchor;
        if (i.goals().isEmpty()) {
            BlockPos at = near == null || s == Stage.C8_AFTER ? null : i.target().isEmpty() ? near.pos() : Markers.pos(i.target(), near);
            return List.of(new Objective(StageInfo.objective(s), at == null ? null : StageInfo.place(near), at, 0, 0));
        }
        List<Objective> out = new ArrayList<>();
        for (StageInfo.Goal g : i.goals()) {
            BlockPos at = Markers.pos(g.marker(), near); boolean done = st.goalDone(s, g.id());
            out.add(new Objective(StageInfo.goal(s, g.id()), StageInfo.place(nearest(at)), at, done ? 1 : 0, 1));
        }
        return out;
    }
    static Anchors nearest(BlockPos at) {
        Anchors best = Anchors.ARRIVAL; double d = Double.MAX_VALUE;
        for (Anchors a : Anchors.values()) { double x = a.x - at.getX(), y = 3.0 * (a.y - at.getY()), z = a.z - at.getZ(), q = x * x + y * y + z * z; if (q < d) { d = q; best = a; } }
        return best;
    }
}
