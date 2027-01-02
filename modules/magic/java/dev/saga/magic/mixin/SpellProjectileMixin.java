package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.spell.ProjectileSpell;
import dev.saga.magic.*;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.*;

/** Reports hits, keeps the caster known while a spell lands, and leaves the picture to vfx. */
@Mixin(value = SpellProjectileEntity.class, remap = false)
abstract class SpellProjectileMixin {
    @Shadow private ProjectileSpell spell;
    @WrapMethod(method = "onHit")
    private void saga$hit(HitResult result, Operation<Void> original) {
        SpellProjectileEntity self = (SpellProjectileEntity) (Object) this;
        if (Hooks.stopped(self, spell, result)) return;
        CastContext.with(self.getOwner(), () -> original.call(result));
        Hooks.hit(self, spell, result);
    }
    @WrapOperation(method = {"tick", "onHit"}, at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerLevel;sendParticles(Lnet/minecraft/core/particles/ParticleOptions;DDDIDDDD)I"))
    private int saga$particles(ServerLevel l, ParticleOptions p, double x, double y, double z, int n, double dx, double dy, double dz, double v, Operation<Integer> original) { return Hooks.vfx() ? 0 : original.call(l, p, x, y, z, n, dx, dy, dz, v); }
    @WrapWithCondition(method = "onHit", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerLevel;playSound(Lnet/minecraft/world/entity/Entity;DDDLnet/minecraft/sounds/SoundEvent;Lnet/minecraft/sounds/SoundSource;FF)V"))
    private boolean saga$sound(ServerLevel l, Entity e, double x, double y, double z, SoundEvent s, SoundSource c, float v, float p) { return !Hooks.vfx(); }
}
