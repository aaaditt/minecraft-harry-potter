package dev.saga.mastery.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.saga.mastery.Net;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.narration.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.*;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;

/** Skills: opened by the menu (Screens "skills"), by teachers and at the first rank. Mouse, wheel or keyboard. */
public final class SkillScreen extends Screen {
    static Book book = new Book();
    final SkillView view = new SkillView(); private long opened = System.currentTimeMillis();

    SkillScreen(int subject) { super(Component.translatable("mastery.hogwarts_saga.screen.title")); show(subject); send(Net.Do.REFRESH, 0, 0); }
    private void show(int s) { view.subject = s; view.notes = false; view.focus = -1; opened = System.currentTimeMillis(); if (s >= 0) view.node = Math.min(book.rank[s], 2) + (book.rank[s] >= 3 ? 1 + (book.path[s] == 2 ? 1 : 0) : 0); }
    static void send(Net.Do d, int subject, int arg) { if (ClientPlayNetworking.canSend(Net.Action.TYPE)) ClientPlayNetworking.send(new Net.Action(d.ordinal(), subject, arg)); }

    @Override public boolean isPauseScreen() { return false; }
    @Override public void extractRenderState(GuiGraphicsExtractor g, int mx, int my, float pt) {
        view.book = book; view.open = dev.saga.core.api.client.Ui.ease((System.currentTimeMillis() - opened) / 200f); view.draw(new GameCanvas(g, font), width, height, mx, my, (System.currentTimeMillis() % 1_000_000) / 1000f);
        super.extractRenderState(g, mx, my, pt);
    }
    private boolean act(SkillView.Hit h) {
        if (h == null) return false; minecraft.getSoundManager().play(net.minecraft.client.resources.sounds.SimpleSoundInstance.forUI(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.ui.page")), 1)); String[] a = h.action().split(":"); int n = a.length > 1 ? Integer.parseInt(a[1]) : 0;
        switch (a[0]) {
            case "subject", "open" -> { view.shown = n; show(n); } case "back" -> { view.shown = view.subject; show(-1); } case "node" -> { view.node = n; view.notes = false; } case "notes" -> view.notes = !view.notes;
            case "begin" -> { send(Net.Do.BEGIN, n, book.next[n]); onClose(); } case "track" -> { send(Net.Do.TRACK, n, 0); onClose(); } case "travel" -> { send(Net.Do.TRAVEL, n, 0); onClose(); }
            case "path" -> send(Net.Do.PATH, view.subject, n); case "leave" -> { send(Net.Do.LEAVE, 0, 0); onClose(); } default -> {}
        }
        triggerImmediateNarration(true); return true;
    }
    @Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) { return e.button() == 0 && act(view.at(e.x(), e.y())) || super.mouseClicked(e, twice); }
    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) { if (dy == 0) return false; int d = -(int) Math.signum(dy); if (view.subject >= 0) { show(Math.floorMod(view.subject + d, 9)); return true; } return focus(Math.floorMod((view.focus >= 0 && view.focus < 9 ? view.focus : view.shown) + d, 9)); }
    @Override public boolean keyPressed(KeyEvent e) {
        int k = e.key(), n = view.hits.size();
        if (k == InputConstants.KEY_ESCAPE && view.subject >= 0) { view.shown = view.subject; show(-1); return true; }
        if (n > 0) {
            if (k == InputConstants.KEY_TAB || k == InputConstants.KEY_RIGHT) return focus((view.focus + 1) % n); if (k == InputConstants.KEY_LEFT) return focus(Math.floorMod(view.focus - 1, n));
            if (k == InputConstants.KEY_DOWN) return focus(view.subject < 0 && view.focus < 9 ? Math.min(n - 1, 9) : Math.min(n - 1, view.focus + 1)); if (k == InputConstants.KEY_UP) return focus(view.subject < 0 && view.focus == 9 ? Math.max(0, view.shown) : Math.max(0, view.focus - 1));
            if ((k == InputConstants.KEY_RETURN || k == InputConstants.KEY_SPACE) && view.focused() != null) return act(view.focused());
        }
        return super.keyPressed(e);
    }
    private boolean focus(int i) { view.focus = i; triggerImmediateNarration(true); return true; }
    @Override protected void updateNarrationState(NarrationElementOutput out) { out.add(NarratedElementType.TITLE, getTitle()); if (view.focused() != null) out.add(NarratedElementType.POSITION, Component.literal(view.focused().label())); }
}
