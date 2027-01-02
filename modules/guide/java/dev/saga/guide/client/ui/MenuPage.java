package dev.saga.guide.client.ui;

import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.Ui;
import dev.saga.guide.StageInfo;
import dev.saga.guide.client.State;
import net.minecraft.network.chat.Component;

import java.util.List;

/** The saga menu (H): the engraved back of the mirror. The next step stands on top, everything else is one press away. */
public final class MenuPage extends Page {
    private int x, w0, top, nextH, bottom; private boolean sceneFits;
    @Override public Component title() { return t("menu"); }
    @Override public String key() { return "menu"; }
    @Override public Component narration() { int a = State.active(host().x(), host().z()); return Component.empty().append(t("menu.next")).append(": ").append(a < 0 ? State.next() : State.goals.get(a).text()); }

    @Override protected void layout(List<Btn> out) {
        ClientSaga.Snapshot s = ClientSaga.get(); Host g = host(); boolean after = s.stage() == Stage.C8_AFTER, fights = after || State.exploring(), here = g.inHogwarts();
        w0 = Math.min(300, w - 20); x = (w - w0) / 2; int gap = h < 260 ? 2 : 3, col = (w0 - 6) / 2; List<State.Task> open = open(); int rows = (fights ? 6 : 5) + (open.size() > 1 || State.side != null ? 1 : 0); nextH = 56;
        int bh = Math.clamp((h - 16 - 34 - nextH - 13) / rows - gap, 17, 22), all = 34 + nextH + rows * (bh + gap) + 13; top = Math.max(3, (h - all) / 2); bottom = top + all; sceneFits = w0 >= 260;
        int y = top + 34 + nextH;
        List<Btn> list = new java.util.ArrayList<>();
        list.add(b("travel", "menu.travel", "travel", () -> go(new TravelPage())));
        list.add(other("skills", "menu.skills", "skills"));
        list.add(b("journal", "menu.journal", "journal", () -> go(new JournalPage("story"))));
        list.add(b("album", "menu.album", "album", () -> go(new JournalPage("album"))));
        list.add(other("spellbook", "menu.spellbook", "spellbook"));
        list.add(b("tree", "menu.tree", "tree", () -> g.other("advancements", "")).hint(t("menu.tree.hint")));
        list.add(b("settings", "menu.settings", "settings", () -> go(new SettingsPage())));
        list.add(b("home", here ? "menu.leave" : "menu.to_hogwarts", here ? "home" : "hogwarts", () -> { g.open(null); g.send("hogwarts", ""); }).hint(t(here ? "menu.leave.hint" : "menu.to_hogwarts.hint")));
        if (fights) list.add(b("after", after ? "menu.after" : "menu.fights", "after", () -> go(new AfterPage())));
        for (int i = 0; i < list.size(); i++) { Btn p = list.get(i); boolean wide = i == list.size() - 1 && i % 2 == 0; out.add(place(p, x + (i % 2) * (col + 6), y + i / 2 * (bh + gap), wide ? w0 : col, bh)); }
        y += (list.size() + 1) / 2 * (bh + gap);
        Btn who = new Btn("company", x, y, w0, bh, t("menu.company"), Btn.Look.PLATE, () -> { g.open(null); g.send("company", ""); }).icon("art:icon_company").hint(t("menu.company.hint"));
        if (after) out.add(who);
        else {
            boolean free = State.exploring(); out.add(new Btn("mode", x, y, col, bh, t(free ? "menu.mode.follow" : "menu.mode.explore"), Btn.Look.PLATE, () -> g.send("mode", "")).icon(free ? "art:icon_follow" : "art:icon_explore").hint(t(free ? "menu.mode.follow.hint" : "menu.mode.explore.hint")));
            out.add(new Btn("company", x + col + 6, y, col, bh, who.label, who.look, who.act).icon(who.icon).hint(who.hint));
        }
        y += bh + gap;
        if (open.size() > 1) out.add(new Btn("follow", x, y, w0, bh, t("menu.follow", State.pick < 0 ? t("menu.nearest") : State.goals.get(Math.min(State.pick, State.goals.size() - 1)).text()), Btn.Look.PLATE, this::follow).icon("art:icon_pin"));
        else if (State.side != null) out.add(new Btn("untrack", x, y, w0, bh, t("menu.untrack", State.side.text()), Btn.Look.PLATE, () -> g.send("untrack", "")).icon("art:icon_quill"));
    }
    private static List<State.Task> open() { return State.tasks(host().x(), host().z()).stream().filter(o -> !State.finished(o.shown())).toList(); }
    private static Btn b(String id, String key, String icon, Runnable r) { return new Btn(id, 0, 0, 0, 0, t(key), Btn.Look.PLATE, r).icon("art:icon_" + icon); }
    private static Btn other(String screen, String key, String icon) { boolean has = host().has(screen); return b(screen, key, icon, () -> host().other(screen, "")).enabled(has).hint(has ? null : t("menu.missing")); }
    private static Btn place(Btn p, int x, int y, int w, int h) { return new Btn(p.id, x, y, w, h, p.label, p.look, p.act).icon(p.icon).hint(p.hint).enabled(p.enabled); }
    /** nearest, first open task, second, ... Goals with the same words count as one. */
    private void follow() {
        List<State.Task> l = open(); int at = -1; if (State.pick >= 0) for (int i = 0; i < l.size(); i++) if (l.get(i).followed()) at = i;
        host().send("pick", Integer.toString(at + 1 >= l.size() ? -1 : l.get(at + 1).index()));
    }

    @Override public void paint(Canvas c, int mx, int my) {
        ClientSaga.Snapshot s = ClientSaga.get(); float a = in(); int size = Math.min(h + 70, 420), cx = w / 2, chapter = s.stage().chapter, cr = State.cracks();
        c.art("mirror", cx - size / 2, (h - size) / 2, size, size, Canvas.alpha(0xFFFFFFFF, a));
        for (int i = 1; i <= Math.min(6, cr); i++) c.art("crack_" + i, cx - size / 2, (h - size) / 2, size, size, Canvas.alpha(0xFFFFFFFF, 0.8f * a));
        c.sprite("silver", x - 9, top - 8, w0 + 18, bottom - top + 14, Canvas.alpha(0xFFFFFFFF, a));
        for (int i = 1; i <= Math.min(6, cr); i++) c.art("crack_" + i, cx - size / 2, (h - size) / 2, size, size, Canvas.alpha(0xFFFFFFFF, 0.12f * a));
        c.heading(title(), x + 2, top, 1.8f, w0 / 2, 0xFFE8C878, true, 0);
        int side = house(c, s); Component full = Component.empty().append(t("menu.chapter", Hud.roman(chapter))).append(" - ").append(StageInfo.chapter(chapter));
        c.text(c.cut(full, side - x - 6), x + 2, top + 19, Ui.HUD_FADED, true);
        c.sprite("goldline", x, top + 30, w0, 3);
        int y = top + 36, tw = w0 - 4; State.Task now = null; for (State.Task k : State.tasks(host().x(), host().z())) if (k.followed()) now = k;
        if (sceneFits) { c.art("scene_" + chapter, x + w0 - 86, y - 1, 86, 52, Canvas.alpha(0xFFE8C878, 0.5f * a)); tw -= 90; }
        c.shadowed(t("menu.next"), x + 2, y, 0xFFE8C878);
        // Quiet scenes have no task line; whoever opens the menu still gets the stage's own.
        if (now == null) { c.block(State.next(), x + 2, y + 11, tw, 4, 0xFFFFF6E0, true); return; }
        Objective o = now.shown(); int used = c.block(Hud.counted(o), x + 2, y + 11, tw, 3, 0xFFFFF6E0, true);
        Component where = o.target() != null && host().inHogwarts() ? Component.empty().append(Hud.distance(o.target(), host().x(), o.target().getY(), host().z())).append(o.where() == null ? Component.empty() : Component.empty().append(" - ").append(o.where())) : host().inHogwarts() || o.target() == null ? o.where() : t("menu.to_hogwarts.hint");
        if (where != null) c.text(c.cut(where, tw), x + 2, y + 12 + used, Ui.HUD_FADED, true);
    }
    @Override public void paintOver(Canvas c, int mx, int my, Btn b) { if (b != null && b.hint != null) c.text(c.cut(b.hint, w0 - 4), x + 2, bottom - 10, 0xFFE8E0D0, true); }

    /** The four crests with their points; your own is larger and stands on a gold line. Returns where the row begins. */
    private int house(Canvas c, ClientSaga.Snapshot s) {
        int right = x + w0 - 1;
        if (s.house() == null) { Component n = t("menu.no_house"); c.shadowed(n, right - c.width(n), top + 19, Ui.HUD_FADED); return right - c.width(n); }
        for (int i = 3; i >= 0; i--) {
            SagaState.House hs = SagaState.House.values()[i]; boolean mine = hs == s.house(); Component n = Component.literal(Integer.toString(s.points()[i])); int cw = mine ? 17 : 13, ch = mine ? 20 : 15, wd = Math.max(cw, c.width(n)), mid = right - wd / 2;
            c.art("crest_" + hs.id(), mid - cw / 2, top + 18 - ch, cw, ch, mine ? 0xFFFFFFFF : 0xFFD0D0D0); c.shadowed(n, mid - c.width(n) / 2, top + 20, mine ? 0xFFFFF6E0 : Ui.HUD_FADED);
            if (mine) c.fill(mid - wd / 2 - 1, top + 29, mid + wd / 2 + 1, top + 30, 0xFFE8C878);
            right -= wd + 7;
        }
        return right;
    }
}
