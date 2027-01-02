package dev.saga.vfx.mixin.client;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import dev.saga.vfx.client.CameraFx;
import net.minecraft.client.Camera;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Camera scenes and shake, after vanilla (and FH) placed the camera. */
@Mixin(value = Camera.class, priority = 1500)
abstract class CameraMixin implements CameraFx.Access {
    @Shadow private float xRot; @Shadow private float yRot; @Shadow private boolean detached; @Shadow private int matrixPropertiesDirty;
    @Shadow @Final private Quaternionf rotation;
    @Shadow protected abstract void setRotation(float yaw, float pitch);
    @Shadow protected abstract void setPosition(Vec3 pos);
    @Inject(method = "alignWithEntity", at = @At("TAIL"))
    private void saga$move(float pt, CallbackInfo ci) { CameraFx.apply(this, yRot, xRot, pt); }
    @ModifyReturnValue(method = "calculateFov", at = @At("RETURN"))
    private float saga$narrow(float fov, float pt) { return CameraFx.narrow(fov, pt); }
    @Override public void saga$place(Vec3 pos, float yaw, float pitch, boolean apart) { setPosition(pos); setRotation(yaw, pitch); detached = apart; }
    @Override public void saga$turn(float yaw, float pitch, float roll) { setRotation(yaw, pitch); if (roll != 0) { rotation.rotateZ((float) Math.toRadians(roll)); matrixPropertiesDirty |= 3; } }
}
