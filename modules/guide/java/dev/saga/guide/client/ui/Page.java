package dev.saga.guide.client.ui;

import net.minecraft.network.chat.Component;

import java.util.List;

/** A screen without the game behind it: lays out buttons, paints, reacts. SagaScreen shows it. */
public abstract class Page {
    protected int w, h;
    /** Milliseconds since the page opened. */
    public long age;
    public abstract Component title();
    public final void size(int w, int h, List<Btn> out) { this.w = w; this.h = h; layout(out); }
    protected abstract void layout(List<Btn> out);
    /** Under the buttons. */
    public abstract void paint(Canvas c, int mx, int my);
    /** Over the buttons. */
    public void paintOver(Canvas c, int mx, int my, Btn pointed) { if (pointed != null && pointed.hint != null) Kit.tooltip(c, pointed.hint, mx, my); }
    /** Read by the narrator after the title. */
    public Component narration() { return Component.empty(); }
    public void tick() {}
    /** Where Escape leads; null closes. */
    public Page back() { return null; }
    /** Return true to keep the screen open. */
    public boolean escape() { return false; }
    /** A click beside all buttons. */
    public void click(int button) {}
    /** Page Up/Down and the wheel: -1 back, 1 forward. */
    public boolean turn(int dir) { return false; }
    /** Space, Enter without a focused button, or a digit 1 to 9 (0 = space or enter). */
    public boolean press(int digit) { return false; }
    /** Darkens the world behind. */
    public boolean dim() { return true; }
    /** The key that opened this page closes it too: "menu", "journal" or "". */
    public String key() { return ""; }

    protected static Component t(String key, Object... a) { return Component.translatable("guide.hogwarts_saga." + key, a); }
    protected static Host host() { return Host.get(); }
    protected void go(Page p) { host().sound("minecraft:item.book.page_turn", 1.1f); host().open(p); }
    /** 0 to 1 while the page slides in. */
    protected float in() { return dev.saga.guide.client.Options.get().motion ? 1 - (float) Math.pow(1 - Math.clamp(age / 200f, 0f, 1f), 3) : 1; }
}
