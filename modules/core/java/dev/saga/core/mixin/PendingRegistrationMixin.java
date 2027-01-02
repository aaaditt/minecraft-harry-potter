package dev.saga.core.mixin;
import dev.saga.core.compat.LegacyDataUpgrader;
import com.google.gson.JsonElement;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.packs.resources.Resource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(targets = "net.minecraft.resources.RegistryLoadTask$PendingRegistration")
abstract class PendingRegistrationMixin {
    @ModifyExpressionValue(method = "loadFromResource", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/util/StrictJsonParser;parse(Ljava/io/Reader;)Lcom/google/gson/JsonElement;"))
    private static JsonElement saga$upgradeHpww(JsonElement json, @Local(argsOnly = true) ResourceKey<?> key, @Local(argsOnly = true) Resource resource) {
        return resource.sourcePackId().equals("mr_harry_potterwizardingworld") ? LegacyDataUpgrader.upgrade(key.registry().getPath(), json) : json;
    }
}
