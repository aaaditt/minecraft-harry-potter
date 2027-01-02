package dev.saga.mastery;

import dev.saga.core.api.*;
import dev.saga.mastery.lesson.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** A new rank is seen and then tried: a seal of wax is pressed into the air, breaks and goes into the wand; after it something to use the new rank on stands there for twenty seconds. */
final class Moment {
    private static final List<Moment> ALL = new ArrayList<>(); private static final int SEAL = 60, STAY = 400, GONE = 24;
    private final ServerPlayer p; private final Subject s; private final ServerArena arena; private Arena.Prop thing; private int t, done = -1;
    private Moment(ServerPlayer p, Subject s) { this.p = p; this.s = s; arena = new ServerArena(p.level(), s, Sessions.v(p.position()), V.ZERO); }

    static void start(ServerPlayer p, Subject s, int rank) {
        forget(p); Moment m = new Moment(p, s); ALL.add(m); V eye = Sessions.v(p.getEyePosition()), look = m.ahead(), at = eye.add(look.mul(m.arena.sees(eye, eye.add(look.mul(2.3))) ? 2 : .9)).add(0, -.15, 0);
        // Not a prop of the arena: it ends by itself and is not put away.
        LessonProp seal = new LessonProp(Things.PROP, p.level()); seal.kind("item:seal_" + s.id()); seal.color(s.color); seal.size(.7f + .08f * rank); seal.snapTo(at.x(), at.y(), at.z(), (float) look.yaw() + 180, 0); ServerArena.mark(seal); p.level().addFreshEntity(seal); Sessions.expire(seal, 62);
    }
    private V ahead() { V l = Sessions.v(p.getLookAngle()).flat(); return l.len() < .05 ? new V(0, 0, 1) : l.norm(); }
    private boolean cast() { return s == Subject.CHARMS || s == Subject.DEFENCE || s == Subject.TRANSFIGURATION || s == Subject.DUELLING; }
    /** Puts the target where the player can see it; nothing at all when there is no room. */
    private boolean place() {
        V look = ahead(), feet = Sessions.v(p.position()), eye = Sessions.v(p.getEyePosition());
        for (double d = cast() ? 5 : 4; d >= 2; d -= .75) {
            V at = arena.ground(feet.add(look.mul(d))); if (Math.abs(at.y() - feet.y()) > 1.6 || !arena.sees(eye, at.add(0, 1, 0))) continue;
            thing = arena.spawn(switch (s) { case CHARMS -> "item:book"; case TRANSFIGURATION -> "item:stone"; case DEFENCE, DUELLING -> "actor:dummy"; case FLYING -> "ring"; case POTIONS -> "item:bottle"; case HERBOLOGY -> "item:pod"; case CREATURES -> "item:bell"; case ASTRONOMY -> "star"; }, at.add(0, switch (s) { case FLYING -> 1.9; case DEFENCE, DUELLING -> 0; case HERBOLOGY -> .02; case ASTRONOMY -> 1.7; default -> 1; }, 0));
            thing.yaw(look.yaw() + 180); thing.color(s == Subject.CHARMS || s == Subject.TRANSFIGURATION || s == Subject.CREATURES || s == Subject.HERBOLOGY ? -1 : s.color); if (s == Subject.FLYING) { thing.scale(1.5); thing.state(1); } else if (s == Subject.ASTRONOMY) thing.scale(.45);
            Dialogue.subtitle(List.of(p), new Dialogue.Line(s.title(), Component.translatable("mastery.hogwarts_saga.try." + (cast() ? "cast" : s == Subject.FLYING ? "fly" : "touch")), "warm"), 80); return true;
        }
        return false;
    }
    private void hit() {
        if (done >= 0 || thing == null) return; done = t; V at = thing.pos().add(0, cast() && s != Subject.CHARMS && s != Subject.TRANSFIGURATION ? 1 : .2, 0); arena.burst("rank_up", at, s.color, .8); arena.sound("mastery.good", at, .9, 1.1); arena.sound("mastery.applause", Sessions.v(p.position()).add(0, 1, 0), .6, 1);
        switch (s) { case TRANSFIGURATION -> thing.look("item:bird"); case FLYING -> thing.state(2); case HERBOLOGY, DEFENCE, DUELLING -> thing.state(5); case ASTRONOMY -> thing.scale(1); default -> thing.state(1); }
    }
    /** False when it is over. */
    private boolean tick() {
        if (p.hasDisconnected() || p.isRemoved() || p.level() != arena.level || Bosses.fightOf(p) != null || Sessions.of(p) != null && t > SEAL) return false;
        if (++t < SEAL || Sessions.of(p) != null) return t < SEAL * 4; if (thing == null && !place()) return false; arena.tick();
        if (done < 0 && !cast() && thing.pos().flatDist(Sessions.v(p.position())) < 1.5 && Math.abs(p.getY() + 1 - thing.pos().y()) < 2.4) hit();
        return done >= 0 ? t < done + GONE : t < SEAL + STAY;
    }
    private void close() { arena.close(); }

    /** A spell or bolt towards the target counts, wherever it lands. The spell itself flies as always. */
    static void wand(ServerPlayer p) {
        for (Moment m : ALL) if (m.p == p && m.thing != null && m.cast()) { V eye = Sessions.v(p.getEyePosition()), to = m.thing.pos().add(0, m.s == Subject.CHARMS || m.s == Subject.TRANSFIGURATION ? 0 : 1, 0).sub(eye); if (to.len() < 16 && V.angle(Sessions.v(p.getLookAngle()), to) < 14) m.hit(); }
    }
    static void tickAll() { if (!ALL.isEmpty()) ALL.removeIf(m -> { if (m.tick()) return false; m.close(); return true; }); }
    static void forget(ServerPlayer p) { ALL.removeIf(m -> { if (m.p != p) return false; m.close(); return true; }); }
    static void clear() { ALL.forEach(Moment::close); ALL.clear(); }
}
