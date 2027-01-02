package dev.saga.forest;

/** The Forbidden Forest: its blocks, the Whomping Willow with the passage below it, the Flying Car and the places to find. The map itself comes from gen/. */
public final class SagaForest {
    private SagaForest() {}
    public static void init() { ForestSounds.init(); ForestBlocks.init(); ForestEntities.init(); Willow.init(); Passage.init(); Places.init(); Car.init(); }
}
