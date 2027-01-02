package dev.saga.core.mixin;
import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import java.util.List;
import net.minecraft.server.ServerFunctionLibrary;
import net.minecraft.server.packs.resources.Resource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(ServerFunctionLibrary.class)
abstract class ServerFunctionLibraryMixin {
    @ModifyReturnValue(method = "readLines", at = @At("RETURN"))
    private static List<String> saga$upgradeHpww(List<String> lines, Resource resource) {
        if (!resource.sourcePackId().equals("mr_harry_potterwizardingworld")) return lines;
        return lines.stream().map(l -> l.replace("predicate {condition:", "predicate {type:").replace("swing_animation", "attack_animation")).toList();
    }
}
