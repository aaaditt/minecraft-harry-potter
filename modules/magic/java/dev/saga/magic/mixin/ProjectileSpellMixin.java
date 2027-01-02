package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.spell.ProjectileSpell;
import dev.saga.magic.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;

/** Every flying spell, from players and from enemies, gets its voice, flash and trail. */
@Mixin(value = ProjectileSpell.class, remap = false)
abstract class ProjectileSpellMixin {
    @Inject(method = "fire", at = @At("HEAD"), cancellable = true)
    private void saga$mute(ServerLevel l, LivingEntity caster, Vec3 dir, SoundSource source, CallbackInfo ci) { if (Hooks.mute(caster)) ci.cancel(); }
    @WrapOperation(method = "fire", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerLevel;addFreshEntity(Lnet/minecraft/world/entity/Entity;)Z"))
    private boolean saga$trail(ServerLevel l, Entity e, Operation<Boolean> original) { boolean ok = original.call(l, e); if (ok) Hooks.fired(l, (ProjectileSpell) (Object) this, (SpellProjectileEntity) e); return ok; }
    @WrapWithCondition(method = "fire", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerLevel;playSound(Lnet/minecraft/world/entity/Entity;DDDLnet/minecraft/sounds/SoundEvent;Lnet/minecraft/sounds/SoundSource;FF)V"))
    private boolean saga$sound(ServerLevel l, Entity e, double x, double y, double z, SoundEvent s, SoundSource c, float v, float p) { return !Hooks.vfx(); }
}
