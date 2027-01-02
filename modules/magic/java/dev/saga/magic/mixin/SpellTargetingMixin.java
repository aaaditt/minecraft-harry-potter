package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.spell.SpellTargeting;
import net.minecraft.world.entity.Entity;

/** Saga bosses count as bosses for FH's curses. */
@Mixin(value = SpellTargeting.class, remap = false)
abstract class SpellTargetingMixin {
    @ModifyReturnValue(method = "isBoss", at = @At("RETURN"))
    private static boolean saga$boss(boolean boss, Entity e) { return boss || e.entityTags().contains("saga_boss"); }
}
