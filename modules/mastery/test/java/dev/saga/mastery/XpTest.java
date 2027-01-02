package dev.saga.mastery;

public final class XpTest {
    static int n; static void is(Object a, Object b, String what) { n++; if (!a.equals(b)) throw new AssertionError(what + ": " + a + " instead of " + b); }
    public static void main(String[] a) {
        var p = new Xp.Progress(); is(Xp.lessonXp(p, 1, 0), 100, "lesson 1"); p.grade[1] = 1; is(Xp.lessonXp(p, 1, 2), 0, "lesson 1 again");
        is(Xp.lessonXp(p, 2, 0), 100, "lesson 2"); p.grade[2] = 1; is(Xp.lessonXp(p, 2, 2), 30, "better grade"); p.grade[2] = 3; is(Xp.lessonXp(p, 2, 0), 0, "worse grade"); is(Xp.lessonXp(p, 3, 1), 135, "lesson 3");
        is(Xp.useXp(p, 2), 0, "novice gets no use xp"); p.rank = 1; p.use = 29; is(Xp.useXp(p, 2), 1, "cap");
        // Worst grades, no practice, no story: lessons and eight notes are exactly a Mastery.
        is(100 + 100 + 120 + 8 * Xp.NOTE, Xp.NEED[4], "nobody can be stuck");
        // Story only: Defence after chapter 3, a favourite with three lessons for the chapter 6 door.
        is(100 + 100 + Xp.STORY >= Xp.NEED[2], true, "defence Adept in c3_map"); is(320 + 4 * Xp.STORY >= Xp.NEED[3], true, "favourite Expert in c6");
        p = new Xp.Progress(); is(Xp.lesson(p, 2, true), Xp.Why.LESSON_BEFORE, "order"); is(Xp.lesson(p, 1, false), Xp.Why.CLOSED, "teacher not met"); is(Xp.lesson(p, 1, true), Xp.Why.OK, "first lesson at any time"); p.grade[1] = 1; is(Xp.lesson(p, 2, true), Xp.Why.OK, "ok");
        p.rank = 1; p.xp = 300; is(Xp.exam(p, 2, 0, false), Xp.Why.LESSON_BEFORE, "exam needs lesson"); p.grade[2] = 1; is(Xp.exam(p, 2, 0, false), Xp.Why.OK, "exam"); is(Xp.exam(p, 3, 0, false), Xp.Why.RANK, "one rank at a time"); p.xp = 219; is(Xp.exam(p, 2, 0, false), Xp.Why.XP, "xp");
        p.rank = 3; p.xp = 520; is(Xp.exam(p, 4, 0, false), Xp.Why.OK, "trial at any time"); is(Xp.exam(p, 4, 3, false), Xp.Why.SLOTS, "three masteries"); is(Xp.exam(p, 4, 3, true), Xp.Why.OK, "limit lifted");
        for (int r = 1; r < 5; r++) { is(Xp.cooldown(r) < Xp.cooldown(r - 1), true, "cooldown falls"); is(Xp.power(r, "damage") > Xp.power(r - 1, "damage"), true, "power grows"); is(Xp.power(r, "radius"), 1.0, "radius fixed"); }
        System.out.println(n + " checks passed");
    }
}
