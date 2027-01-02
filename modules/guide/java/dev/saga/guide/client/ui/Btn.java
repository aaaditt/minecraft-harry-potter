package dev.saga.guide.client.ui;

import net.minecraft.network.chat.Component;

/** One button on a page. id keeps the keyboard focus when the page is built again. */
public final class Btn {
    public enum Look { CHOICE, PAPER, PLATE, TAB, ROW, CARD, BARE }
    public final String id; public final int x, y, w, h; public final Component label; public final Look look; public final Runnable act;
    /** Shown while hovered or focused, and read by the narrator. */
    public Component hint;
    /** Right-hand text, and the item or sprite on the left ("sprite:quill"). */
    public java.util.List<net.minecraft.util.FormattedCharSequence> rows = java.util.List.of();
    public Component value; public String icon = "";
    public boolean enabled = true, on;
    /** Filled part of the little gauge before the value, 0 to 1; below 0 there is none. */
    public float part = -1;
    public Btn(String id, int x, int y, int w, int h, Component label, Look look, Runnable act) { this.id = id; this.x = x; this.y = y; this.w = w; this.h = h; this.label = label; this.look = look; this.act = act; }
    public Btn hint(Component c) { hint = c; return this; }
    public Btn value(Component c) { value = c; return this; }
    public Btn icon(String i) { icon = i; return this; }
    public Btn enabled(boolean b) { enabled = b; return this; }
    public Btn part(float p) { part = p; return this; }
    public Btn on(boolean b) { on = b; return this; }
}
