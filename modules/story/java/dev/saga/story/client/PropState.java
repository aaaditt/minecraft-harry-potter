package dev.saga.story.client;

import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;

/** Copied once per frame from a thing of a scene. */
final class PropState extends EntityRenderState {
    String model = "none"; dev.saga.story.server.Props.Kind kind; int color; float size, yaw, time, touched, moved, scale, mid, swing; boolean usable, lit, spell;
    final ItemStackRenderState item = new ItemStackRenderState(), leg = new ItemStackRenderState(), throat = new ItemStackRenderState(); EntityRenderState creature;
}
