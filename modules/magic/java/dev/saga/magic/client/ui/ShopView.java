package dev.saga.magic.client.ui;

import net.minecraft.nbt.*;

import java.util.*;

/** A shop: its sign and its keeper's word above, the goods on the left, the chosen one large on a shelf with its price in real coins. */
public final class ShopView extends View {
    public CompoundTag tag; private int top, picked; private float since; private static final int ROWS = 6, ROW = 18;
    /** The thing on the sign and the colour of the awning. */
    private record Sign(String item, int color) {}
    private static final Map<String, Sign> SIGNS = Map.of("barnaby", new Sign("four_houses:spell_scroll", 0xFF5B3A6E), "mirabel", new Sign("four_houses:nimbus_2000", 0xFF2F5A3C), "ollivander", new Sign("hogwarts_saga:wand_core_phoenix_feather", 0xFF6A4A22), "rosmerta", new Sign("hogwarts_saga:butterbeer", 0xFF8A4A1A), "flume", new Sign("hogwarts_saga:chocolate_frog", 0xFF9A3A62), "zonko", new Sign("hogwarts_saga:decoy_detonator", 0xFFB0501C), "gladrags", new Sign("hogwarts_saga:house_scarf", 0xFF2C4A86), "wendeline", new Sign("hogwarts_saga:enchanted_letter", 0xFF3C5C6A), "griphook", new Sign("four_houses:galleon", 0xFF6A5418));
    public ShopView(CompoundTag t) { super(308, 232); tag = t; }
    @Override public String title() { return "shop.hogwarts_saga." + tag.getStringOr("id", "") + ".title"; }
    private ListTag goods() { return tag.getListOrEmpty("goods"); }
    private static CompoundTag thing(String id) { CompoundTag t = new CompoundTag(); t.putString("id", id); return t; }
    private void big(CompoundTag item, float x, float y, float k) { c.push(); c.move(x, y); c.scale(k); c.item(item, 0, 0); c.pop(); }
    /** Sign, name, what the keeper says, and the purse. */
    private void header(String id) {
        Sign s = SIGNS.getOrDefault(id, new Sign("", 0xFF5A4632)); int x = x0 + 12, y = y0 + 12, ww = w - 24, dark = 0xFF000000 | (s.color >> 1 & 0x7F7F7F); c.fill(x, y, ww, 26, s.color); c.fill(x, y, ww, 1, 0x50FFFFFF); c.fill(x, y + 24, ww, 2, dark); for (int i = 0; i < ww; i += 12) { boolean odd = i / 12 % 2 == 0; int q = Math.min(12, ww - i); c.fill(x + i, y + 26, q, 3, odd ? s.color : LIGHT); c.fill(x + i + 1, y + 29, Math.max(0, q - 2), 1, odd ? dark : SHADE); }
        if (!s.item.isEmpty()) big(thing(s.item), x + 3, y + 1, 1.5f); int cx = x + ww - 4, right; for (String m : new String[]{"knut", "sickle", "galleon"}) { String n = "" + tag.getIntOr(m, 0); cx -= c.width(n); c.text(n, cx, y + 9, LIGHT, true); cx -= 17; c.item(thing("four_houses:" + m), cx, y + 4); cx -= 4; } right = cx - x - 34; String says = "shop.hogwarts_saga.says." + id; c.text(cut(c.tr(title()), right), x + 31, y + 3, LIGHT, true); if (right > 60) c.text(cut(c.tr(says), right), x + 31, y + 14, 0xFFE0D0A8);
    }
    @Override protected void paint() {
        panel(); String id = tag.getStringOr("id", ""); header(id); if (id.equals("griphook")) { bank(); return; } ListTag l = goods(); top = Math.clamp(top, 0, Math.max(0, l.size() - ROWS)); picked = Math.clamp(picked, 0, Math.max(0, l.size() - 1)); int x = x0 + 12, lw = w - 24 - 104, ly = y0 + 46;
        for (int i = 0; i < ROWS && top + i < l.size(); i++) {
            CompoundTag g = l.getCompoundOrEmpty(top + i), item = g.getCompoundOrEmpty("item"); int y = ly + i * ROW, k = top + i; boolean no = g.contains("no"), on = k == picked; c.fill(x, y, lw, ROW - 1, on ? 0x40523C28 : hover(x, y, lw, ROW - 1) ? 0x24523C28 : i % 2 == 0 ? 0x12523C28 : 0x08523C28); if (on) c.fill(x, y, 2, ROW - 1, WAX);
            c.item(item, x + 4, y + 1); String price = price(g.getLongOr("price", 0)); int pw = c.width(price); c.text(price, x + lw - 4 - pw, y + 5, no ? FADED : INK); c.text(cut(c.itemName(item), lw - 32 - pw), x + 23, y + 5, no ? FADED : INK); hit(x, y, lw, ROW - 1, "pick", k, c.itemName(item) + ", " + price);
        }
        if (l.size() > ROWS) { int all = ROWS * ROW - 1, bar = all * ROWS / l.size(); c.fill(x + lw + 2, ly, 3, all, LINE); c.fill(x + lw + 2, ly + (all - bar) * top / (l.size() - ROWS), 3, bar, FADED); } if (l.isEmpty()) return;
        CompoundTag g = l.getCompoundOrEmpty(picked), item = g.getCompoundOrEmpty("item"); String key = g.getStringOr("key", ""); int sx = x0 + w - 12 - 94, sh = 78; c.fill(sx, ly, 94, sh, 0xFF3A2A20); c.fill(sx + 1, ly + 1, 92, sh - 9, 0xFF57402E); c.fill(sx + 16, ly + 1, 62, sh - 9, 0xFF664C36); c.fill(sx + 28, ly + 6, 38, sh - 14, 0xFF76593E); c.fill(sx, ly + sh - 8, 94, 3, 0xFFB08A58); c.fill(sx, ly + sh - 5, 94, 5, 0xFF7A5836);   // a lit niche with a board
        float grow = Math.min(1, (age - since) * 6), size = 56 * (0.8f + 0.2f * grow), bx = sx + 47 - size / 2, by = ly + sh - 9 - size - (1 - grow) * 6; if (key.startsWith("spell:")) { String spell = key.substring(6); boolean fh = Arrays.asList(FH).contains(spell); int q = Math.round(size) / 16 * 16; c.image((fh ? "four_houses:" : "") + "textures/gui/spell/" + spell + ".png", sx + 47 - q / 2, ly + 34 - q / 2, q, q, -1); } else big(item, bx, by, size / 16);
        int py = ly + sh + 4; coins(g.getLongOr("price", 0), sx + 47, py); String no = g.contains("no") ? c.text(g.get("no")) : null; int y = ly + ROWS * ROW + 3; para(c.tr(about(key, g)), x, y, w - 24, FADED, 3); if (no != null) c.text(cut(no, w - 166), x, y0 + h - 22, WAX); else if (g.contains("left")) c.text(k("left", g.getIntOr("left", 0)), x, y0 + h - 22, FADED);
        boolean one = key.startsWith("spell:") || key.startsWith("broom:") || item.getStringOr("id", "").endsWith("robe"); button(x0 + w - 74, y0 + h - 25, 62, k("buy"), "buy", 1, false, no == null); if (!one) button(x0 + w - 140, y0 + h - 25, 62, k("buy_n", 5), "buy", 5, false, no == null && tag.getLongOr("purse", 0) >= 5 * g.getLongOr("price", 0));
    }
    private static final String[] FH = {"flipendo", "diffindo", "expelliarmus", "desmaius", "protego", "petrificus_totalus", "patronus", "incendio", "confringo", "sectumsempra", "crucio", "imperio", "avada_kedavra"};
    /** The price as coins with their number. */
    private void coins(long price, int mid, int y) { long[] n = {price / 493, price % 493 / 29, price % 29}; String[] m = {"galleon", "sickle", "knut"}; int all = 0; for (int i = 0; i < 3; i++) if (n[i] > 0) all += 19 + c.width("" + n[i]); int x = mid - (all - 2) / 2; for (int i = 0; i < 3; i++) if (n[i] > 0) { int pile = (int) Math.min(3, 1 + n[i] / 5); for (int q = 0; q < pile; q++) c.item(thing("four_houses:" + m[i]), x, y + 4 - q * 2); c.text("" + n[i], x + 16, y + 9, INK); x += 19 + c.width("" + n[i]); } }
    private static String about(String key, CompoundTag g) { if (key.startsWith("spell:")) return "spell.hogwarts_saga." + key.substring(6) + ".desc"; if (key.startsWith("broom:")) return "shop.hogwarts_saga.broom." + key.substring(6); String id = g.getCompoundOrEmpty("item").getStringOr("id", ""); int i = id.indexOf(':'); return (key.equals("wandmakers_bench") || key.equals("owl_post_box") || key.equals("portrait") ? "shop.hogwarts_saga.about." + key : "item." + id.substring(0, Math.max(0, i)) + "." + id.substring(i + 1) + ".tip"); }
    private String price(long k) { long g = k / 493, s = k % 493 / 29, n = k % 29; StringBuilder b = new StringBuilder(); if (g > 0) b.append(c.tr("magic.hogwarts_saga.galleons", g)); if (s > 0) b.append(b.isEmpty() ? "" : " ").append(c.tr("magic.hogwarts_saga.sickles", s)); if (n > 0) b.append(b.isEmpty() ? "" : " ").append(c.tr("magic.hogwarts_saga.knuts", n)); return b.toString(); }
    private void bank() { int y = para(k("bank"), x0 + 14, y0 + 50, w - 28, INK, 5) + 8; c.text(k("bank_all", price(tag.getLongOr("purse", 0))), x0 + 14, y, FADED); y += 18; button(x0 + 14, y, w - 28, k("bank_sum"), "sum", 0, false, tag.getLongOr("purse", 0) > 0); button(x0 + 14, y + 20, w - 28, k("bank_galleon"), "galleon", 0, false, tag.getIntOr("galleon", 0) > 0); button(x0 + 14, y + 40, w - 28, k("bank_sickle"), "sickle", 0, false, tag.getIntOr("sickle", 0) > 0); }
    @Override public void act(String a, int n) { switch (a) { case "pick" -> { picked = n; since = age; } case "buy" -> send("buy", "shop", tag.getStringOr("id", ""), "key", goods().getCompoundOrEmpty(picked).getStringOr("key", ""), "n", n); default -> send("change", "what", a); } }
    @Override public void scroll(int d) { top += d; } @Override public boolean arrow(int dy) { picked = Math.clamp(picked + dy, 0, Math.max(0, goods().size() - 1)); since = age; if (picked < top) top = picked; if (picked >= top + ROWS) top = picked - ROWS + 1; return true; }
}
