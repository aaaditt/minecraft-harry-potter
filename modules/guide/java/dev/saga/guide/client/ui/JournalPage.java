package dev.saga.guide.client.ui;

import com.magicwizard.quest.QuestLogEntry;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.Ui;
import dev.saga.guide.StageInfo;
import dev.saga.guide.client.State;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** The journal (J): an open book with ribbons. Nothing in it names a chapter, a stage or a person before the story does. */
public final class JournalPage extends Page {
    public static final List<String> TABS = List.of("story", "quests", "album", "cards", "words", "next");
    private static final Stage[] PICTURES = {Stage.C1_MIRROR, Stage.C2_FLIGHT, Stage.C3_LIGHTS, Stage.C3_SHORE, Stage.C4_BALL, Stage.C5_CLUB};
    /** Middle of the two faces on each plate, in plate pixels, and their size. The first is you. */
    private static final int[][] FACES = {{34, 41, 94, 41, 18}, {61, 34, 97, 46, 10}, {48, 41, 80, 41, 18}, {26, 41, 50, 45, 16}, {52, 41, 76, 41, 18}, {50, 41, 78, 41, 18}};
    /** Errands of The Four Houses, from its own quest log. */
    public static List<QuestLogEntry> errands = List.of();
    public static java.util.function.Consumer<String> giveUp = id -> {};
    private static String lastTab = "story";

    private String tab; private int px, py, pw, ph, col, rx, ty, bh, page, pages, chapter; private String chosen = ""; private boolean sure;
    private record Ink(FormattedCharSequence s, int x, int color) {}
    private List<Ink> words = List.of(); private Canvas measure;

    public JournalPage(String tab) { this.tab = TABS.contains(tab) ? tab : lastTab; lastTab = this.tab; chapter = ClientSaga.get().stage().chapter; host().send("journal", "0"); }
    @Override public Component title() { return t("journal"); }
    @Override public String key() { return "journal"; }
    @Override public Component narration() { return Component.empty().append(t("journal.now")).append(": ").append(State.next()); }
    public void measure(Canvas c) { measure = c; }
    private void tab(String to) { host().sound("minecraft:item.book.page_turn", 1.1f); tab = lastTab = to; page = 0; chosen = ""; sure = false; if (to.equals("words")) host().send("journal", Integer.toString(chapter)); host().refresh(); }

    @Override protected void layout(List<Btn> out) {
        pw = Math.min(w - 10, 400); ph = Math.min(h - 26, 232); px = (w - pw) / 2; py = (h - ph - 14) / 2 + 14; col = (pw - 48) / 2; rx = px + pw / 2 + 10; ty = py + 12; bh = ph - 24;
        int tw = (pw - 24) / TABS.size();
        for (int i = 0; i < TABS.size(); i++) { String id = TABS.get(i); out.add(new Btn("tab_" + id, px + 12 + i * tw, py - 14, tw - 2, 18, t("journal." + id), Btn.Look.TAB, () -> tab(id)).on(tab.equals(id))); }
        pages = 1;
        switch (tab) { case "story" -> story(out); case "quests" -> quests(out); case "album" -> album(out); case "cards" -> cards(out); case "words" -> words(out); case "next" -> next(out); default -> { } }
    }
    private int lx() { return px + 14; }
    private void show(int p) { page = Math.clamp(p, 0, pages - 1); host().sound("minecraft:item.book.page_turn", 1.1f); host().refresh(); }
    @Override public boolean turn(int d) {
        if (page + d >= 0 && page + d < pages) { show(page + d); return true; }
        return false;
    }

    @Override public void paint(Canvas c, int mx, int my) {
        c.sprite("book", px, py, pw, ph); c.sprite("spine", px + pw / 2 - 8, py + 4, 16, ph - 8);
        switch (tab) { case "story" -> paintStory(c); case "quests" -> paintQuests(c); case "album" -> paintAlbum(c); case "cards" -> paintCards(c); case "words" -> paintWords(c); case "next" -> paintNext(c); default -> { } }
    }
    private void head(Canvas c, Component t, int x) { c.heading(t, x, ty, 1.4f, col, Ui.INK, false, 0); c.sprite("divider", x + (col - 96) / 2, ty + 14, 96, 7); }

    // ---- story: chapters left, the steps of one chapter right

    private void story(List<Btn> out) {
        int now = ClientSaga.get().stage().chapter;
        for (int i = 1; i <= 8; i++) {
            int n = i; boolean open = i <= now; if (i == 8 && !open) break;
            out.add(new Btn("ch" + i, lx(), ty + 24 + (i - 1) * 16, col, 15, Component.literal(Hud.roman(i) + "  ").append(open ? StageInfo.chapter(i) : t("journal.unwritten")), Btn.Look.ROW, () -> { chapter = n; host().refresh(); }).enabled(open).on(i == chapter)
                    .icon(i < now ? "sprite:tick" : "").hint(open && col < 150 ? StageInfo.chapter(i) : null));
        }
    }
    private void paintStory(Canvas c) {
        head(c, title(), lx()); drawn = false; Stage now = ClientSaga.get().stage(); head(c, StageInfo.chapter(chapter), rx); int y = ty + 25, end = ty + bh;
        List<Stage> list = new ArrayList<>(); for (Stage s : Stage.values()) if (s.chapter == chapter && s.ordinal() <= now.ordinal()) list.add(s);
        Component task = StageInfo.objective(now); List<dev.saga.core.api.Objectives.Objective> goals = State.goals; int active = State.active(host().x(), host().z()); if (active >= 0) task = goals.get(active).text();
        boolean current = chapter == now.chapter; int need = current ? 26 + Math.min(4, c.split(task, col - 4).size()) * 10 : 0;
        // The oldest steps give way when the page is full, never the current one.
        int room = Math.max(1, (end - y - need) / 10) + (current ? 1 : 0); if (list.size() > room) list = list.subList(list.size() - room, list.size());
        for (Stage s : list) {
            if (s != now) { c.sprite("tick", rx, y, 8, 8, 0xFF4E6B3A); c.text(c.cut(StageInfo.title(s), col - 12), rx + 12, y, Ui.INK_FADED, false); y += 10; continue; }
            y += 3; c.fill(rx - 3, y - 2, rx + col, y + 9, 0x40B98B3E); c.text(c.cut(StageInfo.openTitle(s), col - 4), rx, y, Ui.WAX, false); y += 12;
            y += c.block(task, rx, y, col - 4, 4, Ui.INK, false) + 1;
            StageInfo.Info i = StageInfo.of(s); Component more = i.rest() ? t("journal.rest") : i.minutes() > 0 ? t("journal.minutes", i.minutes()) : null;
            if (more != null && y < end - 6) { c.text(c.cut(more, col), rx, y, Ui.INK_FADED, false); y += 10; }
        }
        // The engraving of the chapter stands where the page is still free, on the right or below the list of chapters.
        int low = ty + 24 + (now.chapter == 8 ? 8 : 7) * 16 + 4; scene(c, rx, y + 4, end); if (!drawn) scene(c, lx(), low, end); else crest(c, lx(), low, end);
    }

    private boolean drawn;
    /** The owner's house, like a bookplate. */
    private void crest(Canvas c, int x, int y, int end) { SagaState.House hs = ClientSaga.get().house(); int s = Math.min(56, end - y - 2); if (hs != null && s >= 34) c.art("crest_" + hs.id(), x + (col - s * 24 / 28) / 2, end - s, s * 24 / 28, s, 0xE0FFFFFF); }
    private void scene(Canvas c, int x, int y, int end) {
        int sh = Math.min(end - y, col * 3 / 5); if (sh < 38) return;
        drawn = true; int sw = sh * 5 / 3; c.art("scene_" + chapter, x + (col - sw) / 2, end - sh, sw, sh, 0xC02E2118);
    }

    // ---- people who need help, and errands of The Four Houses

    private record Quest(String id, Component title, StageInfo.Quest ours, QuestLogEntry fh, boolean done) {}
    private Set<String> set(String key) { Set<String> s = new HashSet<>(); for (var t : State.journal.getListOrEmpty(key)) s.add(t.asString().orElse("")); return s; }
    private List<Quest> questList() {
        List<Quest> open = new ArrayList<>(), done = new ArrayList<>(); Set<String> d = set("quests"); Stage now = ClientSaga.get().stage();
        for (StageInfo.Quest q : StageInfo.quests().values()) if (q.open(now)) (d.contains(q.id()) ? done : open).add(new Quest(q.id(), q.title(), q, null, d.contains(q.id())));
        for (QuestLogEntry e : errands) (e.done() ? done : open).add(new Quest("fh:" + e.id(), Component.literal(e.title()), null, e, e.done()));
        open.addAll(done); return open;
    }
    private Quest quest() { List<Quest> l = questList(); for (Quest q : l) if (q.id.equals(chosen)) return q; return l.isEmpty() ? null : l.get(0); }
    private void quests(List<Btn> out) {
        List<Quest> l = questList(); int rows = Math.max(1, (bh - 24 - 18) / 16); pages = Math.max(1, (l.size() + rows - 1) / rows); page = Math.min(page, pages - 1); Quest sel = quest();
        for (int i = 0; i < rows && page * rows + i < l.size(); i++) { Quest q = l.get(page * rows + i); out.add(new Btn(q.id, lx(), ty + 24 + i * 16, col, 15, q.title, Btn.Look.ROW, () -> { chosen = q.id; sure = false; host().refresh(); }).icon(q.done ? "sprite:tick" : "sprite:box").hint(col < 150 ? q.title : null).on(sel != null && sel.id.equals(q.id))); }
        Kit.pager(out, "p", lx(), ty + bh - 14, col, page, pages, this::show);
        if (sel == null || sel.done) return;
        boolean tracked = sel.ours != null && State.journal.getStringOr("tracked", "").equals(sel.id);
        if (sel.ours != null) out.add(new Btn("way", rx, ty + bh - 18, col, 17, t(tracked ? "quests.hide" : "quests.show"), Btn.Look.PAPER, () -> host().send("quest", sel.id)).on(tracked));
        else out.add(new Btn("give_up", rx, ty + bh - 18, col, 17, t(sure ? "quests.sure" : "quests.give_up"), Btn.Look.PAPER, () -> { if (sure) { giveUp.accept(sel.fh.id()); sure = false; } else sure = true; host().refresh(); }));
    }
    private void paintQuests(Canvas c) {
        head(c, t("journal.quests"), lx()); Kit.pagerText(c, lx(), ty + bh - 14, col, page, pages); Quest q = quest();
        if (q == null) { c.block(t("quests.none"), lx(), ty + 28, col, 8, Ui.INK_FADED, false); return; }
        head(c, q.title, rx); int y = ty + 26, room = bh - 26 - 20;
        if (q.ours != null) {
            if (q.done) { c.sprite("tick", rx, y, 8, 8, 0xFF4E6B3A); c.block(q.ours.line("after"), rx + 12, y, col - 12, 8, Ui.INK, false); return; }
            y += c.block(t("quests.giver", q.ours.line("giver")), rx, y, col, 2, Ui.INK_FADED, false) + 2;
            y += c.block(t("quests.where", q.ours.line("place")), rx, y, col, 2, Ui.INK_FADED, false) + 5;
            y += c.block(q.ours.line("what"), rx, y, col, Math.max(1, (ty + 26 + room - y) / 10), Ui.INK, false) + 6; where(c, q.ours, y, ty + 26 + room - 3); return;
        }
        y += c.block(Component.literal(q.fh.log()), rx, y, col, 7, Ui.INK, false) + 5;
        for (QuestLogEntry.Need n : q.fh.needs()) if (y < ty + 26 + room - 8) { c.text(c.cut(t("quests.need", need(n), n.have(), n.need()), col), rx, y, n.have() >= n.need() ? 0xFF4E6B3A : Ui.INK_FADED, false); y += 10; }
    }
    /** A piece of the map round the place, so that the page answers "where" at a glance. */
    private void where(Canvas c, StageInfo.Quest q, int y, int end) {
        int mh = Math.min(62, end - y); if (mh < 34) return; y = end - mh;
        var p = dev.saga.core.api.Markers.pos(q.marker(), q.near()); boolean castle = Math.abs(p.getX()) < 122 && Math.abs(p.getZ()) < 122;
        int mx = (int) Math.clamp(castle ? 95 + p.getX() / 1.3 : (p.getX() + 380) / 4.0, 8, 182), my = (int) Math.clamp(castle ? (195 - p.getY()) / 1.3 : (p.getZ() + 200) / 4.0, 8, 142);
        int mw = Math.min(col, 176), ox = Math.clamp(mx - mw / 2, 4, 186 - mw), oy = Math.clamp(my - mh / 2, 4, 146 - mh);
        c.clip(rx, y, rx + mw, y + mh); c.art(castle ? "map_castle" : "map", rx - ox, y - oy, 190, 150); c.sprite("pin", rx + mx - ox - 4, y + my - oy - 4, 9, 9); c.unclip(); Kit.frame(c, rx, y, mw, mh, Ui.INK_FADED);
    }
    private static Component need(QuestLogEntry.Need n) {
        if (!n.label().isEmpty()) return Component.literal(n.label());
        if (!n.spell().isEmpty()) return Component.translatable("spell.four_houses." + n.spell());
        String[] id = n.item().split(":"); return id.length == 2 ? Component.translatableWithFallback("item." + id[0] + "." + id[1], id[1].replace('_', ' ')) : Component.literal(n.item());
    }

    // ---- six pictures

    private void album(List<Btn> out) { pages = 3; page = Math.min(page, 2); Kit.pager(out, "p", rx, ty + bh - 14, col, page, pages, this::show); }
    private void paintAlbum(Canvas c) {
        head(c, t("journal.album"), lx()); Kit.pagerText(c, rx, ty + bh - 14, col, page, pages);
        for (int i = 0; i < 2; i++) picture(c, page * 2 + i, i == 0 ? lx() : rx);
    }
    private void picture(Canvas c, int i, int x) {
        CompoundTag pics = State.journal.getCompoundOrEmpty("pics"), p = pics.getCompoundOrEmpty(PICTURES[i].id()); boolean have = pics.contains(PICTURES[i].id()), given = p.getBooleanOr("given", false);
        float k = Math.min(1.25f, col / 128f); int pw0 = Math.round(128 * k), y = ty + 28; x += (col - pw0) / 2;
        c.push(); c.move(x, y); c.scale(k); c.fill(1, 2, 130, 83, 0x40000000); c.art(have && !given ? "pic_" + (i + 1) : "pic_0", 0, 0, 128, 80);
        if (have && !given) {
            int[] f = FACES[i]; String name = p.getStringOr("name", ""); face(c, new Canvas.Face("", ""), f[0], f[1], f[4], ClientSaga.get().house(), true);
            face(c, name.isEmpty() ? Canvas.Face.NOBODY : new Canvas.Face(p.getStringOr("uuid", ""), name), f[2], f[3], f[4], SagaState.House.byId(p.getStringOr("house", "")), false);
        }
        c.pop(); y += Math.round(80 * k) + 8; int mid = x + pw0 / 2;
        if (have) c.heading(t("album." + PICTURES[i].id()), mid, y, 1.2f, col, Ui.INK, false, 1);
        Component under = given ? t("album.given") : have ? t("album.with", p.getStringOr("name", "").isEmpty() ? Component.literal("Ottilie") : Component.literal(p.getStringOr("name", ""))) : t("album.empty");
        var rows = c.split(under, col - 8); for (int r = 0; r < Math.min(3, rows.size()); r++) { int wd = Math.min(col - 8, width(c, rows, under)); c.text(rows.get(r), mid - wd / 2, y + (have ? 14 : 2) + r * 10, Ui.INK_FADED, false); }
    }
    private static int width(Canvas c, List<FormattedCharSequence> rows, Component t) { return rows.size() == 1 ? c.width(t) : 100000; }
    /** cy is the chin: the face stands on the painted shoulders. A scarf in the house colours joins them. */
    private static void face(Canvas c, Canvas.Face f, int cx, int cy, int size, SagaState.House h, boolean me) {
        int x = cx - size / 2, y = cy - size + size / 4;
        if (h != null) { c.fill(x - 1, y + size - 1, x + size + 1, y + size + 2, h.color); c.fill(x + size / 2, y + size + 2, x + size / 2 + 3, y + size + 8, h.color); c.fill(x + size / 2, y + size + 5, x + size / 2 + 3, y + size + 6, h.accent); }
        c.face(me ? host().self() : f, x, y, size);
    }

    // ---- chocolate frog cards

    private Set<Integer> cardSet() { Set<Integer> s = new HashSet<>(); for (String k : set("cards")) try { s.add(Integer.parseInt(k)); } catch (NumberFormatException e) { /* not a card number */ } return s; }
    private int cw, ch, cgx, cgy;
    /** Left all 24 in six columns, right the chosen one, large. */
    private void cards(List<Btn> out) {
        Set<Integer> have = cardSet(); int room = bh - 24 - 12; ch = Math.min((room - 9) / 4, (col - 15) / 6 * 102 / 84); cw = ch * 84 / 102; cgx = (col - 6 * cw) / 5; cgy = Math.min(8, (room - 4 * ch) / 3);
        if (!chosen.startsWith("card") && !have.isEmpty()) chosen = "card" + java.util.Collections.min(have);
        for (int i = 0; i < 24; i++) {
            int n = i + 1; boolean own = have.contains(n);
            out.add(new Btn("card" + n, lx() + i % 6 * (cw + cgx), ty + 25 + i / 6 * (ch + cgy), cw, ch, own ? t("card." + n) : t("cards.unknown"), Btn.Look.CARD, () -> { chosen = "card" + n; host().refresh(); }).enabled(own).on(own && chosen.equals("card" + n)).hint(own ? t("card." + n) : null));
        }
    }
    private void paintCards(Canvas c) {
        head(c, t("journal.cards"), lx()); int n = cardSet().size(); c.centered(t("cards.count", n, 24), lx() + col / 2, ty + bh - 9, Ui.INK_FADED, false);
        if (!chosen.startsWith("card") || n == 0) { c.art("oval", rx + (col - 56) / 2, ty + 34, 56, 68, 0x90FFFFFF); c.heading(Component.literal("?"), rx + col / 2, ty + 52, 3f, 40, 0x906B5540, false, 1); c.block(t("cards.unknown"), rx, ty + 112, col, 4, Ui.INK_FADED, false); return; }
        int id = Integer.parseInt(chosen.substring(4)), big = Math.min(102, bh - 74), wide = big * 84 / 102, x = rx + (col - wide) / 2, y = ty + 2;
        c.fill(x + 2, y + 2, x + wide + 2, y + big + 2, 0x50301808); c.art("bigcard_" + id, x, y, wide, big); y += big + 7;
        c.heading(t("card." + id), rx + col / 2, y, 1.4f, col, Ui.INK, false, 1); c.sprite("divider", rx + (col - 96) / 2, y + 15, 96, 7); c.block(t("card." + id + ".text"), rx, y + 25, col, Math.max(2, (ty + bh - y - 25) / 10), Ui.INK, false);
    }
    /** Cards are looked at large on the right, so only tabs and rows need a tooltip. */
    @Override public void paintOver(Canvas c, int mx, int my, Btn b) { if (b == null || b.look != Btn.Look.CARD) super.paintOver(c, mx, my, b); }

    // ---- everything that was said

    private void words(List<Btn> out) {
        int now = ClientSaga.get().stage().chapter, rows = Math.max(1, (bh - 24 - 16) / 10); List<Ink> l = new ArrayList<>(); boolean ready = State.journal.getIntOr("log_chapter", 0) == chapter;
        if (ready && measure != null) for (var e : State.journal.getListOrEmpty("log")) {
            CompoundTag t = e.asCompound().orElse(new CompoundTag()); Component who = t.read("who", ComponentSerialization.CODEC).orElse(Component.empty()), say = t.read("say", ComponentSerialization.CODEC).orElse(Component.empty());
            if (l.size() % rows != 0) l.add(new Ink(FormattedCharSequence.EMPTY, 0, 0));
            if (!who.getString().isEmpty()) { if (l.size() % rows == rows - 1) l.add(new Ink(FormattedCharSequence.EMPTY, 0, 0)); l.add(new Ink(measure.cut(who, col), 0, Ui.WAX)); }
            for (var s : measure.split(say, col - 6)) l.add(new Ink(s, 6, Ui.INK));
        }
        words = l; pages = Math.max(1, (l.size() + rows * 2 - 1) / (rows * 2)); page = Math.min(page, pages - 1);
        for (int i = 1; i <= now; i++) { int n = i; out.add(new Btn("w" + i, rx + col - (now - i + 1) * 17, ty - 1, 16, 14, Component.literal(Integer.toString(i)), Btn.Look.PAPER, () -> { chapter = n; page = 0; host().send("journal", Integer.toString(n)); host().refresh(); }).on(i == chapter).hint(StageInfo.chapter(i))); }
        Kit.pager(out, "p", rx, ty + bh - 14, col, page, pages, this::show);
    }
    private void paintWords(Canvas c) {
        head(c, t("journal.words"), lx()); Kit.pagerText(c, rx, ty + bh - 14, col, page, pages); int rows = Math.max(1, (bh - 24 - 16) / 10);
        if (words.isEmpty()) { c.block(t("words.none"), lx(), ty + 28, col, 5, Ui.INK_FADED, false); return; }
        for (int i = 0; i < rows * 2 && page * rows * 2 + i < words.size(); i++) { Ink k = words.get(page * rows * 2 + i); c.text(k.s, (i < rows ? lx() : rx) + k.x, ty + 25 + i % rows * 10, k.color, false); }
    }

    // ---- one open step for every branch of the story guide

    private List<CompoundTag> branches() { List<CompoundTag> l = new ArrayList<>(); ListTag n = State.journal.getListOrEmpty("next"); for (var t : n) t.asCompound().ifPresent(l::add); return l; }
    private CompoundTag branch() { List<CompoundTag> l = branches(); for (CompoundTag b : l) if (b.getStringOr("id", "").equals(chosen)) return b; return l.isEmpty() ? null : l.get(0); }
    private void next(List<Btn> out) {
        List<CompoundTag> l = branches(); CompoundTag sel = branch(); int rows = Math.max(1, (bh - 24 - 16) / 14); pages = Math.max(1, (l.size() + rows - 1) / rows); page = Math.min(page, pages - 1);
        for (int i = 0; i < rows && page * rows + i < l.size(); i++) {
            CompoundTag b = l.get(page * rows + i); String id = b.getStringOr("id", ""); int d = b.getIntOr("done", 0), a = b.getIntOr("all", 0);
            out.add(new Btn(id, lx(), ty + 24 + i * 14, col, 13, t("branch." + id), Btn.Look.ROW, () -> { chosen = id; host().refresh(); }).value(Component.literal(d + "/" + a)).icon(d >= a ? "sprite:tick" : "").on(b == sel));
        }
        Kit.pager(out, "p", lx(), ty + bh - 14, col, page, pages, this::show);
        out.add(new Btn("tree", rx, ty + bh - 18, col, 17, t("next.tree"), Btn.Look.PAPER, () -> host().other("advancements", "")));
    }
    private void paintNext(Canvas c) {
        head(c, t("journal.next"), lx()); Kit.pagerText(c, lx(), ty + bh - 14, col, page, pages); CompoundTag b = branch(); if (b == null) return;
        head(c, t("branch." + b.getStringOr("id", "")), rx); int d = b.getIntOr("done", 0), a = Math.max(1, b.getIntOr("all", 1)), y = ty + 26;
        Kit.bar(c, rx, y, col, (float) d / a, Ui.WAX); c.text(t("next.count", d, a), rx, y + 6, Ui.INK_FADED); y += 20;
        String n = b.getStringOr("next", "");
        if (d >= a) { c.block(t("next.done"), rx, y, col, 3, Ui.INK, false); return; }
        if (n.isEmpty()) { c.block(t("next.locked"), rx, y, col, 3, Ui.INK, false); return; }
        String key = "advancement.hogwarts_saga." + n.replace('/', '.');
        // Many descriptions speak to somebody who has the advancement already. So the story shows the present task, the rest a line of its own.
        boolean story = n.startsWith("story/"); y += c.block(Component.translatable(key), rx, y, col, 2, Ui.WAX, false) + 3;
        y += c.block(story ? State.next() : t("how." + n.replace('/', '.')), rx, y, col, Math.max(2, (ty + bh - 22 - y) / 10), Ui.INK, false) + 6;
        if (story) { chapter = ClientSaga.get().stage().chapter; scene(c, rx, y, ty + bh - 26); } else crest(c, rx, y, ty + bh - 26);
    }
}
