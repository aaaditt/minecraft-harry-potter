package dev.saga.magic.quidditch;

import dev.saga.magic.broom.Flight;

import java.util.*;

/**
 * A match without any Minecraft class, so that the test can play hundreds of them. Five a side; empty places are bots that fly with the same model as players.
 * Team 0 scores in the south rings (rings[1]), team 1 in the north rings (rings[0]). Positions of players are fed in before each tick.
 */
public final class Game {
    public enum Role { SEEKER, KEEPER, BEATER, CHASER }
    public record V(double x, double y, double z) {
        public static final V ZERO = new V(0, 0, 0);
        public V plus(V o) { return new V(x + o.x, y + o.y, z + o.z); } public V minus(V o) { return new V(x - o.x, y - o.y, z - o.z); } public V mul(double f) { return new V(x * f, y * f, z * f); }
        public double len() { return Math.sqrt(x * x + y * y + z * z); } public double to(V o) { return minus(o).len(); } public double dot(V o) { return x * o.x + y * o.y + z * o.z; } public V unit() { double l = len(); return l < 1e-6 ? new V(0, 0, 1) : mul(1 / l); }
    }
    public static final class Flyer {
        public final int team, slot; public Role role; public boolean human; public V at = V.ZERO, was = V.ZERO, look = new V(0, 0, 1); public final Flight.State fly = new Flight.State(); public double max, acc, snitch;
        /** Ticks: without control, safe from stealing, until the next strike, safe from Bludgers. */
        public int daze, safe, strike, spare; int think, held, tried; V goal = V.ZERO;
        Flyer(int team, int slot, Role role) { this.team = team; this.slot = slot; this.role = role; }
        public V speed() { return at.minus(was); } public boolean seeker() { return role == Role.SEEKER; }
    }
    public static final class Ball { public V at = V.ZERO, v = V.ZERO; public Flyer target, by; public int free, age; }
    /** What the referee, Lee and the crowd notice. */
    public interface Events {
        default void goal(Flyer by, int team, boolean own) {} default void save(Flyer keeper) {} default void take(Flyer f) {} default void steal(Flyer by, Flyer from) {} default void pass(Flyer from, Flyer to) {} default void shot(Flyer by) {}
        default void hit(Flyer victim, Flyer beater) {} default void strike(Flyer beater) {} default void snitchOut() {} default void snitchNear(Flyer f) {} default void caught(Flyer f) {} default void over(int winner) {} default void extra() {}
    }
    public static final int LENGTH = 4800, SHORT = 2400, SNITCH_AT = 1500, EXTRA = 1200, GOAL = 10, SNITCH = 150, CATCH_TICKS = 24, DAZE = 30;
    public static final double HALF_X = 30, HALF_Z = 50, FLOOR = 66, CEILING = 110, RING = 2.8, TOUCH = 1.7, GRAVITY = 0.018;

    public final List<Flyer> flyers = new ArrayList<>(); public final V centre; public final V[][] rings; public final int[] score = new int[2]; public final boolean quick;
    public final Ball quaffle = new Ball(); public final Ball[] bludgers = {new Ball(), new Ball()}; public final Ball snitch = new Ball();
    public Flyer holder, last; Flyer receiver; public int time, pause = 40, winner = -2; public boolean out, extra; private int cool, dart, idle; private V way; private final int[] ready = new int[2];
    private final Random rnd; private final Events ev; private final double level;

    /** level 0 to 1: how good the bots of the other side are. sides: 5, or 4 on a slow server. */
    public Game(V centre, V[][] rings, int side, boolean quick, double level, long seed, Events ev) {
        this.centre = centre; this.rings = rings; this.quick = quick; this.level = level; this.ev = ev; rnd = new Random(seed); Role[] r = {Role.SEEKER, Role.KEEPER, Role.BEATER, Role.CHASER, Role.CHASER};
        for (int t = 0; t < 2; t++) for (int i = 0; i < 5; i++) { if (i == 4 && side < 5 || quick && i == 0) continue; Flyer f = new Flyer(t, i, r[i]); f.at = f.was = start(t, i); f.fly.yaw = t == 0 ? 0 : 180; flyers.add(f); }
        ready[0] = 1200 + rnd.nextInt(1200); ready[1] = 1200 + rnd.nextInt(1200); reset(centre);
        for (int i = 0; i < 2; i++) bludgers[i].at = centre.plus(new V(i * 20 - 10, 8, 0)); snitch.at = centre.plus(new V(0, 12, 0)); way = snitch.at;
    }
    /** Where a flyer waits for the whistle. */
    public V start(int team, int slot) { double z = team == 0 ? -1 : 1; return switch (slot) { case 0 -> centre.plus(new V(0, 14, z * 16)); case 1 -> rings[team][1].plus(new V(0, 0, -z * 4)); case 2 -> centre.plus(new V(14, 6, z * 20)); case 3 -> centre.plus(new V(-6, 2, z * 10)); default -> centre.plus(new V(6, 2, z * 10)); }; }
    public Flyer find(int team, Role r) { for (Flyer f : flyers) if (f.team == team && f.role == r) return f; return null; }
    /** Speed of all bots follows the broom of the players, so nobody is left behind. */
    public void brooms(double max, double acc) { for (Flyer f : flyers) if (!f.human) { f.max = max * 0.97; f.acc = acc; } }
    private void reset(V at) { holder = null; receiver = null; quaffle.at = at; quaffle.v = V.ZERO; cool = 0; idle = 0; }
    public int length() { return quick ? SHORT : LENGTH; }

    public void tick() {
        if (winner != -2) return; if (pause > 0) { pause--; for (Flyer f : flyers) { if (!f.human) hover(f, start(f.team, f.slot)); } return; } time++;
        for (Flyer f : flyers) { if (f.daze > 0) f.daze--; if (f.safe > 0) f.safe--; if (f.strike > 0) f.strike--; if (f.spare > 0) f.spare--; if (f.tried > 0) f.tried--; if (!f.human) think(f); }
        ball(); for (Ball b : bludgers) bludger(b); if (!quick) { if (time == SNITCH_AT) { out = true; ev.snitchOut(); } if (out) snitch(); }
        if (winner != -2) return; if (quick && Math.max(score[0], score[1]) >= 30) end(score[0] > score[1] ? 0 : 1);
        else if (time >= length()) { if (score[0] != score[1]) end(score[0] > score[1] ? 0 : 1); else if (!extra) { extra = true; ev.extra(); } else if (time >= length() + EXTRA) end(-1); }
    }
    private void end(int w) { winner = w; ev.over(w); }

    // ---- the Quaffle
    private void ball() {
        if (cool > 0) cool--;
        if (holder != null) {
            Flyer h = holder; h.held++; quaffle.at = h.at.plus(new V(0, 0.6, 0)).plus(h.look.mul(0.5)); if (h.daze > 0 || !inside(h.at, 6)) { drop(); return; }
            if (h.safe == 0) for (Flyer f : flyers) if (f.team != h.team && f.daze == 0 && f.at.to(h.at) < 1.5 + (f.human ? 0.5 : 0) && (f.human || rnd.nextInt(f.role == Role.CHASER ? 34 : 60) == 0)) { ev.steal(f, h); give(f); return; }
            return;
        }
        V from = quaffle.at; if (receiver != null) { double s = quaffle.v.len(); quaffle.v = quaffle.v.mul(0.86).plus(receiver.at.plus(new V(0, 0.8, 0)).minus(from).unit().mul(s * 0.14)); } else if (quaffle.v.len() > 0.01) quaffle.v = quaffle.v.mul(0.995).plus(new V(0, -GRAVITY, 0));
        V to = from.plus(quaffle.v);
        for (int side = 0; side < 2; side++) for (V r : rings[side]) if ((from.z() - r.z()) * (to.z() - r.z()) <= 0 && from.z() != to.z()) { double k = (r.z() - from.z()) / (to.z() - from.z()); V p = from.plus(to.minus(from).mul(k)); if (Math.hypot(p.x() - r.x(), p.y() - r.y()) < RING) { goal(1 - side); return; } }
        quaffle.at = to; idle++;
        if (cool == 0 || receiver != null) { Flyer best = null; double d = 9; for (Flyer f : flyers) {
            if (f.daze > 0 || f == last && cool > 0 || f.role == Role.SEEKER && !f.human || f.role == Role.BEATER && !f.human) continue; double reach = f.role == Role.KEEPER ? 2.3 : f.human ? 2.1 : TOUCH, x = segment(from, to, f.at.plus(new V(0, 0.6, 0))); if (x > reach || x >= d) continue;
            if (!f.human && f.role == Role.KEEPER && last != null && last.team != f.team && quaffle.v.len() > 0.6) { if (f.tried > 0) continue; f.tried = 14; if (rnd.nextDouble() > 0.30 + 0.22 * strength(f)) continue; }
            best = f; d = x; }
            if (best != null) { boolean saved = best.role == Role.KEEPER && last != null && last.team != best.team && Math.abs(best.at.z() - rings[best.team][0].z()) < 12; if (saved) ev.save(best); else ev.take(best); give(best); return; } }
        if (!inside(to, 0) || idle > 160) { if (to.y() < FLOOR && idle < 160) { quaffle.at = new V(to.x(), FLOOR, to.z()); quaffle.v = new V(quaffle.v.x() * 0.6, Math.abs(quaffle.v.y()) * 0.5, quaffle.v.z() * 0.6); } else { V c = new V(clamp(to.x(), centre.x() - 18, centre.x() + 18), centre.y() + 4, clamp(to.z(), centre.z() - 24, centre.z() + 24)); reset(c); last = null; } }
    }
    private void give(Flyer f) { holder = f; last = f; receiver = null; f.held = 0; f.safe = f.human ? 30 : 18; cool = 0; idle = 0; }
    private void drop() { Flyer h = holder; holder = null; last = h; cool = 16; receiver = null; quaffle.v = h.speed().mul(0.3).plus(new V(0, -0.05, 0)); idle = 0; }
    private void goal(int team) {
        Flyer by = last; score[team] += GOAL; ev.goal(by, team, by != null && by.team != team); reset(centre); if (extra) { end(team); return; } Flyer k = find(1 - team, Role.KEEPER); quaffle.at = k.at; give(k); k.safe = 60;
    }
    /** Lets go of the Quaffle. power 0 to 1. A player's throw bends a little towards a ring or a team-mate it was meant for. */
    public boolean shoot(Flyer f, V dir, double power) {
        if (holder != f || winner != -2) return false; dir = dir.unit(); double v = 0.9 + 0.7 * clamp(power, 0, 1); if (f.human) { V best = null; double q = 0.95; for (V r : rings[1 - f.team]) { V aim = lead(f.at, r, V.ZERO, v); double c = aim.dot(dir); if (c > q && f.at.to(r) < 34) { q = c; best = aim; } } if (best != null) dir = dir.plus(best).unit(); }
        release(f, dir.mul(v).plus(f.speed().mul(0.25))); ev.shot(f); return true;
    }
    public boolean pass(Flyer f) {
        if (holder != f || winner != -2) return false; Flyer to = mate(f); if (to == null) return false; double v = 1.35; release(f, lead(f.at, to.at.plus(new V(0, 0.6, 0)), to.speed(), v).mul(v)); receiver = to; ev.pass(f, to); return true;
    }
    /** The team-mate a pass would go to. */
    public Flyer mate(Flyer f) { Flyer best = null; double q = -1e9; for (Flyer o : flyers) if (o != f && o.team == f.team && o.daze == 0 && (o.role == Role.CHASER || o.role == Role.KEEPER && f.role != Role.CHASER)) { double s = o.role == Role.CHASER ? 100 : 0; s -= o.at.to(f.at); for (Flyer e : flyers) if (e.team != f.team && e.at.to(o.at) < 4) s -= 15; if (s > q) { q = s; best = o; } } return best; }
    private void release(Flyer f, V v) { holder = null; last = f; receiver = null; quaffle.at = f.at.plus(new V(0, 0.6, 0)); quaffle.v = v; cool = 10; idle = 0; }
    /** Direction that hits a moving point with a falling ball. */
    static V lead(V from, V to, V move, double v) { double t = from.to(to) / v; V p = to.plus(move.mul(t)); return new V(p.x(), p.y() + 0.5 * GRAVITY * t * t, p.z()).minus(from.plus(new V(0, 0.6, 0))).unit(); }

    // ---- Bludgers
    private void bludger(Ball b) {
        b.age++; if (b.free > 0) b.free--; double speed = b.by != null && b.free > 0 ? 1.45 : 0.62 * top();
        if (b.free == 0) { b.by = null; if (b.target == null || b.target.daze > 0 || b.target.spare > 0 || b.age % 60 == 0) { int lead = score[0] == score[1] ? -1 : score[0] > score[1] ? 0 : 1; Flyer best = null; double d = 1e9; for (Flyer f : flyers) { if (f.daze > 0 || f.spare > 0) continue; double x = f.at.to(b.at) + (lead >= 0 && f.team != lead ? 25 : 0) + (f.role == Role.KEEPER ? 12 : 0); if (x < d) { d = x; best = f; } } b.target = best; }
            if (b.target != null) b.v = b.v.mul(0.9).plus(b.target.at.plus(new V(0, 0.7, 0)).minus(b.at).unit().mul(0.1 * speed)); }
        if (b.v.len() > 1e-3) b.v = b.v.unit().mul(b.v.len() + (speed - b.v.len()) * 0.12); V from = b.at; b.at = b.at.plus(b.v);
        if (!inside(b.at, 4)) { b.at = new V(clamp(b.at.x(), centre.x() - HALF_X - 4, centre.x() + HALF_X + 4), clamp(b.at.y(), FLOOR, CEILING), clamp(b.at.z(), centre.z() - HALF_Z - 4, centre.z() + HALF_Z + 4)); b.v = centre.plus(new V(0, 6, 0)).minus(b.at).unit().mul(speed); b.by = null; b.free = 0; }
        for (Flyer f : flyers) { if (f.daze > 0 || f.spare > 0 || b.by != null && f.team == b.by.team || b.by == null && b.free > 0 || segment(from, b.at, f.at.plus(new V(0, 0.7, 0))) > (f.human ? 1.05 : 1.2)) continue; f.daze = DAZE; f.spare = f.human ? 240 : 140; ev.hit(f, b.by); if (holder == f) drop(); b.by = null; b.free = 45; b.v = b.v.mul(-0.5).plus(new V(rnd.nextDouble() - 0.5, 0.4, rnd.nextDouble() - 0.5)); b.target = null; return; }
    }
    /** A Beater strikes a Bludger in reach; it flies at the enemy nearest to the line of sight. */
    public boolean strike(Flyer f, V dir) {
        if (f.role != Role.BEATER || f.daze > 0 || f.strike > 0 || winner != -2) return false; Ball b = null; double d = f.human ? 4.2 : 2.8; for (Ball x : bludgers) if (x.at.to(f.at.plus(new V(0, 0.7, 0))) < d) { d = x.at.to(f.at); b = x; } f.strike = 12; if (b == null) return false;
        dir = dir.unit(); Flyer t = null; double q = f.human ? 0.88 : 0.2; for (Flyer e : flyers) if (e.team != f.team && e.daze == 0 && e.spare == 0) { double c = e.at.minus(f.at).unit().dot(dir) + (e == holder ? 0.05 : 0); if (c > q && e.at.to(f.at) < 45) { q = c; t = e; } }
        V v = t == null ? dir : lead(b.at, t.at.plus(new V(0, 0.7, 0)), t.speed(), 1.45); if (!f.human) v = v.plus(new V(rnd.nextGaussian(), rnd.nextGaussian(), rnd.nextGaussian()).mul(0.05 + 0.05 * (1 - strength(f)))).unit(); b.v = v.mul(1.45); b.by = f; b.free = 40; b.target = null; f.strike = 24; ev.strike(f); return true;
    }

    // ---- the Snitch
    private double top() { double m = 0.45; for (Flyer f : flyers) m = Math.max(m, f.max); return m; }
    private void snitch() {
        Ball s = snitch; double speed = 0.78 * top(); Flyer near = null; double d = 1e9; for (Flyer f : flyers) if (f.seeker()) { double x = f.at.plus(new V(0, 0.8, 0)).to(s.at); if (x < d) { d = x; near = f; } }
        s.age++; if (dart > 0) dart--; if (near != null && d < 5 && dart == 0 && rnd.nextInt(16) == 0) { V away = s.at.minus(near.at).unit(); V side = new V(-away.z(), (rnd.nextDouble() - 0.4) * 1.6, away.x()).mul(rnd.nextBoolean() ? 1 : -1); way = s.at.plus(away.mul(6)).plus(side.mul(9)); dart = 44; } if (dart > 32) speed *= 1.35; else if (dart > 0) speed *= 0.72;
        if (way.to(s.at) < 2 || s.age % 140 == 0) way = centre.plus(new V((rnd.nextDouble() * 2 - 1) * 24, 4 + rnd.nextDouble() * 24, (rnd.nextDouble() * 2 - 1) * 42)); way = new V(clamp(way.x(), centre.x() - 26, centre.x() + 26), clamp(way.y(), FLOOR + 3, CEILING - 4), clamp(way.z(), centre.z() - 45, centre.z() + 45));
        s.v = s.v.mul(0.82).plus(way.minus(s.at).unit().mul(speed * 0.18)); s.at = s.at.plus(s.v);
        for (Flyer f : flyers) if (f.seeker() && f.daze == 0) { double x = f.at.plus(new V(0, 0.8, 0)).to(s.at); boolean can = f.human || time - SNITCH_AT > ready[f.team]; if (x < 2 && can) { if (f.snitch == 0) ev.snitchNear(f); f.snitch += f.human ? 1 : 0.8; } if (f.snitch >= CATCH_TICKS) { score[f.team] += SNITCH; ev.caught(f); end(score[0] == score[1] ? f.team : score[0] > score[1] ? 0 : 1); /* the points decide, as in the books */ return; } }
    }

    /** A grab with the hand: worth a quarter of the way when the Snitch is in reach. */
    public boolean snatch(Flyer f) { if (!out || !f.seeker() || f.daze > 0 || f.strike > 0 || winner != -2) return false; f.strike = 14; if (f.at.plus(new V(0, 0.8, 0)).to(snitch.at) > 2.4) return false; if (f.snitch == 0) ev.snitchNear(f); f.snitch += 6; return true; }
    /** Two of one team change places. */
    public boolean swap(Flyer f, Role want) { if (f.role == want) return true; for (Flyer o : flyers) if (o != f && o.team == f.team && o.role == want && !o.human) { o.role = f.role; f.role = want; o.snitch = f.snitch = Math.max(o.snitch, f.snitch); return true; } return false; }

    // ---- bots
    private double strength(Flyer f) { int ahead = score[f.team] - score[1 - f.team]; double base = f.team == 1 ? level : 0.55; return clamp(base - clamp((ahead - 10) / 60.0, -0.4, 0.6), 0, 1); }
    private void think(Flyer f) {
        if (f.daze > 0) { fly(f, null, false); return; } V t; boolean rush = false; int away = 1 - f.team; double in = f.team == 0 ? 1 : -1;   // in: the way this team attacks along z
        switch (f.role) {
            case SEEKER -> { if (out && time - SNITCH_AT > ready[f.team]) { t = snitch.at.plus(snitch.v.mul(4)).plus(new V(0, -0.8, 0)); rush = f.at.to(snitch.at) > 5; } else { if (f.think-- <= 0 || f.goal.to(f.at) < 3) { f.think = 160; f.goal = centre.plus(new V((rnd.nextDouble() * 2 - 1) * 22, 12 + rnd.nextDouble() * 16, (rnd.nextDouble() * 2 - 1) * 38)); } t = f.goal; } }
            case KEEPER -> {
                if (holder == f) { if (f.held > 14) pass(f); t = rings[f.team][1].plus(new V(0, 0, in * 5)); break; } V ring = rings[f.team][1]; double best = 1e9; for (V r : rings[f.team]) { double x = Math.abs(quaffle.at.x() - r.x()); if (x < best) { best = x; ring = r; } }
                t = ring.plus(new V(clamp(quaffle.at.x() - ring.x(), -3, 3) * 0.4, -0.4, in * 3)); if (holder == null && quaffle.v.z() * in < -0.3) { double k = (ring.z() + in * 1.5 - quaffle.at.z()) / quaffle.v.z(); if (k > 0 && k < 26) { t = new V(quaffle.at.x() + quaffle.v.x() * k, quaffle.at.y() + quaffle.v.y() * k - 0.5 * GRAVITY * k * k - 0.6, ring.z() + in * 1.5); rush = true; } } else if (holder == null && last != null && quaffle.at.to(f.at) < 9 && quaffle.v.len() < 0.4) t = quaffle.at;
            }
            case BEATER -> { Ball b = bludgers[0]; double best = 1e9; for (Ball x : bludgers) { double q = x.at.to(f.at) - (x.target != null && x.target.team == f.team ? 18 : 0) + (x.by != null && x.by.team == f.team ? 40 : 0); if (q < best) { best = q; b = x; } } t = b.at.plus(b.v.mul(3)); rush = b.at.to(f.at) > 8; if (b.at.to(f.at) < 2.8 && f.strike == 0 && rnd.nextInt(4) == 0) { Flyer foe = holder != null && holder.team != f.team ? holder : null; if (foe == null) for (Flyer e : flyers) if (e.team != f.team && (foe == null || e.at.to(f.at) < foe.at.to(f.at))) foe = e; if (foe != null) strike(f, foe.at.minus(f.at)); } }
            default -> {
                if (holder == f) { t = shooting(f, away, in); break; }
                Flyer mate = null; for (Flyer o : flyers) if (o != f && o.team == f.team && o.role == Role.CHASER) mate = o;
                if (holder == null) { boolean mine = receiver == f || receiver == null && (mate == null || mate.daze > 0 || f.at.to(quaffle.at) <= mate.at.to(quaffle.at) || mate.human && f.at.to(quaffle.at) < 25); t = mine ? quaffle.at.plus(quaffle.v.mul(Math.min(12, f.at.to(quaffle.at) / Math.max(0.3, f.max)))) : quaffle.at.plus(new V(f.slot == 3 ? -9 : 9, 2, in * 9)); rush = mine; }
                else if (holder.team == f.team) { t = holder.at.plus(new V(holder.at.x() > centre.x() ? -11 : 11, 1.5, in * 9)); rush = f.at.to(t) > 12; }
                else { boolean mine = mate == null || mate.daze > 0 || f.at.to(holder.at) <= mate.at.to(holder.at); t = mine ? holder.at.plus(holder.speed().mul(6)) : rings[f.team][1].plus(holder.at).mul(0.5); rush = mine; }
            }
        }
        fly(f, t, rush);
    }
    private V shooting(Flyer f, int away, double in) {
        V ring = rings[away][Math.floorMod(f.slot + time / 90, rings[away].length)]; double d = f.at.to(ring); boolean pressed = false; for (Flyer e : flyers) if (e.team != f.team && e.role != Role.KEEPER && e.at.to(f.at) < 3.2) pressed = true;
        if (d < 15 && f.held > 12 && Math.abs(ring.x() - f.at.x()) < 14) { double s = strength(f), v = 1.1 + 0.2 * rnd.nextDouble(), err = 0.09 + 0.17 * (1 - s); V dir = lead(f.at, ring, V.ZERO, v).plus(new V(rnd.nextGaussian(), rnd.nextGaussian(), 0).mul(err)).unit(); release(f, dir.mul(v)); ev.shot(f); return ring; }
        if (pressed && f.held > 10 && f.safe == 0 && rnd.nextInt(12) == 0) { Flyer m = mate(f); if (m != null && m.role == Role.CHASER) { pass(f); return m.at; } } return ring.plus(new V(0, 1, -in * 9));
    }
    private void hover(Flyer f, V at) { f.was = f.at; f.at = f.at.plus(at.minus(f.at).mul(0.1)); f.look = new V(0, 0, f.team == 0 ? 1 : -1); f.fly.vx = f.fly.vy = f.fly.vz = 0; }
    /** Steers with the same inputs a player has, plus a little push when close: a bot has no fine hand. */
    private void fly(Flyer f, V t, boolean rush) {
        f.was = f.at; Flight.State s = f.fly; if (t == null) { Flight.step(s, new Flight.In(false, true, false, false, s.yaw + 40, 20, 8), Flight.Handling.PLAIN, f.max, f.acc); move(f, V.ZERO); return; }
        V d = t.minus(f.at); double flat = Math.hypot(d.x(), d.z()), len = d.len(); float yaw = flat < 0.3 ? s.yaw : (float) Math.toDegrees(Math.atan2(-d.x(), d.z())), pitch = (float) -Math.toDegrees(Math.atan2(d.y(), Math.max(0.01, flat))); boolean facing = Math.abs(Flight.wrap(yaw - s.yaw)) < 70;
        double cap = f.max * (0.86 + 0.14 * strength(f)); Flight.step(s, new Flight.In(len > 2.5 && (facing || len > 9), len < 2.5 && s.speed > 0.2 || !facing && len < 9, false, rush && facing && s.stamina > 0.4, yaw, pitch, 8), Flight.Handling.PLAIN, cap, f.acc);
        move(f, len < 5 ? d.mul(Math.min(1, 0.16 / Math.max(0.16, len))).mul(f.role == Role.KEEPER ? 1.35 : 1) : V.ZERO);
    }
    private void move(Flyer f, V push) {
        V n = f.at.plus(new V(f.fly.vx, f.fly.vy, f.fly.vz)).plus(push); for (Flyer o : flyers) if (o != f) { double d = o.at.to(n); if (d < 1.3 && d > 1e-3) n = n.plus(n.minus(o.at).mul(0.08 / d)); }
        f.at = new V(clamp(n.x(), centre.x() - HALF_X, centre.x() + HALF_X), clamp(n.y(), FLOOR, CEILING), clamp(n.z(), centre.z() - HALF_Z, centre.z() + HALF_Z)); double y = Math.toRadians(f.fly.yaw), p = Math.toRadians(f.fly.pitch); f.look = new V(-Math.sin(y) * Math.cos(p), -Math.sin(p), Math.cos(y) * Math.cos(p));
    }
    public boolean inside(V p, double more) { return Math.abs(p.x() - centre.x()) <= HALF_X + more && Math.abs(p.z() - centre.z()) <= HALF_Z + more && p.y() >= FLOOR - more && p.y() <= CEILING + more; }
    static double clamp(double v, double lo, double hi) { return v < lo ? lo : Math.min(v, hi); }
    /** Distance of a point from the way something moved in this tick, so that nothing fast slips through. */
    static double segment(V a, V b, V p) { V d = b.minus(a); double l = d.dot(d), k = l < 1e-9 ? 0 : clamp(p.minus(a).dot(d) / l, 0, 1); return a.plus(d.mul(k)).to(p); }
}
