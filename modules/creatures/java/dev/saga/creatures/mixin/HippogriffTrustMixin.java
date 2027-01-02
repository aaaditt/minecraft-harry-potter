package dev.saga.creatures.mixin;

import com.magicwizard.entity.HippogriffEntity;
import dev.saga.creatures.Bonds;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = HippogriffEntity.class, remap = false)
abstract class HippogriffTrustMixin {
    @Inject(method = "trust", at = @At("TAIL")) private void saga$trusted(Player p, CallbackInfo ci) { if (p instanceof ServerPlayer s) Bonds.hippogriff(s, (HippogriffEntity) (Object) this); }
}
