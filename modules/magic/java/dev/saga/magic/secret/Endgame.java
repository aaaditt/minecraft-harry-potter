package dev.saga.magic.secret;

import java.util.*;

/** King and two rooks against a king: enough chess for the giant board, and small enough to search to the end. Squares 0 to 63, a1 = 0, row by row. */
public final class Endgame {
    public int king = sq("c2"), r1 = sq("a5"), r2 = sq("b1"), black = sq("f6"); public int moves;
    public static int sq(String s) { return s.charAt(0) - 'a' + (s.charAt(1) - '1') * 8; }
    Endgame copy() { Endgame e = new Endgame(); e.king = king; e.r1 = r1; e.r2 = r2; e.black = black; e.moves = moves; return e; }
    private static boolean next(int a, int b) { return Math.abs(a % 8 - b % 8) <= 1 && Math.abs(a / 8 - b / 8) <= 1; }
    private boolean rook(int r, int to, int through) {
        if (r < 0 || r == to || r % 8 != to % 8 && r / 8 != to / 8) return false; int d = r % 8 == to % 8 ? (to > r ? 8 : -8) : to > r ? 1 : -1;
        for (int s = r + d; s != to; s += d) if (s == king || s == r1 && r != r1 || s == r2 && r != r2 || s == black && s != through) return false; return true;
    }
    /** Is this square covered by white? The black king does not hide what is behind it. */
    boolean covered(int s) { return next(king, s) || rook(r1, s, black) || rook(r2, s, black); }
    List<Integer> replies() { List<Integer> l = new ArrayList<>(); for (int s = 0; s < 64; s++) { if (s == black || !next(black, s)) continue; Endgame e = copy(); if (e.r1 == s) e.r1 = -1; else if (e.r2 == s) e.r2 = -1; if (!e.covered(s)) l.add(s); } return l; }
    public boolean check() { return covered(black); }
    public boolean mate() { return check() && replies().isEmpty(); }
    public boolean legal(int from, int to) {
        if (from == to || to < 0 || to > 63 || to == king || to == r1 || to == r2 || to == black) return false; if (from == king) return next(king, to) && !next(black, to); return (from == r1 || from == r2) && from >= 0 && rook(from, to, -1);
    }
    public void play(int from, int to) { if (from == king) king = to; else if (from == r1) r1 = to; else r2 = to; moves++; }
    /** White moves needed to mate, at most n; 99 if there is none. */
    int solve(int n) {
        if (n == 0) return 99; int best = 99; for (int from : new int[]{r1, r2, king}) for (int to = 0; to < 64; to++) { if (from < 0 || !legal(from, to)) continue; Endgame e = copy(); e.play(from, to); if (e.mate()) return 1; if (n == 1) continue; List<Integer> l = e.replies(); if (l.isEmpty()) continue; int worst = 0; for (int b : l) { Endgame f = e.copy(); f.take(b); worst = Math.max(worst, f.solve(Math.min(n, best - 1) - 1)); if (worst >= 99) break; } best = Math.min(best, worst + 1); } return Math.min(best, 99);
    }
    public void take(int to) { if (r1 == to) r1 = -1; else if (r2 == to) r2 = -1; black = to; }
    /** The black king goes where he lives longest. */
    public void answer(int left) { int best = -1, at = black; for (int b : replies()) { Endgame e = copy(); e.take(b); int v = left <= 0 ? 99 : e.solve(left); if (v > best) { best = v; at = b; } } take(at); }
}
