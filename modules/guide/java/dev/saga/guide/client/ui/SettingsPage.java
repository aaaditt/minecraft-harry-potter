package dev.saga.guide.client.ui;

import dev.saga.core.api.client.Ui;
import dev.saga.guide.client.Options;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;

/** Comfort settings. A click goes one step on and starts again at the end, so mouse and keyboard work the same. */
public final class SettingsPage extends Page {
    private int px, py, pw, ph, page, pages;
    @Override public Component title() { return t("settings"); }
    @Override public String key() { return "menu"; }
    @Override public Page back() { return new MenuPage(); }

    private record Row(String key, Component value, float part, Runnable next) {}
    private static Row amount(String key, int now, int[] steps, IntConsumer set) {
        return new Row(key, now == 0 ? t("settings.off") : Component.literal(now + "%"), now / (float) steps[steps.length - 1], () -> { int i = 0; while (i < steps.length && steps[i] <= now) i++; set.accept(steps[i % steps.length]); });
    }
    private static Row toggle(String key, boolean now, java.util.function.Consumer<Boolean> set) { return new Row(key, t(now ? "settings.on" : "settings.off"), -1, () -> set.accept(!now)); }

    private static List<Row> rows() {
        Options o = Options.get(); int[] part = {0, 25, 50, 75, 100}; List<Row> r = new ArrayList<>();
        r.add(amount("hud_size", o.hud_size, new int[]{75, 100, 125, 150}, v -> o.hud_size = v));
        r.add(amount("subtitle_size", o.subtitle_size, new int[]{75, 100, 125, 150, 200}, v -> o.subtitle_size = v));
        r.add(new Row("text_speed", t("settings.text_speed." + o.text_speed), -1, () -> o.text_speed = (o.text_speed + 1) % 4));
        r.add(toggle("waypoint", o.waypoint, v -> o.waypoint = v));
        r.add(toggle("tasks_outside", o.tasks_outside, v -> o.tasks_outside = v));
        r.add(toggle("motion", o.motion, v -> o.motion = v));
        r.add(new Row("struggle", t("settings.struggle." + o.struggle), -1, () -> o.struggle = o.struggle.equals("tap") ? "pulse" : o.struggle.equals("pulse") ? "hold" : "tap"));
        r.add(amount("camera_roll", o.camera_roll, part, v -> o.camera_roll = v));
        r.add(amount("camera_shake", o.camera_shake, part, v -> o.camera_shake = v));
        r.add(amount("fov_change", o.fov_change, part, v -> o.fov_change = v));
        r.add(amount("flashes", o.flashes, part, v -> o.flashes = v));
        r.add(amount("blur", o.blur, part, v -> o.blur = v));
        r.add(amount("particles", o.particles, new int[]{25, 50, 75, 100}, v -> o.particles = v));
        r.add(amount("dread_screen", o.dread_screen, part, v -> o.dread_screen = v));
        r.add(toggle("jump_scares", o.jump_scares, v -> o.jump_scares = v));
        r.add(toggle("whispers", o.whispers, v -> o.whispers = v));
        return r;
    }
    @Override protected void layout(List<Btn> out) {
        pw = Math.min(w - 12, 330); ph = Math.min(h - 10, 256); px = (w - pw) / 2; py = (h - ph) / 2; List<Row> all = rows();
        int n = Math.max(1, (ph - 80) / 16); pages = (all.size() + n - 1) / n; page = Math.min(page, pages - 1);
        for (int i = 0; i < n && page * n + i < all.size(); i++) {
            Row r = all.get(page * n + i);
            out.add(new Btn(r.key, px + 10, py + 28 + i * 16, pw - 20, 15, t("settings." + r.key), Btn.Look.ROW, () -> { r.next.run(); host().saveOptions(); host().refresh(); }).value(r.value).part(r.part).hint(t("settings.hint." + r.key)));
        }
        Kit.pager(out, "p", px + 10, py + ph - 23, 110, page, pages, p -> { page = p; host().refresh(); });
        out.add(new Btn("reset", px + pw - 110, py + ph - 24, 100, 16, t("settings.reset"), Btn.Look.PAPER, () -> { Options.reset(); host().refresh(); }));
        out.add(new Btn("back", px + pw - 60, py + 7, 50, 15, t("back"), Btn.Look.PAPER, () -> go(new MenuPage())));
    }
    @Override public boolean turn(int d) { int p = Math.clamp(page + d, 0, pages - 1); if (p == page) return false; page = p; host().refresh(); return true; }
    @Override public void paint(Canvas c, int mx, int my) { c.sprite("panel", px, py, pw, ph); c.heading(title(), px + 13, py + 10, 1.5f, pw - 90, Ui.INK, false, 0); Kit.pagerText(c, px + 10, py + ph - 23, 110, page, pages); }
    @Override public void paintOver(Canvas c, int mx, int my, Btn b) { c.sprite("divider", px + (pw - 96) / 2, py + ph - 52, 96, 7); Kit.hint(c, b, px + 13, py + ph - 43, pw - 26, Ui.INK_FADED, false); }
}
