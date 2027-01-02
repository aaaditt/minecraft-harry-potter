package dev.saga.magic.client.ui;

import net.minecraft.nbt.CompoundTag;

import java.util.*;

/** A screen without the game behind it. paint() draws and lists what can be clicked; act() reacts. */
public abstract class View {
    public static final int INK = 0xFF2E2118, FADED = 0xFF6B5540, SHADE = 0xFFCDB98C, WAX = 0xFF8E2F2A, LINE = 0x55523C28, LIGHT = 0xFFF3E9D2, DIM = 0xFFC9BDA4;
    public record Hit(int x, int y, int w, int h, String action, int n, String label) { public boolean in(double mx, double my) { return mx >= x && my >= y && mx < x + w && my < y + h; } }
    /** The way out to the game; replaced in tests. */
    public interface Out { void send(String op, CompoundTag tag); void close(); void sound(String id, float pitch); }
    public static Out out = new Out() { public void send(String op, CompoundTag t) {} public void close() {} public void sound(String id, float p) {} };
    protected Canvas c; protected int mx, my, x0, y0, w, h; public final List<Hit> hits = new ArrayList<>(); public int focus = -1; public float age;
    protected String tip; private int maxW = 308, maxH = 226;
    protected View() {} protected View(int w, int h) { maxW = w; maxH = h; }
    public final void draw(Canvas canvas, int width, int height, int mouseX, int mouseY, float seconds) {
        c = canvas; mx = mouseX; my = mouseY; age = seconds; tip = null; hits.clear(); w = Math.min(maxW, width - 8); h = Math.min(maxH, height - 6); x0 = (width - w) / 2; y0 = (height - h) / 2; paint(); if (focus >= hits.size()) focus = hits.size() - 1; Hit f = focused(); if (f != null) frame(f.x - 1, f.y - 1, f.w + 2, f.h + 2, WAX);
        if (tip != null) tooltip(tip, width, height);
    }
    protected abstract void paint();
    /** Name of the screen, for the narrator. */
    public abstract String title();
    public abstract void act(String action, int n);
    /** Text being written, or null. */
    public StringBuilder typing() { return null; } public int limit() { return 400; } public boolean lines() { return false; } public void typed() {}
    /** Arrow up (-1) or down (1); true if used. */
    public boolean arrow(int dy) { return false; } public void scroll(int dir) {} public void closed() {} public void released(int x, int y) {}
    /** Digits are shortcuts; true if used. */
    public boolean digit(int d) { return false; }
    public Hit at(double x, double y) { for (int i = hits.size() - 1; i >= 0; i--) if (hits.get(i).in(x, y)) return hits.get(i); return null; }
    public Hit focused() { return focus >= 0 && focus < hits.size() ? hits.get(focus) : null; }
    /** Under the mouse, or with the keyboard focus. */
    protected Hit pointed() { Hit k = at(mx, my); return k != null ? k : focused(); }
    protected boolean hover(int x, int y, int w, int h) { return mx >= x && my >= y && mx < x + w && my < y + h; }
    protected void hit(int x, int y, int w, int h, String action, int n, String label) { hits.add(new Hit(x, y, w, h, action, n, label)); }
    protected void frame(int x, int y, int w, int h, int col) { c.fill(x, y, w, 1, col); c.fill(x, y + h - 1, w, 1, col); c.fill(x, y + 1, 1, h - 2, col); c.fill(x + w - 1, y + 1, 1, h - 2, col); }
    protected void panel() { c.sprite("ui/panel", x0, y0, w, h); }
    protected void button(int x, int y, int w, String label, String action, int n, boolean on, boolean enabled) {
        boolean over = enabled && hover(x, y, w, 14); c.sprite(!enabled ? "ui/button_off" : over ? "ui/button_hover" : on ? "ui/button_on" : "ui/button", x, y, w, 14); String s = cut(label, w - 6); c.text(s, x + (w - c.width(s)) / 2, y + 3, !enabled ? FADED : over ? WAX : INK); if (enabled) hit(x, y, w, 14, action, n, label);
    }
    protected String cut(String s, int width) { if (c.width(s) <= width) return s; while (s.length() > 1 && c.width(s + "...") > width) s = s.substring(0, s.length() - 1); return s.stripTrailing() + "..."; }
    protected int para(String s, int x, int y, int width, int col, int max) { List<String> l = c.wrap(s, width); for (int i = 0; i < Math.min(max, l.size()); i++) { c.text(i == max - 1 && l.size() > max ? cut(l.get(i) + " ...", width) : l.get(i), x, y, col); y += 10; } return y; }
    protected void center(String s, int x, int y, int col) { c.text(s, x - c.width(s) / 2, y, col); }
    protected String k(String key, Object... a) { return c.tr("magic.hogwarts_saga.ui." + key, a); }
    protected void tooltip(String s, int sw, int sh) { List<String> l = c.wrap(s, 150); int tw = l.stream().mapToInt(c::width).max().orElse(0) + 10, th = l.size() * 10 + 8, x = Math.clamp(mx + 10, 2, Math.max(2, sw - tw - 2)), y = Math.clamp(my + 10, 2, Math.max(2, sh - th - 2)); c.sprite("ui/tooltip", x, y, tw, th); for (int i = 0; i < l.size(); i++) c.text(l.get(i), x + 5, y + 5 + i * 10, LIGHT); }
    protected static void send(String op, Object... kv) { CompoundTag t = new CompoundTag(); for (int i = 0; i < kv.length; i += 2) { String k = (String) kv[i]; switch (kv[i + 1]) { case Integer n -> t.putInt(k, n); case Boolean b -> t.putBoolean(k, b); case Float f -> t.putFloat(k, f); case int[] a -> t.putIntArray(k, a); case Object o -> t.putString(k, o.toString()); } } out.send(op, t); }
}
