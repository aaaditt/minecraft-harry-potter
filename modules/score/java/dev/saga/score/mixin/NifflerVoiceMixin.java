package dev.saga.score.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.magicwizard.entity.NifflerEntity;
import dev.saga.score.SagaScore;
import net.minecraft.sounds.SoundEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** A voice of its own instead of a borrowed animal's. */
@Mixin(value = NifflerEntity.class, remap = false)
abstract class NifflerVoiceMixin {
    @ModifyReturnValue(method = "getAmbientSound", at = @At("RETURN")) private SoundEvent score$voice(SoundEvent old) { return SagaScore.sound("creature.niffler"); }
    @ModifyReturnValue(method = "getHurtSound", at = @At("RETURN")) private SoundEvent score$hurt(SoundEvent old) { return SagaScore.sound("creature.niffler_squeak"); }
    @ModifyReturnValue(method = "getDeathSound", at = @At("RETURN")) private SoundEvent score$death(SoundEvent old) { return SagaScore.sound("creature.niffler_squeak"); }
}
