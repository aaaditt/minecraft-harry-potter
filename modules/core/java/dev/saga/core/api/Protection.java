package dev.saga.core.api;

/** Hogwarts cannot be damaged by players or mobs; core enforces that. Our own code changes blocks inside bypass(). Server thread only. */
public final class Protection {
    private Protection() {}
    private static int depth;
    public static void bypass(Runnable change) { depth++; try { change.run(); } finally { depth--; } }
    /** Core's handlers let everything through while this is true. */
    public static boolean bypassed() { return depth > 0; }
}
