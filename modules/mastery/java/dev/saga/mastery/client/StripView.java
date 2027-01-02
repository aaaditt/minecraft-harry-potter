package dev.saga.mastery.client;

/** A slip of parchment at the top while a class runs: seal, name, one pip per part, what is left of time or work, and candles for the mistakes an exam allows. */
public final class StripView {
    private StripView() {}
    public static final int W = 184, H = 30;
    /** progress 0 to 1; lives -1 = a lesson, which does not count them. */
    public record State(int subject, String title, int part, int parts, float progress, int lives, int allowed) {}
    public static void draw(Canvas c, int screen, int y, State s, float shown) {
        int k = Math.clamp(s.subject, 0, 8), lives = Math.min(6, s.allowed), marks = s.parts * 9 + (lives > 0 ? lives * 8 + 4 : 0); String t = s.title; int w = Math.clamp(c.width(t) + 46, W - 20, Math.min(260, screen - 20)), x = (screen - w) / 2, top = y - Math.round((1 - shown) * (H + y)), left = x + 31, right = x + w - 14, ink = Book.INK[k];
        c.sprite("mastery/slip", x, top, w, H); c.sprite("mastery/seal_" + Book.ID[k], x + 9, top + 4, 20, 20); while (c.width(t) > right - left && t.length() > 4) t = t.substring(0, t.length() - 4).stripTrailing() + "..."; c.text(t, left, top + 5, ink);
        for (int i = 0; i < s.parts; i++) c.sprite(i < s.part ? "mastery/pip_full" : i == s.part ? "mastery/pip_now" : "mastery/pip_empty", right - marks + i * 9 + 2, top + 15, 7, 7);
        for (int i = 0; i < lives; i++) c.sprite(i < s.lives ? "mastery/life_on" : "mastery/life_off", right - lives * 8 + i * 8 + 1, top + 13, 7, 11);
        int end = right - marks - 3, done = Math.round((end - left) * Math.clamp(s.progress, 0, 1)); c.fill(left, top + 17, end - left, 3, 0x55523C28); c.fill(left, top + 17, done, 3, ink); c.fill(left, top + 17, done, 1, 0x50FFFFFF);
    }
}
