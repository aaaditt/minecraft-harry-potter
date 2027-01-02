package dev.saga.mastery;

import java.util.LinkedHashSet;
import java.util.Set;

/** The rules of ranks and XP (research/classes-mastery.md section 3). No Minecraft classes, tested by XpTest. */
public final class Xp {
    private Xp() {}
    /** Total XP needed for rank 1 to 4. */
    public static final int[] NEED = {0, 100, 220, 370, 520};
    public static final int NOTE = 25, STORY = 25, USE = 2, USE_CAP = 30, MASTERIES = 3;
    private static final int[] LESSON = {0, 100, 100, 120}, BONUS = {0, 15, 30};

    /** Everything saved about one player and one subject. */
    public static final class Progress {
        public int rank, xp, path, use, notes; /** best grade + 1 of lesson 1 to 3; 0 = not taken */ public final int[] grade = new int[4]; public final int[] tries = new int[5]; public boolean opened;
        public final Set<String> sources = new LinkedHashSet<>();
        public boolean passed(int lesson) { return grade[lesson] > 0; }
    }
    /** XP for passing lesson n with this grade (0 to 2) now: the first pass, then only the difference to the best grade. */
    public static int lessonXp(Progress p, int n, int grade) {
        int old = p.grade[n], bonus = n == 1 ? 0 : BONUS[grade];
        if (old == 0) return LESSON[n] + bonus;
        return n == 1 ? 0 : Math.max(0, bonus - BONUS[old - 1]);
    }
    /** How much of the practice XP still counts. */
    public static int useXp(Progress p, int amount) { return p.rank == 0 || p.rank >= 4 ? 0 : Math.clamp(amount, 0, USE_CAP - p.use); }

    /** CLOSED: the player has not met the teacher yet. No chapter of the story closes anything. */
    public enum Why { OK, CLOSED, LESSON_BEFORE, RANK, XP, SLOTS, DONE }
    /** May lesson n start? met: the player has been to the teacher once. */
    public static Why lesson(Progress p, int n, boolean met) {
        if (!met && p.rank == 0) return Why.CLOSED;
        return n > 1 && !p.passed(n - 1) ? Why.LESSON_BEFORE : Why.OK;
    }
    /** May the exam for rank r start? masteries: how many the player holds; free: the limit is lifted (after the story, or for an Expert in all nine). */
    public static Why exam(Progress p, int r, int masteries, boolean free) {
        if (p.rank >= r) return Why.DONE;
        if (p.rank < r - 1) return Why.RANK;
        if (r < 4 && !p.passed(r)) return Why.LESSON_BEFORE;
        if (p.xp < NEED[r]) return Why.XP;
        if (r == 4 && !free && masteries >= MASTERIES) return Why.SLOTS;
        return Why.OK;
    }

    private static final double[] COOLDOWN = {1, .95, .90, .80, .70}, POWER = {1, 1.05, 1.10, 1.20, 1.30};
    /** Sidestep in seconds, potions, brooms ... by rank. Others read them through Skills.statFactor, see NOTES.md. */
    private static final double[] SIDESTEP = {1, 1, .875, .75, .625}, FLY_SPEED = {1, 1.03, 1.06, 1.10, 1.15}, FLY_TURN = {1, 9.5 / 9, 10 / 9.0, 10.5 / 9, 11 / 9.0}, FLY_LENGTH = {1, 1, 1, 1, 2.5 / 1.5}, FLY_REFILL = {1, .75, .75, .75, .75},
            BREW_TIME = {1, 1, 1.25, 1.25, 1.5}, BREW_HEAL = {1, 1, 1.15, 1.15, 1.3}, CURSE = {1, .9, .8, .65, .5}, BOW = {1, .8, .7, .6, .5};
    public static double cooldown(int rank) { return COOLDOWN[rank]; }
    /** Factor of a spell's own number. radius and creature multipliers never change. */
    public static double power(int rank, String stat) {
        return switch (stat) { case "radius", "acromantula_multiplier", "boss_damage" -> 1; default -> POWER[rank]; };
    }
    public static double sidestep(int rank) { return SIDESTEP[rank]; }
    public static double broom(int rank, String stat) { return switch (stat) { case "speed" -> FLY_SPEED[rank]; case "turn" -> FLY_TURN[rank]; case "boost" -> FLY_LENGTH[rank]; case "refill" -> FLY_REFILL[rank]; case "crash" -> rank >= 3 ? .5 : 1; default -> 1; }; }
    public static double potion(int rank, String stat) { return switch (stat) { case "time" -> BREW_TIME[rank]; case "heal" -> BREW_HEAL[rank]; case "drink" -> rank >= 2 ? .5 : 1; case "bottles" -> rank >= 3 ? 4 / 3.0 : 1; case "radius" -> rank >= 4 ? 1.3 : 1; default -> 1; }; }
    /** Length of dark curses on a player with this Defence rank. */
    public static double curse(int rank) { return CURSE[rank]; }
    public static double bow(int rank) { return BOW[rank]; }
}
