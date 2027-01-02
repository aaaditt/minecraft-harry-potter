package dev.saga.mastery;

import dev.saga.core.api.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/**
 * What this module saves per player, in SagaState.player(p).data("mastery"): {v, rev, &lt;subject&gt;: {rank, xp, path, use, notes, grade[4], tries[5], opened, src}, kinds, secrets, bed...}.
 * Read through a cache; "rev" tells when somebody else (core's reset) changed the tag.
 */
final class Data {
    static final int VERSION = 1;
    final Map<Subject, Xp.Progress> subjects = new EnumMap<>(Subject.class);
    final Set<String> secrets = new LinkedHashSet<>(), brewed = new LinkedHashSet<>(), fed = new LinkedHashSet<>(), sketched = new LinkedHashSet<>(), herbs = new LinkedHashSet<>(), lostTo = new LinkedHashSet<>(), once = new LinkedHashSet<>();
    String bed = ""; int bedStage; long bedTime; boolean freshHerbs; private int rev;
    private static final Map<UUID, Data> CACHE = new HashMap<>();

    Xp.Progress get(Subject s) { return subjects.get(s); }
    int masteries() { int n = 0; for (var p : subjects.values()) if (p.rank >= 4) n++; return n; }

    static Data of(ServerPlayer p) {
        CompoundTag t = SagaState.get(p).player(p).data("mastery"); Data d = CACHE.get(p.getUUID());
        if (d == null || d.rev != t.getIntOr("rev", 0)) CACHE.put(p.getUUID(), d = read(t));
        return d;
    }
    static void forget(ServerPlayer p) { CACHE.remove(p.getUUID()); }
    static void clear() { CACHE.clear(); }

    private static Data read(CompoundTag t) {
        Data d = new Data(); d.rev = t.getIntOr("rev", 0);
        for (Subject s : Subject.values()) {
            Xp.Progress p = new Xp.Progress(); CompoundTag c = t.getCompoundOrEmpty(s.id());
            p.rank = Math.clamp(c.getIntOr("rank", 0), 0, 4); p.xp = Math.max(0, c.getIntOr("xp", 0)); p.path = Math.clamp(c.getIntOr("path", 0), 0, 2); p.use = c.getIntOr("use", 0); p.notes = c.getIntOr("notes", 0); p.opened = c.getBooleanOr("opened", false);
            copy(c.getIntArray("grade").orElse(new int[0]), p.grade); copy(c.getIntArray("tries").orElse(new int[0]), p.tries); set(c, "src", p.sources); d.subjects.put(s, p);
        }
        set(t, "secrets", d.secrets); set(t, "brewed", d.brewed); set(t, "fed", d.fed); set(t, "sketched", d.sketched); set(t, "herbs", d.herbs); set(t, "lost", d.lostTo); set(t, "once", d.once);
        d.bed = t.getStringOr("bed", ""); d.bedStage = t.getIntOr("bed_stage", 0); d.bedTime = t.getLongOr("bed_time", 0); d.freshHerbs = t.getBooleanOr("fresh", false);
        return d;
    }
    private static void copy(int[] from, int[] to) { System.arraycopy(from, 0, to, 0, Math.min(from.length, to.length)); }
    private static void set(CompoundTag t, String k, Set<String> into) { for (String x : t.getStringOr(k, "").split("\\|")) if (!x.isEmpty()) into.add(x); }

    static void save(ServerPlayer p) {
        var st = SagaState.get(p).player(p); CompoundTag t = st.data("mastery"); Data d = of(p); t.putInt("v", VERSION);
        d.subjects.forEach((s, x) -> {
            CompoundTag c = new CompoundTag(); c.putInt("rank", x.rank); c.putInt("xp", x.xp); c.putInt("path", x.path); c.putInt("use", x.use); c.putInt("notes", x.notes); c.putBoolean("opened", x.opened);
            c.putIntArray("grade", x.grade.clone()); c.putIntArray("tries", x.tries.clone()); c.putString("src", String.join("|", x.sources)); t.put(s.id(), c);
        });
        t.putString("secrets", String.join("|", d.secrets)); t.putString("brewed", String.join("|", d.brewed)); t.putString("fed", String.join("|", d.fed)); t.putString("sketched", String.join("|", d.sketched)); t.putString("herbs", String.join("|", d.herbs)); t.putString("lost", String.join("|", d.lostTo)); t.putString("once", String.join("|", d.once));
        t.putString("bed", d.bed); t.putInt("bed_stage", d.bedStage); t.putLong("bed_time", d.bedTime); t.putBoolean("fresh", d.freshHerbs); t.putInt("rev", ++d.rev); st.setDirty();
        Net.dirty(p);
    }
}
