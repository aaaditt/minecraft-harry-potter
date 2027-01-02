package dev.saga.mastery;

import dev.saga.core.api.*;
import dev.saga.mastery.lesson.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;

import java.util.*;

/** One running lesson or exam with one or two players. More friends have their own next to it; when the room has no half left, as a copy in the same place that only its pupils see. */
final class Session {
    static final int IDLE = 20 * 180;
    final Def def; final Subject subject; final ServerArena arena; final Machine machine; final List<ServerPupil> pupils = new ArrayList<>(); final V floor; final int lane; final boolean copy; final Component teacher; private final Component title; private final Map<ServerPlayer, Net.Strip> strips = new HashMap<>(); /** Somebody who was asked by a friend and came too late to be his partner: the next one joins him. */ boolean waits; private boolean closed;

    Session(Def def, ServerPlayer first, V room, V forward, int lane, boolean copy, int tries) {
        this.def = def; this.lane = lane; this.copy = copy; subject = Subject.byId(def.subject); teacher = Teachers.name(first, subject); V shift = lane == 0 ? V.ZERO : forward.right().mul(5); floor = room.add(shift);
        arena = new ServerArena(first.level(), subject, floor, shift); arena.audience = this::seen; arena.rival = Teachers.id(first, subject == Subject.DUELLING ? Subject.DEFENCE : subject); title = Component.translatable(def.exam ? "mastery.hogwarts_saga.bar.exam" : "mastery.hogwarts_saga.bar.lesson", subject.title(), def.number);
        ServerPupil p = new ServerPupil(first, this); pupils.add(p); seat(p, forward);
        machine = new Machine(def, arena, new ArrayList<>(List.of(p)), floor, forward, subject.color, tries); machine.lane = lane; machine.events = (q, what) -> Notes.bout(((ServerPupil) q).player, what);
    }
    private void strip() {
        Net.Strip s = new Net.Strip(subject.ordinal(), title, machine.round(), def.rounds.size(), (int) Math.round(machine.progress() * 100), machine.livesLeft(), def.lives);
        for (ServerPupil q : pupils) if (!s.equals(strips.put(q.player, s))) Net.strip(q.player, s);
    }
    private void unstrip(ServerPlayer p) { if (strips.remove(p) != null) Net.strip(p, Net.Strip.NONE); }
    private void seat(ServerPupil p, V forward) { if (p.pos().flatDist(floor) > 6 || Math.abs(p.pos().y() - floor.y()) > 4) p.warp(floor.add(forward.right().mul(pupils.size() - 1)), forward.yaw()); }
    ServerPupil pupil(ServerPlayer p) { for (ServerPupil q : pupils) if (q.player == p) return q; return null; }
    /** Onlookers see the lessons that have the room; a pupil only his own and the one in the other half. */
    private boolean seen(ServerPlayer p) { Session s = Sessions.of(p); return s == this || !copy && (s == null || !s.copy && s.lane != lane || s.floor.dist(floor) > 12); }
    void join(ServerPlayer p, V forward) { ServerPupil q = new ServerPupil(p, this); pupils.add(q); seat(q, forward); machine.join(q); }

    /** False when it is over. */
    boolean tick() {
        for (ServerPupil q : List.copyOf(pupils)) {
            ServerPlayer p = q.player; String why = null;
            if (p.hasDisconnected() || p.isRemoved() || p.isSpectator() || p.level() != arena.level) why = ""; else if (q.pos().flatDist(floor) > def.radius + 6) why = "left";
            else if (q.pos().dist(q.lastPos) > 0.05 || V.angle(q.look(), q.lastLook) > 0.5) { q.idle = 0; q.lastPos = q.pos(); q.lastLook = q.look(); } else if (++q.idle > IDLE) why = "idle";
            if (why != null && !leave(q, why)) return false;
        }
        machine.tick(); arena.tick();
        if (arena.level.getGameTime() % 4 == 0) strip();
        if (!machine.over()) return true;
        finish(); return false;
    }
    private void finish() {
        List<ServerPlayer> all = pupils.stream().map(q -> q.player).toList(); Set<ServerPlayer> took = new HashSet<>(); for (ServerPupil q : pupils) if (machine.played(q)) took.add(q.player); boolean won = machine.phase() == Machine.Phase.PASSED; int grade = machine.grade(); close(); Sessions.forget(this);
        for (ServerPlayer p : all) {
            if (!took.contains(p)) { if (won) Dialogue.card(List.of(p), subject.title(), Component.translatable("mastery.hogwarts_saga.helped")); continue; }
            if (won) { if (def.exam) { Data.of(p).get(subject).tries[def.number] = 0; Data.save(p); } SkillsImpl.I.passed(p, def, grade); if (def.question) Teachers.askMemory(p); }
            else if (def.exam) { Data.of(p).get(subject).tries[def.number]++; Data.save(p); if (p == all.get(0)) Dialogue.ask(p, Component.translatable("mastery.hogwarts_saga.again"), 20, a -> { if (a == 1 && Sessions.of(p) == null && !p.hasDisconnected()) Skills.startExam(p, subject, def.number); }); }
        }
    }
    /** why: "" = say nothing. Returns false if nobody is left; the session is closed then. */
    boolean leave(ServerPupil q, String why) {
        pupils.remove(q); unstrip(q.player); q.end(); if (!why.isEmpty()) Dialogue.toast(q.player, subject.title(), Component.translatable("mastery.hogwarts_saga.end." + why), SkillsImpl.icon(subject)); Objectives.track(q.player, null);
        if (machine.leave(q)) return true; close(); Sessions.forget(this); return false;
    }
    void close() { if (closed) return; closed = true; machine.stop(); arena.close(); for (ServerPupil q : pupils) { q.end(); Objectives.track(q.player, null); } List.copyOf(strips.keySet()).forEach(this::unstrip); }
}
