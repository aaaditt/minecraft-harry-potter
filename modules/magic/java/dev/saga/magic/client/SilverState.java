package dev.saga.magic.client;

import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;

/** One state for all small renderers of this module. */
final class SilverState extends EntityRenderState { String kind = ""; String house = "gryffindor"; void skinHouse(String h) { house = h; } float yaw, pitch, bank, size = 1, alpha = 1; int look; boolean flag, bat; float turn; net.minecraft.world.phys.Vec3 back = net.minecraft.world.phys.Vec3.ZERO; final ItemStackRenderState item = new ItemStackRenderState(), extra = new ItemStackRenderState(); }
