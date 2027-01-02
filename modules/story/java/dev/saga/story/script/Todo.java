package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

/**
 * What a player should do now. The same record makes the line on the HUD, the compass target and the bot in test/ act, so a bot that reaches
 * the end of the story proves that the HUD alone was enough.
 */
public record Todo(Act act, String text, Vec3 at, String id, int done, int goal) {
    public enum Act { WAIT, GO, TALK, USE, CAST, FIGHT, FLY, FOLLOW, SNEAK, LOOK, CHOOSE, LESSON, BOSS }
    public static Todo go(Vec3 at) { return new Todo(Act.GO, null, at, "", 0, 0); }
    public static Todo wait_() { return new Todo(Act.WAIT, null, null, "", 0, 0); }
    public static Todo of(Act a, Vec3 at, String id) { return new Todo(a, null, at, id, 0, 0); }
    public Todo count(int done, int goal) { return new Todo(act, text, at, id, done, goal); }
    public Todo text(String t) { return new Todo(act, t, at, id, done, goal); }
}
