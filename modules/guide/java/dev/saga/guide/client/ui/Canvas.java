package dev.saga.guide.client.ui;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FontDescription;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;

/**
 * Everything the saga's screens and HUD need to draw. The game has one implementation (GameCanvas); test/Preview.java has another that paints
 * into a picture, so each screen can be looked at and measured at any size without starting the game.
 */
public interface Canvas {
    int w();
    int h();
    void fill(int x0, int y0, int x1, int y1, int argb);
    /** A sprite from textures/gui/sprites/ui, stretched the way its .mcmeta says, multiplied by the colour. */
    void sprite(String name, int x, int y, int w, int h, int argb);
    /** A large smooth picture from textures/gui/art (see gen/plates.py), stretched over the given area, multiplied by the colour. */
    void art(String name, int x, int y, int w, int h, int argb);
    default void art(String name, int x, int y, int w, int h) { art(name, x, y, w, h, 0xFFFFFFFF); }
    void text(FormattedCharSequence s, int x, int y, int argb, boolean shadow);
    int width(FormattedText t);
    List<FormattedCharSequence> split(FormattedText t, int width);
    void item(String id, int x, int y);
    void face(Face who, int x, int y, int size);
    /** The living entity with this id, head and shoulders, or nothing if it is not there. */
    boolean portrait(int entity, int x0, int y0, int x1, int y1);
    void push();
    void move(float x, float y);
    void scale(float s);
    void turn(float radians);
    void pop();
    void clip(int x0, int y0, int x1, int y1);
    void unclip();
    /** Later calls lie above everything drawn so far. */
    void above();

    /** uuid and name may be empty: then a plain silhouette is drawn. */
    record Face(String uuid, String name) { public static final Face NOBODY = new Face("", ""); }

    Style TITLE = Style.EMPTY.withFont(new FontDescription.Resource(dev.saga.core.api.Saga.id("title")));

    default void sprite(String name, int x, int y, int w, int h) { sprite(name, x, y, w, h, 0xFFFFFFFF); }
    default FormattedCharSequence line(FormattedText t) { var l = split(t, 100000); return l.isEmpty() ? FormattedCharSequence.EMPTY : l.get(0); }
    default void text(FormattedText t, int x, int y, int argb) { text(line(t), x, y, argb, false); }
    default void shadowed(FormattedText t, int x, int y, int argb) { text(line(t), x, y, argb, true); }
    default void centered(FormattedText t, int x, int y, int argb, boolean shadow) { text(line(t), x - width(t) / 2, y, argb, shadow); }
    /** Not FormattedCharSequence.composite: that stops after a part that reports false, which some text orders do. */
    static FormattedCharSequence dotted(FormattedCharSequence s) { FormattedCharSequence dots = FormattedCharSequence.forward("...", Style.EMPTY); return sink -> { s.accept(sink); return dots.accept(sink); }; }
    /** One line, cut with an ellipsis when it does not fit. */
    default FormattedCharSequence cut(FormattedText t, int width) {
        if (width(t) <= width) return line(t);
        int dots = width(Component.literal("...")); var l = split(t, Math.max(8, width - dots));
        return dotted(l.isEmpty() ? FormattedCharSequence.EMPTY : l.get(0));
    }
    /** Wrapped text of at most max lines. Returns the height used, 10 per line. */
    default int block(FormattedText t, int x, int y, int width, int max, int argb, boolean shadow) {
        var l = split(t, width); int n = Math.min(l.size(), max);
        for (int i = 0; i < n; i++) {
            var s = l.get(i);
            if (i == max - 1 && l.size() > max) s = dotted(s);
            text(s, x, y + i * 10, argb, shadow);
        }
        return n * 10;
    }
    static Component title(Component c) { return c.copy().withStyle(s -> s.withFont(TITLE.getFont())); }
    /** In the title font, made smaller if it would be wider than max. align: 0 left, 1 centre. */
    default void heading(Component c, int x, int y, float scale, int max, int argb, boolean shadow, int align) {
        Component t = title(c); int w = Math.max(1, width(t)); float s = Math.min(scale, (float) max / w);
        push(); move(align == 1 ? x - w * s / 2 : x, y + (scale - s) * 5); scale(s); text(line(t), 0, 0, argb, shadow); pop();
    }
    static int alpha(int argb, float a) { return Math.round((argb >>> 24) * Math.clamp(a, 0f, 1f)) << 24 | argb & 0xFFFFFF; }
}
