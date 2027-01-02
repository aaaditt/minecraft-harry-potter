package dev.saga.story.script;

import dev.saga.core.api.Stage;
import dev.saga.core.api.Subject;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.Random;
import java.util.function.IntConsumer;

/**
 * Everything a scene may do to the game. The server implements it (Stagehand); test/ has a second one in which bots play the whole story without Minecraft.
 * Ids of props and people are plain words. Text ids are the headings in gen/text.
 */
public interface World {
    // ---- who and when
    /** Those who follow the story. In a side quest: those who play it. */
    List<Hero> party();
    /** Everybody in Hogwarts, explorers too. */
    default List<Hero> here() { return party(); }
    int now();
    Random rng();
    Stage stage();

    // ---- shared memory, saved
    boolean flag(String name);
    void flag(String name, boolean on);
    /** The small quill "this was remembered", and the flag. */
    default void remember(String name) { flag(name, true); }
    int num(String name);
    void num(String name, int value);

    /** Clears all numbers that begin like this. */
    void forget(String prefix);
    boolean goalDone(String goal);
    void goal(String goal);
    /** The current stage is over. */
    void finish();
    /** What this stage gives at its start; again after a failure. */
    void supply(Hero h);

    // ---- places
    /** All points of a marker, feet positions in the middle of the block. Never empty: an unknown marker gives the anchor of the stage. */
    List<Vec3> path(String marker);
    default Vec3 at(String marker) { return marker.indexOf('#') > 0 ? at0(marker) : path(marker).get(0); }
    /** "marker#2" = its third point. */
    default Vec3 at0(String marker) { return Beats.Inspect.spot(this, marker); }
    /** Where a marker has fewer points than a scene wants: a place to stand around its last one, always the same for the same k (1, 2, ..). */
    default Vec3 beside(String marker, int k) { return ground(path(marker).getLast().add(Math.cos(k * 2.4) * (1.5 + k * .2), 0, Math.sin(k * 2.4) * (1.5 + k * .2))); }
    /** The nearest place to stand, a few blocks around at the most. */
    Vec3 ground(Vec3 near);

    /** The nearest open air for something that floats, a few steps away at the most. */
    default Vec3 air(Vec3 near) { return near; }
    /** Somebody could stand here now: loaded, firm ground, air above it. */
    default boolean room(Vec3 at) { return true; }
    default boolean outside(Vec3 at) { return true; }

    // ---- people (Npcs)
    void place(String who, Vec3 at, Vec3 facing);
    default void place(String who, String marker) { place(who, at(marker), null); }
    void hide(String who);
    /** Null if this person is not on stage. */
    Vec3 where(String who);
    void walk(String who, Vec3 to, double speed);
    /** 0 stand, 1 sit, 2 kneel, 3 lie, 4 wand raised, 5 afraid, 6 stone, 7 arms folded, 8 dance. */
    void pose(String who, int pose);
    /** Lets a person who was moved for a scene go back to the usual place. */
    void release(String who);
    void releaseAll();

    // ---- things
    /** model: an item id or a name from server/Props ("glow", "mark", "smoke" and "none" are lights). label: text id under "label." or null. usable: reacts to use. */
    void prop(String id, String model, Vec3 at, float size, int color, boolean usable, String label);
    /** With a wand in hand a click on this thing casts instead of touching it. */
    default void aim(String id) {}
    void moveProp(String id, Vec3 to);
    void lit(String id, boolean on);
    void drop(String id);
    boolean hasProp(String id);
    void seat(Hero h, String prop);
    void unseat(Hero h);

    // ---- enemies
    /** Kinds: eater, duellist, shade, spider, pixie, grindylow, skrewt, troll, dementor. */
    int foe(String kind, Vec3 at, double health);
    boolean alive(int foe);
    Vec3 foeAt(int foe);
    void dismiss(int foe);
    /** This enemy can be seen through walls. */
    default void shine(int foe) {}
    /** It cannot move from its place for so many ticks, but it still fights. */
    default void hold(int foe, int ticks) {}
    /** Buckbeak dives over this place. */
    default void swoop(Vec3 at) {}

    // ---- words
    void say(List<Hero> to, String scene);
    /** How long a scene takes when it is spoken over play, in ticks. */
    int length(String scene);
    boolean has(String scene);
    /** A conversation in the window. done: the choice, 0 without choices, -1 if the player left. */
    void open(Hero h, String who, String scene, IntConsumer done);
    /** In a conversation now. */
    boolean talking(Hero h);
    void ask(Hero h, String question, int seconds, IntConsumer answer);
    /** One short line over the hotbar, at once: why a click does nothing yet. spell: the id that fills the line, "any" or null. */
    default void tell(Hero h, String text, String spell) {}
    /** Takes back a question of ask() that has become pointless. */
    default void unask(Hero h, String question) {}
    /** Puts somebody who has no broom on a lent one. It is his until he gets off. */
    default void lend(Hero h) {}
    /** Title card; small and large are text ids under "card.". */
    void card(String small, String large);
    void toast(Hero h, String text, String icon);

    // ---- show
    void fx(String burst, Vec3 at, int color, float size);
    void beam(String kind, Vec3 from, Vec3 to, int color, int ticks);
    void sound(String id, Vec3 at, float volume, float pitch);
    /** Ends a long sound for everybody. */
    default void hush(String id) {}
    void screen(Hero h, String effect, int ticks);
    void shake(Vec3 at, float strength, float radius);
    void sky(String mood);
    void time(int time);
    /** Camera flight: x, y, z, yaw, pitch, ticks per key. Skippable. */
    void camera(List<Hero> who, double[]... keys);
    /** Block changes that belong to a scene, such as "brick_wall" or "maze"; off puts everything back, also after a restart. */
    void change(String what, boolean on);

    // ---- moving players
    void hop(Hero h, String marker);
    void hopTo(Hero h, Vec3 to);
    /** A soft push away from a place. */
    void push(Hero h, Vec3 from, double strength);

    // ---- other modules
    boolean lesson(Hero h, Subject s, int n);
    boolean exam(Hero h, Subject s, int rank);
    /** This lesson was taken before, with the story or without it. */
    default boolean passed(Hero h, Subject s, int n) { return false; }
    Subject favourite(Hero h);
    void favourite(Hero h, Subject s);
    /** The person who teaches this subject now. */
    String teacher(Subject s);
    /** 0 cannot start, 1 started or already running. */
    boolean boss(String id, List<Hero> who);
    boolean bossExists(String id);
    boolean bossRunning(String id);
    void xp(Hero h, Subject s, String source);
    void happened(Hero h, String what);
    void points(Hero h, int amount, String reason);
    int rank(Hero h, Subject s);
    /** Tells the caller of WAND_CHOSEN and HOUSE_CHOSEN. */
    void wand(Hero h, String item);
    void sort(Hero h, String house);
}
