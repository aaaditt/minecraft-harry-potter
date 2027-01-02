package dev.saga.magic.mixin.client;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.client.ModKeys;
import com.mojang.blaze3d.platform.InputConstants;
import dev.saga.core.api.client.Screens;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;

/** FH's "next" and "previous spell" start unbound, and Z opens our spell book. */
@Mixin(value = ModKeys.class, remap = false)
abstract class ModKeysMixin {
    @Unique private static final String KEY = "Lnet/minecraft/client/KeyMapping;<init>(Ljava/lang/String;ILnet/minecraft/client/KeyMapping$Category;)V";
    @ModifyArg(method = "<clinit>", at = @At(value = "INVOKE", target = KEY, ordinal = 0), index = 1) private static int saga$next(int k) { return InputConstants.UNKNOWN.getValue(); }
    @ModifyArg(method = "<clinit>", at = @At(value = "INVOKE", target = KEY, ordinal = 1), index = 1) private static int saga$previous(int k) { return InputConstants.UNKNOWN.getValue(); }
    @WrapOperation(method = "openMenuOnFreshPress", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/Minecraft;setScreenAndShow(Lnet/minecraft/client/gui/screens/Screen;)V"))
    private static void saga$book(Minecraft mc, Screen wheel, Operation<Void> original) { if (Screens.has("spellbook")) Screens.open("spellbook", ""); else original.call(mc, wheel); }
}
