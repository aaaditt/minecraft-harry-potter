package dev.saga.core.api.client;

import dev.saga.core.api.Saga;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;

/** One look for every saga screen. Colours and sprites are in DESIGN.md 14; guide draws the sprites, mastery, magic and guide use them. */
public final class Ui {
    private Ui() {}
    public static final int PARCHMENT = 0xFFE9DBB8, PARCHMENT_SHADE = 0xFFCDB98C, INK = 0xFF2E2118, INK_FADED = 0xFF6B5540, WAX = 0xFF8E2F2A;
    /** Ornament and titles at double size only: as small text on parchment it is unreadable (contrast 2.2). */
    public static final int GOLD = 0xFFB98B3E;
    /** Over the open world: light text with shadow on this strip, never a parchment slab. */
    public static final int HUD_STRIP = 0x66100C0A, HUD_TEXT = 0xFFF3E9D2, HUD_FADED = 0xFFC9BDA4;
    public static final Identifier PANEL = Saga.id("ui/panel"), BUTTON = Saga.id("ui/button"), BUTTON_HOVER = Saga.id("ui/button_hover"), TAB = Saga.id("ui/tab"),
            TOOLTIP = Saga.id("ui/tooltip"), SCROLLBAR = Saga.id("ui/scrollbar"), SEAL = Saga.id("ui/seal"), DIVIDER = Saga.id("ui/divider");

    /** Draws one of the sprites above, stretched the way its .mcmeta says. */
    public static void sprite(GuiGraphicsExtractor g, Identifier sprite, int x, int y, int w, int h) { g.blitSprite(RenderPipelines.GUI_TEXTURED, sprite, x, y, w, h); }
    public static void strip(GuiGraphicsExtractor g, int x, int y, int w, int h) { g.fill(x, y, x + w, y + h, HUD_STRIP); }
    /** 0 to 1 with a soft end; use for every slide and fade, 150 to 250 ms. */
    public static float ease(float t) { t = Math.clamp(t, 0f, 1f); return 1 - (1 - t) * (1 - t) * (1 - t); }
}
