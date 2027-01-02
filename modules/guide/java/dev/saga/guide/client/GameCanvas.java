package dev.saga.guide.client;

import dev.saga.core.api.Saga;
import dev.saga.guide.client.ui.Canvas;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.PlayerFaceExtractor;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ResolvableProfile;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Draws with the game's own GUI. g is null while only measuring. */
final class GameCanvas implements Canvas {
    private static final Map<String, Identifier> SPRITES = new HashMap<>();
    private static final Map<String, Identifier> ART = new HashMap<>();
    private static final Map<String, ItemStack> ITEMS = new HashMap<>();
    private static final Map<String, ResolvableProfile> PROFILES = new HashMap<>();
    private final GuiGraphicsExtractor g; private final Minecraft mc = Minecraft.getInstance();
    GameCanvas(GuiGraphicsExtractor g) { this.g = g; }

    @Override public int w() { return g == null ? mc.getWindow().getGuiScaledWidth() : g.guiWidth(); }
    @Override public int h() { return g == null ? mc.getWindow().getGuiScaledHeight() : g.guiHeight(); }
    @Override public void fill(int x0, int y0, int x1, int y1, int c) { if (x1 > x0 && y1 > y0 && c >>> 24 != 0) g.fill(x0, y0, x1, y1, c); }
    @Override public void sprite(String n, int x, int y, int w, int h, int c) { if (w > 0 && h > 0 && c >>> 24 != 0) g.blitSprite(RenderPipelines.GUI_TEXTURED, SPRITES.computeIfAbsent(n, k -> Saga.id("ui/" + k)), x, y, w, h, c); }
    @Override public void art(String n, int x, int y, int w, int h, int c) { if (w > 0 && h > 0 && c >>> 24 != 0) g.blit(RenderPipelines.GUI_TEXTURED, ART.computeIfAbsent(n, k -> Saga.id("textures/gui/art/" + k + ".png")), x, y, 0, 0, w, h, 1, 1, 1, 1, c); }
    @Override public void text(FormattedCharSequence s, int x, int y, int c, boolean shadow) { if (c >>> 24 > 4) g.text(mc.font, s, x, y, c, shadow); }
    @Override public int width(FormattedText t) { return mc.font.width(t); }
    @Override public List<FormattedCharSequence> split(FormattedText t, int w) { return mc.font.split(t, w); }
    @Override public void item(String id, int x, int y) {
        ItemStack s = ITEMS.computeIfAbsent(id, k -> { Identifier i = Identifier.tryParse(k); return i == null ? ItemStack.EMPTY : new ItemStack(BuiltInRegistries.ITEM.getOptional(i).orElse(Items.PAPER)); });
        if (!s.isEmpty()) g.fakeItem(s, x, y);
    }
    @Override public void face(Face f, int x, int y, int size) {
        if (f.uuid().isEmpty()) { // Ottilie, or a friend who has no picture: copper hair, kind face
            int u = Math.max(1, size / 8); g.fill(x, y, x + size, y + size, 0xFFE8C2A0); g.fill(x, y, x + size, y + 2 * u, 0xFFB4622E); g.fill(x, y, x + u, y + 5 * u, 0xFFB4622E); g.fill(x + size - u, y, x + size, y + 5 * u, 0xFFB4622E);
            g.fill(x + 2 * u, y + 4 * u, x + 3 * u, y + 5 * u, 0xFF2E2118); g.fill(x + size - 3 * u, y + 4 * u, x + size - 2 * u, y + 5 * u, 0xFF2E2118); return;
        }
        java.util.UUID id; try { id = java.util.UUID.fromString(f.uuid()); } catch (IllegalArgumentException e) { return; }
        PlayerInfo info = mc.getConnection() == null ? null : mc.getConnection().getPlayerInfo(id);
        if (info != null) PlayerFaceExtractor.extractRenderState(g, info.getSkin(), x, y, size);
        else PlayerFaceExtractor.extractRenderState(g, PROFILES.computeIfAbsent(f.uuid(), k -> ResolvableProfile.createUnresolved(id)), x, y, size);
    }
    @Override public boolean portrait(int entity, int x0, int y0, int x1, int y1) {
        if (mc.level == null || !(mc.level.getEntity(entity) instanceof LivingEntity e) || e.isInvisible()) return false;
        float h = Math.max(0.4f, e.getBbHeight()); int scale = Math.round(Math.clamp(52 / Math.min(h, 2.4f) * (h > 1.2f ? 1.55f : 0.9f), 8, 90));
        float lift = h > 1.2f ? h * 0.30f : 0; g.enableScissor(x0, y0, x1, y1);
        InventoryScreen.extractEntityInInventoryFollowsMouse(g, x0, y0, x1, y1, scale, lift, (x0 + x1) / 2f + 18, (y0 + y1) / 2f + 4, e); g.disableScissor(); return true;
    }
    @Override public void push() { g.pose().pushMatrix(); }
    @Override public void move(float x, float y) { g.pose().translate(x, y); }
    @Override public void scale(float s) { g.pose().scale(s, s); }
    @Override public void turn(float r) { g.pose().rotate(r); }
    @Override public void pop() { g.pose().popMatrix(); }
    @Override public void clip(int x0, int y0, int x1, int y1) { g.enableScissor(x0, y0, x1, y1); }
    @Override public void unclip() { g.disableScissor(); }
    @Override public void above() { g.nextStratum(); }
}
