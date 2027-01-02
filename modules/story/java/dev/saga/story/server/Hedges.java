package dev.saga.story.server;

import java.util.*;

/** A maze on a grid of nx by nz cells, each three blocks wide with a hedge of one block between them. */
public final class Hedges {
    private Hedges() {}
    /** True where one can walk. Every cell can be reached; a sixth of the dead ends is opened, so that a wrong turn is a detour and not a trap. The outer hedge has one gap in the middle of each short side. */
    public static boolean[][] grow(int nx, int nz, long seed) {
        boolean[][] open = new boolean[nx * 4 + 1][nz * 4 + 1], seen = new boolean[nx][nz]; Random r = new Random(seed); ArrayDeque<int[]> way = new ArrayDeque<>(); way.push(new int[]{nx / 2, 0}); seen[nx / 2][0] = true;
        for (int x = 0; x < nx; x++) for (int z = 0; z < nz; z++) for (int i = 1; i < 4; i++) for (int k = 1; k < 4; k++) open[x * 4 + i][z * 4 + k] = true;
        while (!way.isEmpty()) {
            int[] c = way.peek(); List<int[]> next = new ArrayList<>(); for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) { int x = c[0] + d[0], z = c[1] + d[1]; if (x >= 0 && z >= 0 && x < nx && z < nz && !seen[x][z]) next.add(d); }
            if (next.isEmpty()) { way.pop(); continue; }
            int[] d = next.get(r.nextInt(next.size())); gap(open, c[0], c[1], d); seen[c[0] + d[0]][c[1] + d[1]] = true; way.push(new int[]{c[0] + d[0], c[1] + d[1]});
        }
        for (int n = 0; n < nx * nz / 6; n++) { int x = r.nextInt(nx), z = r.nextInt(nz); int[] d = r.nextBoolean() ? new int[]{1, 0} : new int[]{0, 1}; if (x + d[0] < nx && z + d[1] < nz) gap(open, x, z, d); }
        for (int i = 1; i < 4; i++) { open[nx / 2 * 4 + i][0] = true; open[nx / 2 * 4 + i][nz * 4] = true; }
        return open;
    }
    private static void gap(boolean[][] o, int x, int z, int[] d) { for (int i = 1; i < 4; i++) { if (d[0] != 0) o[(x + (d[0] > 0 ? 1 : 0)) * 4][z * 4 + i] = true; else o[x * 4 + i][(z + (d[1] > 0 ? 1 : 0)) * 4] = true; } }
}
