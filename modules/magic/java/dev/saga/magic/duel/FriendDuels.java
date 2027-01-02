package dev.saga.magic.duel;

import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import dev.saga.magic.spell.Guards;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;

/** Friend against friend, only after both said yes: whoever lands five spells first wins. A raised ward or a sidestep in time stops a touch. Several pairs can duel at once. */
public final class FriendDuels implements FriendDuel.Provider {
    public static final int TOUCHES = 5, READY = 60, LIMIT = 2400, PAUSE = 12; static final double NEAR = 40, FAR = 48;
    private static final class Bout { ServerPlayer[] p; int[] touches = new int[2], last = {-99, -99}; int age = -READY; int of(ServerPlayer x) { return p[0] == x ? 0 : p[1] == x ? 1 : -1; } }
    private static final List<Bout> NOW = new ArrayList<>();

    private static Component t(String key, Object... a) { return Component.translatable("magic.hogwarts_saga.duel." + key, a); }
    private static Bout find(ServerPlayer p) { for (Bout b : NOW) if (b.of(p) >= 0) return b; return null; }
    @Override public boolean active(ServerPlayer p) { return find(p) != null; }
    /** Why this player cannot duel now, or null. */
    private static String no(ServerPlayer p) { return p.isRemoved() || p.hasDisconnected() || !p.isAlive() || p.isSpectator() || Skills.busy(p) || Bosses.fightOf(p) != null || BeamStruggle.active(p) || find(p) != null ? "busy" : !Mag.wand(p) && p.getInventory().getNonEquipmentItems().stream().noneMatch(s -> com.magicwizard.item.ModItems.isWand(s)) ? "no_wand" : null; }
    private static boolean may(ServerPlayer a, ServerPlayer b, ServerPlayer tell) {
        for (ServerPlayer x : List.of(a, b)) { String n = no(x); if (n != null) { tell.sendSystemMessage(t(n, x.getDisplayName())); return false; } }
        if (a.level() != b.level() || a.distanceTo(b) > NEAR) { tell.sendSystemMessage(t("far", (a == tell ? b : a).getDisplayName())); return false; } return true;
    }
    @Override public void ask(ServerPlayer from, ServerPlayer to) {
        if (from == to || !may(from, to, from)) return; from.sendSystemMessage(t("asked", to.getDisplayName()));
        Dialogue.ask(to, t("ask", from.getDisplayName()), 20, a -> { if (a != 1) { if (!from.hasDisconnected()) from.sendSystemMessage(t("declined", to.getDisplayName())); } else if (may(from, to, to)) start(from, to); });
    }
    public static void start(ServerPlayer a, ServerPlayer b) { Bout x = new Bout(); x.p = new ServerPlayer[]{a, b}; NOW.add(x); for (ServerPlayer p : x.p) { Mag.say(p, "duel.ready", TOUCHES); Mag.sound(p.level(), "mastery.tell_guard", p.position(), 1, 1); } }
    /** A spell of one met the other. True if it counted. */
    static boolean touch(ServerPlayer by, net.minecraft.world.entity.LivingEntity at) {
        Bout b = find(by); if (b == null || b.age < 0 || !(at instanceof ServerPlayer o) || o == by) return false; int i = b.of(by), k = b.of(o); if (k < 0 || b.age - b.last[k] < PAUSE) return false;
        b.last[k] = b.age; if (Guards.warded(o) || Guards.immune(o)) { Mag.sound(o.level(), "mastery.good", o.position(), 1, 1.2f); return false; }
        b.touches[i]++; Fx.burst(o.level(), "impact", Mag.mid(o), 0xFFFFD98A, 1); Mag.sound(o.level(), "mastery.touch", o.position(), 1, 1.2f); score(b); if (b.touches[i] >= TOUCHES) end(b, i); return true;
    }
    private static void score(Bout b) { for (int i = 0; i < 2; i++) Mag.say(b.p[i], "duel.score", b.touches[i], b.touches[1 - i]); }
    /** winner -1: nobody. */
    private static void end(Bout b, int winner) {
        if (!NOW.remove(b)) return;
        for (int i = 0; i < 2; i++) if (!b.p[i].hasDisconnected()) b.p[i].sendSystemMessage(winner < 0 ? t("draw", b.p[1 - i].getDisplayName()) : t(winner == i ? "won" : "lost", b.p[1 - i].getDisplayName(), b.touches[i], b.touches[1 - i]));
        if (winner >= 0) { SagaEvents.happened(b.p[winner], "duel.friend"); Fx.burst(b.p[winner].level(), "confetti", b.p[winner].position().add(0, 2, 0), 0xFFFFD98A, 1.5f); }
    }
    private static void tick() {
        for (Bout b : List.copyOf(NOW)) {
            b.age++; if (b.age == 0) for (ServerPlayer p : b.p) { Mag.say(p, "duel.go"); Mag.sound(p.level(), "mastery.good", p.position(), 1, 1.4f); }
            Predicate<ServerPlayer> gone = p -> p.hasDisconnected() || p.isRemoved() || !p.isAlive() || Bosses.fightOf(p) != null;
            boolean g0 = gone.test(b.p[0]), g1 = gone.test(b.p[1]);
            if (g0 || g1 || b.p[0].level() != b.p[1].level() || b.p[0].distanceTo(b.p[1]) > FAR) end(b, -1);
            else if (b.age > LIMIT) end(b, b.touches[0] == b.touches[1] ? -1 : b.touches[0] > b.touches[1] ? 0 : 1);
            else if (b.age > 0 && b.age % 40 == 0) score(b);
        }
    }
    public static void init() {
        FriendDuel.provide(new FriendDuels()); SagaTick.every("magic", "friend duels", 1, s -> tick());
        SagaEvents.SPELL_HIT.register((p, spell, target, block) -> { if (target != null) touch(p, target); });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> NOW.clear());
    }
}
