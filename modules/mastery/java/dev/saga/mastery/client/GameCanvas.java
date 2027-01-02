package dev.saga.mastery.client;

import dev.saga.core.api.Saga;
import dev.saga.core.api.client.Ui;
import net.minecraft.client.gui.*;
import net.minecraft.network.chat.*;
import net.minecraft.locale.Language;

import java.util.*;

record GameCanvas(GuiGraphicsExtractor g, Font font) implements Canvas {
    private static final Style TITLE = Style.EMPTY.withFont(new FontDescription.Resource(Saga.id("title")));
    public void fill(int x, int y, int w, int h, int argb) { if (w > 0 && h > 0) g.fill(x, y, x + w, y + h, argb); }
    public void text(String s, int x, int y, int argb) { g.text(font, s, x, y, argb, false); }
    public int width(String s) { return font.width(s); }
    public List<String> wrap(String s, int width) { List<String> l = new ArrayList<>(); font.getSplitter().splitLines(s, width, Style.EMPTY).forEach(t -> l.add(t.getString())); return l; }
    public void sprite(String name, int x, int y, int w, int h) { Ui.sprite(g, Saga.id(name), x, y, w, h); }
    public String tr(String key, Object... args) { return Language.getInstance().has(key) ? Component.translatable(key, args).getString() : key; }
    private static Component titled(String s) { return Component.literal(s).withStyle(TITLE); }
    public int titleWidth(String s) { return font.width(titled(s)); }
    public void title(String s, float x, float y, float scale, int argb) { g.pose().pushMatrix(); g.pose().translate(x, y); g.pose().scale(scale, scale); g.text(font, titled(s), 0, 0, argb, false); g.pose().popMatrix(); }
    public void line(double x0, double y0, double x1, double y1, float thick, int argb) { double l = Math.hypot(x1 - x0, y1 - y0); if (l < .01) return; g.pose().pushMatrix(); g.pose().translate((float) x0, (float) y0); g.pose().rotate((float) Math.atan2(y1 - y0, x1 - x0)); g.pose().scale((float) l / 16, thick / 16); g.fill(0, -8, 16, 8, argb); g.pose().popMatrix(); }
    public void spin(String name, int cx, int cy, int w, int h, float degrees) { g.pose().pushMatrix(); g.pose().translate(cx, cy); g.pose().rotate(degrees * 0.017453292f); g.pose().translate(-w / 2f, -h / 2f); sprite(name, 0, 0, w, h); g.pose().popMatrix(); }
    public void above() { g.nextStratum(); }
}
