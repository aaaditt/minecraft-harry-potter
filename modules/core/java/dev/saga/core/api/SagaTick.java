package dev.saga.core.api;

import net.minecraft.server.MinecraftServer;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/** Repeated server work. Tasks with the same interval are spread over different ticks and timed per module, so /saga admin perf can name the slow one. */
public final class SagaTick {
    private SagaTick() {}
    /** Milliseconds per tick each module may use on average, on the small server with two players (DESIGN.md 3.4). */
    public static final Map<String, Double> BUDGET = Map.of("bosses", 1.5, "creatures", 1.2, "magic", 1.0, "story", 0.4, "mastery", 0.3, "core", 0.4, "forest", 0.1, "vfx", 0.1);
    private record Task(String module, String name, int interval, int offset, Consumer<MinecraftServer> run) {}
    private static final class Cost { long total, worst; String worstTask = "-"; }
    private static final List<Task> TASKS = new ArrayList<>();
    private static final Map<String, Cost> COST = new LinkedHashMap<>();
    private static long tick, measured;

    public static void every(String module, String name, int interval, Consumer<MinecraftServer> run) {
        if (interval < 1) throw new IllegalArgumentException("interval " + interval);
        int same = (int) TASKS.stream().filter(t -> t.interval == interval).count();
        TASKS.add(new Task(module, name, interval, same % interval, run));
    }
    /** Core calls this once at the end of each server tick. */
    public static void run(MinecraftServer server) {
        tick++; measured++;
        for (Task t : TASKS) {
            if (tick % t.interval != t.offset) continue;
            long from = System.nanoTime();
            try { t.run.accept(server); } catch (RuntimeException | LinkageError e) { SagaEvents.fault("SagaTick " + t.module + "/" + t.name, t.run, e); }
            add(t.module, t.name, System.nanoTime() - from);
        }
    }
    /** Work that does not run through every(), such as an entity's own tick, may report its time here. */
    public static void add(String module, String name, long nanos) {
        Cost c = COST.computeIfAbsent(module, m -> new Cost());
        c.total += nanos;
        if (nanos > c.worst) { c.worst = nanos; c.worstTask = name; }
    }
    /** One line per module: average ms per tick, budget, slowest task. Then starts a new measurement. */
    public static List<String> report() {
        List<String> out = new ArrayList<>();
        COST.forEach((m, c) -> out.add(String.format(java.util.Locale.ROOT, "%s: %.3f ms/tick (budget %.1f), worst %.2f ms in %s",
                m, c.total / 1e6 / Math.max(1, measured), BUDGET.getOrDefault(m, 0.1), c.worst / 1e6, c.worstTask)));
        COST.clear(); measured = 0;
        return out;
    }
}
