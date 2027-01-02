package dev.saga.magic.client.ui;

import net.minecraft.nbt.*;

import java.util.List;

/** What the screens and the HUD draw with. GameCanvas draws in Minecraft, PreviewCanvas (test/java) into a picture. */
public interface Canvas {
    void fill(int x, int y, int w, int h, int argb);
    void text(String s, int x, int y, int argb, boolean shadow);
    void scaled(String s, int x, int y, float scale, int argb);
    int width(String s);
    List<String> wrap(String s, int width);
    /** A sprite of textures/gui/sprites, multiplied by the colour. */
    void sprite(String name, int x, int y, int w, int h, int argb);
    /** A whole texture, for example "textures/gui/map/ground.png"; with a colon it is taken from that namespace. */
    void image(String path, int x, int y, int w, int h, int argb);
    /** An item stack as the server sent it (ItemStack codec), or only {id:"..."}. */
    void item(CompoundTag stack, int x, int y);
    String itemName(CompoundTag stack);
    /** A text component as the server sent it. */
    String text(Tag component);
    String tr(String key, Object... args);
    void push(); void move(float x, float y); void turn(float radians); void scale(float s); void pop();
    default void text(String s, int x, int y, int argb) { text(s, x, y, argb, false); }
    default void sprite(String name, int x, int y, int w, int h) { sprite(name, x, y, w, h, -1); }
    static int alpha(int argb, float a) { return Math.round((argb >>> 24) * Math.clamp(a, 0f, 1f)) << 24 | argb & 0xFFFFFF; }
}
