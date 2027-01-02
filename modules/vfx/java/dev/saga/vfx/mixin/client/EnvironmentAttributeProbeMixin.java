package dev.saga.vfx.mixin.client;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.llamalad7.mixinextras.sugar.Local;
import dev.saga.vfx.client.Mood;
import net.minecraft.world.attribute.EnvironmentAttribute;
import net.minecraft.world.attribute.EnvironmentAttributeProbe;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** Sky moods: colours of sky, fog, clouds and light, all from this one place. */
@Mixin(EnvironmentAttributeProbe.class)
abstract class EnvironmentAttributeProbeMixin {
    @ModifyReturnValue(method = "getValue", at = @At("RETURN"))
    private <V> V saga$mood(V value, @Local(argsOnly = true) EnvironmentAttribute<V> attribute) { return Mood.change((EnvironmentAttributeProbe) (Object) this, attribute, value); }
}
