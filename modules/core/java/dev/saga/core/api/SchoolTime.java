package dev.saga.core.api;

import net.minecraft.server.MinecraftServer;

/**
 * Time of day at Hogwarts. The dimension has its own world clock (hogwarts_saga:school), so neither story time nor a nap at school
 * touches the overworld. Story sets the time from Stage.time; in free play the clock runs.
 */
public final class SchoolTime {
    private SchoolTime() {}
    public static final int DAWN = 23500, MORNING = 1000, NOON = 6000, DUSK = 12600, NIGHT = 14500, MIDNIGHT = 18000;
    public interface Provider {
        void set(MinecraftServer s, int timeOfDay, int fadeTicks);
        void hold(MinecraftServer s, boolean stopped);
        int get(MinecraftServer s);
        default void own(net.minecraft.server.level.ServerPlayer p, int time) {}
        default int get(net.minecraft.server.level.ServerPlayer p) { return get(p.level().getServer()); }
    }
    private static Provider impl = new Provider() {
        public void set(MinecraftServer s, int t, int f) {}
        public void hold(MinecraftServer s, boolean b) {}
        public int get(MinecraftServer s) { return NOON; }
    };
    public static void provide(Provider p) { impl = p; }
    /** Runs the clock forward to a time of day (0 to 23999) within fadeTicks; 0 jumps. Never runs backwards. */
    public static void set(MinecraftServer s, int timeOfDay, int fadeTicks) { impl.set(s, timeOfDay, fadeTicks); }
    /** true stops the clock for a scene, false lets it run. */
    public static void hold(MinecraftServer s, boolean stopped) { impl.hold(s, stopped); }
    /**
     * The hour this player sees, standing still, while friends in other stories see another; -1: the common one again. What the school does goes by {@link #get(MinecraftServer)}, what this player does by {@link #get(net.minecraft.server.level.ServerPlayer)}.
     * Forgotten when he leaves.
     */
    public static void own(net.minecraft.server.level.ServerPlayer p, int timeOfDay) { impl.own(p, timeOfDay); }
    public static int get(MinecraftServer s) { return impl.get(s); }
    /** The hour this player sees: his own one if he has one. */
    public static int get(net.minecraft.server.level.ServerPlayer p) { return impl.get(p); }
}
