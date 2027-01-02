package dev.saga.magic.client.ui;

import dev.saga.magic.secret.Endgame;
import net.minecraft.nbt.CompoundTag;

/** The giant board from above. White moves; click a piece, then a square. */
public final class ChessView extends View {
    private Endgame g = new Endgame(); private int left, from = -1; private String say = "";
    public ChessView(CompoundTag t) { super(290, 226); fresh(t); }
    public void fresh(CompoundTag t) { int[] a = t.getIntArray("board").orElse(new int[]{0, 1, 2, 60}); g = new Endgame(); if (a.length == 4) { g.king = a[0]; g.r1 = a[1]; g.r2 = a[2]; g.black = a[3]; } left = t.getIntOr("moves", 0); say = t.getStringOr("say", ""); from = -1; }
    @Override public String title() { return "magic.hogwarts_saga.ui.chess"; }
    private static String square(int s) { return "" + (char) ('a' + s % 8) + (s / 8 + 1); }
    private String piece(int s) { return s == g.king ? "king" : s == g.r1 || s == g.r2 ? "rook" : s == g.black ? "black_king" : null; }
    @Override protected void paint() {
        panel(); int q = Math.min(24, (h - 26) / 8), bx = x0 + 12, by = y0 + (h - q * 8) / 2; c.fill(bx - 2, by - 2, q * 8 + 4, q * 8 + 4, INK);
        for (int s = 0; s < 64; s++) { int x = bx + s % 8 * q, y = by + (7 - s / 8) * q; String p = piece(s); boolean can = from >= 0 && g.legal(from, s); c.fill(x, y, q, q, (s % 8 + s / 8) % 2 == 0 ? 0xFF6A5A4C : 0xFFD8CBAE); if (s == from) c.fill(x, y, q, q, 0x80E0B04A); if (p != null) c.sprite("magic/chess_" + p, x + (q - 16) / 2, y + (q - 16) / 2, 16, 16); if (can) c.fill(x + q / 2 - 2, y + q / 2 - 2, 4, 4, WAX); if (hover(x, y, q, q)) frame(x, y, q, q, WAX); if (can || p != null && !p.startsWith("black")) hit(x, y, q, q, "sq", s, (p == null ? "" : k("chess_" + p) + " ") + square(s)); }
        int tx = bx + q * 8 + 10, tw = x0 + w - tx - 10; int y = para(k("chess_goal"), tx, by, tw, INK, 8) + 8; y = para(k("chess_moves", left), tx, y, tw, FADED, 2) + 8; if (!say.isEmpty()) para(c.tr("magic.hogwarts_saga." + say), tx, y, tw, WAX, 6);
    }
    @Override public void act(String a, int n) { if (from >= 0 && g.legal(from, n)) { send("chess", "from", from, "to", n); from = -1; } else from = n == from || n == g.black ? -1 : n; }
}
