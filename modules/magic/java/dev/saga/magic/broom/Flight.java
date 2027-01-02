package dev.saga.magic.broom;

/** Broom flight without any Minecraft class, so that the client, the match bots and the tests share one model. Angles in degrees, speeds in blocks per tick. */
public final class Flight {
    private Flight() {}
    /** Rank factors, sent by the server when you mount: cruise speed, turn cap, boost length, refill time, crash damage. */
    public record Handling(double speed, double turn, double boost, double refill, double crash) { public static final Handling PLAIN = new Handling(1, 1, 1, 1, 1); }
    /** What the rider holds. lookYaw and lookPitch as in the game: pitch above 0 looks down. ground = free blocks below, up to 8. */
    public record In(boolean forward, boolean back, boolean up, boolean boost, float lookYaw, float lookPitch, double ground) {}
    public static final class State {
        public float yaw, pitch, turn, bank, bankO; public double speed, vx, vy, vz, stamina = 1; public boolean boosting, spent; public int idle, age;
        public double horizontal() { return Math.sqrt(vx * vx + vz * vz); }
    }
    public static final double BOOST = 1.35, CAP = 1.8, CEILING = 250, BOOST_TICKS = 30, REFILL_TICKS = 160;

    public static void step(State s, In in, Handling h, double maxSpeed, double acceleration) {
        double max = maxSpeed * h.speed(); s.age++;
        boolean want = in.boost() && in.forward();
        if (!want) s.spent = false;                                   // a drained boost needs a fresh press
        s.boosting = want && !s.spent && s.stamina > 0;
        if (s.boosting) { s.stamina = Math.max(0, s.stamina - 1 / (BOOST_TICKS * h.boost())); if (s.stamina == 0) s.spent = true; }
        else s.stamina = Math.min(1, s.stamina + 1 / (REFILL_TICKS * h.refill()));
        float cap = (float) (9 * h.turn());
        float turn = clamp(wrap(in.lookYaw() - s.yaw) * 0.35f, -cap, cap);
        float aim = clamp(in.lookPitch(), -75, 75);
        boolean slow = s.speed < max * 0.5;
        if (in.ground() < 4 && slow && aim > 0) aim *= (float) (in.ground() / 4 * 0.6);   // landing: the nose comes up
        float nod = clamp((aim - s.pitch) * 0.35f, -7, 7);
        s.yaw = wrap(s.yaw + turn); s.pitch += nod; s.turn = turn;
        double sin = Math.sin(Math.toRadians(s.pitch)), cruise = max * (s.boosting ? BOOST : 1) * (sin < 0 ? 1 + 0.45 * sin : 1);
        if (in.forward()) { if (s.speed < cruise) s.speed = Math.min(cruise, s.speed + acceleration * (s.boosting ? 2 : 1)); }
        else if (in.back()) s.speed -= acceleration * 2.5;
        else s.speed *= 0.969;
        if (in.forward() || s.speed > 0.05) s.speed += sin * (sin > 0 ? 0.045 : 0.028) * Math.min(1, max / 0.7);   // gravity along the broom
        s.speed -= Math.abs(turn) * 0.0008 * s.speed / max;
        if (s.speed > cruise) s.speed += (cruise - s.speed) * 0.03;
        s.speed = Math.clamp(s.speed, 0, max * CAP); if (s.speed < 0.01) s.speed = 0;
        s.idle = in.forward() || in.back() || in.up() ? 0 : s.idle + 1;
        double yaw = Math.toRadians(s.yaw), pitch = Math.toRadians(s.pitch), c = Math.cos(pitch);
        double wx = -Math.sin(yaw) * c * s.speed, wy = -Math.sin(pitch) * s.speed + (in.up() ? 0.2 : 0), wz = Math.cos(yaw) * c * s.speed;
        if (s.speed == 0 && s.idle > 10) wy += Math.sin(s.age * 0.12) * 0.012;             // hover: a gentle bob
        s.vx += (wx - s.vx) * 0.25; s.vy += (wy - s.vy) * 0.25; s.vz += (wz - s.vz) * 0.25;
    }
    /** After the move: the wall took the speed away. */
    public static void stop(State s) { s.speed = 0; s.vx = s.vy = s.vz = 0; }
    /** Tilt of broom and rider, up to 42 degrees, from the real turn of the last tick. */
    public static float bank(float old, float turn, double horizontal) { return old + (clamp(-turn * 4.7f, -42, 42) * (float) Math.min(1, horizontal / 0.3) - old) * 0.25f; }

    /** Speed limit of the server for one tick, and how often it may be broken in 20 ticks before the broom is put back. */
    public static double limit(double maxSpeed) { return maxSpeed * 2.5 * 3 + 1; }
    public static final int STRIKES = 3, WINDOW = 20;
    /** Counts violations; true when the third one falls into one window. */
    public static final class Check {
        private final long[] at = new long[STRIKES]; private int n;
        public Check() { java.util.Arrays.fill(at, Long.MIN_VALUE / 2); }
        public boolean strike(long now) { at[n++ % STRIKES] = now; for (long t : at) if (now - t >= WINDOW) return false; java.util.Arrays.fill(at, Long.MIN_VALUE / 2); return true; }
    }
    public static float wrap(float a) { a %= 360; return a >= 180 ? a - 360 : a < -180 ? a + 360 : a; }
    static float clamp(float v, float lo, float hi) { return v < lo ? lo : Math.min(v, hi); }
}
