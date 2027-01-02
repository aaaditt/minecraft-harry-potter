package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Transfiguration on the floor: a board of 8 x 8 squares, 1.5 blocks each. */
final class BoardGames {
    private BoardGames() {}
    static final double CELL = 1.5;

    abstract static class Board extends Game {
        V square(int x, int y) { return at((x - 3.5) * CELL, 0, (y - 3.5) * CELL); }
        int[] under(Pupil p) { V d = p.pos().sub(o); int x = (int) Math.floor(d.dot(side) / CELL + 4), y = (int) Math.floor(d.dot(f) / CELL + 4); return x < 0 || y < 0 || x > 7 || y > 7 ? null : new int[]{x, y}; }
        final Map<Pupil, int[]> on = new HashMap<>(), rest = new HashMap<>();
        /** The square somebody has stood still on for a moment, or null. */
        int[] stood(Pupil p) { int[] u = under(p), q = rest.get(p); if (u == null) { rest.remove(p); return null; } int k = u[0] * 8 + u[1]; if (q == null || q[0] != k) { rest.put(p, new int[]{k, 0}); return null; } if (moved(p) < 0.05) q[1]++; return q[1] >= 7 ? u : null; }
    }

    /** Chess Step: be the piece shown and use only its moves to reach the far side. Stone pieces stand in the way. */
    static final class Chess extends Board {
        static final String[] PIECE = {"rook", "bishop", "knight", "king"}; int piece; final boolean[][] block = new boolean[8][8]; final Map<Pupil, Prop> badge = new HashMap<>(); final Set<Pupil> over = new HashSet<>();
        void begin() {
            piece = r.i("piece", m.round() % 4); Prop b = prop("board", o.add(0, 0.03, 0), color()); b.yaw(f.yaw() + 180); b.scale(CELL);
            int start = 3; do { for (boolean[] c : block) Arrays.fill(c, false); for (int i = 0; i < r.i("blocks", 10); i++) { int x = rnd(8), y = 1 + rnd(6); block[x][y] = true; } } while (steps(start, 0) < 0 || steps(start + 1, 0) < 0);
            for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (block[x][y]) prop("item:pawn", square(x, y)).yaw(f.yaw() + 180);
            for (Pupil p : pupils) { int x = start + pupils.indexOf(p); on.put(p, new int[]{x, 0}); warp(p, square(x, 0), f.yaw()); Prop c = prop("item:" + PIECE[piece], beside(p)); c.yaw(f.yaw()); badge.put(p, c); }
            say("chess." + PIECE[piece]);
        }
        /** The piece you are glides along at your side. */
        private V beside(Pupil p) { return new V(p.pos().x(), o.y() + 0.03, p.pos().z()).add(side.mul(0.72)).add(f.mul(0.55)); }
        /** Moves needed to the last row, -1 if there is no way. */
        int steps(int sx, int sy) {
            int[][] d = new int[8][8]; for (int[] c : d) Arrays.fill(c, -1); ArrayDeque<int[]> q = new ArrayDeque<>(); q.add(new int[]{sx, sy}); d[sx][sy] = 0;
            while (!q.isEmpty()) { int[] c = q.poll(); if (c[1] == 7) return d[c[0]][c[1]]; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (d[x][y] < 0 && legal(c[0], c[1], x, y)) { d[x][y] = d[c[0]][c[1]] + 1; q.add(new int[]{x, y}); } }
            return -1;
        }
        boolean legal(int x, int y, int u, int v) {
            int dx = u - x, dy = v - y; if (dx == 0 && dy == 0 || block[u][v]) return false; int ax = Math.abs(dx), ay = Math.abs(dy);
            if (piece == 2) return ax * ay == 2; if (piece == 3) return ax <= 1 && ay <= 1;
            if (piece == 0 ? dx != 0 && dy != 0 : ax != ay) return false;
            int sx = Integer.signum(dx), sy = Integer.signum(dy); for (int i = 1; i < Math.max(ax, ay); i++) if (block[x + sx * i][y + sy * i]) return false; return true;
        }
        void tick() {
            for (Pupil p : pupils) {
                badge.get(p).pos(badge.get(p).pos().lerp(beside(p), 0.35)); if (over.contains(p)) continue;
                int[] s = stood(p), c = on.get(p); if (s == null || s[0] == c[0] && s[1] == c[1]) continue;
                if (legal(c[0], c[1], s[0], s[1])) { on.put(p, s); good(square(s[0], s[1]).add(0, 0.4, 0), color()); if (s[1] == 7) over.add(p); }
                else { warp(p, square(c[0], c[1]), f.yaw()); rest.remove(p); miss(square(s[0], s[1]).add(0, 0.5, 0), "move"); if (m.game() != this) return; }
            }
            if (over.size() >= pupils.size()) pass();
        }
        boolean input(Pupil p, Input in, boolean sneak) { p.say("chess." + PIECE[piece]); return true; }
        double progress() { int b = 0; for (int[] c : on.values()) b = Math.max(b, c[1]); return b / 7.0; }
    }

    /** The Changing Room: rows of shapes you cannot cross; turn one into a bridge. Every 20 s the room turns and the rows slide. */
    static final class Turning extends Board {
        static final String[] SHAPE = {"thorns", "water", "bridge"}; final int[][] row = new int[8][8]; final Prop[][] prop = new Prop[8][8]; final int[] ROWS = {1, 3, 5, 6}; int wait; final Set<Pupil> over = new HashSet<>(); final Map<Pupil, V> safe = new HashMap<>();
        void begin() {
            Prop b = prop("board", o.add(0, 0.03, 0), color()); b.yaw(f.yaw() + 180); b.scale(CELL);
            for (int y : ROWS) for (int x = 0; x < 8; x++) { row[x][y] = rnd(2); prop[x][y] = prop("item:" + SHAPE[row[x][y]], square(x, y)); prop[x][y].scale(1.5); prop[x][y].yaw(f.yaw()); }
            for (Pupil p : pupils) { V v = square(3 + pupils.indexOf(p), 0); warp(p, v, f.yaw()); safe.put(p, v); }
        }
        void tick() {
            if (wait > 0) wait--;
            if (t % 400 == 340) say("turning.soon");
            if (t % 400 == 0) { a.sound("mastery.room_turn", o, 1.2, 1); a.burst("rubble", o.add(0, 1, 0), 0xFF9A9A92, 1.5); for (int y : ROWS) { int[] c = new int[8]; int s = y % 2 == 0 ? 7 : 1; for (int x = 0; x < 8; x++) c[(x + s) % 8] = row[x][y] == 2 && rnd(2) == 0 ? rnd(2) : row[x][y]; for (int x = 0; x < 8; x++) set(x, y, c[x]); } }
            for (Pupil p : pupils) {
                if (over.contains(p)) continue; int[] u = under(p); if (u == null) continue;
                if (prop[u[0]][u[1]] != null && row[u[0]][u[1]] != 2) { warp(p, safe.get(p), f.yaw()); miss(square(u[0], u[1]).add(0, 0.6, 0), SHAPE[row[u[0]][u[1]]]); if (m.game() != this) return; continue; }
                if (prop[u[0]][u[1]] == null) safe.put(p, square(u[0], u[1])); if (u[1] == 7 && over.add(p)) good(p.pos().add(0, 1, 0), color());
            }
            if (over.size() >= pupils.size()) pass();
        }
        private void set(int x, int y, int k) { row[x][y] = k; prop[x][y].look("item:" + SHAPE[k]); }
        boolean input(Pupil p, Input in, boolean sneak) {
            if (in != Input.BOLT || wait > 0) return true; List<V> l = new ArrayList<>(); List<int[]> k = new ArrayList<>(); for (int y : ROWS) for (int x = 0; x < 8; x++) { l.add(square(x, y).add(0, 0.4, 0)); k.add(new int[]{x, y}); }
            int i = aimed(p, l, 12, 6); if (i < 0) return true; int[] c = k.get(i); set(c[0], c[1], Math.floorMod(row[c[0]][c[1]] + (sneak ? -1 : 1), 3)); wait = 4; a.beam(p.eye().add(0, -0.3, 0), l.get(i), color(), 4); a.sound("mastery.turn", l.get(i), 0.8, 1); return true;
        }
        double progress() { return over.size() / (double) pupils.size(); }
    }
}
