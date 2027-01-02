package dev.saga.story.chapter;

/** All scripts of the story. */
public final class Chapters {
    private Chapters() {}
    private static boolean done;
    public static synchronized void init() {
        if (done) return; done = true;
        Chapter1.init(); Chapter2.init(); Chapter3.init(); Chapter4.init(); Chapter5.init(); Chapter6.init(); Chapter7.init(); dev.saga.story.side.Quests.init();
    }
}
