package dev.saga.mastery.client;

import java.util.List;

/** What the skill screen and the lesson strip draw with. GameCanvas draws in Minecraft, PreviewCanvas (test/java) into a picture. */
public interface Canvas {
    void fill(int x, int y, int w, int h, int argb);
    void text(String s, int x, int y, int argb);
    int width(String s);
    List<String> wrap(String s, int width);
    /** A sprite of textures/gui/sprites: "mastery/seal_charms" or a shared "ui/button". */
    void sprite(String name, int x, int y, int w, int h);
    String tr(String key, Object... args);
    /** In the title font of the saga's screens. */
    void title(String s, float x, float y, float scale, int argb);
    int titleWidth(String s);
    void line(double x0, double y0, double x1, double y1, float thick, int argb);
    /** A sprite turned about its middle, which comes to cx, cy. Degrees clockwise. */
    void spin(String name, int cx, int cy, int w, int h, float degrees);
    /** Later things lie above everything drawn so far. */
    void above();
}
