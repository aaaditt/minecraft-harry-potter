package dev.saga.magic.client.ui;

import java.util.*;

/** The spell book: ink drawn in the air. Four slots, three loadouts, pages by subject. Click or drag a spell onto a slot, or point at it and press 1 to 4. */
public final class BookView extends View {
    public record Spell(String id, String name, String about, int subject, int seconds, boolean wand, String icon) {}
    public record Data(List<Spell> known, int total, String[][] slots, String[] names, int now, String selected, Set<String> combos, Map<String, String> pairs, Set<String> looks, Map<String, String> worn, List<String> allLooks) {}
    public static Data data = new Data(List.of(), 0, new String[3][4], new String[3], 0, "", Set.of(), Map.of(), Set.of(), Map.of(), List.of());
    private static final String[] SUBJECTS = {"charms", "defence", "flying", "potions", "herbology", "creatures", "astronomy", "transfiguration", "duelling"};
    private int subject = -1, page, tab; private String armed; private StringBuilder name; private int dragX = -1, dragY;
    public BookView() { super(312, 230); }
    @Override public String title() { return "magic.hogwarts_saga.ui.book"; }
    private Spell spell(String id) { for (Spell s : data.known) if (s.id.equals(id)) return s; return null; }
    private String loadout(int i) { String s = data.names[i]; return s == null || s.isEmpty() ? k("loadout." + i) : s; }

    @Override protected void paint() {
        c.fill(x0, y0, w, h, 0xC0141018); c.sprite("magic/book_frame", x0, y0, w, h);
        String t = k(tab == 0 ? "to_looks" : "to_spells"); int tw = c.width(t) + 8; c.fill(x0 + w - tw - 10, y0 + 8, tw, 14, hover(x0 + w - tw - 10, y0 + 8, tw, 14) ? 0x40FFE9B0 : 0x18FFE9B0); c.text(t, x0 + w - tw - 6, y0 + 11, DIM, true); hit(x0 + w - tw - 10, y0 + 8, tw, 14, "tab", 0, t);
        int[] wide = new int[3]; int room = w - 30 - tw - 6; for (int i = 0; i < 3; i++) wide[i] = Math.max(44, c.width(data.now == i && name != null ? name + "_" : loadout(i)) + 10); while (wide[0] + wide[1] + wide[2] > room) { int m = wide[0] >= wide[1] && wide[0] >= wide[2] ? 0 : wide[1] >= wide[2] ? 1 : 2; wide[m]--; }   // names are as wide as they are
        for (int i = 0, x = x0 + 10; i < 3; x += wide[i++] + 3) { int bw = wide[i]; boolean on = data.now == i, over = hover(x, y0 + 8, bw, 14); c.fill(x, y0 + 8, bw, 14, on ? 0x50FFE9B0 : over ? 0x30FFE9B0 : 0x18FFE9B0); String s = on && name != null ? name + "_" : cut(loadout(i), bw - 6); while (on && name != null && c.width(s) > bw - 4) s = s.substring(1); if (over && name == null && s.endsWith("...")) tip = loadout(i); c.text(s, x + (bw - c.width(s)) / 2, y0 + 11, on ? LIGHT : DIM, true); hit(x, y0 + 8, bw, 14, on ? "rename" : "loadout", i, on ? k("rename") : loadout(i)); }
        for (int i = 0; i < 4; i++) {
            int x = x0 + w / 2 - 78 + i * 40, y = y0 + 28; String id = data.slots[data.now][i]; Spell s = id == null || id.isEmpty() ? null : spell(id); boolean now = s != null && s.id.equals(data.selected); c.sprite(now ? "magic/slot_on" : "magic/slot", x, y, 36, 36); if (s != null) { c.push(); c.move(x + 6, y + 6); c.scale(1.5f); c.image(s.icon, 0, 0, 16, 16, s.wand ? -1 : 0x60FFFFFF); c.pop(); } c.text("" + (i + 1), x + 3, y + 26, LIGHT, true); hit(x, y, 36, 36, "slot", i, k("slot", i + 1, s == null ? k("empty") : s.name));
        }
        if (tab == 1) { looks(); return; }
        int sx = x0 + 10, sy = y0 + 70; for (int i = -1; i < SUBJECTS.length; i++) { int n = i; boolean any = i < 0 || data.known.stream().anyMatch(s -> s.subject == n); if (!any) continue; String l = i < 0 ? k("all") : c.tr("subject.hogwarts_saga." + SUBJECTS[i]); boolean on = subject == i; int bw = i < 0 ? c.width(l) + 8 : 16; c.fill(sx, sy, bw, 14, on ? 0x50FFE9B0 : hover(sx, sy, bw, 14) ? 0x30FFE9B0 : 0x18FFE9B0); if (i < 0) c.text(l, sx + 4, sy + 3, on ? LIGHT : DIM, true); else c.sprite("mastery/seal_" + SUBJECTS[i], sx + 2, sy + 1, 12, 12); if (hover(sx, sy, bw, 14)) tip = l; hit(sx, sy, bw, 14, "subject", i, l); sx += bw + 3; }
        String n = k("known", data.known.size(), data.total); c.text(n, x0 + w - 12 - c.width(n), sy + 3, DIM, true);
        List<Spell> show = data.known.stream().filter(s -> subject < 0 || s.subject == subject).toList(); int per = 12 * 4, col = (w - 20) / 12, gx = x0 + (w - 12 * col) / 2, gy = y0 + 88; page = Math.clamp(page, 0, Math.max(0, (show.size() - 1) / per));
        for (int i = 0; i < per && page * per + i < show.size(); i++) { Spell s = show.get(page * per + i); int x = gx + i % 12 * col + (col - 20) / 2, y = gy + i / 12 * 22; boolean over = hover(x, y, 20, 20); c.sprite(s.id.equals(armed) || over ? "magic/seal_on" : "magic/seal", x, y, 20, 20); c.image(s.icon, x + 2, y + 2, 16, 16, s.wand ? -1 : 0x60FFFFFF); hit(x, y, 20, 20, "spell", data.known.indexOf(s), s.name); }
        if (show.isEmpty()) center(k("no_spells"), x0 + w / 2, gy + 30, DIM); if (show.size() > per) { String p = (page + 1) + " / " + ((show.size() - 1) / per + 1); c.text(p, x0 + w - 12 - c.width(p), y0 + 178, DIM, true); hit(x0 + w - 40, y0 + 176, 30, 12, "page", 0, p); }
        Hit f = pointed(); Spell s = f != null && f.action().equals("spell") && f.n() < data.known.size() ? data.known.get(f.n()) : f != null && f.action().equals("slot") && data.slots[data.now][f.n()] != null ? spell(data.slots[data.now][f.n()]) : armed != null ? spell(armed) : null; int y = y0 + 180;
        if (s == null) para(k("help"), x0 + 12, y + 6, w - 24, DIM, 3); else { c.text(s.name, x0 + 12, y, LIGHT, true); String cd = k("seconds", s.seconds); c.text(cd, x0 + 18 + c.width(s.name), y, DIM, true); int end = para(s.about, x0 + 12, y + 11, w - 24, LIGHT, 2); String first = data.pairs.get(s.id); if (!s.wand) c.text(k("wrong_wand"), x0 + 12, end, 0xFFFFB0A0, true); else if (first != null) c.text(data.combos.contains(s.id) ? k("combo", c.tr("spell.hogwarts_saga." + first)) : k("combo_unknown"), x0 + 12, end, DIM, true); }
        if (armed != null && dragX >= 0 && spell(armed) != null) c.image(spell(armed).icon, mx - 8, my - 8, 16, 16, 0xD0FFFFFF);
    }
    private void looks() {
        int y = y0 + 72; c.text(k("looks"), x0 + 12, y, LIGHT, true); y += 13; int i = 0; for (String id : data.allLooks) { boolean own = data.looks.contains(id), trophy = id.startsWith("trophy"); String kind = id.substring(0, id.indexOf('_')); boolean on = id.equals(data.worn.get(kind)); int x = x0 + 12 + i % 2 * ((w - 24) / 2), yy = y + i / 2 * 16, bw = (w - 24) / 2 - 4; c.fill(x, yy, bw, 14, on ? 0x50FFE9B0 : 0x18FFE9B0); String s = own ? c.tr("look.hogwarts_saga." + id) : "?  " + c.tr("look.hogwarts_saga." + id + ".hint"); c.text(cut((on ? "* " : "") + s, bw - 6), x + 4, yy + 3, own ? LIGHT : DIM, true); if (own && !trophy) hit(x, yy, bw, 14, "wear", data.allLooks.indexOf(id), s); i++; }
        para(k("looks_help"), x0 + 12, y0 + 196, w - 24, DIM, 2);
    }
    @Override public void act(String a, int n) {
        switch (a) {
            case "loadout" -> { finish(); send("use_loadout", "loadout", n); } case "rename" -> name = new StringBuilder(data.names[n] == null ? "" : data.names[n]); case "tab" -> tab = 1 - tab; case "subject" -> { subject = n; page = 0; } case "page" -> scroll(1); case "wear" -> send("wear", "id", data.allLooks.get(n));
            case "spell" -> { armed = data.known.get(n).id; dragX = mx; dragY = my; } case "slot" -> { if (armed != null) { place(n, armed); armed = null; } else if (data.slots[data.now][n] != null && !data.slots[data.now][n].isEmpty()) { send("select", "spell", data.slots[data.now][n]); out.close(); } } default -> {}
        }
    }
    private void place(int slot, String id) { out.sound("minecraft:item.book.page_turn", 1.3f); send("set_slot", "loadout", data.now, "slot", slot, "spell", id); }
    @Override public void released(int x, int y) { if (dragX < 0) return; boolean moved = Math.abs(x - dragX) + Math.abs(y - dragY) > 6; dragX = -1; if (!moved) return; Hit k = at(x, y); if (k != null && k.action().equals("slot") && armed != null) place(k.n(), armed); armed = null; }
    @Override public boolean digit(int d) { if (name != null || d < 1 || d > 4) return false; Hit k = pointed(); String id = k != null && k.action().equals("spell") ? data.known.get(k.n()).id : armed; if (id == null) { String s = data.slots[data.now][d - 1]; if (s != null && !s.isEmpty()) { send("select", "spell", s); out.close(); } return true; } place(d - 1, id); armed = null; return true; }
    @Override public void scroll(int dir) { int n = (int) data.known.stream().filter(s -> subject < 0 || s.subject == subject).count(), pages = Math.max(1, (n - 1) / 48 + 1); page = Math.floorMod(page + dir, pages); }
    @Override public StringBuilder typing() { return name; } @Override public int limit() { return 16; } @Override public void typed() { finish(); } @Override public void closed() { finish(); }
    private void finish() { if (name != null) send("name_loadout", "loadout", data.now, "name", name.toString()); name = null; }
}
