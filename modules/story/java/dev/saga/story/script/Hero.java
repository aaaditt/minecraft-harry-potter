package dev.saga.story.script;

import dev.saga.core.api.SagaState;
import net.minecraft.world.phys.Vec3;

import java.util.UUID;

/** One player as the scripts see them. */
public interface Hero {
    UUID id();
    String name();
    Vec3 pos();
    default Vec3 eye() { return pos().add(0, sneaking() ? 1.27 : 1.62, 0); }
    Vec3 look();
    boolean sneaking();
    boolean sprinting();
    /** Under the Cloak of Invisibility: guards look through this player. */
    default boolean unseen() { return false; }
    /** On a broom or a winged creature. */
    boolean flying();
    /** "wand", "house", "broom", "spell:&lt;id&gt;", "item:&lt;ns:path&gt;", "adept:any", "expert:any". */
    boolean has(String what);
    SagaState.House house();
    /** A reward string as in design/stages.json. */
    void give(String reward);
    void take(String item, int count);
    /** Saved with the player. */
    boolean flag(String name);
    void flag(String name, boolean on);
    int stat(String name);
    void stat(String name, int value);
    /** Out of the world, in a boss fight or in a lesson: scenes do not wait for this player. */
    boolean busy();
}
