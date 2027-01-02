package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.gen.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.potion.*;
import java.util.*;
import net.minecraft.world.item.Item;

@Mixin(value = PotionRecipes.class, remap = false)
public interface PotionRecipesMixin {
    @Accessor("ITEMS") static Map<String, Item> saga$items() { throw new AssertionError(); }
    @Accessor("builtIn") static List<PotionRecipe> saga$builtIn() { throw new AssertionError(); }
    @Accessor("builtIn") static void saga$setBuiltIn(List<PotionRecipe> l) { throw new AssertionError(); }
    @Accessor("recipes") static void saga$setRecipes(List<PotionRecipe> l) { throw new AssertionError(); }
}
