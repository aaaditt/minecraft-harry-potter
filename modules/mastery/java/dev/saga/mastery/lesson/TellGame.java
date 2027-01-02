package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/**
 * Defence: a shade takes a pose, you give the answer. Pale ring and creak: step aside. Blue glow and hum: ward. Gold chest and bell: bolt.
 * tell = from the wardrobe, patrol = along a corridor, guard = round a lantern, motes = tells go on while you hold on to a warm light.
 */
final class TellGame extends Game implements Machine.Timed {
    static final int STEP = 1, WARD = 2, BOLT = 3, LIE = 10;
    static final int[] COLOR = {0, 0xFFE8E4D8, 0xFF6FA8FF, 0xFFFFC94A}; static final String[] SOUND = {"", "mastery.tell_step", "mastery.tell_ward", "mastery.tell_open"};
    static final class Shade { Prop real, blind, mark; V at; int kind, from, until; boolean lie, over; Pupil owner; V line, stood; }
    /** Before a tell it rattles, then the doors fly open; they slam when nobody is out any more. */ private Prop wardrobe; final String mode; final List<Shade> shades = new ArrayList<>(); int asked, doneTells, next = 30; List<V> path; int station = 1; double seconds; V centre;
    final Map<Pupil, Integer> warm = new HashMap<>(); final List<V> motes = new ArrayList<>(); final List<Prop> moteProps = new ArrayList<>(); int filled, bright;
    TellGame(String mode) { this.mode = mode; }

    void begin() {
        centre = at(0, 0, 0); seconds = r.d("time", 0);
        if (mode.equals("patrol")) { path = a.path(r.s("path", "")); seconds = Math.max(seconds, wayTime(pupils.get(0).pos(), path, 2.4) + path.size() * 6); }
        if (mode.equals("guard")) { prop("item:lantern", centre.add(0, 0.2, 0)).scale(1.8); }
        if (mode.equals("tell") || mode.equals("motes")) { V w = at(0, 0, 7); wardrobe = prop("item:wardrobe", w); wardrobe.scale(1.5); wardrobe.yaw(f.yaw() + 180); }
        if (mode.equals("motes")) for (int i = 0; i < 3; i++) { motes.add(at((i - 1) * 3, 3, 5)); Prop p = prop("orb", motes.get(i), 0xFFFFD890); p.scale(0.4); moteProps.add(p); }
    }
    public double seconds() { return seconds; }
    private int window() { return (int) Math.round((r.i("window", 28) + 4) * ease()); }

    private void ask(V at, Pupil owner, boolean lie) {
        Shade s = new Shade(); s.at = at; s.owner = owner; s.kind = 1 + rnd(3); s.from = t; s.until = t + (lie ? 22 : window()); s.lie = lie;
        s.line = owner.pos().sub(at).flat().norm(); s.stood = owner.pos(); double yaw = s.line.yaw();
        String look = r.s("look", "shade"); s.real = prop("actor:" + look, at, color()); s.real.yaw(yaw); s.real.state(s.kind + (lie ? LIE : 0));
        // Two players, wardrobe game: you see your friend's tell, not your own.
        if (two() && mode.equals("tell") && !r.b("open")) { Pupil friend = other(owner); s.real.only(friend); s.blind = prop("actor:" + look, at, color()); s.blind.only(owner); s.blind.yaw(yaw); owner.say("tell.ask"); friend.say("tell.call"); }
        if (s.kind == STEP && !lie) { s.mark = prop("mark", a.ground(owner.pos()).add(0, 0.05, 0), COLOR[STEP]); s.mark.scale(1.3); }
        a.sound(SOUND[s.kind], at.add(0, 1.5, 0), 1, lie ? 1.4 : 1); if (!lie) asked++;
        if (m.round() == 0 && !m.def.exam && !lie && asked <= 3) owner.say("tell.hint" + s.kind);
        shades.add(s);
    }
    void tick() {
        for (int i = shades.size() - 1; i >= 0; i--) {
            Shade s = shades.get(i);
            if (!s.over && !pupils.contains(s.owner)) end(s, 0);
            if (!s.over && s.lie && t >= s.until) end(s, 0);
            if (!s.over && !s.lie && s.kind == STEP && aside(s) >= 1.6) { doneTells++; end(s, 1); }
            if (!s.over && t >= s.until) { doneTells++; end(s, 2); miss(s.owner.pos().add(0, 1, 0), "tell" + s.kind); if (m.game() != this) return; }
            if (s.over && t > s.until) { drop(s.real); drop(s.blind); shades.remove(i); }
        }
        if (mode.equals("patrol")) { patrol(); return; }
        if (wardrobe != null) { int was = wardrobe.state(), now = !shades.isEmpty() ? 2 : was == 2 ? 3 : next - t <= 14 && next > t ? 1 : was; if (was != now) { wardrobe.state(now); if (now != 2) a.sound("mastery.knock", wardrobe.pos().add(0, 1.5, 0), now == 3 ? 1 : 0.5, now == 3 ? 0.7 : 1.3); } }
        if (mode.equals("motes")) { warmth(); if (m.game() != this) return; }
        int n = r.i("tells", 6), at = r.i("overlap", 1);
        if (!mode.equals("motes") && doneTells >= n && shades.isEmpty()) { pass(); return; }
        long open = shades.stream().filter(s -> !s.over).count();
        if (t >= next && open < at && (mode.equals("motes") || asked < n)) {
            next = t + r.i("gap", 16); Pupil p = owner(asked);
            if (mode.equals("guard")) ask(round(), p, false);
            else {
                boolean lie = r.i("lies", 0) > 0 && rnd(100) < r.i("lies", 0); double sideways = (asked % 2 == 0 ? -1 : 1) * (two() || at > 1 || lie ? 2.2 : 0);
                if (lie) ask(at(-sideways, 0, 6), p, true);
                ask(at(sideways, 0, 6), p, false); if (lie) { Shade s = shades.get(shades.size() - 1); s.until += 6; }
            }
        }
    }
    double aside(Shade s) { V d = s.owner.pos().sub(s.stood).flat(); return Math.abs(d.dot(s.line.right())); }
    private void end(Shade s, int how) {
        s.over = true; s.until = t + 8; boolean shade = r.s("look", "shade").equals("shade"); int pose = how == 1 ? shade ? 8 : 5 : how == 2 ? 4 : shade ? 8 : 0; s.real.state(pose); if (s.blind != null) s.blind.state(pose); drop(s.mark); s.mark = null;
        if (how == 1) good(s.at.add(0, 1.2, 0), COLOR[s.kind]);
    }
    /** A spot can be seen, and a figure fits there. */
    private boolean open(V from, V at) { return a.sees(from.add(0, 1.6, 0), at.add(0, 1.4, 0)) && a.sees(from.add(0, 1.6, 0), at.add(0, 0.6, 0)); }
    /** Somewhere on the ring round the lantern, not inside or behind a tree. */
    private V round() { V v = centre; for (int i = 0; i < 12; i++) { double k = a.rng().nextDouble() * Math.PI * 2, d = 7 - i / 3; v = a.ground(centre.add(Math.sin(k) * d, 0, Math.cos(k) * d)); if (open(centre, v)) break; } return v; }
    private void patrol() {
        if (station >= path.size()) { if (shades.isEmpty()) pass(); return; }
        V to = path.get(station); if (t % 24 == 0) a.burst("sparkle", to.add(0, 1, 0), color(), 0.5);
        if (!shades.isEmpty()) return;
        for (Pupil p : pupils) if (p.pos().dist(to) < 3.5) {
            if (station == path.size() - 1) { station++; good(to, color()); return; }
            V ahead = path.get(station + 1).sub(to).flat().norm(); station++; V at = to; for (double d = 5; d >= 2; d -= .5) { V q = a.ground(to.add(ahead.mul(d))); if (open(to, q) && open(p.pos(), q)) { at = q; break; } }
            ask(at == to ? a.ground(to.add(ahead.mul(2))) : at, p, false); return;
        }
    }
    private void warmth() {
        if (t % 90 == 1) { bright = rnd(3); for (int i = 0; i < 3; i++) { moteProps.get(i).state(i == bright ? 1 : 0); moteProps.get(i).scale(i == bright ? 0.7 : 0.35); } }
        for (int i = 0; i < 3; i++) { double k = t * 0.02 + i * 2.1; motes.set(i, at((i - 1) * 3 + Math.sin(k) * 1.1, 3 + Math.sin(k * 1.7) * 0.7, 5)); moteProps.get(i).pos(motes.get(i)); }
        for (Pupil p : pupils) if (aim(p, motes.get(bright), 7 * ease())) {
            int w = warm.merge(p, 1, Integer::sum); if (w % 10 == 0) a.sound("mastery.note", p.pos(), 0.5, 0.7 + w * 0.01);
            if (w >= 60) { warm.put(p, 0); filled++; good(motes.get(bright), 0xFFFFD890); a.beam(motes.get(bright), p.pos().add(0, 1.2, 0), 0xFFFFD890, 15); if (filled >= r.i("motes", 1) * pupils.size()) { pass(); return; } }
        }
    }
    boolean input(Pupil p, Input in, boolean sneak) {
        if (in == Input.SPELL) return true;
        Shade mine = null; for (Shade s : shades) if (!s.over && s.owner == p && (mine == null || !s.lie)) { if (mode.equals("guard") && in == Input.BOLT && !aim(p, s.at.add(0, 1.2, 0), 35)) continue; mine = s; }
        if (mine == null) return true;
        a.beam(p.eye().add(0, -0.3, 0), mine.at.add(0, 1.2, 0), in == Input.BOLT ? color() : COLOR[WARD], 5);
        if (mine.lie) { end(mine, 0); miss(mine.at.add(0, 1.2, 0), "lie"); }
        else if (in == Input.BOLT && mine.kind == BOLT || in == Input.WARD && mine.kind == WARD) { doneTells++; end(mine, 1); }
        else { doneTells++; end(mine, 2); miss(mine.at.add(0, 1.2, 0), "tell" + mine.kind); }
        return true;
    }
    double progress() { return mode.equals("motes") ? filled / (double) (r.i("motes", 1) * pupils.size()) : mode.equals("patrol") ? station / (double) path.size() : doneTells / (double) r.i("tells", 6); }
}
