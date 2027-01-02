package dev.saga.magic.mixin.client;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import dev.saga.magic.client.BroomView;
import net.minecraft.client.Camera;
import org.joml.Quaternionf;

/** Banking and speed on a broom. vfx moves the camera at 1500; this comes before it. */
@Mixin(value = Camera.class, priority = 1400)
abstract class CameraMixin {
    @Shadow @Final private Quaternionf rotation; @Shadow private int matrixPropertiesDirty;
    @Inject(method = "alignWithEntity", at = @At("TAIL"))
    private void saga$roll(float pt, CallbackInfo ci) { float r = BroomView.roll(pt); if (r != 0) { rotation.rotateZ((float) Math.toRadians(r)); matrixPropertiesDirty |= 3; } }
    @ModifyReturnValue(method = "calculateFov", at = @At("RETURN"))
    private float saga$fov(float fov) { return fov + BroomView.fov(); }
}
