package dev.saga.core.api;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/** The one line that says what to do next. story sets it, guide shows it. Core syncs and saves nothing: story sets it again after a restart. */
public final class Objectives {
    private Objectives() {}
    /** done/goal: 0/0 hides the counter; done == goal draws a tick. target may be null. where names the floor or place. */
    public record Objective(Component text, Component where, BlockPos target, int done, int goal) {
        /** A place without a name is no place: nothing is shown behind the distance. */
        public Objective { if (where != null && where.getString().isBlank()) where = null; }
    }
    public interface Provider { void set(ServerPlayer p, List<Objective> now); List<Objective> get(ServerPlayer p); void track(ServerPlayer p, Objective side); }
    private static Provider impl = new Provider() {
        public void set(ServerPlayer p, List<Objective> now) {}
        public List<Objective> get(ServerPlayer p) { return List.of(); }
        public void track(ServerPlayer p, Objective side) {}
    };
    public static void provide(Provider p) { impl = p; }
    /** Replaces the story objectives of one player; at most 4. The compass points to the nearest unfinished one unless the player picked another. */
    public static void set(ServerPlayer p, List<Objective> now) { impl.set(p, now); }
    public static List<Objective> get(ServerPlayer p) { return impl.get(p); }
    /** Extra marker the player asked for (a lesson, a side quest); null clears it. */
    public static void track(ServerPlayer p, Objective side) { impl.track(p, side); }
}
