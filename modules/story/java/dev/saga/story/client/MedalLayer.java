package dev.saga.story.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.core.api.Saga;
import dev.saga.story.Medals;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityRenderLayerRegistrationCallback;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.item.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.*;

import java.util.*;

/** Medals on the left side of the chest, over whatever is worn. */
final class MedalLayer extends RenderLayer<AvatarRenderState, HumanoidModel<AvatarRenderState>> {
    private static final Map<String, ItemStack> STACKS = new HashMap<>();
    private final ItemModelResolver items; private final ItemStackRenderState item = new ItemStackRenderState();
    private MedalLayer(RenderLayerParent<AvatarRenderState, HumanoidModel<AvatarRenderState>> p, ItemModelResolver items) { super(p); this.items = items; }
    @SuppressWarnings({"unchecked", "rawtypes"})
    static void init() { LivingEntityRenderLayerRegistrationCallback.EVENT.register((type, r, helper, ctx) -> { if (r instanceof net.minecraft.client.renderer.entity.player.AvatarRenderer<?>) helper.register(new MedalLayer((RenderLayerParent) r, ctx.getItemModelResolver())); }); }
    @Override public void submit(PoseStack ps, SubmitNodeCollector c, int light, AvatarRenderState s, float yaw, float pitch) {
        var level = Minecraft.getInstance().level; if (s.isInvisible || level == null || !(level.getEntity(s.id) instanceof LivingEntity e)) return; String worn = e.getAttachedOrElse(Medals.WORN, ""); if (worn.isEmpty()) return;
        float out = e.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST).isEmpty() ? 2.35f : 3.5f; int i = 0;
        for (String m : worn.split(",")) {
            ItemStack q = STACKS.computeIfAbsent(m, k -> { ItemStack x = new ItemStack(Items.PAPER); x.set(DataComponents.ITEM_MODEL, Saga.id(k)); return x; }); items.updateForNonLiving(item, q, ItemDisplayContext.NONE, e);
            ps.pushPose(); getParentModel().body.translateAndRotate(ps); ps.translate((2.7f - i * 1.7f) / 16, (3.6f + .3f * i) / 16, -out / 16); ps.rotate(Axis.ZP.rotationDegrees(180)); ps.scale(.19f, .19f, .19f); item.submit(ps, c, light, OverlayTexture.NO_OVERLAY, s.outlineColor); ps.popPose(); i++;
        }
    }
}
