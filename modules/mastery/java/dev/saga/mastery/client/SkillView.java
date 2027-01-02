package dev.saga.mastery.client;

import dev.saga.mastery.NoteIds;
import dev.saga.mastery.Xp;

import java.util.*;

/** The skill screen itself: an astrolabe with nine seals that move one ring inwards with every rank, and one page per subject. Two sizes. Pure drawing and hit areas. */
public final class SkillView {
    public static final int INK = 0xFF2E2118, FADED = 0xFF6B5540, GOLD = 0xFFB98B3E, LINE = 0x55523C28;
    /** An area that can be clicked or focused. action: "subject:3", "node:2", "begin", "track", "travel", "path:1", "notes", "back", "leave". round: a disc, not a box. tip: shown beside the mouse, null = nothing more to say than what is there. */
    public record Hit(int x, int y, int w, int h, String action, String label, boolean round, String tip) {
        boolean in(double mx, double my) { if (round) { double r = w / 2.0; return Math.hypot(mx - x - r, my - y - r) <= r; } return mx >= x && my >= y && mx < x + w && my < y + h; }
        public boolean meets(Hit q) { return round && q.round ? Math.hypot(x + w / 2.0 - q.x - q.w / 2.0, y + h / 2.0 - q.y - q.h / 2.0) < (w + q.w) / 2.0 - 1.6 : x < q.x + q.w && q.x < x + w && y < q.y + q.h && q.y < y + h; }
    }
    private record Tip(int x, int y, int w, int h, String text) {}
    public Book book = new Book(); public int subject = -1, node = 1; public boolean notes; public int focus = -1; public final List<Hit> hits = new ArrayList<>(); private final List<Tip> tips = new ArrayList<>();
    private Canvas c; private int mx, my, x0, y0, w, h, lastMx = -1, lastMy = -1; private float time; private boolean big; private final float[] at = new float[9]; private float hand = Float.NaN, before;
    /** The subject the plate on the right speaks about; stays when the mouse goes on to its buttons. */
    public int shown = -1;
    /** 0 to 1 while a page opens. */
    public float open = 1;
    /** Parts of the radius at which the seals lie: outside, then the four engraved rings (gen/gui.py draws them there). */
    static final double[] RING = {.815, .685, .565, .445, .335};

    /** Width and height of the page at a screen size. */
    public static int[] size(int width, int height) { boolean b = width >= 428 && height >= 268; return new int[]{b ? 420 : 308, b ? 262 : 226}; }
    public void draw(Canvas canvas, int width, int height, int mouseX, int mouseY, float seconds) {
        c = canvas; mx = mouseX; my = mouseY; float dt = Math.clamp(seconds - before, 0, .1f); before = time = seconds; hits.clear(); tips.clear(); int[] s = size(width, height); w = s[0]; h = s[1]; big = w > 308; x0 = (width - w) / 2; y0 = (height - h) / 2 + Math.round((1 - open) * 12);
        c.sprite(big ? "mastery/page_l" : "mastery/page_s", x0, y0, w, h);
        if (subject < 0) overview(dt); else page();
        if (focus >= hits.size()) focus = hits.size() - 1;
        Hit f = focused(); if (f != null && f.round) c.sprite("mastery/focus", f.x - 3, f.y - 3, f.w + 6, f.h + 6); else if (f != null) frame(f.x - 1, f.y - 1, f.w + 2, f.h + 2, GOLD);
        lastMx = mx; lastMy = my; tooltip();
    }
    public Hit at(double x, double y) { for (Hit k : hits) if (k.in(x, y)) return k; return null; }
    public Hit focused() { return focus >= 0 && focus < hits.size() ? hits.get(focus) : null; }
    private void hit(int x, int y, int w, int h, String action, String label) { hits.add(new Hit(x, y, w, h, action, label, false, null)); }
    private void disc(int x, int y, int d, String action, String label, String tip) { hits.add(new Hit(x - d / 2, y - d / 2, d, d, action, label, true, tip)); }

    // ---- small parts
    private void frame(int x, int y, int w, int h, int col) { c.fill(x, y, w, 1, col); c.fill(x, y + h - 1, w, 1, col); c.fill(x, y + 1, 1, h - 2, col); c.fill(x + w - 1, y + 1, 1, h - 2, col); }
    private static final int TALL = 16;
    private void button(int x, int y, int w, String label, String action) { boolean on = mx >= x && my >= y && mx < x + w && my < y + TALL || focused() != null && focused().action.equals(action); c.sprite(on ? "ui/button_hover" : "ui/button", x, y, w, TALL); String s = cut(label, w - 8); c.text(s, x + (w - c.width(s) + 1) / 2, y + 4, INK); hit(x, y, w, TALL, action, label); }
    private String cut(String s, int width) { if (c.width(s) <= width) return s; while (s.length() > 1 && c.width(s + "...") > width) s = s.substring(0, s.length() - 1); return s.stripTrailing() + "..."; }
    private int para(String s, int x, int y, int width, int col, int max) { List<String> l = c.wrap(s, width); if (l.size() > max && max > 0) tips.add(new Tip(x, y, width, max * 10, s)); for (int i = 0; i < Math.min(max, l.size()); i++) { c.text(i == max - 1 && l.size() > max ? cut(l.get(i) + " ...", width) : l.get(i), x, y, col); y += 10; } return y; }
    private void head(String s, int x, int y, float scale, int room, int col) { c.title(s, x, y, Math.min(scale, room / (float) Math.max(1, c.titleWidth(s))), col); }
    private void rule(int x, int y, int w) { c.sprite("ui/divider", x, y, w, 6); }
    private void tooltip() {
        String t = null; Hit k = at(mx, my); if (k != null) t = k.tip; if (t == null) for (Tip q : tips) if (mx >= q.x && my >= q.y && mx < q.x + q.w && my < q.y + q.h) t = q.text; if (t == null) return;
        List<String> l = new ArrayList<>(); for (String p : t.split("\n")) l.addAll(c.wrap(p, 150)); int tw = 0; for (String s : l) tw = Math.max(tw, c.width(s)); int bw = tw + 12, bh = l.size() * 10 + 9, x = Math.clamp(mx + 10, x0 + 2, x0 + w - bw - 2), y = my - bh - 4 < y0 + 2 ? Math.min(my + 14, y0 + h - bh - 2) : my - bh - 4;
        c.above(); c.sprite("ui/tooltip", x, y, bw, bh); for (int i = 0; i < l.size(); i++) c.text(l.get(i), x + 6, y + 5 + i * 10, INK);
    }
    private String k(String s) { return "mastery.hogwarts_saga.screen." + s; }
    private String name(int s) { return c.tr("subject.hogwarts_saga." + Book.ID[s]); }
    private String rank(int r) { return c.tr("rank.hogwarts_saga." + Book.RANK[r]); }
    private String place(int s) { return c.tr("anchor.hogwarts_saga." + Book.PLACE[s]); }
    private String seal(int s) { return (closed(s) ? "mastery/shut_" : "mastery/seal_") + Book.ID[s]; }
    private boolean closed(int s) { return book.rank[s] == 0 && book.next[s] == 0; }

    /** One sentence: what to do next in this subject. */
    public String next(int s) {
        int n = book.next[s], r = book.rank[s]; String t = c.tr(book.teacher(s));
        if (n == 14) return c.tr(k("next.trial"), t); if (n > 10) return c.tr(k("next.exam"), rank(n - 10), t); if (n > 0) return c.tr(k("next.lesson"), n, t);
        if (r >= 4) return c.tr(k("next.done"));
        return switch (Xp.Why.values()[Math.clamp(book.why[s], 0, Xp.Why.values().length - 1)]) {
            case CLOSED -> c.tr(k("next.opens"), t); case XP -> c.tr(k("next.xp"), book.when[s]); case SLOTS -> c.tr(k("next.slots")); default -> c.tr(k("next.before"));
        };
    }
    /** Who is how far, for a tooltip and for the narrator. */
    private String mates(int s) { StringBuilder b = new StringBuilder(); for (int i = 0; i < book.mates.length; i++) b.append(i == 0 ? "" : "\n").append(book.mates[i]).append(": ").append(rank(book.mateRank(i, s))); return b.toString(); }
    private String words(int s) { return name(s) + ", " + (closed(s) ? c.tr(k("closed")) + ". " + c.tr(book.teacher(s)) + ", " + place(s) : rank(book.rank[s])) + ". " + next(s) + (book.mates.length == 0 ? "" : ". " + mates(s).replace("\n", ", ")); }

    // ------------------------------------------------------------ the astrolabe
    private void overview(float dt) {
        int r = big ? 110 : 86, cx = x0 + r + (big ? 16 : 9), cy = y0 + h - r - (big ? 20 : 19), best = book.best(), seal = big ? 24 : 20;
        for (int i = 0; i < 9; i++) { float[] p = spot(cx, cy, r, i); if (Math.hypot(mx - p[0], my - p[1]) < seal / 2.0 && (mx != lastMx || my != lastMy)) shown = i; }
        if (focused() != null && focus < 9 && focused().action.startsWith("subject")) shown = focus; if (shown < 0) shown = best < 0 ? 0 : best;
        head(c.tr(k("title")), x0 + 16, y0 + 8, big ? 1.5f : 1.3f, 120, INK); String m = c.tr(k("masteries"), book.masteries, book.free ? 9 : Xp.MASTERIES); c.text(m, x0 + w - 16 - c.width(m), y0 + 11, FADED);
        c.sprite(big ? "mastery/astrolabe_l" : "mastery/astrolabe_s", cx - r, cy - r, r * 2, r * 2);
        // The finished part of each way is laid in with the colour of the subject.
        for (int i = 0; i < 9; i++) { double a = Math.PI * 2 * i / 9; float[] p = spot(cx, cy, r, i); double d = Math.hypot(p[0] - cx, p[1] - cy); if (closed(i)) continue; double out = r * .885; c.line(cx + Math.sin(a) * out, cy - Math.cos(a) * out, cx + Math.sin(a) * d, cy - Math.cos(a) * d, 3, 0xFFEBCB74); c.line(cx + Math.sin(a) * out, cy - Math.cos(a) * out, cx + Math.sin(a) * d, cy - Math.cos(a) * d, 2, Book.INK[i]); }
        // The pointer swings to what the school recommends and trembles a little, like a compass.
        int goal = best < 0 ? shown : best; float want = goal * 40; if (Float.isNaN(hand)) hand = want - 50; float turn = ((want - hand) % 360 + 540) % 360 - 180; hand += turn * Math.min(1, dt * 5); c.spin(big ? "mastery/hand_l" : "mastery/hand_s", cx, cy, 15, r * 2, hand + (float) Math.sin(time * 2.1) * .9f);
        for (int i = 0; i < 9; i++) {
            float aim = (float) RING[Math.clamp(book.rank[i], 0, 4)]; at[i] = at[i] == 0 ? aim : at[i] + (aim - at[i]) * Math.min(1, dt * 4); float[] p = spot(cx, cy, r, i); int sx = Math.round(p[0]), sy = Math.round(p[1]), d = seal + (i == shown ? 2 : 0);
            if (book.next[i] != 0) c.sprite("mastery/focus", sx - d / 2 - 2, sy - d / 2 - 2, d + 4, d + 4);
            c.sprite(seal(i), sx - d / 2, sy - d / 2, d, d); disc(sx, sy, seal, "subject:" + i, words(i), null);
        }
        beads(cx, cy, r); int hub = Math.round(r * .15f); String sum = String.valueOf(book.masteries); c.sprite("mastery/node_full", cx - 11, cy - 11, 22, 22); c.title(sum, cx - c.titleWidth(sum) * 1.3f / 2 + .5f, cy - 5, 1.3f, INK); tips.add(new Tip(cx - hub, cy - hub, hub * 2, hub * 2, m));
        plate(shown, cx + r + (big ? 16 : 8), y0 + (big ? 30 : 25), x0 + w - (big ? 18 : 12)); c.text(cut(c.tr(k("foot")), w - 28), x0 + 14, y0 + h - 14, FADED);
    }
    private float[] spot(int cx, int cy, int r, int i) { double a = Math.PI * 2 * i / 9; double d = (at[i] == 0 ? RING[Math.clamp(book.rank[i], 0, 4)] : at[i]) * r; return new float[]{(float) (cx + Math.sin(a) * d), (float) (cy - Math.cos(a) * d)}; }
    /** Friends are beads with their first letter on the rings of the subject looked at. */
    private void beads(int cx, int cy, int r) {
        int[] on = new int[5]; double a = Math.PI * 2 * shown / 9;
        for (int i = 0; i < Math.min(7, book.mates.length); i++) {
            int k = Math.clamp(book.mateRank(i, shown), 0, 4), n = on[k]++; double d = RING[k] * r, step = ((n / 2) * 10 + (big ? 18 : 15.5)) / d * (n % 2 == 0 ? 1 : -1); int x = (int) Math.round(cx + Math.sin(a + step) * d), y = (int) Math.round(cy - Math.cos(a + step) * d); c.sprite("mastery/bead", x - 5, y - 5, 11, 11); String l = book.mates[i].isEmpty() ? "?" : book.mates[i].substring(0, 1).toUpperCase(Locale.ROOT); c.text(l, x - (c.width(l) - 1) / 2, y - 4, INK); tips.add(new Tip(x - 5, y - 5, 10, 10, book.mates[i] + ": " + rank(k)));
        }
    }
    /** All about one subject, beside the disc. */
    private void plate(int s, int x, int y, int right) {
        int width = right - x, ink = Book.INK[s], r = book.rank[s], bottom = y0 + h - 19; boolean shut = closed(s); head(name(s), x, y, big ? 1.5f : 1.2f, width, ink); y += big ? 17 : 14;
        if (shut) { c.text(c.tr(k("closed")), x, y, FADED); y += 11; } else { c.text(rank(r), x, y, INK); String xp = r < 4 ? book.xp[s] + "/" + Xp.NEED[r + 1] : c.tr(k("xp.done"), book.xp[s]); c.text(xp, right - c.width(xp), y, FADED); y += 10; }
        int gap = (width - 7) / 4; for (int i = 0; i < 4; i++) { int a = x + gap * i + 3, e = x + gap * (i + 1) + 3; c.fill(a, y + 3, e - a, 2, 0x66523C28); double part = i < r ? 1 : i > r ? 0 : part(s, i); c.fill(a, y + 3, (int) Math.round((e - a) * part), 2, ink); }
        for (int i = 0; i <= 4; i++) { String pip = i <= r && !shut ? "full" : i == r + 1 ? "now" : "empty"; c.sprite("mastery/pip_" + pip, x + gap * i, y, 7, 7); tips.add(new Tip(x + gap * i - 2, y - 2, 11, 11, rank(i) + (i == 0 ? "" : ". " + how(i)))); } y += 11; rule(x, y, width); y += 9;
        int buttons = book.busy ? 1 : 3, by = bottom - buttons * (TALL + 2); String t = next(s); y = para(shut ? c.tr(book.teacher(s)) + ", " + place(s) : t, x, y, width, INK, 4) + 3;
        int lines = (by - y - 2) / 10; if (r < 4 && lines > 1) { if (lines > 3) { c.text(cut(c.tr(k("then.rank"), rank(r + 1)), width), x, y, ink); y += 10; lines--; } para(c.tr("mastery.hogwarts_saga.new." + Book.ID[s] + "." + (r + 1)), x, y, width, FADED, lines); } else if (r >= 4 && lines > 1) para(c.tr("path.hogwarts_saga." + Book.ID[s] + "." + Math.max(1, book.path[s])) + ". " + c.tr("mastery.hogwarts_saga.new." + Book.ID[s] + ".4"), x, y, width, FADED, lines);
        if (book.busy) { button(x, by, width, c.tr(k("leave")), "leave"); return; } boolean here = book.here[s] == 1;
        button(x, by, width, c.tr(k(here && book.next[s] != 0 ? "begin" : "track")), (here && book.next[s] != 0 ? "begin:" : "track:") + s); button(x, by + TALL + 2, width, c.tr(k("travel")), "travel:" + s); button(x, by + (TALL + 2) * 2, width, c.tr(k("open")), "open:" + s);
    }
    private String how(int r) { return c.tr(k(r == 1 ? "how.1" : r < 4 ? "how.2" : "how.4"), r, Xp.NEED[r]); }

    // ------------------------------------------------------------ one subject
    private void page() {
        int s = subject, r = book.rank[s], ink = Book.INK[s], x = x0 + 14, right = x0 + w - 14, y = y0 + 9, p = book.path[s]; boolean shut = closed(s);
        int th = big ? 112 : 88, top = y0 + 30, gs = big ? 112 : 88; c.sprite("mastery/ghost_" + Book.ID[s], x0 + w * 36 / 100 - gs / 2, top, gs, gs);
        c.sprite(seal(s), x, y - 2, 22, 22); int bw = c.width(c.tr(k("back"))) + 14; button(right - bw, y, bw, c.tr(k("back")), "back"); head(name(s), x + 27, y - 3, 1.4f, right - bw - x - 35, ink);
        c.text(cut(shut ? c.tr(k("closed")) + " \u00b7 " + place(s) : rank(r) + " \u00b7 " + (r < 4 ? c.tr(k("xp"), book.xp[s], Xp.NEED[r + 1]) : c.tr(k("xp.done"), book.xp[s])), right - bw - x - 35), x + 27, y + 14, FADED);
        if (book.mates.length > 0) tips.add(new Tip(x + 27, y - 2, 150, 24, mates(s)));
        // The way: three ranks, then it parts into two branches.
        int span = right - x, mid = top + th / 2 - 4, n0 = x + 6; int[] nx = {x + span * 20 / 100, x + span * 43 / 100, x + span * 66 / 100, right - 20, right - 20}, ny = {mid + 4, mid - 4, mid + 2, top + 15, top + th - (big ? 30 : 23)};
        vein(n0, mid, nx[0], ny[0], r >= 1 ? 1 : part(s, 0), ink, 0); vein(nx[0], ny[0], nx[1], ny[1], r >= 2 ? 1 : part(s, 1), ink, 0); vein(nx[1], ny[1], nx[2], ny[2], r >= 3 ? 1 : part(s, 2), ink, 0);
        vein(nx[2], ny[2], nx[3], ny[3], p == 2 ? 0 : r >= 4 ? 1 : p == 1 ? part(s, 3) : 0, ink, -1); vein(nx[2], ny[2], nx[4], ny[4], p == 1 ? 0 : r >= 4 ? 1 : p == 2 ? part(s, 3) : 0, ink, 1); c.sprite(shut ? "mastery/pip_empty" : "mastery/pip_full", n0 - 3, mid - 3, 7, 7);
        for (int i = 0; i < 5; i++) {
            int rk = Math.min(4, i + 1), way = i - 2; boolean got = r >= rk && (i < 3 || p == way), mine = i >= 3 && p == way; String st = got || mine && r >= 3 ? "full" : r + 1 == rk && (i < 3 || p != 3 - way) ? "now" : "empty"; int d = 26;
            if (!notes && node == i) c.sprite("mastery/focus", nx[i] - 16, ny[i] - 16, 32, 32); c.sprite("mastery/node_" + st, nx[i] - d / 2, ny[i] - d / 2, d, d); c.sprite("mastery/pic_" + Book.ID[s] + "_" + i, nx[i] - 8, ny[i] - 8, 17, 17); if (st.equals("empty")) c.sprite("mastery/veil", nx[i] - 9, ny[i] - 9, 18, 18);
            String l = i < 3 ? rank(rk) : c.tr("path.hogwarts_saga." + Book.ID[s] + "." + way), full = l + ". " + (i < 3 ? how(rk) + "\n" + c.tr("mastery.hogwarts_saga.new." + Book.ID[s] + "." + rk) : c.tr("path.hogwarts_saga." + Book.ID[s] + "." + way + ".a")); int lw = c.width(l); c.text(l, Math.clamp(nx[i] - lw / 2, x, right - lw), ny[i] + 15, got || mine ? ink : FADED); disc(nx[i], ny[i], d, "node:" + i, full.replace("\n", ". "), full);
        }
        // Lessons as stamps; the notes.
        y = top + th + 1; rule(x, y, span); y += 8; int lx = x; String ll = c.tr(k("lessons")); c.text(ll, lx, y + 3, FADED); lx += c.width(ll) + 6;
        for (int i = 0; i < 3; i++) { int g = book.grade[s * 3 + i]; c.sprite(g == 0 ? "mastery/stamp_none" : "mastery/stamp_" + (g - 1), lx, y, 13, 13); tips.add(new Tip(lx, y, 13, 13, c.tr(k("lesson"), i + 1) + ": " + (g == 0 ? c.tr(k("not.yet")) : c.tr("grade.hogwarts_saga." + (g - 1))))); lx += 17; }
        int count = Integer.bitCount(book.notes[s]), bottom = y0 + h - 29; String nl = c.tr(k("notes"), count); int nw = Math.max(80, c.width(nl) + 14), by = y + 18;
        if (big) { int col = right - 184; c.text(nl, col, y + 3, ink); notePage(s, col, by, 184, bottom); detail(s, x, by, col - x - 12, bottom); }
        else { button(right - nw, y - 1, nw, notes ? c.tr(k("details")) : nl, "notes"); if (notes) notePage(s, x, by, span, bottom); else detail(s, x, by, span, bottom); }
        bottom += 3; rule(x, bottom - 1, span); bottom += 7; boolean here = book.here[s] == 1, start = book.next[s] != 0 && here && !book.busy; int edge = right;
        if (book.busy) { button(edge - 96, bottom, 96, c.tr(k("leave")), "leave"); edge -= 100; }
        else if (node >= 3 && !notes && r >= 3 && p != node - 2) { button(edge - 104, bottom, 104, c.tr(k("choose")), "path:" + (node - 2)); edge -= 108; }
        else if (start) { button(edge - 80, bottom, 80, c.tr(k("begin")), "begin:" + s); edge -= 84; }
        else if (!here) { button(edge - 50, bottom, 50, c.tr(k("travel")), "travel:" + s); button(edge - 50 - 82, bottom, 78, c.tr(k("track")), "track:" + s); edge -= 136; }
        String n = next(s); List<String> l = c.wrap(n, edge - x - 4); if (l.size() == 1) c.text(n, x, bottom + 4, book.next[s] != 0 ? ink : FADED); else para(n, x, bottom - 1, edge - x - 4, book.next[s] != 0 ? ink : FADED, 2);
    }
    private double part(int s, int i) { return book.rank[s] < i ? 0 : Math.clamp((book.xp[s] - Xp.NEED[i]) / (double) (Xp.NEED[i + 1] - Xp.NEED[i]), 0, 1); }
    /** A way from one medallion to the next, grown like a twig; the finished part is inked. bend: -1 up, 1 down for the two branches. */
    private void vein(int ax, int ay, int bx, int by, double done, int ink, int bend) {
        int n = 14; double px = ax, py = ay; for (int i = 1; i <= n; i++) { double t = i / (double) n, e = bend == 0 ? t : 1 - (1 - t) * (1 - t), x = ax + (bx - ax) * t, y = ay + (by - ay) * (bend == 0 ? t * t * (3 - 2 * t) : e) + (bend == 0 ? Math.sin(t * Math.PI) * 5 * (ay <= by ? -1 : 1) : 0); boolean in = t <= done + 1e-6 && done > 0; c.line(px, py, x, y, in ? 3 : 1.5f, in ? ink : 0xFFA08A64); px = x; py = y; }
    }

    /** Left: what you have now. Right: what the chosen medallion gives. */
    private void detail(int s, int x, int y, int width, int bottom) {
        int r = book.rank[s], i = node, half = (width - 12) / 2, x2 = x + half + 12, room = (bottom - y) / 10; String id = Book.ID[s]; if (i < 3 && i + 1 == r && r < 4) i = r < 3 ? r : 2 + Math.max(1, book.path[s]); c.fill(x + half + 5, y, 1, bottom - y - 2, LINE);
        c.text(cut(c.tr(k("now"), rank(r)), half), x, y, Book.INK[s]); int yy = para(r == 0 ? c.tr(k("now.none")) : c.tr("mastery.hogwarts_saga.new." + id + "." + r), x, y + 11, half, INK, Math.min(5, room - 1));
        if (r >= 3 && book.path[s] > 0 && yy + 10 <= bottom) para(c.tr("path.hogwarts_saga." + id + "." + book.path[s]) + ": " + c.tr("path.hogwarts_saga." + id + "." + book.path[s] + (r >= 4 ? ".b" : ".a")), x, yy + 1, half, FADED, (bottom - yy) / 10);
        int rk = Math.min(4, i + 1); String head = i < 3 ? rank(rk) : c.tr("path.hogwarts_saga." + id + "." + (i - 2)); c.text(cut(head, half), x2, y, Book.INK[s]); y += 11;
        if (i < 3) { y = para(c.tr("mastery.hogwarts_saga.new." + id + "." + rk), x2, y, half, INK, 4); List<String> n = c.wrap(numbers(s, rk), half); if (y + n.size() * 10 <= bottom) para(numbers(s, rk), x2, y, half, FADED, 2); }
        else { y = para(c.tr("path.hogwarts_saga." + id + "." + (i - 2) + ".a"), x2, y, half, INK, 4); if (y + 10 <= bottom) para(c.tr(k("then"), c.tr("path.hogwarts_saga." + id + "." + (i - 2) + ".b")), x2, y, half, FADED, (bottom - y) / 10); }
    }
    /** Before and after, in plain numbers. */
    private String numbers(int s, int r) {
        String id = Book.ID[s];
        return switch (id) {
            case "flying" -> c.tr(k("numbers.flying"), pct(Xp.broom(r - 1, "speed")), pct(Xp.broom(r, "speed")), pct(Xp.broom(r - 1, "turn")), pct(Xp.broom(r, "turn")));
            case "potions" -> c.tr(k("numbers.potions"), pct(Xp.potion(r - 1, "time")), pct(Xp.potion(r, "time")), pct(Xp.potion(r - 1, "heal")), pct(Xp.potion(r, "heal")));
            case "creatures" -> c.tr(k("numbers.creatures"), tenth(2 * Xp.bow(r - 1)), tenth(2 * Xp.bow(r)));
            default -> c.tr(k("numbers"), pct(Xp.cooldown(r - 1)), pct(Xp.cooldown(r)), pct(Xp.power(r - 1, "damage")), pct(Xp.power(r, "damage")));
        };
    }
    private static String pct(double d) { return Math.round(d * 100) + "%"; }
    private static String tenth(double d) { return String.format(Locale.ROOT, "%.1f", d); }
    private void notePage(int s, int x, int y, int width, int bottom) {
        List<String> l = NoteIds.notes(Book.ID[s]); int step = Math.min(11, (bottom - y) / l.size());
        if (step >= 9) for (int i = 0; i < l.size(); i++) note(s, l.get(i), i, x, y + i * step, width); else for (int i = 0; i < l.size(); i++) note(s, l.get(i), i, x + i % 2 * width / 2, y + i / 2 * 11, width / 2 - 4);
    }
    private void note(int s, String id, int i, int x, int y, int width) { boolean done = (book.notes[s] & 1 << i) != 0; String t = c.tr("note.hogwarts_saga." + Book.ID[s] + "." + id), q = cut(t, width - 12); c.sprite(done ? "mastery/tick" : "mastery/box", x, y, 8, 8); c.text(q, x + 12, y, done ? INK : FADED); if (!q.equals(t)) tips.add(new Tip(x, y, width, 10, t)); }
}
