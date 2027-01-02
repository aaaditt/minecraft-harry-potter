package dev.saga.core;

import dev.saga.core.api.Markers;
import dev.saga.core.api.Objectives;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Objectives while the guide module is not there: the plain line of the current stage. The guide replaces it by calling Objectives.provide in its init. */
public final class Fallback implements Objectives.Provider {
    private final Map<UUID, List<Objectives.Objective>> set = new HashMap<>();
    static void init() { Objectives.provide(new Fallback()); }

    @Override public void set(ServerPlayer p, List<Objectives.Objective> now) { set.put(p.getUUID(), List.copyOf(now)); }
    @Override public List<Objectives.Objective> get(ServerPlayer p) { var l = set.get(p.getUUID()); return l != null && !l.isEmpty() ? l : dev.saga.core.api.StoryMode.follows(p) ? ofStage(p) : List.of(); }
    @Override public void track(ServerPlayer p, Objectives.Objective side) {}

    /** The open goals of the current stage, or its one line. */
    public static List<Objectives.Objective> ofStage(ServerPlayer p) {
        SagaState st = SagaState.get(p); Stage s = st.stage(); StageData d = StageData.of(s); List<Objectives.Objective> out = new ArrayList<>();
        BlockPos at = s.anchor == null ? null : s.anchor.pos(); Component where = s.anchor == null ? Component.empty() : s.anchor.title();
        d.goals().forEach((id, g) -> { if (!st.goalDone(s, id) && out.size() < 4) out.add(new Objectives.Objective(Component.literal(g.text()), where, Markers.has(g.marker()) ? Markers.path(g.marker()).getFirst() : at, 0, 0)); });
        if (out.isEmpty()) out.add(new Objectives.Objective(Component.translatableWithFallback("guide.hogwarts_saga.objective." + s.id(), d.objective()), where, at, 0, 0));
        return out;
    }
}
