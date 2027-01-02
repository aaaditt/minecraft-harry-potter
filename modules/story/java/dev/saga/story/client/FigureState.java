package dev.saga.story.client;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;

/** Copied once per frame from a person or an enemy. */
final class FigureState extends LivingEntityRenderState {
    Bodies.Look look; int act; float since, swing, aim; boolean armed, flying;
    /** Petrified: 0 all stone to 5 nearly awake, -1 not at all. */
    int stone = -1;
    /** 0 silent, else 1 + mood. */
    int talk;
    /** Moves blinking and breathing apart. */
    int seed;
    /** Free depth under the knees of somebody who sits, in pixels. */
    float drop;
    /** See {@link Sway#read}. */
    final float[] sway = new float[6];
    boolean ghost() { return look.ghost(); }
}
