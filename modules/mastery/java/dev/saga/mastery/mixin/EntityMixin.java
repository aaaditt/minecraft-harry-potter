package dev.saga.mastery.mixin;

import dev.saga.mastery.Stuck;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;

@Mixin(Entity.class)
abstract class EntityMixin {
    @ModifyVariable(method = "makeStuckInBlock", at = @At("HEAD"), argsOnly = true)
    private Vec3 saga$ease(Vec3 hold) { return Stuck.ease((Entity) (Object) this, hold); }
}
