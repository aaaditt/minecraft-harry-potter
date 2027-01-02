package dev.saga.core.mixin;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** The handbook of The Four Houses is still given to everybody, but without a line in chat in the first seconds of the story. */
@Mixin(targets = "com.magicwizard.book.WizardBook", remap = false)
abstract class WizardBookMixin {
    @WrapWithCondition(method = "giveIfNew", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ServerPlayer;sendSystemMessage(Lnet/minecraft/network/chat/Component;)V"))
    private static boolean saga$quietBook(ServerPlayer p, Component text) { return false; }
}
