package dev.saga.creatures.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.magicwizard.entity.NifflerEntity;
import dev.saga.creatures.Bonds;
import dev.saga.creatures.CreatureItems;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Shaking a niffler that has something in its pouch counts as giving it back; a button is as good as a coin. */
@Mixin(value = NifflerEntity.class, remap = false)
abstract class NifflerMixin {
    @Inject(method = "shake", at = @At("HEAD")) private void saga$shaken(ServerLevel l, Vec3 to, CallbackInfo ci) {
        NifflerEntity n = (NifflerEntity) (Object) this; if (n.loot().stream().allMatch(s -> s.is(CreatureItems.BUTTON))) return;
        for (ServerPlayer p : l.players()) if (p.position().distanceToSqr(to) < 9) Bonds.niffler(p);
    }
    @ModifyReturnValue(method = "isShiny", at = @At("RETURN")) private static boolean saga$button(boolean shiny, ItemStack s) { return shiny || s.is(CreatureItems.BUTTON); }
}
