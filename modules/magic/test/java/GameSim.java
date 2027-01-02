import dev.saga.magic.quidditch.Game;
import dev.saga.magic.quidditch.Game.*;
import java.util.*;
/** Plays full matches of bots, and of a simple stand-in for a player. Fails if the balance promised in DESIGN 11.2 is gone. */
public class GameSim {
    static int bad; static void check(boolean ok, String what) { System.out.println((ok ? "ok    " : "FAIL  ") + what); if (!ok) bad++; }
    static V[][] rings() { V[][] r = new V[2][3]; for (int s = 0; s < 2; s++) for (int i = 0; i < 3; i++) r[s][i] = new V(220.5 + i * 10, i == 1 ? 77 : 74, s == 0 ? -45.5 : 46.5); return r; }
    public static void main(String[] a) {
        double[][] speeds = {{0.45, 0.02}, {0.7, 0.03}, {0.95, 0.04}, {1.3, 0.05}}; for (double[] sp : speeds) {
            int n = 200, wins = 0, caught = 0, near = 0, goals = 0, saves = 0, shots = 0, hits = 0, steals = 0, passes = 0, draws = 0; int[] first = new int[n]; long t0 = System.nanoTime(), ticks = 0; double worst = 0;
            for (int i = 0; i < n; i++) { int[] c = new int[8]; Game g = new Game(new V(230.5, 72, 0.5), rings(), 5, false, 0.55, i, new Events() {
                    public void goal(Flyer by, int t, boolean own) { c[0]++; } public void save(Flyer k) { c[1]++; } public void shot(Flyer f) { c[2]++; } public void hit(Flyer v, Flyer b) { c[3]++; } public void steal(Flyer b, Flyer f) { c[4]++; } public void pass(Flyer f, Flyer t) { c[5]++; } public void caught(Flyer f) { c[6] = 1; } });
                g.brooms(sp[0], sp[1]); int diff = 0; while (g.winner == -2) { g.tick(); ticks++; if (g.winner == -2) diff = Math.abs(g.score[0] - g.score[1]); for (Flyer f : g.flyers) worst = Math.max(worst, f.speed().len()); if (ticks > 1e8) throw new IllegalStateException("endless"); }
                if (g.winner == 0) wins++; if (g.winner == -1) draws++; caught += c[6]; first[i] = g.time - Game.SNITCH_AT; if (diff <= 60) near++; goals += c[0]; saves += c[1]; shots += c[2]; hits += c[3]; steals += c[4]; passes += c[5]; }
            Arrays.sort(first); System.out.printf(Locale.ROOT, "broom %.2f: own wins %d%%, draws %d, snitch %d%%, end %d..%d s after it appears, within 60: %d%%; per match goals %.1f, shots %.1f, saves %.1f, hits %.1f, steals %.1f, passes %.1f; top speed %.2f; %.1f us/tick%n", sp[0], wins * 100 / n, draws, caught * 100 / n, first[n / 20] / 20, first[n * 19 / 20] / 20, near * 100 / n, goals / (double) n, shots / (double) n, saves / (double) n, hits / (double) n, steals / (double) n, passes / (double) n, worst, (System.nanoTime() - t0) / 1e3 / ticks);
            check(wins * 100 / n > 35 && wins * 100 / n < 65, "both sides win about half"); check(near * 100 / n >= 90, "goals stay within 60 points of each other"); check(goals / (double) n > 5 && goals / (double) n < 30, "5 to 30 goals"); check(first[n / 20] / 20 >= 60, "bots need at least 60 s for the Snitch"); check(caught * 100 / n >= 80, "the Snitch is caught in most matches");
        }
        // a player as Seeker who simply flies at the Snitch: must catch it, but not at once
        int got = 0, sum = 0, n = 60; for (int i = 0; i < n; i++) { boolean[] mine = {false}; Game g = new Game(new V(230.5, 72, 0.5), rings(), 5, false, 0.55, 1000 + i, new Events() { public void caught(Flyer f) { mine[0] = f.human; } }); Flyer me = g.find(0, Role.SEEKER); me.human = true; me.max = 0.7; me.acc = 0.03; g.brooms(0.7, 0.03); dev.saga.magic.broom.Flight.State s = me.fly; int out = 0;
            while (g.winner == -2) { me.was = me.at; V t = g.out && me.at.to(g.snitch.at) < 24 ? g.snitch.at.plus(new V(0, -0.8, 0)) : new V(230 + 15 * Math.sin(g.time / 90.0), 84, 34 * Math.sin(g.time / 200.0)); V d = t.minus(me.at); if (me.daze == 0) dev.saga.magic.broom.Flight.step(s, new dev.saga.magic.broom.Flight.In(true, false, false, d.len() > 6, (float) Math.toDegrees(Math.atan2(-d.x(), d.z())), (float) -Math.toDegrees(Math.atan2(d.y(), Math.hypot(d.x(), d.z()))), 8), dev.saga.magic.broom.Flight.Handling.PLAIN, 0.7, 0.03); me.at = me.at.plus(new V(s.vx, s.vy, s.vz)); g.tick(); if (g.out) out++; }
            if (mine[0]) { got++; sum += out; } }
        System.out.printf("simple player Seeker catches it in %d of %d, on average after %d s%n", got, n, got == 0 ? 0 : sum / got / 20); check(got >= n / 2, "a plain chase catches the Snitch in at least half the matches"); System.exit(bad == 0 ? 0 : 1);
    }
}
