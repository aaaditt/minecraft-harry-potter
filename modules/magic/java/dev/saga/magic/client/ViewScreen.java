package dev.saga.magic.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.saga.core.api.Saga;
import dev.saga.magic.Net;
import dev.saga.magic.client.ui.View;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.narration.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.*;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;

/** Shows one View and passes mouse, keys and narration on. */
public final class ViewScreen extends Screen {
    public final View view; private final long opened = System.currentTimeMillis();
    public ViewScreen(View v) { super(Component.translatable(v.title())); view = v; }
    static void show(View v) { Minecraft.getInstance().gui.setScreen(new ViewScreen(v)); }
    /** The open view if it is of this kind, else null. */
    static <T extends View> T open(Class<T> k) { return Minecraft.getInstance().gui.screen() instanceof ViewScreen s && k.isInstance(s.view) ? k.cast(s.view) : null; }
    static void send(String op, CompoundTag t) { if (ClientPlayNetworking.canSend(Net.ToServer.TYPE)) ClientPlayNetworking.send(new Net.ToServer(op, t)); }
    static void play(String id, float pitch) { BuiltInRegistries.SOUND_EVENT.getOptional(id.indexOf(':') >= 0 ? Identifier.parse(id) : Saga.id(id)).ifPresent(s -> Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(s, pitch))); }
    static void setup() { View.out = new View.Out() {
        @Override public void send(String op, CompoundTag t) { ViewScreen.send(op, t); } @Override public void close() { if (Minecraft.getInstance().gui.screen() instanceof ViewScreen) Minecraft.getInstance().gui.setScreen(null); } @Override public void sound(String id, float p) { play(id, p); } }; }

    @Override public boolean isPauseScreen() { return false; }
    @Override public void removed() { view.closed(); GameCanvas.forget(); super.removed(); }
    @Override public void extractRenderState(GuiGraphicsExtractor g, int mx, int my, float pt) { view.draw(new GameCanvas(g, font), width, height, mx, my, (System.currentTimeMillis() - opened) / 1000f); super.extractRenderState(g, mx, my, pt); }
    private boolean act(View.Hit h) { if (h == null) return false; play("minecraft:ui.button.click", 1.3f); view.act(h.action(), h.n()); triggerImmediateNarration(true); return true; }
    @Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) { view.focus = -1; return e.button() == 0 && act(view.at(e.x(), e.y())) || super.mouseClicked(e, twice); }
    @Override public boolean mouseReleased(MouseButtonEvent e) { view.released((int) e.x(), (int) e.y()); return super.mouseReleased(e); }
    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) { if (dy == 0) return false; view.scroll(dy > 0 ? -1 : 1); return true; }
    @Override public boolean charTyped(CharacterEvent e) { StringBuilder b = view.typing(); if (b == null || !e.isAllowedChatCharacter()) return super.charTyped(e); if (b.length() < view.limit()) b.append(e.codepointAsString()); return true; }
    @Override public boolean keyPressed(KeyEvent e) {
        int k = e.key(), n = view.hits.size(); StringBuilder b = view.typing();
        if (e.isEscape()) { onClose(); return true; }
        if (b != null) {
            if (k == InputConstants.KEY_BACKSPACE) { if (!b.isEmpty()) b.setLength(b.offsetByCodePoints(b.length(), -1)); return true; } if (e.isPaste()) { String s = minecraft.keyboardHandler.getClipboard(); b.append(net.minecraft.util.StringUtil.filterText(s, view.lines())); if (b.length() > view.limit()) b.setLength(view.limit()); return true; }
            if (k == InputConstants.KEY_RETURN) { if (view.lines()) { if (b.length() < view.limit()) b.append('\n'); } else view.typed(); return true; } if (k != InputConstants.KEY_TAB) return true;
        }
        int[] digits = {InputConstants.KEY_1, InputConstants.KEY_2, InputConstants.KEY_3, InputConstants.KEY_4}; for (int i = 0; i < 4; i++) if (k == digits[i] && view.digit(i + 1)) return true;
        if (k == InputConstants.KEY_PAGEUP || k == InputConstants.KEY_PAGEDOWN) { view.scroll(k == InputConstants.KEY_PAGEUP ? -1 : 1); return true; }
        if (k == InputConstants.KEY_UP && view.arrow(-1) || k == InputConstants.KEY_DOWN && view.arrow(1)) return true;
        if (n > 0) { boolean back = k == InputConstants.KEY_LEFT || k == InputConstants.KEY_UP || k == InputConstants.KEY_TAB && e.hasShiftDown(); if (back || k == InputConstants.KEY_RIGHT || k == InputConstants.KEY_DOWN || k == InputConstants.KEY_TAB) { view.focus = Math.floorMod(view.focus + (back ? view.focus < 0 ? 0 : -1 : 1), n); triggerImmediateNarration(true); return true; } if (e.isSelection() && view.focused() != null) return act(view.focused()); }
        if (Input.bookKey(e) && view instanceof dev.saga.magic.client.ui.BookView) { onClose(); return true; } return super.keyPressed(e);
    }
    @Override protected void updateNarrationState(NarrationElementOutput o) { o.add(NarratedElementType.TITLE, getTitle()); if (view.focused() != null) o.add(NarratedElementType.POSITION, Component.literal(view.focused().label())); }
}
