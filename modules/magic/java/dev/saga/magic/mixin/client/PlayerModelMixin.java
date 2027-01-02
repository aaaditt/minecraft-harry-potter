package dev.saga.magic.mixin.client;

import dev.saga.magic.client.MapHands;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The arms of someone who reads the Marauder's Map. */
@Mixin(PlayerModel.class)
abstract class PlayerModelMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V", at = @At("TAIL"))
    private void saga$map(AvatarRenderState s, CallbackInfo ci) { MapHands.arms((HumanoidModel<?>) (Object) this, s); }
}
