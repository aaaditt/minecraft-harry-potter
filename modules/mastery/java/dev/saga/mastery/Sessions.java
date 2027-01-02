package dev.saga.mastery;

import com.magicwizard.duel.DuelService;
import com.magicwizard.magic.MagicManager;
import com.magicwizard.item.ModItems;
import dev.saga.core.api.*;
import dev.saga.mastery.lesson.*;
import dev.saga.mastery.lesson.Arena.Input;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Starts, finds and ends lessons; the only place that hears wands for them. */
final class Sessions {
    private Sessions() {}
    private static final List<Session> ALL = new ArrayList<>(); private static final Map<Entity, Integer> EXPIRE = new HashMap<>();
    static Session of(ServerPlayer p) { for (Session s : ALL) if (s.pupil(p) != null) return s; return null; }
    static boolean in(Subject s) { for (Session x : ALL) if (x.subject == s) return true; return false; }
    static void forget(Session s) { ALL.remove(s); }
    static V v(Vec3 a) { return new V(a.x, a.y, a.z); }
    static Vec3 vec(V a) { return new Vec3(a.x(), a.y(), a.z()); }

    /** Where a lesson happens now, and which way it faces. In the story duelling moves from the Great Hall to the hidden room, and Defence hides with it under the decrees; an explorer finds both where they always were. */
    static V[] room(ServerPlayer p, Def d) {
        Stage st = SagaState.get(p).stage(); String room = d.room, face = d.face; boolean hidden = st.ordinal() >= Stage.C5_ROOM.ordinal() && StoryMode.follows(p);
        if (room.equals("duelling")) room = hidden ? "lesson.duelling.strip2" : "lesson.duelling.strip"; else if (room.equals("lesson.defence.floor") && st.chapter == 5 && hidden) room = "lesson.duelling.strip2";
        List<V> l = ServerArena.place(room, V.ZERO);
        if (room.startsWith("lesson.duelling")) { V a = l.get(0), b = l.get(l.size() - 1); return new V[]{a.lerp(b, 0.5), a.dist(b) < 1 ? new V(0, 0, -1) : square(b.sub(a))}; }
        V o = l.get(0); V to = face.isEmpty() ? null : ServerArena.place(face, o).get(0); if (face.endsWith(".pods")) { List<V> q = ServerArena.place(face, o); to = q.get(q.size() - 1); }
        return new V[]{o, to == null || to.flatDist(o) < 0.5 ? new V(0, 0, -1) : square(to.sub(o))};
    }
    /** The nearest of the four directions: rooms are square. */
    private static V square(V d) { return Math.abs(d.x()) > Math.abs(d.z()) ? new V(Math.signum(d.x()), 0, 0) : new V(0, 0, d.z() == 0 ? -1 : Math.signum(d.z())); }

    private static boolean no(ServerPlayer p, String why) { p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.no." + why)); return false; }
    static boolean start(ServerPlayer p, String id) { return start(p, id, false); }
    private static boolean start(ServerPlayer p, String id, boolean asked) {
        Def d = Lessons.get(id); if (d == null) { Saga.LOG.error("No lesson {}", id); return false; }
        if (of(p) != null) return no(p, "busy"); if (!Saga.inHogwarts(p)) return no(p, "away"); if (Bosses.fightOf(p) != null || BeamStruggle.active(p) || DuelService.isDueling(p)) return no(p, "fight"); if (p.isSpectator() || !p.isAlive()) return false;
        boolean wand = MagicManager.heldWand(p) != null && !MagicManager.heldWand(p).isEmpty(); if (!wand) for (int i = 0; i < 36 && !wand; i++) wand = ModItems.isWand(p.getInventory().getItem(i));
        if (!wand && !d.subject.equals("flying")) return no(p, "wand");
        Subject s = Subject.byId(d.subject); V[] r = room(p, d); boolean[] lane = new boolean[2]; Session friend = null;
        for (Session x : ALL) if (x.floor.dist(r[0]) < 12) { if (x.def == d && x.pupils.size() == 1 && !x.machine.over() && (d.lanes < 2 || x.waits)) friend = x; if (x.copy) continue; lane[x.lane] = true; if (d.lanes < 2 || x.def.lanes < 2) lane[0] = lane[1] = true; }
        if (friend != null) { friend.join(p, r[1]); return true; }
        if (p.isPassenger()) p.stopRiding();
        boolean full = lane[0] && lane[1]; Session n = new Session(d, p, r[0], r[1], lane[0] && !lane[1] ? 1 : 0, full, d.exam ? Data.of(p).get(s).tries[d.number] : 0); ALL.add(n);
        Objectives.track(p, null); if (asked) { n.waits = true; return true; }
        // The first who says yes learns with him, the others find a partner among themselves or have a lesson of their own.
        for (ServerPlayer q : p.level().players()) if (q != p && !q.isSpectator() && of(q) == null && q.distanceTo(p) < 24 && Bosses.fightOf(q) == null)
            Dialogue.ask(q, Component.translatable("mastery.hogwarts_saga.join", p.getDisplayName(), s.title()), 12, a -> { if (a != 1 || q.hasDisconnected() || of(q) != null || !Saga.inHogwarts(q)) return; if (ALL.contains(n) && n.pupils.size() == 1 && !n.machine.over()) n.join(q, r[1]); else start(q, id, true); });
        return true;
    }
    static boolean leave(ServerPlayer p, String why) { Session s = of(p); if (s == null) return false; s.leave(s.pupil(p), why); return true; }

    // ---- events
    static SagaEvents.Answer wand(ServerPlayer p, SagaEvents.WandInput in, String spell, boolean sneak) {
        Session s = of(p); if (s == null) { if (in != SagaEvents.WandInput.WARD) Moment.wand(p); return SagaEvents.Answer.PASS; }
        Input i = switch (in) { case SPELL -> Input.SPELL; case BOLT -> Input.BOLT; case WARD -> Input.WARD; };
        if (s.machine.input(s.pupil(p), i, sneak)) return SagaEvents.Answer.CONSUMED;
        // The things of a class are only pictures: a spell that needs something to work on finds nothing there and would not count, however well it was aimed.
        if (i == Input.SPELL && ready(p, spell) && s.machine.wants(s.pupil(p), spell)) {
            if (spell.equals("wingardium_leviosa")) { Fx.beam(p.level(), "thread", p.getEyePosition().add(p.getLookAngle().scale(0.8)).add(0, -0.3, 0), p.getEyePosition().add(p.getLookAngle().scale(6)), 0xFFE8D9A0, 12); s.machine.cast(s.pupil(p), spell); return SagaEvents.Answer.CONSUMED; }
            TRIED.put(p, spell);
        }
        return SagaEvents.Answer.PASS;
    }
    /** Spells of this tick that the class waits for; what the spell itself reports takes it out again. */
    private static final Map<ServerPlayer, String> TRIED = new HashMap<>();
    private static boolean ready(ServerPlayer p, String spell) { var d = p.getAttached(com.magicwizard.magic.ModAttachments.MAGIC); return d == null || d.cooldownLeft(spell, p.level().getGameTime()) <= 0; }
    static void cast(ServerPlayer p, String spell) { TRIED.remove(p); Session s = of(p); if (s != null) s.machine.cast(s.pupil(p), spell); }
    static void happened(ServerPlayer p, String what) { Session s = of(p); if (s != null) s.machine.happened(s.pupil(p), what); }
    static void tick(MinecraftServer server) {
        if (!TRIED.isEmpty()) { Map<ServerPlayer, String> l = Map.copyOf(TRIED); TRIED.clear(); l.forEach((p, spell) -> { if (!p.hasDisconnected()) cast(p, spell); }); }
        for (Session s : List.copyOf(ALL)) try { s.tick(); } catch (RuntimeException e) {
            // A fault in a game must never hold a player: end it, say so, keep the rest running.
            Saga.LOG.error("Lesson {} failed and was ended", s.def.id, e); s.close(); ALL.remove(s); for (ServerPupil q : s.pupils) no(q.player, "fault"); if (Boolean.getBoolean("saga.strict")) throw e;
        }
        if (!EXPIRE.isEmpty()) EXPIRE.entrySet().removeIf(e -> { if (server.getTickCount() < e.getValue()) return false; e.getKey().discard(); ServerArena.unmark(e.getKey()); return true; });
    }
    /** A creature that got into the class: it loses interest and is pushed away; a common monster goes up in smoke. */
    static void sendOff(net.minecraft.world.entity.Mob m, ServerPlayer p) {
        ServerLevel l = p.level(); m.setTarget(null); p.clearFire(); boolean common = m instanceof net.minecraft.world.entity.monster.Enemy && !m.isPersistenceRequired() && !m.hasCustomName() && !ServerArena.mine(m);
        Fx.burst(l, common ? "smoke_apparate" : "ward_return", m.position().add(0, m.getBbHeight() / 2, 0), 0xFFE6C45A, 1); if (common && net.minecraft.world.entity.EntityType.getKey(m.getType()).getNamespace().equals("minecraft")) { m.discard(); return; }
        Vec3 d = m.position().subtract(p.position()); d = d.horizontalDistance() < 0.1 ? new Vec3(1, 0, 0) : new Vec3(d.x, 0, d.z).normalize(); m.setDeltaMovement(d.scale(0.9).add(0, 0.3, 0));
    }
    static void expire(Entity e, int ticks) { EXPIRE.put(e, ((ServerLevel) e.level()).getServer().getTickCount() + ticks); }
    static void closeAll() { for (Session s : List.copyOf(ALL)) s.close(); ALL.clear(); EXPIRE.keySet().forEach(Entity::discard); EXPIRE.clear(); }

    // ---- small effects that work without vfx too
    static void play(ServerLevel l, String id, Vec3 at, float v, float p) { var s = Things.sound(id); if (s != null) l.playSound(null, at.x, at.y, at.z, s, SoundSource.PLAYERS, v, p); }
    static boolean plain;
    static void sparkle(ServerLevel l, V at, String effect, int color) { if (plain) l.sendParticles(new DustParticleOptions(color & 0xFFFFFF, 1), at.x(), at.y(), at.z(), effect.equals("sparkle") ? 6 : 10, 0.25, 0.25, 0.25, 0); }
    static void line(ServerLevel l, V a, V b, int color) { if (plain) { int n = (int) Math.min(12, a.dist(b) * 2) + 1; for (int i = 1; i <= n; i++) { V q = a.lerp(b, i / (double) n); l.sendParticles(new DustParticleOptions(color & 0xFFFFFF, 0.7f), q.x(), q.y(), q.z(), 1, 0, 0, 0, 0); } } }
}
