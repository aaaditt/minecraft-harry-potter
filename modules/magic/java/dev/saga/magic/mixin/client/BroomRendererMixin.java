package dev.saga.magic.mixin.client;

import com.magicwizard.client.render.*;
import com.magicwizard.entity.BroomEntity;
import dev.saga.magic.client.BroomView;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The barrel roll. */
@Mixin(value = BroomRenderer.class, remap = false)
abstract class BroomRendererMixin {
    @Inject(method = "extractRenderState(Lcom/magicwizard/entity/BroomEntity;Lcom/magicwizard/client/render/BroomRenderState;F)V", at = @At("TAIL"))
    private void saga$spin(BroomEntity b, BroomRenderState s, float pt, CallbackInfo ci) { s.bank += BroomView.spin(b, pt); }
}
