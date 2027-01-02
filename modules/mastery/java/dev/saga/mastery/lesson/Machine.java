package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Runs one lesson or exam: greeting, rounds, real casts, end. Lessons repeat a failed round; exams end. No Minecraft classes in here. */
public final class Machine {
    public enum Phase { INTRO, PLAY, BREAK, CAST, PASSED, FAILED }
    static final int INTRO = 140, BREAK = 30, CAST_HELP = 300, CAST_SKIP = 1200;
    public final Def def; final Arena arena; public final List<Pupil> pupils = new ArrayList<>(); final V floor, forward; final int color;
    private final int tries; /** 0 or 1: which half of a shared room this session uses. */ public int lane;
    private Phase phase = Phase.INTRO; private int t, round, fails, mistakes, roundMistakes, cast; private Game game; private Prop target; private V from, to; private int moved = -1; private final List<Prop> mates = new ArrayList<>(); private int calm;
    private final Set<Pupil> done = new HashSet<>(); private final List<Pupil> waiting = new ArrayList<>(); private final Set<Pupil> played = new HashSet<>();

    /** tries: failed attempts at this exam before now; they widen the windows, silently. */
    public Machine(Def def, Arena arena, List<Pupil> pupils, V floor, V forward, int color, int tries) {
        this.def = def; this.arena = arena; this.pupils.addAll(pupils); this.floor = floor; this.forward = forward; this.color = color; this.tries = tries;
        for (Pupil p : pupils) p.say(def.id + ".intro"); classmates();
    }
    // ---- two others in the room: one shows how the spell is done, both take part
    private static final Set<String> COMPANY = Set.of("charms", "potions", "transfiguration", "defence");
    private void classmates() {
        if (def.exam || !COMPANY.contains(def.subject)) return; V eye = floor.add(0, 1.5, 0);
        for (int q = -1; q <= 1; q += 2) for (double d = 4.6; d >= 3; d -= .8) { V at = arena.ground(floor.add(forward.right().mul(q * d)).add(forward.mul(.8))); if (Math.abs(at.y() - floor.y()) > .6 || !arena.sees(eye, at.add(0, 1.5, 0)) || !arena.sees(eye, at.add(0, .5, 0))) continue; Prop p = arena.spawn("actor:student" + (q + 1) / 2, at); p.yaw(floor.add(forward.mul(6)).sub(at).flat().norm().yaw()); mates.add(p); break; }
    }
    private void mates(int pose, int ticks) { for (Prop p : mates) p.state(pose); calm = ticks; }
    /** While the teacher speaks, one of them casts the spell of the day at the thing that stands ready. Any click begins the lesson. */
    private void demonstrate() {
        if (mates.isEmpty() || def.casts.isEmpty()) return; Def.Round c = def.casts.get(def.casts.size() - 1); Prop who = mates.get(0);
        if (t == 30) put(c); else if (t == 62) { who.state(21); calm = 46; } else if (t == 74 && target != null) { arena.beam(who.pos().add(0, 1.9, 0), target.pos().add(0, .5, 0), color, 8); arena.sound("mastery.note", target.pos(), .8, 1.2); hit(c); } else if (t == 112) mates(4, 24);
    }
    private void put(Def.Round c) { V at = floor.add(forward.mul(c.d("at", 6))).add(0, lane == 0 ? c.d("up", 0) : 0, 0); target = arena.spawn("target:" + c.s("model", "cushion"), at); target.yaw(forward.yaw() + 180); target.color(color); moved = -1; }        // "up" is for furniture in the middle of the room
    private void hit(Def.Round c) { from = target.pos(); to = c.b("lift") ? from.add(0, 1.4, 0) : c.b("push") ? from.add(forward.mul(3)) : from; moved = 0; target.state(1); arena.burst("sparkle", from.add(0, 0.6, 0), color, 1); }
    private void glide() { if (moved < 0 || target == null || moved >= LIFT) return; double k = ++moved / (double) LIFT; k = k * k * (3 - 2 * k); target.pos(from.lerp(to, k)); }
    private static final int LIFT = 20;
    public Phase phase() { return phase; }
    public boolean over() { return phase == Phase.PASSED || phase == Phase.FAILED; }
    public int round() { return Math.min(round, def.rounds.size() - 1); }
    public int mistakes() { return mistakes; }
    /** 0 Acceptable, 1 Exceeds Expectations, 2 Outstanding. */
    public int grade() { return mistakes <= 1 ? 2 : mistakes <= 4 ? 1 : 0; }
    public int livesLeft() { return def.lives == 0 ? -1 : Math.max(0, def.lives - mistakes); }
    double ease() { int n = def.exam ? tries : fails; return n >= 4 ? 1.5 : n >= 2 ? 1.25 : 1; }
    Game game() { return game; }
    public double progress() {
        if (phase != Phase.PLAY) return phase == Phase.INTRO ? 1 : 0;
        double limit = limit(); if (limit > 0) return Math.clamp(1 - game.t / (limit * 20), 0, 1);
        double own = game.progress(); return own >= 0 ? Math.clamp(own, 0, 1) : (round + 1.0) / def.rounds.size();
    }
    private double limit() { double own = game instanceof Timed x ? x.seconds() : def.rounds.get(round).d("time", 0); return own * ease(); }
    /** Games whose time depends on the map. */
    interface Timed { double seconds(); }

    /** A friend steps in; takes part from the next round (at once during the greeting). */
    public void join(Pupil p) { if (phase == Phase.INTRO) pupils.add(p); else waiting.add(p); p.say(def.id + ".intro"); }
    /** True if somebody is still there. */
    public boolean leave(Pupil p) {
        waiting.remove(p); boolean was = pupils.remove(p); done.remove(p);
        if (pupils.isEmpty()) { if (waiting.isEmpty()) return false; pupils.addAll(waiting); waiting.clear(); }
        // Roles and targets belong to people, so the round starts again for the one who stays; that is not a failure.
        if (was && phase == Phase.PLAY) open(false);
        return true;
    }
    public void tick() {
        t++; if (calm > 0 && --calm == 0) for (Prop p : mates) p.state(0); glide();
        switch (phase) {
            case INTRO -> { demonstrate(); if (t >= INTRO) open(true); }
            case BREAK -> { if (t >= BREAK) { pupils.addAll(waiting); waiting.clear(); open(true); } }
            case PLAY -> {
                game.step();
                if (phase == Phase.PLAY && limit() > 0 && game.t > limit() * 20) failRound("fail.time");
            }
            case CAST -> tickCast();
            default -> {}
        }
    }
    /** False for somebody who only came in for the end. */
    public boolean played(Pupil p) { return played.contains(p); }
    private void open(boolean hint) {
        played.addAll(pupils);
        close(); phase = Phase.PLAY; t = 0; roundMistakes = 0;
        Def.Round r = def.rounds.get(round);
        if (hint) for (Pupil p : pupils) p.say(def.id + ".r" + (round + 1));
        game = Games.create(r.s("game", "")); game.start(this, r);
    }
    private void close() { if (game != null) game.clear(); game = null; if (target != null) { target.remove(); target = null; } }

    void mistake(String why) {
        mistakes++; roundMistakes++;
        for (Pupil p : pupils) p.say(why); if (calm == 0) mates(6, 24);
        if (def.lives > 0 && mistakes > def.lives) failRound("fail.lives");
        else if (!def.exam && roundMistakes >= def.rounds.get(round).i("limit", 6)) failRound("fail.again");
    }
    /** Extra mistakes that only count for the grade. */
    void grade(int extra) { mistakes += extra; }
    void passRound() {
        if (phase != Phase.PLAY) return;
        for (Pupil p : pupils) arena.burst("sparkle", p.pos().add(0, 1.2, 0), color, 1.2);
        arena.sound("mastery.round", pupils.get(0).pos(), 0.8, 1);
        mates(4, 44); close(); t = 0; round++;
        if (round < def.rounds.size()) { phase = Phase.BREAK; fails = 0; }
        else if (!def.casts.isEmpty()) openCast(0);
        else phase = Phase.PASSED;
    }
    void failRound(String why) {
        if (phase != Phase.PLAY) return;
        for (Pupil p : pupils) p.say(why);
        close(); t = BREAK - 20; fails++;
        phase = def.exam ? Phase.FAILED : Phase.BREAK;
    }

    // ---- real casts at the end of a lesson that teaches a spell
    private void openCast(int i) {
        close(); cast = i; t = 0; done.clear(); phase = Phase.CAST;
        Def.Round c = def.casts.get(i); put(c);
        for (Pupil p : pupils) { p.learn(c.s("spell", "")); p.say("cast." + c.s("spell", "")); }
    }
    private int hold;
    private void tickCast() {
        if (t == CAST_HELP) for (Pupil p : pupils) if (!done.contains(p)) p.say("cast.help");
        if (moved >= 0 && moved < LIFT) return; if (moved == LIFT && hold-- > 0) return;      // let everybody see what the spell did
        if (t >= CAST_SKIP || done.size() >= pupils.size() || !done.isEmpty() && t > CAST_HELP + 200) {
            if (cast + 1 < def.casts.size()) openCast(cast + 1); else { close(); phase = Phase.PASSED; }
        }
    }
    private void castDone(Pupil p) {
        if (!done.add(p)) return;
        Def.Round c = def.casts.get(cast); if (moved < 0) hit(c); else arena.burst("sparkle", target.pos().add(0, 0.6, 0), color, 1); hold = 16; mates(4, 36); arena.sound("mastery.round", target.pos(), 0.8, 1.2); t = Math.max(t, 1); 
    }
    /** The player cast a real spell. */
    public void cast(Pupil p, String spell) {
        if (phase == Phase.CAST && spell.equals(def.casts.get(cast).s("spell", ""))) castDone(p);
        else if (phase == Phase.PLAY && game != null) game.happened(p, "cast." + spell);
    }
    public boolean wants(Pupil p, String spell) { return phase == Phase.CAST ? spell.equals(def.casts.get(cast).s("spell", "")) : phase == Phase.PLAY && game != null && pupils.contains(p) && game.wants(p, spell); }
    public void happened(Pupil p, String what) { if (phase == Phase.PLAY && game != null) game.happened(p, what); }
    /** True: the wand does nothing else. False: the real spell goes ahead. */
    public boolean input(Pupil p, Input in, boolean sneak) {
        switch (phase) {
            case INTRO -> { if (t > 20) t = INTRO; return true; }
            case CAST -> {
                if (in == Input.SPELL) return false;
                if (in == Input.BOLT && t > CAST_HELP && V.angle(p.look(), target.pos().add(0, 0.5, 0).sub(p.eye())) < 20) castDone(p);
                return true;
            }
            case PLAY -> { if (!pupils.contains(p)) return true; boolean used = game.input(p, in, sneak); return used || !(in == Input.SPELL && game instanceof RealSpells); }
            default -> { return true; }
        }
    }
    /** Facts for Field Notes: bout.won.<rival>[.clean][.disarm], bout.lost.<rival>, beam. */
    public java.util.function.BiConsumer<Pupil, String> events = (p, e) -> {};
    void event(Pupil p, String what) { events.accept(p, what); }
    /** Rounds in which real spells work. */
    interface RealSpells {}
    public void stop() { close(); for (Prop p : mates) p.remove(); mates.clear(); }
}
