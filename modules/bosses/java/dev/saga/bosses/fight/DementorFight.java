package dev.saga.bosses.fight;

import com.magicwizard.entity.PatronusEntity;
import com.magicwizard.magic.MagicManager;
import dev.saga.bosses.BossSounds;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Protection first. They cannot be killed, only driven off; three who cannot defend themselves lie at the shore, and there are two lamps. */
public final class DementorFight extends FightBase {
    static final int[] WAVES = {4, 6, 8}; static final int HOLD = 100;
    private static final class One { BossMob body; float hold; int victim; double a; int drain; boolean gone; }
    private final List<One> ones = new ArrayList<>(); private final float[] warmth = {100, 100, 100}; private final List<Vec3> patients = new ArrayList<>(), lamps = new ArrayList<>(); private int host = -1, calm; private BossMob stag;

    public DementorFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.DEMENTORS, l, p, 100, BossEvent.BossBarColor.BLUE, BossEvent.BossBarOverlay.PROGRESS, 16); max = hp = 100; }
    @Override protected Vec3 entrance() { return mid; }
    @Override protected void prepare() {
        patients.clear(); for (BlockPos b : Markers.path("story.shore_patients")) if (patients.size() < 3) patients.add(center(b)); while (patients.size() < 3) patients.add(mid.add(patients.size() * 6 - 6, 0, 5));
        lamps.clear(); for (int s : new int[]{-1, 1}) lamps.add(ground(mid.add(6.5 * s, 0, 1))); sky("cold", 60);
    }
    private Vec3 ground(Vec3 v) { BlockPos b = BlockPos.containing(v.add(0, 4, 0)); for (int i = 0; i < 12 && level.getBlockState(b).getCollisionShape(level, b).isEmpty(); i++) b = b.below(); return new Vec3(v.x, b.getY() + 1, v.z); }
    @Override protected List<Fx.CamKey> opening() { say("open", "ottilie", "afraid"); sound(BossSounds.GASP, mid.add(0, 8, -14), 2, 0.7f); return List.of(cam(mid.add(0, 3, 10), mid.add(0, 8, -20), 0), cam(mid.add(4, 2, 7), mid.add(0, 9, -20), 60), cam(mid.add(1, 2, 6), patients.get(0).add(0, 1, 0), 40)); }
    @Override protected void begin(int n) {
        ones.clear(); if (n < 4) Arrays.fill(warmth, 100); host = -1; calm = 0; lampsOn(); int count = n > 3 ? 14 : WAVES[n - 1] - (alone() ? n - 1 : 0);
        for (int i = 0; i < count; i++) { One o = new One(); o.a = Math.TAU * i / count + n; o.victim = i % 3; Vec3 at = mid.add(Math.cos(o.a) * 19, 6 + random.nextDouble() * 4, Math.sin(o.a) * 19); o.body = mob(BossEntities.DEMENTOR, at, 0); o.body.heavy = false; o.body.noPhysics = true; o.body.addTag("saga_dementor"); o.body.loop("walk"); if (n > 3) o.body.size(1.35f); ones.add(o); }
        boss = ones.get(0).body; sound(BossSounds.GASP, mid.add(0, 5, 0), 1.6f, 1.1f - n * 0.1f); if (n == 1) hint("patronus"); if (n == 2) { say("lamps", "ottilie", "stern"); hint("lamps"); } if (n == 3) say("third", "ottilie", "afraid"); if (n == 4) { host = 0; say("host", "ottilie", "afraid"); sky("white", 100); }
    }
    @Override protected void restorePhase() { hp = max; }
    private void lampsOn() { for (Vec3 l : lamps) { BlockPos b = BlockPos.containing(l); if (level.getBlockState(b).canBeReplaced()) { change(b, Blocks.SPRUCE_FENCE.defaultBlockState()); change(b.above(), Blocks.LANTERN.defaultBlockState()); } } }
    @Override protected float progress() { return (warmth[0] + warmth[1] + warmth[2]) / 300; }
    @Override protected void think() {}

    @Override protected void tick() {
        if (state != State.FIGHT) { silver(); return; }
        if (host >= 0) { host(); return; }
        lamp(); if (time % 5 == 0) patrons(); int left = 0; Map<UUID, Integer> cold = new HashMap<>();
        for (One o : ones) {
            if (o.gone) continue; left++; if (phaseTime < 40) { continue; }
            // half of them go for the living, the others for those who lie there; a player in the way draws them off
            ServerPlayer p = nearest(o.body.position()); boolean live = p != null && (p.distanceTo(o.body) < 6 || ones.indexOf(o) % 2 == 0); Vec3 goal = live ? p.position() : patients.get(o.victim); if (!live && warmth[o.victim] <= 0) o.victim = (o.victim + 1) % 3;
            double d = o.body.position().distanceTo(goal); o.a += 0.02; Vec3 want = goal.add(Math.cos(o.a) * 2.6, 1.1 + Math.sin(o.a * 3) * 0.4, Math.sin(o.a) * 2.6), step = want.subtract(o.body.position()); double v = 0.13 * pace * (o.hold > 60 ? 0.5 : 1);
            if (step.length() > 0.2) o.body.setPos(o.body.position().add(step.normalize().scale(Math.min(v, step.length())))); o.body.face(goal, 10); o.body.loop(d < 5 ? "drain" : "walk");
            if (d < 5) {
                if (live) cold.merge(p.getUUID(), 1, Integer::sum); else if (time % 20 == 0) { warmth[o.victim] = Math.max(0, warmth[o.victim] - 2.5f); }
                if (++o.drain % 40 == 1) sound(BossSounds.RATTLE, o.body.position(), 0.8f, 0.8f + random.nextFloat() * 0.3f); breath(o, goal.add(0, live ? 1.45 : 0.9, 0));
            }
            if ((time + ones.indexOf(o) * 3) % 8 == 0) dots(HAZE, o.body.position().subtract(Vec3.directionFromRotation(0, o.body.getYRot()).scale(0.7)).add(0, 1.3, 0), 2, 0.45, 0);
            if (o.hold > 0) { o.hold -= 0.12f; if (time % 3 == 0) dots(ParticleTypes.END_ROD, o.body.position().add(0, 1.5, 0), (int) (o.hold / 25) + 1, 0.5, 0.01); }
        }
        if (time % 20 == 0) {
            for (var e : cold.entrySet()) { ServerPlayer p = level.getServer().getPlayerList().getPlayer(e.getKey()); if (p != null) { drain(p, Math.min(2, e.getValue())); Fx.screen(p, "cold", 30); } }
            for (int i = 0; i < 3; i++) { dots(warmth[i] > 40 ? new DustParticleOptions(0xFFB84A, 1.2f) : new DustParticleOptions(0x7ABAF0, 1.4f), patients.get(i).add(0, 1.4, 0), (int) (warmth[i] / 14) + 1, 0.4, 0); if (warmth[i] > 0 && warmth[i] < 40 && time % 100 == 0) hint("warmth"); }
            if (warmth[0] <= 0 && warmth[1] <= 0 || warmth[1] <= 0 && warmth[2] <= 0 || warmth[0] <= 0 && warmth[2] <= 0) { say("lost", "ottilie", "afraid"); wipe(); return; }
        }
        if (left == 0 && ++calm > 60) { if (phase < 3) for (int i = 0; i < 3; i++) warmth[i] = Math.min(100, warmth[i] + 40); phase(phase + 1); }
    }
    private static final DustParticleOptions HAZE = new DustParticleOptions(0x9FB8C4, 1.8f), BREATH = new DustParticleOptions(0xDDEEF6, 0.9f);
    /** What it takes: one pale thread from the victim's mouth up into the hole under the hood. */
    private void breath(One o, Vec3 from) {
        Vec3 to = o.body.position().add(Vec3.directionFromRotation(0, o.body.getYRot()).scale(0.45)).add(0, 2.3, 0), side = to.subtract(from).cross(new Vec3(0, 1, 0)).normalize();
        for (int k = 0; k < 2; k++) { double t = (time * 0.07 + k * 0.5) % 1; dots(BREATH, from.lerp(to, t).add(side.scale(Math.sin(t * Math.PI * 3 + time * 0.1) * 0.16 * (1 - t))).add(0, Math.sin(t * Math.PI) * 0.25, 0), 1, 0.01, 0); }
        if (time % 10 == 0) dots(ParticleTypes.SOUL, from, 1, 0.1, 0.01);
    }
    /** At a lamp the light comes back twice as fast, and they do not like it there. (FH adds the ticks to every cooldown, so less than zero shortens it.) */
    private void lamp() {
        if (time % 60 == 1) for (Vec3 l : lamps) goal(l, 3.2, 60);
        if (time % 4 == 0) for (Vec3 l : lamps) for (ServerPlayer p : active()) if (p.position().distanceTo(l) < 3.2) { MagicManager.drainCooldowns(p, -4); if (time % 20 == 0) { dots(ParticleTypes.WAX_ON, p.position().add(0, 1, 0), 3, 0.4, 0.05); if (!p.isCreative()) p.heal(0.5f); } }
        if (time % 10 == 0) for (One o : ones) if (!o.gone) for (Vec3 l : lamps) if (o.body.position().distanceTo(l) < 4) push(o, 3);
    }
    /** The silver animals that belong to players. */
    private void patrons() { for (PatronusEntity a : level.getEntitiesOfClass(PatronusEntity.class, new AABB(BlockPos.containing(mid)).inflate(26, 12, 26))) for (One o : ones) if (!o.gone && a.distanceTo(o.body) < 7) push(o, 14); }
    private void push(One o, float n) {
        o.hold += n; if (o.hold < HOLD || o.gone) return; o.gone = true; o.body.removeTag("saga_dementor"); o.body.act("flee"); sound(BossSounds.GASP, o.body.position(), 1.2f, 1.5f); Fx.burst(level, "sparkle", o.body.position().add(0, 1.5, 0), 0xFFDDE8F5, 1.5f); BossMob b = o.body; fade(b, 28);
        ServerPlayer p = nearest(b.position()); if (p != null) SagaEvents.happened(p, "dementor.fled");
    }
    @Override protected void magic(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {
        if (landed) { for (One o : ones) if (o.body == target && !spell.equals("bolt")) push(o, spell.startsWith("lumos") || spell.equals("incendio") ? 14 : 6); return; }
        float n = spell.equals("patronus") ? 55 : spell.equals("lumos_solem") ? 45 : 0; if (n == 0) return; sound(BossSounds.SILVER, p.position(), 1, 1);
        for (One o : ones) if (!o.gone && host < 0 && o.body.distanceTo(p) < 14 && looksAt(p, o.body.position().add(0, 1.5, 0), 50)) push(o, n);
    }
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) { for (One o : ones) if (o.body == on && host < 0) push(o, kind == Kind.MELEE ? 1 : 4); if (kind == Kind.MELEE && by != null && time % 3 == 0) hint(by, "patronus"); return 0; }
    @Override protected boolean borrows() { return phase < 4; }
    @Override protected void beaten() {}

    // ---------- the Host
    private void host() {
        host++; double r = Math.max(5, 19 - host * 0.032);
        for (One o : ones) { int i = ones.indexOf(o); double a = o.a + host * (0.012 + i % 3 * 0.003); Vec3 at = mid.add(Math.cos(a) * r, 2.2 + i % 4 * 1.7 + Math.sin(host * 0.05 + i) * 0.5, Math.sin(a) * r); o.body.setPos(at); o.body.face(mid, 30); o.body.loop(host % 80 < 50 ? "walk" : "drain"); }
        if (host % 20 == 0) { float n = host < 240 ? 0.5f : 1; for (ServerPlayer p : active()) { if (p.getHealth() > 4) drain(p, n); Fx.screen(p, "cold", 40); if (host % 60 == 0) sound(BossSounds.HEART, p.position(), 1, 0.8f); } for (int i = 0; i < 3; i++) warmth[i] = Math.max(12, warmth[i] - 3); }
        if (host == 200) say("fails", "ottilie", "afraid"); if (host == 300) for (ServerPlayer p : active()) Fx.screen(p, "low_light", 100);
        if (host == 400) charge();
    }
    /** Something silver, from the far shore. Later the players will know who sent it. */
    private void charge() {
        Vec3 from = center(Markers.has("story.far_shore") ? Markers.path("story.far_shore").get(0) : new BlockPos(205, 64, 171)); hp = 0; won(220); stag = mob(BossEntities.SILVER_STAG, from.add(0, 1, 0), 0); stag.heavy = false; stag.noPhysics = true; stag.loop("walk"); moodFrom = from; moodAt = time; sound(BossSounds.SILVER, from, 3, 0.8f); sky("cold", 60);
        Fx.cinematic(players(), List.of(cam(mid.add(-6, 2, -3), from.add(0, 2, 0), 0), cam(mid.add(-4, 2.4, -2), from.lerp(mid, 0.5).add(0, 2, 0), 60), cam(mid.add(-5, 3, -6), mid.add(0, 2, 0), 50)), () -> {});
    }
    private Vec3 moodFrom = Vec3.ZERO; private int moodAt;
    private void silver() {
        if (stag == null || stag.isRemoved()) return; int t = time - moodAt; double k = Math.min(1, t / 70.); Vec3 at;
        if (k < 1) { at = moodFrom.lerp(mid, k * k * (3 - 2 * k)); at = new Vec3(at.x, mid.y + 0.4 + Math.abs(Math.sin(t * 0.35)) * 0.5, at.z); } else { double a = (t - 70) * 0.09; at = mid.add(Math.cos(a) * 7, 0.6 + Math.abs(Math.sin(t * 0.35)) * 0.5, Math.sin(a) * 7); }
        Vec3 way = at.subtract(stag.position()); stag.face(stag.position().add(way.scale(20)), 40); stag.setPos(at); dots(ParticleTypes.END_ROD, at.add(0, 1.4, 0), 6, 0.6, 0.03);
        if (t > 60 && t % 6 == 0) for (One o : ones) if (!o.gone && (t > 130 || o.body.position().distanceTo(at) < 9)) { o.gone = true; o.body.removeTag("saga_dementor"); o.body.act("flee"); sound(BossSounds.GASP, o.body.position(), 1, 1.5f); Fx.burst(level, "sparkle", o.body.position().add(0, 1.5, 0), 0xFFDDE8F5, 2); fade(o.body, 28); break; }
        if (t == 150) { for (ServerPlayer p : players()) { p.heal(20); Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.empty(), Component.translatable("bosses.hogwarts_saga.dementors.silver"), "warm"), 60); } sound(BossSounds.SILVER, at, 2, 1.2f); }
        if (t > 190) { dots(ParticleTypes.END_ROD, at.add(0, 1.5, 0), 60, 0.8, 0.1); stag.discard(); }
    }
}
