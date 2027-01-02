package dev.saga.creatures.client;

import com.geckolib.cache.model.GeoBone;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.PerBoneRender;
import com.geckolib.renderer.base.RenderPassInfo;
import com.geckolib.renderer.layer.GeoRenderLayer;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.creatures.Creature;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.layers.EquipmentLayerRenderer;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.EquipmentClientInfo;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

import java.util.function.BiConsumer;

/** Your hat on a pixie, much too big and askew (the bone "hat" says how). Armour is drawn as armour, everything else as the item it is; the same rule as on a player's head. */
final class HatLayer<T extends Creature> extends GeoRenderLayer<T, Void, CreatureRenderer.State> {
    private static final DataTicket<ItemStack> HAT = DataTicket.create("hogwarts_saga_creature_hat", ItemStack.class);
    private static final DataTicket<ItemStackRenderState> MODEL = DataTicket.create("hogwarts_saga_creature_hat_model", ItemStackRenderState.class);
    private static final ItemStackRenderState NONE = new ItemStackRenderState();
    /** A player's head is eight pixels wide, a pixie's not quite four. */
    private static final float SIZE = 0.6f;
    private final ItemModelResolver items; private final EquipmentLayerRenderer armour; private final HumanoidModel<HumanoidRenderState> helmet; private final HumanoidRenderState still = new HumanoidRenderState();

    HatLayer(GeoEntityRenderer<T, CreatureRenderer.State> r, EntityRendererProvider.Context c) { super(r); items = c.getItemModelResolver(); armour = c.getEquipmentRenderer(); helmet = new HumanoidModel<>(c.bakeLayer(ModelLayers.PLAYER_ARMOR.head())); }

    @Override public void addRenderData(T e, Void v, CreatureRenderer.State s, float pt) {
        ItemStack hat = e.getItemBySlot(EquipmentSlot.HEAD); boolean worn = HumanoidArmorLayer.shouldRender(hat, EquipmentSlot.HEAD); s.addGeckolibData(HAT, worn ? hat.copy() : ItemStack.EMPTY);
        ItemStackRenderState m = new ItemStackRenderState(); if (!worn && !hat.isEmpty()) items.updateForLiving(m, hat, ItemDisplayContext.HEAD, e); s.addGeckolibData(MODEL, m);
    }
    @Override public void addPerBoneRender(RenderPassInfo<CreatureRenderer.State> p, BiConsumer<GeoBone, PerBoneRender<CreatureRenderer.State>> out) {
        if (!p.willRender()) return; ItemStack hat = p.renderState().getOrDefaultGeckolibData(HAT, ItemStack.EMPTY); ItemStackRenderState m = p.renderState().getOrDefaultGeckolibData(MODEL, NONE); if (hat.isEmpty() && m.isEmpty()) return;
        p.model().getBone("hat").ifPresent(b -> out.accept(b, (info, bone, c) -> { if (!hat.isEmpty()) armour(info, hat, c); else item(info, m, c); }));
    }
    private void armour(RenderPassInfo<CreatureRenderer.State> p, ItemStack hat, SubmitNodeCollector c) {
        PoseStack s = p.poseStack(); s.pushPose(); s.scale(-SIZE, -SIZE, SIZE);          // vanilla's models hang head down
        armour.renderLayers(EquipmentClientInfo.LayerType.HUMANOID, hat.get(DataComponents.EQUIPPABLE).assetId().orElseThrow(), helmet, still, hat, s, c, p.packedLight(), p.renderState().outlineColor); s.popPose();
    }
    private void item(RenderPassInfo<CreatureRenderer.State> p, ItemStackRenderState m, SubmitNodeCollector c) {
        PoseStack s = p.poseStack(); s.pushPose(); s.scale(SIZE, SIZE, SIZE); s.translate(0, 0.25f, 0); s.scale(0.625f, 0.625f, 0.625f); m.submit(s, c, p.packedLight(), OverlayTexture.NO_OVERLAY, p.renderState().outlineColor); s.popPose();
    }
}
