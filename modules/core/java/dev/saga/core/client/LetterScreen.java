package dev.saga.core.client;

import dev.saga.core.api.client.Ui;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;

/** The acceptance letter: paper, original text, a strip to sign. Fits 320 x 240. */
final class LetterScreen extends Screen {
    private static final int W = 230;
    private final boolean signed, inside;
    private long opened;
    private int signing = -1;
    private List<FormattedCharSequence> body = List.of();
    private int x, y, h;

    LetterScreen(boolean signed, boolean inside) { super(Component.translatable("hogwarts_saga.core.letter.title")); this.signed = signed; this.inside = inside; }

    @Override protected void init() {
        if (opened == 0) opened = System.currentTimeMillis();
        body = font.split(FormattedText.of(Component.translatable("hogwarts_saga.core.letter.body", minecraft.player.getName()).getString()), W - 32);
        h = Math.min(height - 8, 34 + body.size() * 10 + 46); x = (width - W) / 2; y = (height - h) / 2;
        Component label = Component.translatable(!signed ? "hogwarts_saga.core.letter.sign" : inside ? "hogwarts_saga.core.letter.leave" : "hogwarts_saga.core.letter.travel");
        if (signing < 0) addRenderableWidget(Button.builder(label, b -> { if (signed) { SagaCoreClient.act("letter"); onClose(); } else { signing = 0; b.active = false; b.visible = false; } }).bounds(x + 35, y + h - 26, W - 70, 18).build());
    }
    @Override public void tick() { if (signing >= 0 && ++signing == 34) { SagaCoreClient.act("letter"); onClose(); } }
    @Override public boolean isPauseScreen() { return false; }
    @Override public void extractBackground(GuiGraphicsExtractor g, int mx, int my, float pt) { g.fill(0, 0, width, height, (int) (0x70 * age()) << 24); }
    private float age() { return Ui.ease((System.currentTimeMillis() - opened) / 200f); }

    @Override public void extractRenderState(GuiGraphicsExtractor g, int mx, int my, float pt) {
        float a = age();
        g.pose().pushMatrix(); g.pose().translate(0, 12 * (1 - a));
        g.fill(x + 3, y + 3, x + W + 3, y + h + 3, 0x50000000);
        g.fill(x, y, x + W, y + h, Ui.PARCHMENT_SHADE); g.fill(x + 1, y + 1, x + W - 1, y + h - 1, Ui.PARCHMENT);
        for (int i = 1; i <= 2; i++) g.fill(x + 1, y + h * i / 3, x + W - 1, y + h * i / 3 + 1, Ui.PARCHMENT_SHADE);      // folds
        g.pose().pushMatrix(); g.pose().translate(x + W / 2f, y + 9); g.pose().scale(1.4f, 1.4f);
        g.text(font, title, -font.width(title) / 2, 0, Ui.INK, false); g.pose().popMatrix();
        g.fill(x + 40, y + 24, x + W - 40, y + 25, Ui.GOLD);
        int ty = y + 31, room = (h - 31 - 44) / 10;
        for (int i = 0; i < Math.min(room, body.size()); i++) { g.text(font, body.get(i), x + 16, ty, Ui.INK, false); ty += 10; }
        int sy = y + h - 34;
        g.fill(x + 16, sy, x + W - 16, sy + 1, Ui.INK_FADED);
        if (signed || signing >= 0) {
            Component name = minecraft.player.getName(); String s = name.getString();
            int n = signed ? s.length() : Math.min(s.length(), signing * s.length() / 20 + 1);
            g.text(font, Component.literal(s.substring(0, n)).withStyle(net.minecraft.ChatFormatting.ITALIC), x + 20, sy - 10, Ui.INK, false);
        } else g.text(font, Component.translatable("hogwarts_saga.core.letter.line"), x + 20, sy - 10, Ui.INK_FADED, false);
        // the seal
        int cx = x + W - 26, cy = y + h - 18;
        for (int r = -9; r <= 9; r++) { int w = (int) Math.sqrt(81 - r * r); g.fill(cx - w, cy + r, cx + w + 1, cy + r + 1, r < -4 ? 0xFFA84038 : Ui.WAX); }
        g.fill(cx - 1, cy - 5, cx + 1, cy + 5, 0xFF6B1F1B); g.fill(cx - 5, cy - 1, cx + 5, cy + 1, 0xFF6B1F1B);
        super.extractRenderState(g, mx, my, pt);
        g.pose().popMatrix();
    }
}
