package dev.saga.bosses.client;

import dev.saga.bosses.Note;
import dev.saga.core.api.Saga;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.Ui;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

/** Draws the notes of a fight: a hint, and under it a running count. Below the boss bar and the place of title cards (y 24 to 40). */
final class FightNotes {
    private FightNotes() {}
    private static final int TOP = 44;
    private static Component hint, live; private static long hintFrom, hintTo, liveTo;
    static void take(Note n) { long now = System.currentTimeMillis(); if (n.live()) { live = n.text(); liveTo = now + n.ticks() * 50L; } else { if (!n.text().equals(hint) || now > hintTo) hintFrom = now; hint = n.text(); hintTo = now + n.ticks() * 50L; } }
    static void clear() { hint = live = null; }
    static void init() { HudElementRegistry.attachElementBefore(VanillaHudElements.CHAT, Saga.id("boss_notes"), (g, dt) -> draw(g)); }
    private static void draw(GuiGraphicsExtractor g) {
        if (hint == null && live == null || ClientSaga.hudHidden()) return; long now = System.currentTimeMillis(); int y = TOP;
        if (hint != null) { if (now > hintTo) hint = null; else y = line(g, hint, y, Math.min(Ui.ease((now - hintFrom) / 200f), Math.min(1, (hintTo - now) / 250f)), Ui.HUD_TEXT); }
        if (live != null) { if (now > liveTo) live = null; else line(g, live, y, 1, 0xFFE8C878); }
    }
    private static int line(GuiGraphicsExtractor g, Component t, int y, float a, int color) {
        if (a < 0.05f) return y; Font f = Minecraft.getInstance().font; var rows = f.split(t, Math.min(260, g.guiWidth() - 24)); int w = 0; for (var r : rows) w = Math.max(w, f.width(r)); int x = (g.guiWidth() - w) / 2;
        g.fill(x - 6, y, x + w + 6, y + rows.size() * 10 + 4, fade(Ui.HUD_STRIP, a)); int at = y + 3; for (var r : rows) { g.text(f, r, (g.guiWidth() - f.width(r)) / 2, at, fade(color, a), true); at += 10; } return at + 4;
    }
    private static int fade(int argb, float a) { return Math.round((argb >>> 24) * a) << 24 | argb & 0xFFFFFF; }
}
