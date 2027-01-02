package dev.saga.story;

import dev.saga.story.chapter.Chapters;
import dev.saga.story.server.Director;

/** The story: chapters, people, side quests, the ending. Entry point called by core. */
public final class SagaStory {
    private SagaStory() {}
    public static void init() { Lines.load(); Things.init(); Chapters.init(); Director.init(); }
}
