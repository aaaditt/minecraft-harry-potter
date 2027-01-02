package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.potion.PotionRecipe;
import com.magicwizard.item.BrewedPotionItem;
import dev.saga.magic.potion.SagaPotions;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Heals and lasts by the brewer's rank and by the quality of the brew. */
@Mixin(value = BrewedPotionItem.class, remap = false)
abstract class BrewedPotionMixin {
    @WrapOperation(method = "finishUsingItem", at = @At(value = "INVOKE", target = "Lcom/magicwizard/potion/PotionRecipe;apply(Lnet/minecraft/world/entity/LivingEntity;)V"))
    private void saga$apply(PotionRecipe recipe, LivingEntity who, Operation<Void> original, ItemStack stack, Level level, LivingEntity entity) { SagaPotions.drink(recipe, who, stack); }
}
