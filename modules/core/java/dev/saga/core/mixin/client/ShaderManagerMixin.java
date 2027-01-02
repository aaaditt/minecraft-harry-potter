package dev.saga.core.mixin.client;
import dev.saga.core.compat.TextShaderPatch;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.renderpearl.api.pipeline.ShaderType;
import java.util.*;
import net.minecraft.client.renderer.ShaderManager;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(ShaderManager.class)
abstract class ShaderManagerMixin {
    /** HPWW ships 26.2 shaders that 26.3 cannot compile: take the next pack below it instead (vanilla). */
    @ModifyExpressionValue(method = "loadConfigs", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/server/packs/resources/ResourceManager;listResources(Ljava/lang/String;Lnet/minecraft/server/packs/resources/ResourceManager$Selector;)Ljava/util/Map;"))
    private static Map<Identifier, Resource> saga$skipHpwwShaders(Map<Identifier, Resource> found, @Local(argsOnly = true) ResourceManager manager) {
        Map<Identifier, Resource> out = new LinkedHashMap<>();
        found.forEach((id, res) -> {
            if (res.sourcePackId().equals("mr_harry_potterwizardingworld")) {
                List<Resource> stack = manager.getResourceStack(id);          // lowest priority first
                res = null;
                for (Resource r : stack) if (!r.sourcePackId().equals("mr_harry_potterwizardingworld")) res = r;
            }
            if (res != null) out.put(id, res);
        });
        return out;
    }

    /** Re-adds the one effect HPWW needs: its HP readout sits inside the frame above the wheel. */
    @ModifyExpressionValue(method = "loadShader", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/server/packs/resources/Resource;readAllAsString()Ljava/lang/String;"))
    private static String saga$liftHpText(String src, @Local(argsOnly = true) Identifier location, @Local(argsOnly = true) ShaderType type) {
        return type == ShaderType.VERTEX && location.getPath().equals("shaders/core/text.vsh") ? TextShaderPatch.vertex(src) : src;
    }
}
