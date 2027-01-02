package dev.saga.magic.mixin.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.magic.client.Animagi;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Levicorpus hangs people by the ankle; the cloak and the Animagus are drawn differently or not at all. */
@Mixin(LivingEntityRenderer.class)
abstract class LivingRendererMixin {
    @Inject(method = "extractRenderState(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/client/renderer/entity/state/LivingEntityRenderState;F)V", at = @At("TAIL"))
    private void saga$hang(LivingEntity e, LivingEntityRenderState s, float pt, CallbackInfo ci) { if (Animagi.hangs(e)) s.isUpsideDown = true; dev.saga.magic.client.Worn.extract(e, s, pt); }
    @Inject(method = "submit(Lnet/minecraft/client/renderer/entity/state/LivingEntityRenderState;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;Lnet/minecraft/client/renderer/state/level/CameraRenderState;)V", at = @At("HEAD"), cancellable = true)
    private void saga$instead(LivingEntityRenderState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam, CallbackInfo ci) { if (Animagi.submit(s, ps, c, cam)) ci.cancel(); }
}
