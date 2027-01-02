package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.block.CauldronBlock;
import dev.saga.magic.potion.SagaPotions;
import net.minecraft.core.BlockPos;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import com.magicwizard.potion.PotionRecipe;

/** The bottle remembers how well it was brewed; an Expert fills a fourth one. */
@Mixin(value = CauldronBlock.class, remap = false)
abstract class CauldronBlockMixin {
    @WrapOperation(method = "useItemOn", at = @At(value = "INVOKE", target = "Lcom/magicwizard/potion/PotionRecipe;createStack()Lnet/minecraft/world/item/ItemStack;"))
    private ItemStack saga$bottle(PotionRecipe recipe, Operation<ItemStack> original, ItemStack held, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) { return SagaPotions.bottled(player, level, pos, state, recipe, original.call(recipe)); }
}
