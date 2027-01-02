package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.entity.*;
import dev.saga.magic.Hooks;
import dev.saga.magic.broom.*;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** The flight model of DESIGN 11.1 in FH's brooms. */
@Mixin(value = BroomEntity.class, remap = false)
abstract class BroomEntityMixin extends Entity implements Brooms.Flying {
    BroomEntityMixin(EntityType<?> t, Level l) { super(t, l); }
    @Shadow private double speed; @Shadow private Input input; @Shadow private double pendingCrashSpeed; @Shadow private float bank; @Shadow private float bankO; @Shadow private Vec3 lastCheckPos;
    @Shadow public abstract BroomType broomType();
    @Unique private final Flight.State saga$state = new Flight.State();
    @Unique private Flight.Handling saga$handling = Flight.Handling.PLAIN;
    @Unique private final Flight.Check saga$check = new Flight.Check();
    @Unique private Vec3 saga$good;
    @Override public Flight.State saga$state() { return saga$state; }
    @Override public void saga$handling(Flight.Handling h) { saga$handling = h; }
    @Override public Flight.Handling saga$handling() { return saga$handling; }

    @Inject(method = "fly", at = @At("HEAD"), cancellable = true)
    private void saga$fly(LivingEntity rider, CallbackInfo ci) {
        ci.cancel();
        double[] r = Brooms.fly((BroomEntity) (Object) this, saga$state, saga$handling, rider, input);
        speed = r[0]; if (r[1] > 0) pendingCrashSpeed = r[1];
    }
    @Inject(method = "updateBank", at = @At("HEAD"), cancellable = true)
    private void saga$bank(CallbackInfo ci) { ci.cancel(); bankO = bank; bank = Flight.bank(bank, Flight.wrap(getYRot() - yRotO), Math.hypot(getX() - xo, getZ() - zo)); saga$state.bankO = bankO; saga$state.bank = bank; }

    /** Dives and boosts are faster than FH's cruise; FH compares with maxSpeed x 3 + 1. */
    @ModifyExpressionValue(method = "serverValidateAndEffects", at = @At(value = "INVOKE", target = "Lcom/magicwizard/entity/BroomType;maxSpeed()D"))
    private double saga$limit(double max) { return max * 2.5; }
    @Inject(method = "serverValidateAndEffects", at = @At("HEAD"))
    private void saga$remember(CallbackInfo ci) { saga$good = lastCheckPos; }
    /** A lag burst never throws the rider off: three violations within a second put the broom back instead. */
    @WrapOperation(method = "serverValidateAndEffects", at = @At(value = "INVOKE", target = "Lcom/magicwizard/entity/BroomEntity;ejectPassengers()V"))
    private void saga$putBack(BroomEntity self, Operation<Void> original) { if (saga$check.strike(level().getGameTime()) && saga$good != null) { Brooms.putBack(self, saga$good); lastCheckPos = saga$good; } }
    @WrapOperation(method = "serverValidateAndEffects", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerLevel;sendParticles(Lnet/minecraft/core/particles/ParticleOptions;DDDIDDDD)I"))
    private int saga$particles(ServerLevel l, ParticleOptions p, double x, double y, double z, int n, double dx, double dy, double dz, double v, Operation<Integer> original) { return Hooks.vfx() ? 0 : original.call(l, p, x, y, z, n, dx, dy, dz, v); }
    @ModifyArg(method = "applyCrash", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerPlayer;hurtServer(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/damagesource/DamageSource;F)Z"), index = 2)
    private float saga$crash(float damage) { return Brooms.crashDamage((BroomEntity) (Object) this, damage); }
}
