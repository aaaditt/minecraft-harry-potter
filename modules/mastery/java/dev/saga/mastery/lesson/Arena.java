package dev.saga.mastery.lesson;

import java.util.List;
import java.util.Random;
import java.util.function.Consumer;

/** All a game may ask of the world. ServerArena answers it in Minecraft, the simulator in test/java answers it without. */
public interface Arena {
    enum Input { SPELL, BOLT, WARD }
    Random rng();
    /** Everything spawned here is removed when the session ends. Kinds are listed in ServerArena.spawn. */
    Prop spawn(String kind, V at);
    void burst(String effect, V at, int color, double scale);
    void beam(V from, V to, int color, int ticks);
    void sound(String id, V at, double volume, double pitch);
    /** Points of a marker, or a layout made up round the room if the map has no such marker. Never empty; the points are floor centres. */
    List<V> path(String marker);
    /** The same spot with the height corrected to the floor there (up to 3 blocks up or down). */
    default V ground(V at) { return at; }
    /** Nothing solid between two points. */
    default boolean sees(V from, V to) { return true; }
    /** Wand against wand with magic's own rules. False: not available, the game uses its own version. */
    boolean struggle(Pupil p, Prop rival, Consumer<Boolean> won);

    interface Prop {
        V pos();
        void pos(V at);
        void yaw(double yaw);
        void look(String kind);
        void color(int argb);
        /** Meaning depends on the kind: pose, lit, awake ... */
        void state(int state);
        int state();
        void scale(double s);
        void label(String key, Object... args);
        /** Only this player sees it; null = everybody. Call it directly after spawn. */
        void only(Pupil p);
        void remove();
    }

    interface Pupil {
        V pos();
        V eye();
        V look();
        boolean sneaking();
        boolean sprinting();
        /** Standing on something, or slow and low over it. */
        boolean landed();
        boolean mounted();
        /** Seats the player on a lent broom ("broom") or on an animal of the lesson. False if it is not possible now. */
        boolean mount(String what, Prop animal);
        void dismount();
        void warp(V at, double yaw);
        /** One spoken or shown line. Key without the "lesson.hogwarts_saga." prefix. */
        void say(String key, Object... args);
        void learn(String spell);
        /** Lends an item for this lesson; it is taken back at the end whatever happens. */
        void lend(String item);
        /** Something carried for the lesson: shown in the free hand, as a prop model of ours. Null = put it away. False: no hand is free, show it some other way. */
        default boolean hold(String model, int color, String label) { return false; }
        /** Ticks of bowing this player needs for a hippogriff (rank dependent, 40 at the start). */
        int bowTicks();
        /** The real cauldron: 0 busy, 1 brewed, 2 ruined, -1 not possible here. First call prepares it. */
        int brew(String recipe, V cauldron);
    }
}
