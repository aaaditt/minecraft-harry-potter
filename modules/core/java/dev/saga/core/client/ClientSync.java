package dev.saga.core.client;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.Subject;
import dev.saga.core.api.client.ClientSaga;
import net.minecraft.nbt.CompoundTag;

import java.util.HashSet;
import java.util.Set;

/** Reads what Sync.pack wrote. */
final class ClientSync {
    private ClientSync() {}
    static ClientSaga.Snapshot unpack(CompoundTag t) {
        Stage stage = Stage.byId(t.getStringOr("stage", ""));
        Set<Anchors> anchors = new HashSet<>(); strings(t, "anchors").forEach(a -> { Anchors x = Anchors.byId(a); if (x != null) anchors.add(x); });
        return new ClientSaga.Snapshot(stage == null ? Stage.values()[0] : stage, SagaState.House.byId(t.getStringOr("house", "")), arr(t, "points", 4), Set.copyOf(anchors), arr(t, "ranks", 9), arr(t, "xp", 9), arr(t, "paths", 9), arr(t, "notes", 9),
                t.contains("friend") ? arr(t, "friend", 9) : null, strings(t, "flags"), strings(t, "goals"), Subject.byId(t.getStringOr("favourite", "")));
    }
    private static int[] arr(CompoundTag t, String k, int n) { return t.getIntArray(k).filter(a -> a.length == n).orElseGet(() -> new int[n]); }
    private static Set<String> strings(CompoundTag t, String k) { Set<String> s = new HashSet<>(); for (var x : t.getListOrEmpty(k)) x.asString().ifPresent(s::add); return Set.copyOf(s); }
}
