package dev.saga.bosses.fight;

import dev.saga.bosses.BossSounds;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** He cannot be beaten here. Stay behind the stones, free each other, hold the beam, reach the cup. */
public final class ReturnFight extends FightBase {
    static final int CAST = 17, HEAVY = 26, QUICK = 8, CONJURE = 38; static final int[] LONG = {1200, 900, 700, 800};
    private BossMob he; private final List<BossMob> circle = new ArrayList<>(); private Vec3 cup = Vec3.ZERO; private ServerPlayer chained; private int chainAt, volley, smoke, tries; private boolean struggling, done; private int touched;

    public ReturnFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.VOLDEMORT_RETURN, l, p, 100, BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.PROGRESS, QUICK + 8); }
    @Override protected Vec3 entrance() { return mid.add(4, 0, 6); }
    private Prop cupThing;
    @Override protected void prepare() {
        cup = center(Markers.has("boss.voldemort_return.cup") ? Markers.path("boss.voldemort_return.cup").get(0) : new BlockPos(-262, 64, 272)); cupThing = prop(BossEntities.CUP, cup, 130).size(1.15f); he = mob(BossEntities.VOLDEMORT, floor(mid.add(-4, 0, -6)), 0); boss = he; circle.clear();
        List<net.minecraft.world.entity.EntityType<BossMob>> kinds = List.of(BossEntities.DEATH_EATER, BossEntities.DEATH_EATER_1, BossEntities.DEATH_EATER_2); for (int i = 0; i < 6; i++) { double a = Math.TAU * i / 6 + 0.4; Vec3 at = floor(mid.add(Math.cos(a) * 17, 0, Math.sin(a) * 17)); BossMob d = mob(kinds.get(i % 3), at, 0); d.face(mid, 360); d.loop("watch"); circle.add(d); }
    }
    private Vec3 floor(Vec3 v) { BlockPos b = BlockPos.containing(v.x, mid.y + 5, v.z); for (int i = 0; i < 9 && level.getBlockState(b).getCollisionShape(level, b).isEmpty(); i++) b = b.below(); double y = b.getY() + 1; return Math.abs(y - mid.y) > 2.1 ? new Vec3(v.x, mid.y, v.z) : new Vec3(v.x, y, v.z); }
    private boolean stands(Vec3 v) { BlockPos b = BlockPos.containing(v); return level.getBlockState(b).getCollisionShape(level, b).isEmpty() && level.getBlockState(b.above()).getCollisionShape(level, b.above()).isEmpty() && level.getBlockState(b.above(2)).getCollisionShape(level, b.above(2)).isEmpty(); }
    @Override protected List<Fx.CamKey> opening() { he.setInvisible(true); for (ServerPlayer p : players()) Fx.screen(p, "hush", 22); Vec3 f = he.position(); return List.of(cam(he.at(7.5, 1, 0.7), f.add(0, 1.4, 0), 0), cam(he.at(4.5, 0.7, 0.8), f.add(0, 2, 0), 62), cam(he.at(2.4, 0.3, 2.0), f.add(0, 2.4, 0), 70)); }
    @Override protected void intro(int t) {
        if (he == null) return; if (t == 6) Fx.burst(level, "dark_arrival", he.position().add(0, 1.2, 0), 0xFF040406, 1); if (t == 32) { he.setInvisible(false); he.act("arrive"); dread(he, 1); } if (t == 84) say("open", "voldemort", "cold"); if (t == 96) { he.loop("laugh"); sound(BossSounds.COLD_LAUGH, he.position(), 2, 1); }
    }
    @Override protected void begin(int n) {
        if (he == null || he.isRemoved()) prepare(); he.pace((float) pace); he.setInvisible(false); dread(he, n == 1 ? 1 : n == 4 ? 3 : 2); if (n == 2 || n == 4) Fx.burst(level, "dark_surge", he.position().add(0, 1.2, 0), 0xFF040406, 1); he.loop("idle"); chained = null; struggling = false; done = false; touched = 0; volley = 0; for (BossMob d : circle) d.loop("watch");
        switch (n) { case 1 -> { hint("graves"); say("names", "voldemort", "cold"); } case 2 -> { say("pain", "voldemort", "cold"); hint("chain"); } case 3 -> { say("beam", "voldemort", "cold"); tries = 0; } default -> { say("cup", "bram", "afraid"); hint("cup"); if (cupThing != null) cupThing.loop("awake"); for (BossMob d : circle) d.loop("idle"); Fx.burst(level, "sun", cup.add(0, 0.6, 0), 0xFF5AA0FF, 1.5f); } }
    }
    @Override protected void restorePhase() { he = null; }
    @Override protected float progress() { int all = 0, left = 0; for (int i = 0; i < 4; i++) { all += LONG[i]; if (i >= phase) left += LONG[i]; else if (i == phase - 1) left += Math.max(0, LONG[i] - phaseTime); } return left / (float) all; }

    @Override protected void think() {
        if (phase == 1 && phaseTime > LONG[0]) { phase(2); return; } if (phase == 2 && phaseTime > LONG[1]) { phase(3); return; }
        ServerPlayer p = anyone(); if (p == null) return; if (phase == 3 && !struggling) { struggle(); return; } if (struggling) { rest(5); return; }
        if (++smoke % 3 == 0) { step(p); return; } if (phase == 2 && volley % 2 == 1) { volley++; crucio(p); return; } volley++;
        if (alone() && volley % 3 == 0) { Entity b = Npcs.get(level.getServer(), "bram"); if (b != null && b.position().distanceTo(mid) < 18) { say("bram_draws", "bram", "stern"); volley(b.getEyePosition(), null); return; } }
        volley(null, p);
    }
    /** Three green lines in a row; two targets split them. */
    private void volley(Vec3 decoy, ServerPlayer first) {
        he.loop("idle"); int n = phase == 4 ? 2 : 3; List<ServerPlayer> all = active(); act("volley", CAST + n * 24, t -> {
            int k = t / 24, r = t % 24; if (k >= n) return; ServerPlayer p = first == null || all.isEmpty() ? null : k == 0 ? first : all.get(k % all.size()); Vec3 to = decoy != null ? decoy : p == null || kneels(p) ? null : p.position().add(0, 1, 0); if (to == null) return; he.face(to, 20);
            if (r == 0) { he.act(k % 2 == 0 ? "cast" : "cast2"); tell(Tell.STEP, he.position(), CAST); mark(Mark.Shape.LINE, he.position(), 24, 0.9, he.getYRot(), CAST, GREEN); } if (r == CAST) { Vec3 from = he.at(1, 0.4, 1.7); sound(BossSounds.CURSE, from, 1.4f, 1); curse(he, from, to, 1.15, GREEN, 8, 1.2f); }
        });
    }
    private void step(ServerPlayer p) {
        Vec3 old = he.position(); act("smoke", 26, t -> {
            if (t == 0) he.act("flick"); if (t == 10) { Fx.burst(level, "dark_step", old.add(0, 1.2, 0), 0xFF040406, 1); dots(ParticleTypes.LARGE_SMOKE, old.add(0, 1, 0), 30, 0.4, 0.05); Vec3 to = null; for (int i = 0; i < 12 && to == null; i++) { double a = random.nextDouble() * Math.TAU, r = 8 + random.nextDouble() * 5; Vec3 v = floor(p.position().add(Math.cos(a) * r, 0, Math.sin(a) * r)); if (inside(v, -3) && stands(v)) to = v; } if (to == null) return; he.snapTo(to.x, to.y, to.z, he.getYRot(), 0); he.needsSync = true; he.face(p.position(), 360); Fx.burst(level, "dark_step", to.add(0, 1.2, 0), 0xFF040406, 1); }
        });
    }
    // ---------- the chain
    private void crucio(ServerPlayer p) {
        he.act("heavy"); tell(Tell.WARD, he.position(), HEAVY); Vec3 a = he.at(1, 0.4, 1.7);
        act("crucio", HEAVY + 170, t -> {
            he.face(p.position(), 12); if (t < HEAVY) return;
            if (t == HEAVY) { if (kneels(p) || !sees(he.getEyePosition(), p.getEyePosition()) || shielded(p, he.position())) { stop(); if (shielded(p, he.position())) sound(BossSounds.RETURN, p.position(), 1, 1); rest(20); return; } he.loop("hold"); chained = p; chainAt = time; sound(BossSounds.BEAM, p.position(), 1.6f, 1.2f); hint(p, "chain_you"); for (ServerPlayer o : players()) if (o != p) hint(o, "chain_friend"); }
            if (chained != p) { stop(); return; } if (kneels(p)) { free(false); return; } if (t % 5 == 0) { p.addEffect(quiet(MobEffects.SLOWNESS, 8, 3)); beam(he.at(1, 0.4, 1.7), p.position().add(0, 1.1, 0), RED, 6); } if (t % 20 == 0) { drain(p, 3); Fx.screen(p, "hurt_magic", 12); }
            // a friend in the line takes it off
            for (ServerPlayer o : active()) if (o != p) { Vec3 l = p.position().subtract(he.position()), q = o.position().subtract(he.position()); double k = q.dot(l) / Math.max(1, l.lengthSqr()); if (k > 0.1 && k < 0.9 && q.subtract(l.scale(k)).length() < 1) { free(true); return; } }
            if (alone() && time - chainAt > (tale.flag("helped_bram") ? 60 : 100)) { say("bram_frees", "bram", "stern"); free(true); return; } if (t >= HEAVY + 165) free(false);
        });
    }
    private void free(boolean hurtHim) { ServerPlayer p = chained; chained = null; stop(); he.loop("idle"); if (p != null) { p.removeEffect(MobEffects.SLOWNESS); Fx.burst(level, "hex_flash", p.position().add(0, 1, 0), RED, 1); SagaEvents.happened(p, "boss.chain_broken"); } if (hurtHim) { he.act("pain"); open(40); rest(40); } else rest(20); }
    @Override protected void magic(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {
        if (chained == null) return; if (p == chained) { if (spell.equals("relashio")) free(true); return; } if (landed && target instanceof BossBody || looksAt(p, he.position().add(0, 1.4, 0), 12)) free(true);
    }
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) {
        if (on == he) { if (chained != null && by != null && by != chained) free(true); else if (doing().isEmpty()) { Fx.burst(level, "ward_return", he.position().add(0, 1.4, 0), GREEN, 0.7f); } } else if (on instanceof BossMob m && circle.contains(m)) m.act("pain"); return 0;
    }
    // ---------- beam against beam
    private void struggle() {
        List<ServerPlayer> l = active(); if (l.isEmpty()) return; ServerPlayer p = l.get(tries % l.size()); struggling = true; tries++; if (he.position().distanceTo(p.position()) > 13 || !sees(he.getEyePosition(), p.getEyePosition())) { Vec3 best = null; for (int i = 0; i < 16 && best == null; i++) { double a = Math.TAU * i / 16; Vec3 v = floor(p.position().add(Math.cos(a) * 9, 0, Math.sin(a) * 9)); if (inside(v, -2) && stands(v) && sees(v.add(0, 1.7, 0), p.getEyePosition())) best = v; } if (best != null) { Fx.burst(level, "dark_step", he.position().add(0, 1.2, 0), 0xFF040406, 1); he.snapTo(best.x, best.y, best.z, 0, 0); he.needsSync = true; Fx.burst(level, "dark_step", best.add(0, 1.2, 0), 0xFF040406, 1); } }
        he.face(p.position(), 360); he.loop("beam"); tell(Tell.WARD, he.position(), 20); sound(BossSounds.BEAM, he.position(), 2, 1);
        struggle(p, he, BeamStruggle.Rules.NORMAL, won -> {
            if (phase != 3) return; struggling = false; he.loop("idle"); if (won) { he.act("pain"); Fx.burst(level, "sun", he.position().add(0, 1.6, 0), 0xFFE6C45A, 2); for (int i = 0; i < 3; i++) { Vec3 g = he.position().add(Math.cos(i * 2.1) * 2.2, 1, Math.sin(i * 2.1) * 2.2); dots(ParticleTypes.END_ROD, g, 30, 0.3, 0.02); } sound(BossSounds.SILVER, he.position(), 1.6f, 0.9f); say("echoes", "echo", "warm"); rest(60); after(60, () -> phase(4)); return; }
            if (tries >= 2) { say("bram_pulls", "bram", "afraid"); rest(40); after(40, () -> phase(4)); } else rest(70);
        });
    }
    @Override protected void tick() {
        if (state != State.FIGHT || phase != 4) { if (phase == 3 && time % 50 == 0 && struggling) { ServerPlayer o = null; for (ServerPlayer q : active()) if (!BeamStruggle.active(q)) o = q; if (o != null && !alone()) shoot(o); } return; }
        for (int i = 0; i < 2; i++) dots(new DustParticleOptions(0x5AA0FF, 1.6f), cup.add(0, 0.5 + i * 1.2, 0), 4, 0.25, 0); if (time % 20 == 0) { goal(cup, 2.4, 20); sound(BossSounds.HEART, cup, 1, 1.2f); } if (phaseTime % 45 == 20) { ServerPlayer p = anyone(); if (p != null) shoot(p); }
        List<ServerPlayer> l = active(); int near = 0; for (ServerPlayer p : l) if (p.position().distanceTo(cup) < 2.6) near++; if (near > 0) touched++; if (near > 0 && (near >= players().size() || touched > 200 && near == l.size())) { away(); return; } if (near > 0 && time % 40 == 0) hint("cup_wait"); if (phaseTime > LONG[3]) { say("late", "voldemort", "cold"); wipe(); }
    }
    /** One of the circle joins in: a small red curse. */
    private void shoot(ServerPlayer p) { BossMob d = null; double b = 1e9; for (BossMob m : circle) if (!m.isRemoved() && m.distanceToSqr(p) < b && sees(m.getEyePosition(), p.getEyePosition())) { b = m.distanceToSqr(p); d = m; } if (d == null) return; BossMob m = d; m.act("cast"); m.face(p.position(), 360); mark(Mark.Shape.LINE, m.position(), 20, 0.6, m.getYRot(), CAST, RED); after(ticks(CAST), () -> { if (m.isRemoved() || kneels(p)) return; Vec3 from = m.at(0.8, 0.4, 1.5); sound(BossSounds.CURSE, from, 0.9f, 1.3f); curse(m, from, p.position().add(0, 1, 0), 0.9, RED, 3, 0.8f); }); }
    private void away() { if (done) return; done = true; hp = 0; won(50); for (ServerPlayer p : players()) { Fx.screen(p, "fade", 40); dots(ParticleTypes.PORTAL, p.position().add(0, 1, 0), 60, 0.4, 0.6); } Fx.burst(level, "smoke_apparate", cup, 0xFF5AA0FF, 2); he.act("heavy"); sound(BossSounds.COLD_LAUGH, he.position(), 2, 0.8f); say("away", "voldemort", "cold"); }
    @Override protected void beaten() {}
    @Override protected void cleanup() { for (ServerPlayer p : players()) p.removeEffect(MobEffects.SLOWNESS); }
}
