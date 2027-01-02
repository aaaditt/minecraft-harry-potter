package dev.saga.magic.client;

import dev.saga.core.api.Saga;
import dev.saga.magic.client.ui.Canvas;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.*;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.locale.Language;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.*;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;

import java.util.*;

record GameCanvas(GuiGraphicsExtractor g, Font font) implements Canvas {
    private static final Map<CompoundTag, ItemStack> ITEMS = new HashMap<>(); private static final Map<Tag, String> TEXTS = new HashMap<>();
    static void forget() { ITEMS.clear(); TEXTS.clear(); }
    static ItemStack stack(CompoundTag t) {
        return ITEMS.computeIfAbsent(t, x -> { var mc = Minecraft.getInstance(); if (x.isEmpty() || mc.level == null) return ItemStack.EMPTY; if (x.contains("count") || x.contains("components")) return ItemStack.CODEC.parse(mc.level.registryAccess().createSerializationContext(NbtOps.INSTANCE), x).result().orElse(ItemStack.EMPTY);
            Identifier id = Identifier.tryParse(x.getStringOr("id", "")); return id == null ? ItemStack.EMPTY : BuiltInRegistries.ITEM.getOptional(id).map(ItemStack::new).orElse(ItemStack.EMPTY); });
    }
    @Override public void fill(int x, int y, int w, int h, int argb) { if (w > 0 && h > 0) g.fill(x, y, x + w, y + h, argb); }
    @Override public void text(String s, int x, int y, int argb, boolean shadow) { g.text(font, s, x, y, argb, shadow); }
    @Override public void scaled(String s, int x, int y, float wish, int argb) { int gui = Math.max(1, (int) Minecraft.getInstance().getWindow().getGuiScale()); float k = Math.max(1, (float) Math.floor(wish * gui) / gui); push(); move(x, y); scale(k); g.text(font, s, 0, 0, argb, false); pop(); }
    @Override public int width(String s) { return font.width(s); }
    @Override public List<String> wrap(String s, int width) { List<String> l = new ArrayList<>(); font.getSplitter().splitLines(s, width, Style.EMPTY).forEach(t -> l.add(t.getString())); if (l.isEmpty()) l.add(""); return l; }
    @Override public void sprite(String name, int x, int y, int w, int h, int argb) { g.blitSprite(RenderPipelines.GUI_TEXTURED, Saga.id(name), x, y, w, h, argb); }
    @Override public void image(String path, int x, int y, int w, int h, int argb) { Identifier id = path.indexOf(':') >= 0 ? Identifier.parse(path) : Saga.id(path); g.blit(RenderPipelines.GUI_TEXTURED, id, x, y, 0f, 0f, w, h, w, h, argb); }
    @Override public void item(CompoundTag t, int x, int y) { ItemStack s = stack(t); if (!s.isEmpty()) { g.item(s, x, y); g.itemDecorations(font, s, x, y); } }
    @Override public String itemName(CompoundTag t) { ItemStack s = stack(t); return s.isEmpty() ? "" : s.getHoverName().getString(); }
    @Override public String text(Tag t) { return t == null ? "" : TEXTS.computeIfAbsent(t, x -> { var l = Minecraft.getInstance().level; return l == null ? "" : ComponentSerialization.CODEC.parse(l.registryAccess().createSerializationContext(NbtOps.INSTANCE), x).result().map(Component::getString).orElse(""); }); }
    @Override public String tr(String key, Object... args) { return Language.getInstance().has(key) ? Component.translatable(key, args).getString() : key; }
    @Override public void push() { g.pose().pushMatrix(); } @Override public void pop() { g.pose().popMatrix(); }
    @Override public void move(float x, float y) { g.pose().translate(x, y); } @Override public void turn(float r) { g.pose().rotate(r); } @Override public void scale(float s) { g.pose().scale(s, s); }
}
