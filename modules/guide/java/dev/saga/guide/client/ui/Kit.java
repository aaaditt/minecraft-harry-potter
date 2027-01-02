package dev.saga.guide.client.ui;

import dev.saga.core.api.client.Ui;
import net.minecraft.network.chat.Component;

import java.util.List;

/** Shared drawing: buttons, tooltips, pagers. */
public final class Kit {
    private Kit() {}

    public static void button(Canvas c, Btn b, boolean hot) {
        int mid = b.y + (b.h - 8) / 2;
        switch (b.look) {
            case PAPER -> {
                c.sprite(!b.enabled ? "button_off" : hot ? "button_hover" : b.on ? "button_on" : "button", b.x, b.y, b.w, b.h);
                content(c, b, mid, b.enabled ? Ui.INK : 0xFF7D6C55, false);
            }
            case CHOICE -> {
                c.sprite(!b.enabled ? "button_off" : hot ? "button_hover" : "button", b.x, b.y, b.w, b.h); int col = b.enabled ? Ui.INK : 0xFF7D6C55;
                c.text(b.icon.isEmpty() ? Component.empty() : Component.literal(b.icon), b.x + 5, b.y + 5, b.enabled ? Ui.WAX : col); for (int i = 0; i < b.rows.size(); i++) c.text(b.rows.get(i), b.x + 16, b.y + 5 + i * 10, col, false);
            }
            case PLATE -> {
                c.sprite(!b.enabled ? "plate_off" : hot ? "plate_hover" : "plate", b.x, b.y, b.w, b.h);
                content(c, b, mid, !b.enabled ? 0xFF8F8B99 : hot ? 0xFFFFF3C8 : Ui.HUD_TEXT, true);
            }
            case TAB -> {                                 // a ribbon: the open one stands higher and hides the edge of the page
                int up = b.on ? 0 : hot ? 1 : 3; c.sprite(b.on ? "tab_on" : "tab", b.x, b.y + up, b.w, b.h - up, hot || b.on ? 0xFFFFFFFF : 0xFFE4DCCC);
                c.text(c.cut(b.label, b.w - 4), b.x + (b.w - Math.min(b.w - 4, c.width(b.label))) / 2, mid + (b.h < 17 ? 1 : 0) + (b.on ? 0 : up / 2), b.on ? 0xFFFFF3E0 : Ui.INK, false);
                if (hot) c.fill(b.x + 4, b.y + b.h - 2, b.x + b.w - 4, b.y + b.h - 1, b.on ? 0xFFFFF3E0 : Ui.INK);
            }
            case ROW -> {
                if (b.on) { c.fill(b.x, b.y, b.x + b.w, b.y + b.h, 0x40B98B3E); c.fill(b.x, b.y, b.x + 2, b.y + b.h, Ui.WAX); }
                if (hot) { c.fill(b.x, b.y, b.x + b.w, b.y + b.h, 0x30FFFFFF); c.fill(b.x, b.y + b.h - 1, b.x + b.w, b.y + b.h, Ui.INK); }
                content(c, b, mid, b.enabled ? Ui.INK : Ui.INK_FADED, false);
            }
            case CARD -> {                                // id: card1 to card24
                if (b.enabled) { c.fill(b.x + 1, b.y + 1, b.x + b.w + 1, b.y + b.h + 1, 0x50301808); c.art("card_" + b.id.substring(4), b.x, b.y, b.w, b.h); }
                else { c.fill(b.x, b.y, b.x + b.w, b.y + b.h, 0x2E6B5540); frame(c, b.x, b.y, b.w, b.h, 0x606B5540); c.heading(Component.literal("?"), b.x + b.w / 2, b.y + b.h / 2 - 7, 1.4f, b.w, 0x906B5540, false, 1); }
                if (hot || b.on) { frame(c, b.x - 1, b.y - 1, b.w + 2, b.h + 2, b.on ? Ui.WAX : Ui.INK); if (b.on) frame(c, b.x - 2, b.y - 2, b.w + 4, b.h + 4, Ui.WAX); }
            }
            case BARE -> { if (hot) frame(c, b.x - 1, b.y - 1, b.w + 2, b.h + 2, Ui.INK); }
        }
    }
    /** Icon left, label, value right. Without icon and value the label is centred. */
    private static void content(Canvas c, Btn b, int y, int col, boolean shadow) {
        int x = b.x + 5, end = b.x + b.w - 5; boolean centre = b.icon.isEmpty() && b.value == null && b.look != Btn.Look.ROW;
        if (b.icon.startsWith("sprite:")) { if (b.icon.endsWith("place")) c.sprite("place", x + 1, y + 1, 5, 5); else c.sprite(b.icon.substring(7), x, y, 8, 8, (b.look == Btn.Look.ROW || b.look == Btn.Look.PAPER) && !b.icon.endsWith("place") ? col : 0xFFFFFFFF); x += 12; }
        else if (b.icon.startsWith("art:")) { c.art(b.icon.substring(4), x, b.y + (b.h - 16) / 2, 16, 16, b.enabled ? 0xFFFFFFFF : 0x70FFFFFF); x += 20; }
        else if (!b.icon.isEmpty()) { c.item(b.icon, x - 1, b.y + (b.h - 16) / 2); x += 19; }
        if (b.value != null) { int vw = Math.min(c.width(b.value), (end - x) * 2 / 3); c.text(c.cut(b.value, vw), end - vw, y, b.look == Btn.Look.PLATE ? Ui.HUD_FADED : Ui.INK_FADED, shadow); end -= vw + 6; }
        if (b.part >= 0) { int gx = b.x + b.w - 5 - 66 - 44, gy = y + 2, n = Math.round(40 * Math.min(1, b.part)); c.fill(gx, gy + 1, gx + 40, gy + 3, 0x606B5540); c.fill(gx, gy + 1, gx + n, gy + 3, Ui.WAX); c.fill(gx + n - 1, gy - 1, gx + n + 2, gy + 5, Ui.INK); end = Math.min(end, gx - 6); }
        var s = c.cut(b.label, end - x);
        c.text(s, centre ? x + Math.max(0, end - x - c.width(b.label)) / 2 : x, y, col, shadow);
    }
    public static void frame(Canvas c, int x, int y, int w, int h, int col) { c.fill(x, y, x + w, y + 1, col); c.fill(x, y + h - 1, x + w, y + h, col); c.fill(x, y + 1, x + 1, y + h - 1, col); c.fill(x + w - 1, y + 1, x + w, y + h - 1, col); }

    /** What the pointed button does, in a fixed place, so that it never covers its neighbours. At most two lines. */
    public static void hint(Canvas c, Btn b, int x, int y, int w, int col, boolean shadow) { if (b != null && b.hint != null) c.block(b.hint, x, y, w, 2, col, shadow); }

    public static void tooltip(Canvas c, Component text, int mx, int my) {
        var lines = c.split(text, Math.min(180, c.w() - 24)); int w = lines.size() == 1 ? c.width(text) : Math.min(180, c.w() - 24);
        int h = lines.size() * 10 + 8, x = Math.clamp(mx + 10, 4, Math.max(4, c.w() - w - 14)), y = my - h - 4 < 4 ? Math.min(my + 14, c.h() - h - 4) : my - h - 4;
        c.above(); c.sprite("tooltip", x, y, w + 10, h);
        for (int i = 0; i < lines.size(); i++) c.text(lines.get(i), x + 5, y + 5 + i * 10, Ui.HUD_TEXT, false);
    }

    /** "previous 1 / 3 next" at the bottom of a page; nothing when there is one page. */
    public static void pager(List<Btn> out, String id, int x, int y, int w, int page, int pages, java.util.function.IntConsumer go) {
        if (pages < 2) return;
        out.add(new Btn(id + "<", x, y, 20, 14, Component.literal("<"), Btn.Look.PAPER, () -> go.accept(page - 1)).enabled(page > 0).hint(Page.t("previous")));
        out.add(new Btn(id + ">", x + w - 20, y, 20, 14, Component.literal(">"), Btn.Look.PAPER, () -> go.accept(page + 1)).enabled(page < pages - 1).hint(Page.t("next_page")));
    }
    public static void pagerText(Canvas c, int x, int y, int w, int page, int pages) { if (pages > 1) c.centered(Page.t("page", page + 1, pages), x + w / 2, y + 3, Ui.INK_FADED, false); }
    /** Ink bar, 0 to 1. */
    public static void bar(Canvas c, int x, int y, int w, float part, int col) { c.fill(x, y, x + w, y + 3, 0x50000000); c.fill(x, y, x + Math.round(w * Math.clamp(part, 0f, 1f)), y + 3, col); }
}
