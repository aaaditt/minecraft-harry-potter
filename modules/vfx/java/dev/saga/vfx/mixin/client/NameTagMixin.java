package dev.saga.vfx.mixin.client;

import dev.saga.core.api.client.ClientSaga;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Whoever is speaking has his name on the page already; the camera stands so close that the one over his head would fill the screen. */
@Mixin(EntityRenderer.class)
abstract class NameTagMixin {
    @Inject(method = "extractRenderState", at = @At("TAIL"))
    private void saga$speaker(Entity e, EntityRenderState s, float pt, CallbackInfo ci) { int who = ClientSaga.speaker(); if (who >= 0 && e.level().getEntity(who) == e) s.nameTag = null; }
}
