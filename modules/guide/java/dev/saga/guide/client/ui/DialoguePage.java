package dev.saga.guide.client.ui;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.client.Ui;
import dev.saga.guide.client.Options;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;
import java.util.function.IntConsumer;

/** A conversation: a torn strip in the lower third, the speaker in an oval, words that write themselves, then up to four answers. */
public final class DialoguePage extends Page {
    private static final int ROWS = 4;
    private final int entity; private final List<Dialogue.Line> lines; private final List<Component> choices; private final IntConsumer done; private final Runnable pulse;
    /** What Escape does without choices: end normally, or something softer for The Four Houses' own people. */
    private final Runnable leave;
    private int line, from, letters, wait, ticks, px, py, pw, ph, tx, tw; private boolean ended;
    private List<FormattedCharSequence> rows = List.of(); private int[] lengths = {};
    private Canvas measure;

    public DialoguePage(int entity, List<Dialogue.Line> lines, List<Component> choices, IntConsumer done, Runnable leave, Runnable pulse) {
        this.entity = entity; this.lines = lines; this.choices = choices; this.done = done; this.leave = leave; this.pulse = pulse;
        if (!lines.isEmpty()) speak();
    }
    @Override public Component title() { return lines.isEmpty() ? t("dialogue.choose") : lines.get(line).speaker(); }
    @Override public boolean dim() { return false; }
    public int speaker() { return entity; }
    private Dialogue.Line now() { return lines.isEmpty() ? null : lines.get(line); }
    private boolean cold() { return now() != null && "cold".equals(now().mood()); }
    private boolean choosing() { return !choices.isEmpty() && (lines.isEmpty() || line == lines.size() - 1 && from + ROWS >= rows.size() && letters >= shownLength()); }
    private void speak() { host().narrate(Component.empty().append(now().speaker()).append(": ").append(now().text())); }

    /** Text can only be measured with a canvas, so the screen hands one over before layout. */
    public void measure(Canvas c) { measure = c; }
    @Override protected void layout(List<Btn> out) {
        pw = Math.min(w - 12, 420); px = (w - pw) / 2; boolean face = pw >= 260; tx = px + (face ? 74 : 12); tw = px + pw - 12 - tx;
        if (measure != null && now() != null) {
            rows = measure.split(cold() ? Canvas.title(now().text()) : now().text(), tw); lengths = new int[rows.size()];
            for (int i = 0; i < lengths.length; i++) { int[] n = {0}; rows.get(i).accept((a, s, cp) -> { n[0]++; return true; }); lengths[i] = n[0]; }
            from = Math.min(from, Math.max(0, (rows.size() - 1) / ROWS * ROWS));
        }
        int part = Math.clamp(rows.size() - from, 1, ROWS), text = lines.isEmpty() ? 0 : part * 11; boolean ask = choosing();
        // Long answers take a second row: an answer is never cut.
        List<List<FormattedCharSequence>> said = new java.util.ArrayList<>(); int tall = 0; if (ask) for (Component a : choices) { var r = measure == null ? List.<FormattedCharSequence>of() : measure.split(a, tw - 16); said.add(r); tall += 9 + Math.max(1, r.size()) * 10; }
        ph = Math.min(h - 4, Math.max(face ? 84 : 66, 30 + text + (ask ? tall + 6 : 18))); py = h - ph - 4; int cy = py + 28 + text;
        if (ask) for (int i = 0; i < choices.size(); i++) { int n = i, bh = 7 + Math.max(1, said.get(i).size()) * 10; Btn b = new Btn("choice" + i, tx - 2, cy, tw + 4, bh, choices.get(i), Btn.Look.CHOICE, () -> finish(n)).enabled(wait == 0).icon(Integer.toString(i + 1)); b.rows = said.get(i); out.add(b); cy += bh + 2; }
    }
    private int shownLength() { int n = 0; for (int i = from; i < Math.min(rows.size(), from + ROWS); i++) n += lengths[i]; return n; }

    @Override public void tick() {
        ticks++; if (pulse != null && ticks % 20 == 1) pulse.run();
        boolean before = choosing(); int step = new int[]{100000, 1, 2, 4}[Options.get().text_speed];
        letters = Math.min(shownLength(), letters + step);
        // The answers appear under a hand that may still be clicking: they wake up after a third of a second.
        if (!before && choosing()) { wait = 7; host().refresh(); }
        if (wait > 0 && --wait == 0) host().refresh();
    }
    private void advance() {
        if (ended || choosing()) return;
        if (letters < shownLength()) { letters = shownLength(); if (choosing()) { wait = 7; host().refresh(); } return; }
        if (from + ROWS < rows.size()) { from += ROWS; letters = 0; host().refresh(); return; }
        if (line < lines.size() - 1) { line++; from = letters = 0; speak(); host().sound("minecraft:item.book.page_turn", 1.3f); host().refresh(); return; }
        finish(0);
    }
    private void finish(int choice) { if (ended) return; ended = true; host().open(null); done.accept(choice); }
    @Override public void click(int button) { advance(); }
    @Override public boolean press(int digit) {
        if (digit == 0) { if (choosing()) return false; advance(); return true; }
        if (choosing() && wait == 0 && digit <= choices.size()) { finish(digit - 1); return true; }
        return false;
    }
    /** Escape skips the words. It never answers for the player. */
    @Override public boolean escape() {
        if (ended) return false;
        if (choices.isEmpty()) { ended = true; host().open(null); leave.run(); return true; }
        if (!choosing()) { line = Math.max(0, lines.size() - 1); from = 0; host().refresh(); from = Math.max(0, (rows.size() - 1) / ROWS * ROWS); letters = 100000; letters = shownLength(); wait = 7; host().refresh(); }
        return true;
    }

    @Override public void paint(Canvas c, int mx, int my) {
        float slide = (1 - in()) * 14; boolean cold = cold(); int ink = cold ? 0xFFE6EDE8 : Ui.INK, faded = cold ? 0xFF9FB3AB : Ui.INK_FADED;
        c.push(); c.move(0, slide); c.sprite(cold ? "dialogue_cold" : "dialogue", px, py, pw, ph);
        if (pw >= 260 && !lines.isEmpty()) {
            int fx = px + 10, fy = py + 9; c.art("portrait_back", fx + 4, fy + 4, 48, 60);
            boolean there = entity >= 0 && c.portrait(entity, fx + 4, fy + 4, fx + 52, fy + 64);
            // Somebody who is not in sight: the mirror is a clouded glass, everybody else an initial as on a locket.
            if (!there && cold) c.art("glass", fx + 4, fy + 4, 48, 60);
            // no name at all: the school itself is speaking
            else if (!there && title().getString().isBlank()) c.art("icon_hogwarts", fx + 10, fy + 16, 36, 36);
            else if (!there) { String i = initial(title().getString()); c.heading(Component.literal(i), fx + 28, fy + 17, 3.4f, 40, 0xC8F0D8A0, false, 1); c.sprite("goldline", fx + 14, fy + 49, 28, 3, 0xC0FFFFFF); }
            c.above(); c.art(cold ? "oval_cold" : "oval", fx, fy, 56, 68);
        }
        if (now() != null) {
            c.heading(now().speaker(), tx, py + 10, 1.4f, tw, ink, false, 0);
            int left = letters; float shake = "afraid".equals(now().mood()) && Options.get().motion ? (ticks / 2 % 2) * 0.5f : 0;
            for (int i = from; i < Math.min(rows.size(), from + ROWS) && left > 0; i++) {
                int n = left; left -= lengths[i]; FormattedCharSequence r = rows.get(i);
                c.push(); c.move(shake, 0); c.text(n >= lengths[i] ? r : head(r, n), tx, py + 27 + (i - from) * 11, ink, false); c.pop();
            }
        }
        if (!choosing()) {
            Component hint = t("dialogue.continue"); int hy = py + ph - (cold ? 15 : 16), side = cold ? 26 : 12;
            if (letters >= shownLength()) c.text(hint, px + pw - side - c.width(hint), hy, faded);
            c.text(t("dialogue.skip"), tx, hy, Canvas.alpha(faded, 0.85f));
        }
        c.pop();
    }
    /** Professor Crane is a C and the mirror an M. */
    public static String initial(String name) {
        String n = name.strip().replaceFirst("(?i)^(professor|madam|sir|mr|mrs|the|a|an)\\.? +(?=\\S)", "");
        return n.isEmpty() ? "?" : n.substring(0, n.offsetByCodePoints(0, 1)).toUpperCase(java.util.Locale.ROOT);
    }
    private static FormattedCharSequence head(FormattedCharSequence s, int n) { return sink -> { int[] k = {0}; return s.accept((i, st, cp) -> k[0]++ >= n || sink.accept(i, st, cp)); }; }
}
