package dev.saga.core.api;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

/** Ranks 0 Novice, 1 Student, 2 Adept, 3 Expert, 4 Master. Mastery provides it; without mastery every rank is 0 and every factor 1. */
public final class Skills {
    private Skills() {}
    public static final int NOVICE = 0, STUDENT = 1, ADEPT = 2, EXPERT = 3, MASTER = 4;
    public static final int PATH_NONE = 0, PATH_A = 1, PATH_B = 2;

    public interface Provider {
        int rank(ServerPlayer p, Subject s);
        int path(ServerPlayer p, Subject s);
        int xp(ServerPlayer p, Subject s);
        void addXp(ServerPlayer p, Subject s, int amount, String sourceId);
        void note(ServerPlayer p, Subject s, String noteId);
        void setRank(ServerPlayer p, Subject s, int rank);
        double cooldownFactor(ServerPlayer p, String spellId);
        double statFactor(ServerPlayer p, String spellId, String stat);
        boolean startLesson(ServerPlayer p, Subject s, int number);
        boolean startExam(ServerPlayer p, Subject s, int targetRank);
        boolean busy(ServerPlayer p);
        /** Finished Field Notes as bits, in the order of design/notes.json. Core sends it to the client. */
        default int notes(ServerPlayer p, Subject s) { return 0; }
        default boolean passed(ServerPlayer p, Subject s, int lesson) { return false; }
    }
    private static Provider impl = new Provider() {
        public int rank(ServerPlayer p, Subject s) { return 0; }
        public int path(ServerPlayer p, Subject s) { return 0; }
        public int xp(ServerPlayer p, Subject s) { return 0; }
        public void addXp(ServerPlayer p, Subject s, int amount, String sourceId) {}
        public void note(ServerPlayer p, Subject s, String noteId) {}
        public void setRank(ServerPlayer p, Subject s, int rank) {}
        public double cooldownFactor(ServerPlayer p, String spellId) { return 1; }
        public double statFactor(ServerPlayer p, String spellId, String stat) { return 1; }
        public boolean startLesson(ServerPlayer p, Subject s, int number) { return false; }
        public boolean startExam(ServerPlayer p, Subject s, int targetRank) { return false; }
        public boolean busy(ServerPlayer p) { return false; }
    };
    public static void provide(Provider p) { impl = p; }

    public static int getRank(ServerPlayer p, Subject s) { return impl.rank(p, s); }
    /** Specialisation chosen at Expert: PATH_NONE, PATH_A or PATH_B. */
    public static int getPath(ServerPlayer p, Subject s) { return impl.path(p, s); }
    public static int getXp(ServerPlayer p, Subject s) { return impl.xp(p, s); }
    /** sourceId makes one-time XP safe to call twice, e.g. "story:c2_basilisk". Use "use" for the capped practice XP. */
    public static void addXp(ServerPlayer p, Subject s, int amount, String sourceId) { impl.addXp(p, s, amount, sourceId); }
    /** Completes a Field Note (25 XP once). Ids are in DESIGN.md. */
    public static void note(ServerPlayer p, Subject s, String noteId) { impl.note(p, s, noteId); }
    public static int getNotes(ServerPlayer p, Subject s) { return impl.notes(p, s); }
    /** Admin command and tests only. */
    public static void setRank(ServerPlayer p, Subject s, int rank) { impl.setRank(p, s, rank); }
    public static double cooldownFactor(ServerPlayer p, String spellId) { return impl.cooldownFactor(p, spellId); }
    public static double statFactor(ServerPlayer p, String spellId, String stat) { return impl.statFactor(p, spellId, stat); }
    /** Lesson 1 to 3. False if it cannot start; the player has then been told why. */
    public static boolean startLesson(ServerPlayer p, Subject s, int number) { return impl.startLesson(p, s, number); }
    /** True if this lesson has been taken, with the story or without it. */
    public static boolean passed(ServerPlayer p, Subject s, int lesson) { return impl.passed(p, s, lesson); }
    public static boolean startExam(ServerPlayer p, Subject s, int targetRank) { return impl.startExam(p, s, targetRank); }
    /** In a lesson or exam: no travel, no story scenes, no casting outside the lesson. */
    public static boolean busy(ServerPlayer p) { return impl.busy(p); }

    /** Ranks in all nine subjects together that the story alone has given by a chapter. */
    private static final int[] LEARNED = {0, 1, 5, 8, 11, 14, 16, 18, 18};
    /**
     * Players may come to a fight with ten hours of training or with none. ranks: all nine subjects together, the average of those who fight. Above what the story gives, an enemy
     * gets up to half as much health again (less than training adds to the one who fights, so it still pays); below it up to a quarter less.
     */
    public static double strength(double ranks, int chapter) { double d = ranks - LEARNED[Math.clamp(chapter, 0, 8)]; return d >= 0 ? 1 + Math.min(.5, d * .025) : Math.max(.75, 1 + d * .03); }
    public static double strength(java.util.List<ServerPlayer> who, int chapter) {
        if (who.isEmpty()) return 1; double n = 0; for (ServerPlayer p : who) for (Subject s : Subject.values()) n += getRank(p, s); return strength(n / who.size(), chapter);
    }

    /** Best rank among the party; story doors ask this so one player is enough. */
    public static int partyBest(MinecraftServer server, Subject s) {
        return Saga.party(server).stream().mapToInt(p -> getRank(p, s)).max().orElse(0);
    }
    /** True if somebody in the party has any subject at this rank. */
    public static boolean partyHasAny(MinecraftServer server, int rank) {
        for (Subject s : Subject.values()) if (partyBest(server, s) >= rank) return true;
        return false;
    }
    /** Sum over subjects of the best rank in the party. */
    public static int partyTotal(MinecraftServer server) {
        int n = 0; for (Subject s : Subject.values()) n += partyBest(server, s); return n;
    }
}
