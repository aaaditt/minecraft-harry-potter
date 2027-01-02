package dev.saga.mastery.client;

/** The numbers behind the skill screen, as the server sent them. Index = Subject.ordinal(). */
public final class Book {
    public int[] rank = new int[9], xp = new int[9], path = new int[9], notes = new int[9], next = new int[9], why = new int[9], when = new int[9], grade = new int[27], here = new int[9];
    /** Friends who are here, and their ranks: nine numbers for each. */
    public String[] mates = {}; public int[] mateRanks = {};
    int mateRank(int mate, int s) { int i = mate * 9 + s; return i < mateRanks.length ? mateRanks[i] : 0; }
    public int masteries, chapter = 1, fav = -1; public boolean free, busy; public String defence = "crane";
    /** Same order as Subject; plain strings, so that the preview test needs no Minecraft. */
    public static final String[] ID = {"charms", "defence", "flying", "potions", "herbology", "creatures", "astronomy", "transfiguration", "duelling"};
    public static final int[] INK = {0xFF7A5200, 0xFF8F2F18, 0xFF1C5A78, 0xFF6B2F68, 0xFF4E5A10, 0xFF5E3A1C, 0xFF343C94, 0xFF1A5F59, 0xFF55497A};
    static final String[] RANK = {"novice", "student", "adept", "expert", "master"}, TEACHER = {"flitwick", "crane", "hooch", "snape", "sprout", "hagrid", "sinistra", "mcgonagall", "flitwick"};
    /** Anchors of the classrooms. */
    static final String[] PLACE = {"charms", "dada", "quidditch", "potions", "greenhouse", "hagrid", "astronomy", "transfiguration", "requirement"};
    String teacher(int s) { return "teacher.hogwarts_saga." + (s == 1 ? defence : TEACHER[s]); }
    /** What the server recommends: a story lesson or a ready exam first, then the favourite, then the first open subject. */
    int best() {
        int b = -1, score = -1;
        for (int i = 0; i < 9; i++) { if (next[i] == 0) continue; int v = (next[i] > 10 ? 40 : 0) + (i == fav ? 20 : 0) + (here[i] == 1 ? 10 : 0) + (4 - rank[i]) * 2 + (rank[i] == 0 ? 3 : 0); if (v > score) { score = v; b = i; } }
        return b;
    }
}
