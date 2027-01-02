package dev.saga.core;

import dev.saga.core.api.Saga;
import net.minecraft.server.MinecraftServer;

import java.util.ArrayList;
import java.util.List;

/** Work for a later tick. Not saved: anything that must survive a restart belongs into the state. */
public final class Later {
    private Later() {}
    private record Job(int at, Runnable run) {}
    private static final List<Job> JOBS = new ArrayList<>();
    public static void run(MinecraftServer s, int ticks, Runnable r) { JOBS.add(new Job(s.getTickCount() + Math.max(1, ticks), r)); }
    static void tick(MinecraftServer s) {
        if (JOBS.isEmpty()) return;
        List<Job> due = JOBS.stream().filter(j -> j.at <= s.getTickCount()).toList();
        JOBS.removeAll(due);
        for (Job j : due) try { j.run.run(); } catch (RuntimeException | LinkageError e) { Saga.LOG.error("A delayed task failed", e); }
    }
    static void clear() { JOBS.clear(); }
}
