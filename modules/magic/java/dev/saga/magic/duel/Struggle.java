package dev.saga.magic.duel;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;

import java.util.*;
import java.util.function.Consumer;

/** Wand locked against wand. The client counts presses in the way the player chose (tap, pulse, hold); the server only takes as many as a hand can do. */
public final class Struggle implements BeamStruggle.Provider {
    public static final int GET_READY = 30; private static final double START = 50, TAPS_PER_SECOND = 10; private static final net.minecraft.resources.Identifier LOCK = Saga.id("beam_lock");
    private static final class Bout { ServerPlayer p; LivingEntity rival; BeamStruggle.Rules rules; Consumer<BeamStruggle.Result> done; double balance = START, budget; int age = -GET_READY; double tap; }
    private static final Map<UUID, Bout> NOW = new HashMap<>();
    /** What one press is worth: 2.0 for a Novice, 2.5 for a Master of Duelling. */
    public static double tap(int rank) { return 2 + 0.125 * Math.clamp(rank, 0, 4); }
    /** One tick of the rival's strength. */
    public static double push(BeamStruggle.Rules r, int age) { return (r.push() + r.growth() * age / 20.0) / 20; }
    @Override public boolean active(ServerPlayer p) { return NOW.containsKey(p.getUUID()); }
    @Override public boolean start(ServerPlayer p, LivingEntity rival, BeamStruggle.Rules r, Consumer<BeamStruggle.Result> done) {
        if (active(p) || p.isCreative() || p.isSpectator() || !p.isAlive() || rival == null || !rival.isAlive() || rival.level() != p.level() || rival.distanceTo(p) > 64) return false;
        Bout b = new Bout(); b.p = p; b.rival = rival; b.rules = r; b.done = done; b.tap = tap(Skills.getRank(p, Subject.DUELLING)) * Skills.statFactor(p, "struggle", "power"); NOW.put(p.getUUID(), b); lock(p, true); send(b, true); Fx.struggle(p, rival, 0.5f, true); return true;
    }
    @Override public void cancel(ServerPlayer p) { Bout b = NOW.get(p.getUUID()); if (b != null) end(b, BeamStruggle.Result.CANCELLED); }
    private static void lock(ServerPlayer p, boolean on) { for (var a : List.of(Attributes.MOVEMENT_SPEED, Attributes.JUMP_STRENGTH)) { AttributeInstance i = p.getAttribute(a); if (i == null) continue; i.removeModifier(LOCK); if (on) i.addTransientModifier(new AttributeModifier(LOCK, -1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL)); } }
    private static void send(Bout b, boolean on) { CompoundTag t = new CompoundTag(); t.putBoolean("on", on); t.putFloat("balance", (float) (b.balance / 100)); t.putInt("left", b.rules.ticks() - Math.max(0, b.age)); t.putInt("ready", Math.max(0, -b.age)); t.putInt("rival", b.rival.getId()); Net.send(b.p, "beam", t); }
    private static void end(Bout b, BeamStruggle.Result r) {
        if (NOW.remove(b.p.getUUID()) == null) return; lock(b.p, false); Fx.struggle(b.p, b.rival, (float) (b.balance / 100), false); if (!b.p.hasDisconnected()) send(b, false);
        if (r == BeamStruggle.Result.WON) { SagaEvents.happened(b.p, "beam.won"); Saga.advance(b.p, "spells/beam"); Fx.shake(b.p.level(), b.rival.position(), 0.6f, 24); }
        if (r == BeamStruggle.Result.LOST) { b.p.hurtServer(b.p.level(), b.p.level().damageSources().magic(), Math.min(6, Math.max(0, b.p.getHealth() + b.p.getAbsorptionAmount() - 1))); Mag.push(b.p, Mag.flat(b.p.position().subtract(b.rival.position())).scale(0.8).add(0, 0.25, 0)); }
        b.done.accept(r);
    }
    private static void tick(net.minecraft.server.MinecraftServer s) {
        if (NOW.isEmpty()) return;
        for (Bout b : List.copyOf(NOW.values())) {
            if (b.p.isRemoved() || !b.p.isAlive() || !b.rival.isAlive() || b.rival.isRemoved() || b.rival.level() != b.p.level() || b.rival.distanceTo(b.p) > 70) { end(b, BeamStruggle.Result.CANCELLED); continue; }
            b.age++; if (b.age >= 0) { b.budget = Math.min(TAPS_PER_SECOND, b.budget + TAPS_PER_SECOND / 20); b.balance = Math.max(0, b.balance - push(b.rules, b.age)); if (b.balance <= 0) { end(b, BeamStruggle.Result.LOST); continue; } if (b.balance >= 100) { end(b, BeamStruggle.Result.WON); continue; } if (b.age >= b.rules.ticks()) { end(b, result(b.balance)); continue; } }
            if (Math.floorMod(b.age, 2) == 0) send(b, true); if (Math.floorMod(b.age, 10) == 0) { Fx.struggle(b.p, b.rival, (float) (b.balance / 100), true); if (b.rival instanceof Mob m) { m.getNavigation().stop(); m.getLookControl().setLookAt(b.p); } }
        }
    }
    /** When the time is up. */
    public static BeamStruggle.Result result(double balance) { return balance >= 55 ? BeamStruggle.Result.WON : balance <= 45 ? BeamStruggle.Result.LOST : BeamStruggle.Result.DRAW; }
    public static void init() {
        BeamStruggle.provide(new Struggle()); SagaTick.every("magic", "beam", 1, Struggle::tick);
        Net.on("beam", (p, t) -> { Bout b = NOW.get(p.getUUID()); if (b == null || b.age < 0) return; double n = Math.min(Math.clamp(t.getIntOr("n", 0), 0, 10), Math.floor(b.budget)); b.budget -= n; b.balance = Math.min(100, b.balance + n * b.tap); });
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, src, amount) -> !(e instanceof ServerPlayer p && NOW.containsKey(p.getUUID()) && !src.is(DamageTypeTags.BYPASSES_INVULNERABILITY)));
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { Bout b = NOW.get(h.player.getUUID()); if (b != null) end(b, BeamStruggle.Result.CANCELLED); });
    }
    public static void clear() { for (Bout b : List.copyOf(NOW.values())) end(b, BeamStruggle.Result.CANCELLED); NOW.clear(); }
}
