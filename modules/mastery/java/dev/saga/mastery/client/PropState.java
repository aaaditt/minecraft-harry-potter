package dev.saga.mastery.client;

import dev.saga.mastery.Shown;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;

/** Copied once per frame from a prop or figure. */
public class PropState extends EntityRenderState {
    String kind = "", before = ""; int color = -1, state, stateBefore, seed; float size = 1, yaw, since = 99, kindSince = 99, pitch;
    /** Only for the broom of a rider, which is somebody else's model. */
    final ItemStackRenderState item = new ItemStackRenderState();
    void copy(Shown s, float yaw, float age, int stateSince) { kind = s.kind(); color = s.color(); state = s.state(); size = s.size(); this.yaw = yaw; since = Math.max(0, age - stateSince); }
}
