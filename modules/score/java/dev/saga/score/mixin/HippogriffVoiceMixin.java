package dev.saga.score.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.magicwizard.entity.HippogriffEntity;
import dev.saga.score.SagaScore;
import net.minecraft.sounds.SoundEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** A voice of its own instead of a borrowed animal's. */
@Mixin(value = HippogriffEntity.class, remap = false)
abstract class HippogriffVoiceMixin {
    @ModifyReturnValue(method = "getAmbientSound", at = @At("RETURN")) private SoundEvent score$voice(SoundEvent old) { return SagaScore.sound("creature.hippogriff"); }
    @ModifyReturnValue(method = "getHurtSound", at = @At("RETURN")) private SoundEvent score$hurt(SoundEvent old) { return SagaScore.sound("creature.hippogriff_cry"); }
    @ModifyReturnValue(method = "getDeathSound", at = @At("RETURN")) private SoundEvent score$death(SoundEvent old) { return SagaScore.sound("creature.hippogriff_cry"); }
}
