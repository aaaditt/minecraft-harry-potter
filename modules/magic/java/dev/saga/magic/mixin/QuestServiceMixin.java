package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.quest.QuestService;
import com.magicwizard.spell.Spell;
import dev.saga.core.api.SagaEvents;
import net.minecraft.server.level.ServerPlayer;

/** FH calls this after a cast succeeded and its cooldown was stored. */
@Mixin(value = QuestService.class, remap = false)
abstract class QuestServiceMixin {
    @Inject(method = "onCast", at = @At("HEAD"))
    private static void saga$cast(ServerPlayer p, Spell s, CallbackInfo ci) { SagaEvents.SPELL_CAST.invoker().on(p, s.id()); }
}
