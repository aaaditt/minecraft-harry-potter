package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.spell.ActiveSpells;
import dev.saga.magic.Hooks;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.projectile.Projectile;

@Mixin(value = ActiveSpells.class, remap = false)
abstract class ActiveSpellsMixin {
    @Inject(method = "reflect", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/projectile/Projectile;setOwner(Lnet/minecraft/world/entity/Entity;)V"))
    private static void saga$returned(ServerLevel l, ServerPlayer p, Projectile x, CallbackInfo ci) { Hooks.reflected(l, p, x, false); }
}
