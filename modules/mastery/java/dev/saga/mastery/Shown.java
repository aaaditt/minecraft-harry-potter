package dev.saga.mastery;

import java.util.UUID;

/** What LessonProp and LessonActor have in common. */
public interface Shown {
    String kind(); int color(); int state(); float size();
    void kind(String k); void color(int c); void state(int s); void size(float s); void viewer(UUID u);
    /** Who may see it at all; null: everybody. */
    void audience(java.util.function.Predicate<net.minecraft.server.level.ServerPlayer> who);
}
