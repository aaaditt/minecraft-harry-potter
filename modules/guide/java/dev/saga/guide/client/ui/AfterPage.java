package dev.saga.guide.client.ui;

import dev.saga.core.api.BossId;
import dev.saga.core.api.Stage;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.Ui;
import dev.saga.guide.client.State;
import net.minecraft.network.chat.Component;

import java.util.List;

/** After the ending: rematches with modifiers and the last scene. Somebody who explores finds the seven fights here at any time, without the rest. */
public final class AfterPage extends Page {
    private static final String[] MODS = {"faster_tells", "no_second_wind", "mixed_moves", "bolt_only"};
    private int px, py, pw, ph; private final boolean after = ClientSaga.get().stage() == Stage.C8_AFTER;
    public AfterPage() { host().send("journal", "0"); }
    @Override public Component title() { return t(after ? "after" : "fights"); }
    @Override public String key() { return "menu"; }
    @Override public Page back() { return new MenuPage(); }
    @Override protected void layout(List<Btn> out) {
        pw = Math.min(w - 12, 320); ph = Math.min(h - 10, 206); px = (w - pw) / 2; py = (h - ph) / 2; int half = (pw - 24) / 2, y = py + 42; boolean here = host().inHogwarts();
        var on = State.journal.getListOrEmpty("mods");
        if (after) for (int i = 0; i < 4; i++) { String m = MODS[i]; boolean is = on.stream().anyMatch(q -> m.equals(q.asString().orElse(""))); out.add(new Btn(m, px + 10 + i % 2 * (half + 4), y + i / 2 * 18, half, 16, t("mod." + m), Btn.Look.PAPER, () -> host().send("modifier", m)).on(is).icon(is ? "sprite:tick" : "sprite:box").hint(t("mod.hint." + m))); }
        if (after) y += 42; BossId[] all = BossId.values();
        for (int i = 0; i < all.length; i++) { BossId b = all[i]; out.add(new Btn(b.id(), px + 10 + i % 2 * (half + 4), y + i / 2 * 19, i == 6 ? half * 2 + 4 : half, 17, t("boss." + b.id()), Btn.Look.PAPER, () -> { host().open(null); host().send("rematch", b.id()); }).enabled(here).hint(here ? null : t("after.need_hogwarts"))); }
        y += 82;
        if (after) out.add(new Btn("last", px + 10, Math.min(y, py + ph - 26), half, 18, t("after.last_scene"), Btn.Look.PAPER, () -> { host().open(null); host().send("last_scene", ""); }).enabled(here).hint(t(here ? "after.last_scene.hint" : "after.need_hogwarts")));
        out.add(new Btn("left", px + 14 + half, Math.min(y, py + ph - 26), half, 18, t("after.left"), Btn.Look.PAPER, () -> go(new JournalPage("next"))));
        out.add(new Btn("back", px + pw - 60, py + 7, 50, 15, t("back"), Btn.Look.PAPER, () -> go(new MenuPage())));
    }
    @Override public void paint(Canvas c, int mx, int my) { c.sprite("panel", px, py, pw, ph); c.heading(title(), px + 13, py + 10, 1.5f, pw - 90, Ui.INK, false, 0); c.text(c.cut(t(after ? "after.pick" : "fights.pick"), pw - 20), px + 11, py + 29, Ui.INK_FADED, false); }
    @Override public void paintOver(Canvas c, int mx, int my, Btn b) { if (b != null && b.hint != null) { c.fill(px + 10, py + 28, px + pw - 10, py + 39, Ui.PARCHMENT); c.text(c.cut(b.hint, pw - 24), px + 11, py + 29, Ui.INK, false); } }
}
