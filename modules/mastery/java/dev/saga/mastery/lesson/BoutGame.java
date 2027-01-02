package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/**
 * Duelling: touches, not damage. Strike (attack) beats feint, guard (sneak and use) beats strike, feint (use) beats guard.
 * Against a rival with a habit, or friend against friend. A step to the side makes a strike miss.
 */
final class BoutGame extends Game {
    static final int STRIKE = 0, GUARD = 1, FEINT = 2, NONE = -1; /** Same language as Defence: a strike glows blue (ward it), a feint shows a gold chest (hit it); a guard has its own pose. */
    static final int[] POSE = {2, 7, 3}, COLOR = {0xFFFFC94A, 0xFF6FA8FF, 0xFFE0607A};
    final class Side { Pupil p; Prop rival; V at; int move = NONE, plan = NONE, last = NONE, touches, against, step; boolean only = true; V stood; final Deque<int[]> used = new ArrayDeque<>(); final List<Prop> club = new ArrayList<>(); boolean over; }
    final List<Side> sides = new ArrayList<>(); int clock, wind, exchange; boolean versus; String habit;
    static boolean beats(int a, int b) { return a != NONE && b != NONE && (a + 2) % 3 == b; }

    void begin() {
        versus = m.def.versus && two(); habit = r.s("habit", "random"); wind = (int) Math.round((r.i("wind", 30) + 4) * ease()); clock = -30;
        for (int i = 0; i < pupils.size(); i++) {
            Side s = new Side(); s.p = pupils.get(i); double lane = two() ? (i == 0 ? -2.4 : 2.4) : 0; sides.add(s);
            if (versus) { s.at = at(0, 0, i == 0 ? -4 : 4); warp(s.p, s.at, i == 0 ? f.yaw() : f.yaw() + 180); continue; }
            s.at = at(lane, 0, 4.5); warp(s.p, at(lane, 0, -1.5), f.yaw()); s.rival = prop("actor:" + r.s("rival", "dummy"), s.at, color()); s.rival.yaw(f.yaw() + 180);
            if (r.b("club")) for (int k = 0; k < 3; k++) { Prop c = prop("actor:student" + k, at(lane + (k - 1) * 1.6, 0, -4)); c.yaw(f.yaw()); s.club.add(c); }
        }
    }
    private int plan(Side s) {
        exchange++; int n = switch (habit) {
            case "striker" -> new int[]{0, 0, 1, 0, 0, 2}[s.step++ % 6];
            case "guarder" -> new int[]{1, 1, 0, 1, 2}[s.step++ % 5];
            case "feinter" -> new int[]{2, 0, 2, 1}[s.step++ % 4];
            case "sulker" -> s.last == NONE ? rnd(3) : s.last;            // repeats whatever touched somebody last
            case "mirror" -> { int[] c = new int[3]; for (int[] u : s.used) if (t - u[1] < 1200) c[u[0]]++; int b = 0; for (int i = 1; i < 3; i++) if (c[i] > c[b]) b = i; yield c[b] == 0 ? rnd(3) : b; }
            default -> rnd(3);
        };
        return n;
    }
    void tick() {
        clock++; boolean told = !r.b("quiet");
        if (clock == 0) { for (Side s : sides) { s.move = NONE; s.stood = s.p.pos(); if (!versus && !s.over) { s.plan = plan(s); s.rival.state((told ? 0 : 20) + POSE[s.plan]); if (told) { a.sound(new String[]{"mastery.tell_ward", "mastery.tell_guard", "mastery.tell_open"}[s.plan], s.at, 0.8, 1); if (exchange <= 3 && m.round() == 0) s.p.say("bout.hint" + s.plan); } } } if (versus) a.sound("mastery.bell", o, 1, 1); }
        if (clock == wind) { if (versus) duel(); else for (Side s : sides) if (!s.over) { solve(s); if (m.game() != this) return; } }
        if (clock == wind + 8) for (Side s : sides) { if (s.rival != null) s.rival.state(0); for (Prop c : s.club) c.state(0); }
        if (clock >= wind + 14 + (told ? 8 : 0)) { clock = -1; if (sides.stream().allMatch(s -> s.over)) pass(); }
    }
    private void solve(Side s) {
        boolean aside = s.plan == STRIKE && Math.abs(s.p.pos().sub(s.stood).dot(side)) > 1.7; V mid = s.at.lerp(s.p.pos(), 0.5).add(0, 1.3, 0); int to = r.i("to", 3);
        if (beats(s.move, s.plan)) { s.touches++; s.last = s.move; s.rival.state(5); a.burst("sparkle", s.at.add(0, 1.3, 0), COLOR[s.move], 1); a.sound("mastery.touch", s.at, 1, 1.2); s.p.say("bout.touch", s.touches, to); if (s.move != FEINT) s.only = false; }
        else if (s.move == s.plan) { a.burst("clang", mid, 0xFFFFFFFF, 1); a.sound("mastery.clash", mid, 1, 1); }
        else if (s.plan == GUARD && s.move == NONE || aside) { s.rival.state(0); }
        else { s.against++; s.last = s.plan; s.rival.state(4); miss(s.p.pos().add(0, 1.2, 0), "touch" + s.plan); if (m.game() != this) return; if (s.against >= to && !m.def.exam) { m.event(s.p, "bout.lost." + r.s("rival", "dummy")); fail("bout"); return; } }
        if (s.touches >= to) { s.over = true; m.event(s.p, "bout.won." + r.s("rival", "dummy") + (s.against == 0 ? ".clean" : "") + (s.only ? ".disarm" : "")); if (!sides.stream().allMatch(x -> x.over)) s.p.say("bout.wait"); }
    }
    private void duel() {
        if (sides.size() < 2) { pass(); return; }
        Side x = sides.get(0), y = sides.get(1); V mid = x.p.pos().lerp(y.p.pos(), 0.5).add(0, 1.3, 0); Side w = beats(x.move, y.move) || x.move == STRIKE && y.move == NONE || x.move == FEINT && y.move == NONE ? x : beats(y.move, x.move) || (y.move == STRIKE || y.move == FEINT) && x.move == NONE ? y : null;
        if (w == null) { if (x.move != NONE) { a.burst("clang", mid, 0xFFFFFFFF, 1); a.sound("mastery.clash", mid, 1, 1); } return; }
        w.touches++; if (w.move != FEINT) w.only = false; Side l = w == x ? y : x; l.against++; a.burst("sparkle", l.p.pos().add(0, 1.3, 0), COLOR[w.move], 1); a.sound("mastery.touch", l.p.pos(), 1, 1.2); w.p.say("bout.touch", w.touches, r.i("to", 3)); l.p.say("miss.touch" + w.move);
        if (w.touches >= r.i("to", 3)) { m.event(w.p, "bout.won.friend" + (w.against == 0 ? ".clean" : "") + (w.only ? ".disarm" : "")); m.event(l.p, "bout.lost.friend"); w.p.say("bout.won"); l.p.say("bout.lost"); pass(); }
    }
    boolean input(Pupil p, Input in, boolean sneak) {
        if (clock < 0 || clock > wind) return true;
        for (Side s : sides) if (s.p == p && s.move == NONE && !s.over) {
            s.move = in == Input.BOLT ? STRIKE : in == Input.WARD ? GUARD : FEINT; s.used.addLast(new int[]{s.move, t}); if (s.used.size() > 40) s.used.removeFirst();
            a.beam(p.eye().add(0, -0.3, 0), p.eye().add(p.look().mul(1.5)), COLOR[s.move], 5); a.sound("mastery.pick", p.pos(), 0.6, 1 + s.move * 0.2); for (Prop c : s.club) c.state(POSE[s.move]);
        }
        return true;
    }
    void left(Pupil p) { sides.removeIf(s -> s.p == p); }
    double progress() { int b = 0; for (Side s : sides) b = Math.max(b, s.touches); return b / (double) r.i("to", 3); }
}
