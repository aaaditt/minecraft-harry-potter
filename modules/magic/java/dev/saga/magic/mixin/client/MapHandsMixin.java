package dev.saga.magic.mixin.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.magic.client.MapHands;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.state.level.*;
import net.minecraft.world.entity.HumanoidArm;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** While the Marauder's Map is open both hands hold it. */
@Mixin(FirstPersonHandsAndItemsRenderer.class)
abstract class MapHandsMixin {
    @Shadow private void renderMapHand(PoseStack ps, SubmitNodeCollector c, int light, HumanoidArm arm, PlayerRenderState s) {}
    @Inject(method = "submitHandsWithItems", at = @At("HEAD"), cancellable = true)
    private void saga$map(float pt, PoseStack ps, SubmitNodeCollector c, PlayerRenderState s, FirstPersonHandsAndItemsRenderState h, CallbackInfo ci) { float f = MapHands.shown(pt); if (f <= 0 || s.avatarRenderState == null) return; ci.cancel(); MapHands.first(f, pt, ps, c, s.avatarRenderState, right -> renderMapHand(ps, c, s.avatarRenderState.lightCoords, right ? HumanoidArm.RIGHT : HumanoidArm.LEFT, s)); }
}
