package dev.saga.creatures;

/** Module "creatures": animals, ghosts, elves and students of Hogwarts. */
public final class SagaCreatures {
    private SagaCreatures() {}
    public static void init() { CreatureSounds.init(); Kinds.init(); CreatureItems.init(); Bonds.init(); Residents.init(); Reactions.init(); Sightings.init(); }
}
