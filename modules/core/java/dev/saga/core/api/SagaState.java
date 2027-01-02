package dev.saga.core.api;

import net.minecraft.core.GlobalPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.Set;

/**
 * Everything saved. Server thread only. Stage, goals, flags, counters and data("story") belong to a company ({@link Company}): friends who play the story together, or one player alone.
 * House points and the data of the other modules are shared by everybody; {@link Player} is personal.
 */
public interface SagaState {
    interface Provider {
        SagaState get(MinecraftServer server);
        default SagaState of(ServerPlayer p) { return get(p.level().getServer()); }
        default SagaState current() { return null; }
        default void with(SagaState s, Runnable r) { r.run(); }
    }
    /**
     * As the company sees it for which something is being done: inside STAGE_CHANGED, GOAL_DONE and {@link #with}. Elsewhere the first company, so use it there only for what is common
     * (points, data); whoever wants to know how far the story is must ask for a player, or StoryMode.playing.
     */
    static SagaState get(MinecraftServer server) { return Holder.impl.get(server); }
    /** As this player's company sees it. */
    static SagaState get(ServerPlayer p) { return Holder.impl.of(p); }
    /** The company something is being done for, or null. */
    static SagaState current() { return Holder.impl.current(); }
    /** Does something for a company: get(server), StoryMode.followers and Npcs then mean its story. Null: for nobody in particular. */
    static void with(SagaState company, Runnable r) { Holder.impl.with(company, r); }
    static void provide(Provider p) { Holder.impl = p; }
    final class Holder { private Holder() {} private static Provider impl = s -> { throw new IllegalStateException("core is not started"); }; }

    // ---- the story of a company
    /** Its number; 0 is the first. */
    default int company() { return 0; }
    Stage stage();
    default int chapter() { return stage().chapter; }
    /** Moves the story, saves, fires STAGE_CHANGED. Only story and /saga admin call this. A call made inside STAGE_CHANGED waits until that event is over. */
    void setStage(Stage stage);
    /** Goals inside a stage that has several (clues, recruits, relics, gates). Ids are in design/stages.json. */
    boolean goalDone(Stage stage, String goal);
    /** Saves the goal and fires GOAL_DONE once; later calls do nothing. */
    void completeGoal(Stage stage, String goal);
    /** True once the story has reached (or passed) a stage. */
    default boolean reached(Stage s) { return stage().ordinal() >= s.ordinal(); }

    boolean flag(String name);
    void setFlag(String name, boolean value);
    int counter(String name);
    void setCounter(String name, int value);
    /** Free structured data per module, saved with the world. Edit it, then call setDirty. */
    CompoundTag data(String module);
    void setDirty();

    // ---- houses
    int points(House house);
    /** Negative amounts take points; never below 0. Fires POINTS_CHANGED. The reason is a lang key shown to players. */
    void addPoints(House house, int amount, String reasonKey);

    Player player(ServerPlayer p);

    interface Player {
        /** From FH; null before the sorting. */
        House house();
        Set<Anchors> unlocked();
        void unlock(Anchors a);
        /** Where /hogwarts brings the player back to; null if never travelled. */
        GlobalPos returnPos();
        int stat(String name);
        void addStat(String name, int amount);
        boolean flag(String name);
        void setFlag(String name, boolean value);
        /** Stages, or goals written "stage/goal", whose rewards this player has received. Saved by id, so the list of stages may change between versions. */
        boolean rewarded(String stageOrGoal);
        void markRewarded(String stageOrGoal);
        /** The subject chosen at the end of chapter 2; it receives story XP and opens Lesson 3 early. Null until chosen. */
        Subject favourite();
        void setFavourite(Subject s);
        CompoundTag data(String module);
        void setDirty();
    }

    enum House {
        GRYFFINDOR(0xFFB3202C, 0xFFE0B04A), HUFFLEPUFF(0xFFE3B33B, 0xFF2B2622), RAVENCLAW(0xFF274C8F, 0xFFB08D57), SLYTHERIN(0xFF1F6B45, 0xFFC3CCD1);
        public final int color, accent;
        House(int color, int accent) { this.color = color; this.accent = accent; }
        public String id() { return name().toLowerCase(java.util.Locale.ROOT); }
        public static House byId(String id) { for (House h : values()) if (h.id().equals(id)) return h; return null; }
    }
}
