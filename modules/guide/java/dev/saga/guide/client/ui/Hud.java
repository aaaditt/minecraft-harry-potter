package dev.saga.guide.client.ui;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.client.Ui;
import dev.saga.guide.Net;
import dev.saga.guide.StageInfo;
import dev.saga.guide.client.Options;
import dev.saga.guide.client.State;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.List;

/** Everything the guide draws over the world. Areas are fixed in DESIGN.md 2.4. */
public final class Hud {
    private Hud() {}
    public static final int WIDTH = 150, HEIGHT = 58;
    private static Component t(String k, Object... a) { return Component.translatable("guide.hogwarts_saga." + k, a); }
    /** The chosen size, or less in a small window: task lines (150) and messages (104) must fit side by side. */
    public static float size(Canvas c) { return Math.min(Options.get().hud_size / 100f, Math.max(0.75f, (c.w() - 24) / (float) (WIDTH + 104))); }
    private static float fade(long since, int total, int in, int out) {
        if (!Options.get().motion) return since <= total ? 1 : 0;
        return Math.min(Ui.ease(since / (float) in), Math.clamp((total - since) / (float) out, 0f, 1f));
    }

    /** The big card has the screen to itself. */
    private static boolean chapterCard() { var k = State.cards.peek(); return k != null && k.from >= 0 && k.what.chapter() > 0; }
    /** Lowest pixel of the task lines as last drawn, and the lowest one of the small card. */
    static int tasksEnd, cardEnd; public static int askEnd, subtitleTop = 100000;
    /** Call when the task lines are not drawn in this frame. */
    public static void noTasks() { tasksEnd = 0; BUSY[0] = null; }
    /** Where words stand: tasks, question, subtitle, card, message. Marks of the world are drawn first and stay away from there. */
    private static final int[][] BUSY = new int[5][];
    private static boolean covered(float x, float y, int half) { for (int[] b : BUSY) if (b != null && x + half > b[0] && x - half < b[2] && y + 16 > b[1] && y - 9 < b[3]) return true; return false; }
    /** Top of a centred box that is w wide: under the task lines if it would touch them. */
    private static int below(Canvas c, int w, int y) { return (c.w() - w) / 2f < 12 + WIDTH * size(c) ? Math.max(y, tasksEnd + 4) : y; }

    // ---- objective, top left

    public static void objective(Canvas c, double x, double y, double z, float yaw, boolean here, long now) {
        tasksEnd = 0; BUSY[0] = null; List<Objective> all = State.goals; if (all.isEmpty() && State.side == null || chapterCard()) return;
        c.push(); c.move(8, 8); c.scale(size(c));
        int at = 0;
        if (!all.isEmpty()) {
            List<State.Task> tasks = State.tasks(x, z); int tw = WIDTH - 21, n = tasks.size(); Objective a = null; for (State.Task k : tasks) if (k.followed()) a = k.shown();
            // One task gets four rows. With several, the followed one gets two rows and the others one.
            record Row(FormattedCharSequence s, int kind, boolean hot) {}
            List<Row> rows = new ArrayList<>();
            if (n == 1) { Objective o = tasks.get(0).shown(); for (var s : limit(c, counted(o), tw, 4)) rows.add(new Row(s, rows.isEmpty() && State.finished(o) ? 2 : 0, true)); }
            else for (int i = 0; i < Math.min(4, n); i++) {
                Objective o = tasks.get(i).shown(); boolean done = State.finished(o), hot = tasks.get(i).followed(); int k = done ? 2 : 1;
                for (var s : hot ? limit(c, counted(o), tw, n < 4 ? 3 : 2) : List.of(brief(c, counted(o), tw))) { rows.add(new Row(s, k, hot)); k = 0; }
            }
            Component foot = a == null ? null : foot(c, a, x, y, z, here, tw, now);
            int h = rows.size() * 9 + (foot == null ? 0 : 9) + 5; long since = now - State.goalsChanged;
            float slide = Options.get().motion ? Ui.ease(since / 250f) : 1;
            c.push(); c.move((slide - 1) * 12, 0);
            strip(c, 0, 0, WIDTH, h, slide);
            if (since < 2400) { float g = 1 - since / 2400f; c.sprite("goldline", 4, h - 1, Math.round((WIDTH - 8) * slide), 3, Canvas.alpha(0xFFFFFFFF, g)); }
            for (int i = 0; i < rows.size(); i++) {
                Row r = rows.get(i); int ry = 3 + i * 9;
                if (r.kind == 1) c.sprite("box", 6, ry, 8, 8, r.hot ? Ui.HUD_TEXT : Ui.HUD_FADED); else if (r.kind == 2) c.sprite("tick", 6, ry, 8, 8, 0xFF9FD88A);
                c.text(r.s, 18, ry, Canvas.alpha(r.hot ? Ui.HUD_TEXT : Ui.HUD_FADED, slide), true);
            }
            if (foot != null) {
                int fy = 3 + rows.size() * 9;
                if (here && a.target() != null) needle(c, 9.5f, n == 1 ? 7.5f : fy + 3.5f, a.target(), x, z, yaw);
                c.text(c.cut(foot, tw), 18, fy, Canvas.alpha(Ui.HUD_FADED, slide), true);
            }
            c.pop(); at = h + 2;
        }
        if (State.side != null) {
            Objective o = State.side; strip(c, 0, at, WIDTH, 21, 1);
            c.sprite("quill", 4, at + 2, 10, 10); c.text(c.cut(counted(o), WIDTH - 21), 18, at + 3, Ui.HUD_TEXT, true);
            Component foot = foot(c, o, x, y, z, here, WIDTH - 21, now); if (foot != null) c.text(c.cut(foot, WIDTH - 21), 18, at + 12, Ui.HUD_FADED, true);
            if (here && o.target() != null) needle(c, 9.5f, at + 15.5f, o.target(), x, z, yaw);
        }
        tasksEnd = 8 + Math.round((State.side == null ? at - 2 : at + 21) * size(c)); c.pop(); BUSY[0] = new int[]{4, 4, 12 + Math.round(WIDTH * size(c)), tasksEnd + 4};
    }
    /** The common ground of everything over the world: dark, 40 to 50 %, soft at the rim, so the rim lies outside the given area. */
    private static void strip(Canvas c, int x, int y, int w, int h, float a) { c.sprite("strip", x - 3, y - 3, w + 6, h + 6, Canvas.alpha(0xFFFFFFFF, a)); }
    private static List<FormattedCharSequence> limit(Canvas c, Component t, int w, int max) {
        var l = c.split(t, w); if (l.size() <= max) return l;
        var out = new ArrayList<>(l.subList(0, max)); out.set(max - 1, Canvas.dotted(l.get(max - 1))); return out;
    }
    /** One row: a text that is too long ends at a comma, colon or bracket if it can, so the row still reads as a whole. */
    static FormattedCharSequence brief(Canvas c, Component t, int w) {
        if (c.width(t) <= w) return c.line(t);
        String s = t.getString();
        for (int i = s.length() - 1; i > 3; i--) if (",:;(".indexOf(s.charAt(i)) >= 0) { Component p = Component.literal(s.substring(0, i).strip()); if (c.width(p) <= w) return c.line(p); }
        return c.cut(t, w);
    }
    static Component counted(Objective o) { return o.goal() > 1 ? Component.empty().append(o.text()).append(" " + o.done() + "/" + o.goal()) : o.text(); }
    /** How far, and the place in words. When both do not fit in one row they take turns. */
    static Component foot(Canvas c, Objective o, double x, double y, double z, boolean here, int width, long now) {
        if (!here) return o.target() == null ? null : t("hud.outside", Host.get().key("menu"));
        Component d = o.target() == null ? null : distance(o.target(), x, y, z);
        if (d == null) return o.where();
        if (o.where() == null) return d;
        Component both = Component.empty().append(d).append(" - ").append(o.where());
        return c.width(both) <= width ? both : now / 5000 % 2 == 0 ? d : o.where();
    }
    static Component distance(BlockPos p, double x, double y, double z) {
        int flat = (int) Math.round(Math.hypot(p.getX() + .5 - x, p.getZ() + .5 - z)), up = (int) Math.round(p.getY() - y);
        return flat < 4 && Math.abs(up) < 4 ? t("hud.here") : up >= 4 ? t("hud.up", flat, up) : up <= -4 ? t("hud.down", flat, -up) : t("hud.distance", flat);
    }
    /** Angle of the needle on screen: 0 points up, which is straight ahead. */
    public static float heading(double dx, double dz, float yaw) { double a = Math.toRadians(Math.toDegrees(Math.atan2(-dx, dz)) - yaw); return (float) Math.atan2(Math.sin(a), Math.cos(a)); }
    private static void needle(Canvas c, float cx, float cy, BlockPos p, double x, double z, float yaw) {
        c.push(); c.move(cx, cy); c.turn(heading(p.getX() + .5 - x, p.getZ() + .5 - z, yaw)); c.move(-4.5f, -4.5f); c.sprite("needle", 0, 0, 9, 9); c.pop();
    }

    // ---- marks in the world. sx, sy: where the place is on screen

    public static void waypoint(Canvas c, float sx, float sy, int blocks, boolean side) {
        if (blocks < 5 || covered(sx, sy, 8)) return;
        double off = Math.hypot(sx - c.w() / 2f, sy - c.h() / 2f); float a = off < 24 ? 0.35f : 0.9f;      // out of the way of aiming
        c.push(); c.move(sx, sy); c.sprite(side ? "quill" : "pin", -4, -4, 9, 9, Canvas.alpha(0xFFFFFFFF, a));
        Component d = Component.literal(Integer.toString(blocks)); c.text(c.line(d), -c.width(d) / 2, 7, Canvas.alpha(Ui.HUD_TEXT, a), true); c.pop();
    }
    public static void ping(Canvas c, float sx, float sy, Net.Ping p, int blocks, long since) {
        if (covered(sx, sy, 6 + c.width(p.name()) / 2)) return;
        float a = Math.min(1, (State.PING_MS - since) / 800f), pop = Options.get().motion ? 1 + 0.8f * (1 - Ui.ease(since / 250f)) : 1;
        c.push(); c.move(sx, sy); c.scale(pop); c.sprite("ping", -4, -9, 9, 9, Canvas.alpha(p.color(), a)); c.fill(-1, -7, 2, -4, Canvas.alpha(0xFFFFFFFF, a));
        Component n = Component.empty().append(p.name()).append(" " + blocks); c.text(c.line(n), -c.width(n) / 2, 3, Canvas.alpha(Ui.HUD_TEXT, a), true); c.pop();
    }

    // ---- words over play, lower third

    public static void subtitle(Canvas c, long now) {
        subtitleTop = 100000; BUSY[2] = null; var s = State.front(State.subtitles, now); if (s == null) return;
        Dialogue.Line l = s.what.line(); boolean cold = "cold".equals(l.mood()); float k = Options.get().subtitle_size / 100f, a = fade(now - s.from, s.millis, 200, 250);
        int max = (int) (Math.min(c.w() - 24, 320) / k); Component words = cold ? Canvas.title(l.text()) : l.text(); var rows = c.split(words, max - 16);
        int wide = 0; Component who = l.speaker(); boolean named = !who.getString().isEmpty();
        wide = rows.size() > 1 ? max - 16 : c.width(words); if (named) wide = Math.max(wide, c.width(who));
        int h = rows.size() * 10 + (named ? 10 : 0) + 6, w = wide + 16; subtitleTop = c.h() - 74 - Math.round(h * k); BUSY[2] = new int[]{Math.round(c.w() / 2f - w * k / 2), subtitleTop, Math.round(c.w() / 2f + w * k / 2), c.h() - 74};
        c.push(); c.move(c.w() / 2f - w * k / 2, c.h() - 74 - h * k + (1 - a) * 4); c.scale(k);
        if (cold) c.sprite("dialogue_cold", -12, -6, w + 24, h + 12, Canvas.alpha(0xFFFFFFFF, a)); else strip(c, 0, 0, w, h, a);
        int y = 4; if (named) { c.text(c.line(who), 8, y, Canvas.alpha(cold ? 0xFFAFC4BC : 0xFFE8C878, a), true); y += 10; }
        int col = cold ? 0xFFE6EDE8 : "warm".equals(l.mood()) ? 0xFFFFEBCB : Ui.HUD_TEXT;
        for (var r : rows) { c.text(r, 8, y, Canvas.alpha(col, a), true); y += 10; }
        c.pop();
    }

    // ---- cards

    public static final int CARD_MS = 3500, SMALL_MS = 3200;
    public static void card(Canvas c, long now) {
        // In a low window a question and a small card have no room together: the card waits.
        cardEnd = 0; BUSY[3] = null; var first = State.cards.peek(); if (first != null && first.from < 0 && first.what.chapter() == 0 && State.ask != null && c.h() < 300) return;
        var s = State.front(State.cards, now); if (s == null) return;
        long since = now - s.from; Net.Card k = s.what; float a = fade(since, s.millis, 500, 500);
        if (k.chapter() > 0) {
            // From top to bottom: engraving of the chapter in gold, mirror mark with the number, name, gold line. All of it between the black bars.
            int bar = Math.round(c.h() * 0.12f * a), sh = Math.clamp(Math.round(c.h() * 0.27f), 60, 130), sw = sh * 5 / 3, y0 = Math.max((c.h() - sh - 76) / 2 - 8, c.h() * 12 / 100 + 1);
            c.fill(0, 0, c.w(), bar, 0xFF000000); c.fill(0, c.h() - bar, c.w(), c.h(), 0xFF000000);
            c.art("band", 0, y0 - 20, c.w(), sh + 116, Canvas.alpha(0xFFFFFFFF, a));
            c.art("scene_" + k.chapter(), (c.w() - sw) / 2, y0 + Math.round((1 - Ui.ease(since / 900f)) * 5), sw, sh, Canvas.alpha(0xFFE8C878, a));
            Component small = t("menu.chapter", roman(k.chapter())); int wide = c.width(small) + 24, sx = (c.w() - wide) / 2, y = y0 + sh + 3;
            mark(c, sx, y, 20, a); c.text(c.line(small), sx + 24, y + 6, Canvas.alpha(0xFFE8C878, a), true);
            c.heading(StageInfo.chapter(k.chapter()), c.w() / 2, y + 22, 3f, c.w() - 40, Canvas.alpha(0xFFFFF6E0, a), true, 1);
            int gold = Math.round(Math.min(220, c.w() - 60) * Ui.ease(since / 900f)); c.sprite("goldline", (c.w() - gold) / 2, y + 58, gold, 3, Canvas.alpha(0xFFFFFFFF, a));
        } else {
            boolean hasSmall = !k.small().getString().isEmpty(); int w = Math.min(c.w() - 20, Math.max(c.width(k.small()), Math.round(c.width(Canvas.title(k.large())) * 1.6f)) + 28), y = below(c, w, 22) - Math.round((1 - a) * 4);
            int high = hasSmall ? 34 : 21; cardEnd = y + high + 5; BUSY[3] = new int[]{(c.w() - w) / 2, y, (c.w() + w) / 2, cardEnd};
            strip(c, (c.w() - w) / 2, y, w, high, a);
            if (hasSmall) c.centered(k.small(), c.w() / 2, y + 3, Canvas.alpha(0xFFE8C878, a), true);
            c.heading(k.large(), c.w() / 2, y + (hasSmall ? 16 : 4), 1.6f, w - 12, Canvas.alpha(0xFFFFF6E0, a), true, 1);
            c.sprite("goldline", (c.w() - w) / 2, y + high - 1, w, 3, Canvas.alpha(0xFFFFFFFF, a));
        }
    }
    /** The mirror as a small round mark with its cracks so far. */
    static void mark(Canvas c, int x, int y, int size, float a) { int col = Canvas.alpha(0xFFFFFFFF, a); c.sprite("mark_0", x, y, size, size, col); for (int i = 1; i <= Math.min(6, State.cracks()); i++) c.sprite("mark_" + i, x, y, size, size, col); }
    public static String roman(int n) { return new String[]{"0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"}[Math.clamp(n, 0, 8)]; }

    // ---- messages, top right, 104 x 40

    public static int toastMillis(Component title, Component text) { return 2600 + 45 * (title.getString().length() + text.getString().length()); }
    public static void toast(Canvas c, long now) {
        BUSY[4] = null;
        if (chapterCard()) return;
        var s = State.front(State.toasts, now); float k = size(c);
        if (s != null) {
            float a = fade(now - s.from, s.millis, 220, 300); Net.Toast m = s.what; int left = m.icon().isEmpty() ? 7 : 25, tw = 104 - left - 4;
            c.push(); c.move(c.w() - 8 - 104 * k + (1 - a) * 10, 8); c.scale(k);
            BUSY[4] = new int[]{c.w() - 12 - Math.round(104 * k), 4, c.w(), 12 + Math.round(40 * k)};
            c.sprite("toast", 0, 0, 104, 40, Canvas.alpha(0xFFFFFFFF, a));
            if (!m.icon().isEmpty() && a > 0.5f) { if (m.icon().endsWith(":quill")) c.sprite("quill", 8, 14, 10, 10); else c.item(m.icon(), 5, 12); }
            boolean only = m.text().getString().isEmpty(); var title = c.split(m.title(), tw); var text = c.split(m.text(), tw);
            if (only) for (int i = 0; i < Math.min(3, title.size()); i++) c.text(title.get(i), left, 5 + i * 10 + (title.size() == 1 ? 11 : 0), Canvas.alpha(0xFFE8C878, a), true);
            else {
                c.text(c.cut(m.title(), tw), left, 4, Canvas.alpha(0xFFE8C878, a), true);
                // Longer text turns its pages instead of growing over the screen.
                int pages = (text.size() + 1) / 2, page = (int) Math.min(pages - 1, (now - s.from) * pages / Math.max(1, s.millis));
                for (int i = 0; i < 2 && page * 2 + i < text.size(); i++) c.text(text.get(page * 2 + i), left, 16 + i * 10, Canvas.alpha(Ui.HUD_TEXT, a), true);
            }
            c.pop();
        }
        long q = now - State.remembered;
        if (q < 3000) { float a = fade(q, 3000, 250, 500); Component r = t("hud.remembered"); int w = c.width(r) + 18; c.push(); c.move(c.w() - 8 - w * k, 8 + (s == null ? 0 : 43 * k)); c.scale(k); strip(c, 0, 0, w, 14, a); c.sprite("quill", 3, 2, 10, 10, Canvas.alpha(0xFFFFFFFF, a)); c.text(c.line(r), 15, 3, Canvas.alpha(Ui.HUD_FADED, a), true); c.pop(); }
    }

    // ---- small question, under the cards

    public static void ask(Canvas c, long now) {
        BUSY[1] = null; var s = State.ask; if (s == null) return;
        if (s.from < 0) s.from = now;
        long since = now - s.from; if (since > s.millis) return;
        float a = fade(since, s.millis, 200, 200), k = size(c); int max = (int) Math.min(220, (c.w() - 16) / k); var rows = c.split(s.what.question(), max - 16);
        Component yes = t("ask.key", Host.get().key("ping"), t("ask.yes")), no = t("ask.key", Host.get().key("loadout"), t("ask.no"));
        int w = Math.max(rows.size() > 1 ? max : c.width(s.what.question()) + 16, c.width(yes) + c.width(no) + 40), h = rows.size() * 10 + 22;
        int y = Math.max(below(c, Math.round(w * k), 72), cardEnd == 0 ? 0 : cardEnd + 3); askEnd = y + Math.round(h * k); BUSY[1] = new int[]{Math.round(c.w() / 2f - w * k / 2) - 4, y - 4, Math.round(c.w() / 2f + w * k / 2) + 4, askEnd + 4};
        c.push(); c.move(c.w() / 2f - w * k / 2, y); c.scale(k); c.sprite("toast", -6, -4, w + 10, h + 8, Canvas.alpha(0xFFFFFFFF, a));
        for (int i = 0; i < rows.size(); i++) c.text(rows.get(i), 8, 4 + i * 10, Canvas.alpha(Ui.HUD_TEXT, a), true);
        c.text(c.line(yes), 8, h - 14, Canvas.alpha(0xFFB9E2A4, a), true); c.text(c.line(no), w - 8 - c.width(no), h - 14, Canvas.alpha(0xFFE8B9A4, a), true);
        c.fill(4, h - 2, 4 + Math.round((w - 8) * (1 - since / (float) s.millis)), h - 1, Canvas.alpha(0xFFE8C878, a)); c.pop();
    }
}
