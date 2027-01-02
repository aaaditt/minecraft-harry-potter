package dev.saga.guide.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.saga.core.api.client.SagaKeys;
import dev.saga.guide.client.ui.Btn;
import dev.saga.guide.client.ui.DialoguePage;
import dev.saga.guide.client.ui.JournalPage;
import dev.saga.guide.client.ui.Kit;
import dev.saga.guide.client.ui.Page;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.narration.NarratedElementType;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Util;

import java.util.ArrayList;
import java.util.List;

/** Shows a {@link Page}: turns its buttons into widgets, so Tab, arrows, Enter and the narrator work as in every vanilla screen. */
public final class SagaScreen extends Screen {
    public final Page page; private final long opened = Util.getMillis(); private final List<W> widgets = new ArrayList<>(); private String focus = "";

    public SagaScreen(Page page) { super(page.title()); this.page = page; }

    private final class W extends AbstractWidget {
        final Btn b;
        W(Btn b) { super(b.x, b.y, b.w, b.h, b.label); this.b = b; active = b.enabled; }
        boolean hot() { return active && isHoveredOrFocused(); }
        @Override protected void extractWidgetRenderState(GuiGraphicsExtractor g, int mx, int my, float pt) { Kit.button(new GameCanvas(g), b, hot()); }
        private void run() { focus = b.id; playDownSound(minecraft.getSoundManager()); b.act.run(); }
        @Override public void onClick(MouseButtonEvent e, boolean twice) { focus = b.id; b.act.run(); }
        @Override public boolean keyPressed(KeyEvent e) { if (active && visible && e.isSelection()) { run(); return true; } return false; }
        @Override protected void updateWidgetNarration(NarrationElementOutput out) {
            defaultButtonNarrationText(out); Component more = b.value != null && b.hint != null ? Component.empty().append(b.value).append(". ").append(b.hint) : b.value != null ? b.value : b.hint;
            if (more != null) out.add(NarratedElementType.HINT, more);
        }
    }

    @Override protected void init() {
        GameCanvas measure = new GameCanvas(null); if (page instanceof DialoguePage d) d.measure(measure); if (page instanceof JournalPage j) j.measure(measure);
        List<Btn> list = new ArrayList<>(); page.size(width, height, list); widgets.clear();
        for (Btn b : list) { W w = addRenderableWidget(new W(b)); widgets.add(w); if (b.id.equals(focus) && b.enabled && minecraft.getLastInputType().isKeyboard()) setFocused(w); }
    }
    void refresh() { if (minecraft != null && minecraft.gui.screen() == this) rebuildWidgets(); }
    @Override protected void setInitialFocus() { }
    @Override public void tick() { page.tick(); }
    @Override public boolean isPauseScreen() { return false; }
    @Override public Component getNarrationMessage() { return Component.empty().append(page.title()).append(". ").append(page.narration()); }

    @Override public void extractBackground(GuiGraphicsExtractor g, int mx, int my, float pt) { if (page.dim()) g.fillGradient(0, 0, width, height, 0xA0100C14, 0xC8100C14); }
    @Override public void extractRenderState(GuiGraphicsExtractor g, int mx, int my, float pt) {
        page.age = Util.getMillis() - opened; GameCanvas c = new GameCanvas(g); page.paint(c, mx, my); super.extractRenderState(g, mx, my, pt);
        W on = null; for (W w : widgets) if (w.isHovered()) on = w; int x = mx, y = my;
        if (on == null) for (W w : widgets) if (w.isFocused()) { on = w; x = w.getX() + w.getWidth() / 2; y = w.getY(); }
        page.paintOver(c, x, y, on == null ? null : on.b);
    }

    @Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) {
        if (super.mouseClicked(e, twice)) return true;
        for (W w : widgets) if (w.isMouseOver(e.x(), e.y())) return true;
        page.click(e.button()); return true;
    }
    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) { return dy != 0 && page.turn(dy > 0 ? -1 : 1) || super.mouseScrolled(x, y, dx, dy); }
    @Override public boolean keyPressed(KeyEvent e) {
        int k = e.key();
        if (e.isEscape()) { if (!page.escape()) onClose(); return true; }
        if (super.keyPressed(e)) return true;
        if (k == InputConstants.KEY_PAGEUP) return page.turn(-1);
        if (k == InputConstants.KEY_PAGEDOWN) return page.turn(1);
        if (e.isSelection() && page.press(0)) return true;
        int[] digits = {InputConstants.KEY_1, InputConstants.KEY_2, InputConstants.KEY_3, InputConstants.KEY_4};
        for (int i = 0; i < digits.length; i++) if (k == digits[i] && page.press(i + 1)) return true;
        KeyMapping own = page.key().equals("menu") ? SagaKeys.MENU : page.key().equals("journal") ? KeyMapping.get(SagaGuideClient.FH_LOG) : null;
        if (own != null && own.matches(e)) { minecraft.gui.setScreen(null); return true; }
        return false;
    }
    @Override public void onClose() { Page b = page.back(); minecraft.gui.setScreen(b == null ? null : new SagaScreen(b)); }
}
