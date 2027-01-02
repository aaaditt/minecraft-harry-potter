package dev.saga.magic.mixin.client;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.client.hud.*;

/** FH's elytra noise is replaced by our own wind loop. */
@Mixin(value = BroomWindSoundInstance.class, remap = false)
abstract class BroomClientMixin extends net.minecraft.client.resources.sounds.AbstractSoundInstance {
    private BroomClientMixin(net.minecraft.sounds.SoundEvent e, net.minecraft.sounds.SoundSource s, net.minecraft.util.RandomSource r) { super(e, s, r); }
    @Inject(method = "tick", at = @At("TAIL"))
    private void saga$quiet(CallbackInfo ci) { volume = 0; }
}
