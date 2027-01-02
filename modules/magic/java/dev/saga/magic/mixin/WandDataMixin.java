package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.item.*;
import dev.saga.magic.spell.SagaSpells;
import java.util.*;

/** Every wand can cast our spells; the dark four stay as FH set them. */
@Mixin(value = WandData.class, remap = false)
abstract class WandDataMixin {
    @Shadow private static volatile Map<String, WandSpells> current;
    @Inject(method = {"reload", "resetToDefaults"}, at = @At("TAIL"))
    private static void saga$wands(CallbackInfo ci) { current = SagaSpells.onWands(current); }
}
