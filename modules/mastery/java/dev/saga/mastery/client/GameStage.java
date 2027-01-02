package dev.saga.mastery.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.Saga;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.item.*;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.Identifier;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.DyedItemColor;

import java.util.*;

/** Draws in the game. Every piece is an item model; each is looked up once and kept until the resources are loaded again. */
final class GameStage implements Stage {
    private record Key(String model, int color) {}
    private static final Map<Key, ItemStackRenderState> READY = new HashMap<>();
    /** The renderers are made anew whenever resource packs change; what was looked up before belongs to the old models. */
    static void forget() { READY.clear(); }
    private final PoseStack ps; private final SubmitNodeCollector to; private final CameraRenderState cam; private final int light, outline;
    GameStage(PoseStack ps, SubmitNodeCollector to, CameraRenderState cam, int light, int outline) { this.ps = ps; this.to = to; this.cam = cam; this.light = light; this.outline = outline; }

    static ItemStack stack(String model, int color) { ItemStack s = new ItemStack(Items.PAPER); s.set(DataComponents.ITEM_MODEL, Saga.id(model)); if (color != -1) s.set(DataComponents.DYED_COLOR, new DyedItemColor(color & 0xFFFFFF)); return s; }
    private static ItemStackRenderState ready(String model, int color) {
        if (READY.size() > 600) READY.clear();
        return READY.computeIfAbsent(new Key(model, color), k -> { ItemStackRenderState s = new ItemStackRenderState(); Minecraft mc = Minecraft.getInstance(); mc.getItemModelResolver().updateForTopItem(s, stack(model, color), ItemDisplayContext.NONE, mc.level, null, 0); return s; });
    }
    public PoseStack ps() { return ps; }
    public CameraRenderState cam() { return cam; }
    public void piece(String model, int color, boolean bright) { ready(model, color).submit(ps, to, bright ? LightCoordsUtil.FULL_BRIGHT : light, OverlayTexture.NO_OVERLAY, outline); }
    public void light(Glow.Shape s) { Glow.submit(ps, to, s); }
    public void body(Folk.Body b, PropState s, Identifier skin, boolean clear, int tint) { to.submitModel(b, s, ps, clear ? RenderTypes.entityTranslucent(skin) : RenderTypes.entityCutout(skin), light, OverlayTexture.NO_OVERLAY, tint, null, outline); }
}
