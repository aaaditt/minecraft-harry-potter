package dev.saga.guide.client.ui;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.Ui;
import dev.saga.guide.StageInfo;
import dev.saga.guide.client.State;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/** Map and travel: a list of places by area, and the grounds drawn beside it. */
public final class TravelPage extends Page {
    private static final String[] AREAS = {"castle", "grounds", "forest"};
    private int area, page, pages, px, py, pw, ph, lw; private boolean map;
    public TravelPage() { if (host().inHogwarts()) area = host().x() < -150 && host().z() > -200 && host().z() < 200 ? 2 : Math.abs(host().x()) < 122 && Math.abs(host().z()) < 122 ? 0 : 1; }
    @Override public Component title() { return t("travel"); }
    @Override public String key() { return "menu"; }
    @Override public Page back() { return new MenuPage(); }
    @Override public Component narration() { return t("travel.hint"); }

    @Override protected void layout(List<Btn> out) {
        pw = Math.min(w - 12, 400); ph = Math.min(h - 10, 226); px = (w - pw) / 2; py = (h - ph) / 2; map = pw >= 370; lw = map ? pw - 24 - 196 : pw - 20;
        for (int i = 0; i < 3; i++) { int a = i; out.add(new Btn("area" + i, px + 10 + i * (lw / 3), py + 26, lw / 3 - 2, 15, t("travel." + AREAS[i]), Btn.Look.TAB, () -> { area = a; page = 0; host().refresh(); }).on(area == i)); }
        List<Anchors> list = new ArrayList<>(); for (Anchors a : Anchors.values()) if (a.travel && a.module.equals(AREAS[area])) list.add(a);
        // From the top of the towers down, so the list reads like the building.
        if (area == 0) list.sort(java.util.Comparator.comparingInt((Anchors a) -> -a.y).thenComparing(Enum::ordinal));
        int rows = Math.max(1, (ph - 46 - 26 - (map ? 0 : 12)) / 16); pages = Math.max(1, (list.size() + rows - 1) / rows); page = Math.min(page, pages - 1);
        boolean here = host().inHogwarts();
        for (int i = 0; i < rows && page * rows + i < list.size(); i++) {
            Anchors a = list.get(page * rows + i); boolean known = ClientSaga.get().unlocked().contains(a);
            out.add(new Btn(a.id(), px + 10, py + 45 + i * 16, lw, 15, known ? StageInfo.place(a) : t("travel.unknown"), Btn.Look.ROW, () -> { host().open(null); host().send("travel", a.id()); })
                    .enabled(known && here).icon(known ? "sprite:place" : "sprite:lock").hint(!known ? t("travel.hint") : here ? t("travel.go") : t("travel.outside")));
        }
        Kit.pager(out, "p", px + 10, py + ph - 22, lw, page, pages, p -> { page = p; host().refresh(); });
        out.add(new Btn("back", px + pw - 60, py + 7, 50, 15, t("back"), Btn.Look.PAPER, () -> go(new MenuPage())));
    }
    @Override public boolean turn(int d) { int p = Math.clamp(page + d, 0, pages - 1); if (p == page) return false; page = p; host().refresh(); return true; }

    @Override public void paint(Canvas c, int mx, int my) {
        c.sprite("panel", px, py, pw, ph); c.heading(title(), px + 13, py + 10, 1.5f, pw - 90, Ui.INK, false, 0);
        Kit.pagerText(c, px + 10, py + ph - 22, lw, page, pages);
        if (!map) return;
        int x = px + pw - 12 - 190, y = py + 40; c.art(area == 0 ? "map_castle" : "map", x, y, 190, 150);
        for (Anchors a : Anchors.values()) if (a.travel && ClientSaga.get().unlocked().contains(a) && shown(a.x, a.y, a.z, a.module.equals("castle"))) dot(c, x, y, a.x, a.y, a.z, "place", 5, 5);
        int g = State.active(host().x(), host().z()); BlockPos goal = g < 0 ? null : State.goals.get(g).target();
        if (goal != null && shown(goal.getX(), goal.getY(), goal.getZ(), inside(goal.getX(), goal.getZ()))) { dot(c, x, y, goal.getX(), goal.getY(), goal.getZ(), "pin", 9, 9); legend(c, x + 96, y + 154, "pin", "travel.goal"); }
        if (host().inHogwarts() && shown(host().x(), host().y(), host().z(), inside(host().x(), host().z()))) { dot(c, x, y, host().x(), host().y(), host().z(), "here", 7, 8); legend(c, x + 2, y + 154, "here", "travel.you"); }
    }
    private static void legend(Canvas c, int x, int y, String icon, String key) { c.sprite(icon, x, y - 1, icon.equals("pin") ? 9 : 7, icon.equals("pin") ? 9 : 8); c.text(t(key), x + 12, y, Ui.INK_FADED); }
    /** The castle has its own picture, seen from the lake: x and height. The other picture is seen from above, without anything deep below. */
    private boolean shown(double x, double y, double z, boolean castle) { return area == 0 ? castle : !castle && y > 40; }
    private static boolean inside(double x, double z) { return Math.abs(x) < 122 && Math.abs(z) < 122; }
    private int[] at(double x, double y, double z) { return area == 0 ? new int[]{(int) Math.clamp(95 + x / 1.3, 6, 184), (int) Math.clamp((195 - y) / 1.3, 6, 144)} : new int[]{(int) Math.clamp((x + 380) / 4, 6, 184), (int) Math.clamp((z + 200) / 4, 6, 144)}; }
    private void dot(Canvas c, int x, int y, double wx, double wy, double wz, String s, int w, int h) { int[] p = at(wx, wy, wz); c.sprite(s, x + p[0] - w / 2, y + p[1] - h / 2, w, h); }

    /** The hovered place is marked on the map. */
    @Override public void paintOver(Canvas c, int mx, int my, Btn b) {
        Anchors a = b == null ? null : Anchors.byId(b.id); int x = px + pw - 12 - 190, y = py + 40;
        if (map && a != null && b.enabled && shown(a.x, a.y, a.z, area == 0)) { int[] p = at(a.x, a.y, a.z); int cx = x + p[0], cy = y + p[1]; Kit.frame(c, cx - 5, cy - 5, 11, 11, Ui.WAX); Kit.frame(c, cx - 4, cy - 4, 9, 9, Ui.WAX); }
        if (b != null && b.hint != null) { if (map) c.text(c.cut(b.hint, 190), x + 2, y + 167, Ui.INK_FADED, false); else c.text(c.cut(b.hint, lw - 4), px + 12, py + ph - 34, Ui.INK_FADED, false); }
    }
}
