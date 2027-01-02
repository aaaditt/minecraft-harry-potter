package dev.saga.mastery;

import com.magicwizard.entity.*;
import dev.saga.core.api.*;
import dev.saga.mastery.lesson.V;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Rank effects that need no hook in FH: astronomy, creatures, defence. The rest is read by magic, creatures and bosses through Skills (NOTES.md). */
final class Perks {
    private Perks() {}
    private static final Map<UUID, Integer> LAST_CAST = new HashMap<>(), BOW = new HashMap<>(), FIGHT = new HashMap<>(), SWOOP = new HashMap<>(), SHIELD = new HashMap<>(); private static final Map<UUID, Object[]> SIGHT = new HashMap<>(); private static final Map<UUID, UUID> TARGET = new HashMap<>();
    private static final List<Swoop> SWOOPS = new ArrayList<>(); private static boolean shortening;
    private static int now(ServerPlayer p) { return p.level().getServer().getTickCount(); }

    static void cast(ServerPlayer p) { LAST_CAST.put(p.getUUID(), now(p)); }
    /** Astronomy Expert: ten quiet seconds, then a quick spell. */
    static boolean aligned(ServerPlayer p) { return Data.of(p).get(Subject.ASTRONOMY).rank >= 3 && now(p) - LAST_CAST.getOrDefault(p.getUUID(), -9999) > 200; }
    /** Astronomy Master: the first five seconds in which a boss asks for it, once per fight. */
    static boolean clearSight(ServerPlayer p) {
        if (Data.of(p).get(Subject.ASTRONOMY).rank < 4) return false; var f = Bosses.fightOf(p); if (f == null) return false;
        Object[] x = SIGHT.get(p.getUUID()); if (x == null || x[0] != f) { SIGHT.put(p.getUUID(), x = new Object[]{f, now(p)}); Fx.screen(p, "felix", 100); } return now(p) - (int) x[1] < 100;
    }
    static void forget(ServerPlayer p) { UUID u = p.getUUID(); LAST_CAST.remove(u); BOW.remove(u); FIGHT.remove(u); SWOOP.remove(u); SHIELD.remove(u); SIGHT.remove(u); TARGET.remove(u); }
    static void clear() { for (Swoop s : SWOOPS) s.bird.discard(); SWOOPS.clear(); LAST_CAST.clear(); BOW.clear(); FIGHT.clear(); SWOOP.clear(); SHIELD.clear(); SIGHT.clear(); TARGET.clear(); }

    /** Defence shortens what Crucio leaves behind. */
    static boolean effect(MobEffectInstance e, LivingEntity who) {
        if (shortening || !(who instanceof ServerPlayer p) || !(e.is(MobEffects.WITHER) || e.is(MobEffects.SLOWNESS)) || e.isInfiniteDuration() || e.getDuration() < 40 || !Saga.inHogwarts(p)) return true;
        double f = Xp.curse(Skills.getRank(p, Subject.DEFENCE)); if (f >= 1) return true;
        shortening = true; try { p.addEffect(new MobEffectInstance(e.getEffect(), Math.max(1, (int) (e.getDuration() * f)), e.getAmplifier(), e.isAmbient(), e.isVisible(), e.showIcon())); } finally { shortening = false; } return false;
    }
    static boolean dark(Entity e) { return e instanceof DementorEntity || e instanceof AcromantulaEntity || e instanceof WizardEntity w && w.isDeathEaterLook() || e.is(net.minecraft.tags.EntityTypeTags.UNDEAD); }
    /** Hunter: a little more to creatures of the dark. */
    static void hit(ServerPlayer p, String spell, LivingEntity t) {
        fight(p, t); if (t != null && !"bolt".equals(spell) && Skills.getPath(p, Subject.DEFENCE) == Skills.PATH_B && dark(t) && t.isAlive() && !ThrownPlant.boss(t)) Teachers.later(p, 1, () -> { if (t.isAlive() && t.level() == p.level()) { t.setInvulnerableTime(0); t.hurtServer(p.level(), p.damageSources().indirectMagic(p, p), 1); } });
    }
    static void fight(ServerPlayer p, LivingEntity t) { if (t != null && t instanceof Enemy) { FIGHT.put(p.getUUID(), now(p)); TARGET.put(p.getUUID(), t.getUUID()); } }

    /** Every two ticks: a practised bow. FH needs 40 ticks, the rank makes it 32, 28, 24, 20. */
    static void bows(MinecraftServer s) {
        for (ServerPlayer p : s.getPlayerList().getPlayers()) {
            if (!p.isShiftKeyDown() || p.isPassenger() || Sessions.of(p) != null) { BOW.remove(p.getUUID()); continue; } int r = Skills.getRank(p, Subject.CREATURES); if (r == 0) continue;
            HippogriffEntity h = null; for (HippogriffEntity x : p.level().getEntitiesOfClass(HippogriffEntity.class, p.getBoundingBox().inflate(6), x -> !x.trusts(p) && !x.isAngry())) if (p.getViewVector(1).dot(new Vec3(x.getX(), x.getY(0.6), x.getZ()).subtract(p.getEyePosition()).normalize()) > 0.8) h = x;
            if (h == null) BOW.remove(p.getUUID()); else if (BOW.merge(p.getUUID(), 2, Integer::sum) >= 40 * Xp.bow(r)) { BOW.remove(p.getUUID()); h.trust(p); }
        }
    }
    private static final net.minecraft.resources.Identifier MOUNT = Saga.id("mastery_mount");
    /** Every ten ticks. */
    static void slow(MinecraftServer s) {
        for (ServerPlayer p : s.getPlayerList().getPlayers()) {
            if (!Saga.inHogwarts(p)) continue; Data d = Data.of(p); ServerLevel l = p.level();
            if (d.get(Subject.ASTRONOMY).rank >= 2) { int time = SchoolTime.get(p); if (time > 13000 && time < 23500 && l.canSeeSky(p.blockPosition())) p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 260, 0, true, false, false)); }
            int c = d.get(Subject.CREATURES).rank;
            if (c >= 3 && p.getVehicle() instanceof HippogriffEntity h) {
                boost(h, Attributes.MAX_HEALTH, 0.2); boost(h, Attributes.MOVEMENT_SPEED, 0.1); boost(h, Attributes.FLYING_SPEED, 0.1);
                if (c >= 4 && d.get(Subject.CREATURES).path == 1 && now(p) >= SHIELD.getOrDefault(p.getUUID(), 0)) { SHIELD.put(p.getUUID(), now(p) + 1200); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 200, 1, true, false, true)); Fx.attach(p, "shield", 40); }
            }
            if (c >= 3) for (AcromantulaEntity a : l.getEntitiesOfClass(AcromantulaEntity.class, p.getBoundingBox().inflate(20), a -> a.getTarget() == p && a.getLastHurtByMob() != p && a.distanceTo(p) > 4 && !a.entityTags().contains("saga_boss"))) a.setTarget(null);
            if (c >= 4) companion(p, l);
            if (d.get(Subject.HERBOLOGY).rank >= 4 && d.get(Subject.HERBOLOGY).path == 1 && s.getTickCount() % 100 < 10 && calm(p)) for (ServerPlayer f : Saga.party(s)) if (f.level() == l && f.distanceTo(p) < 8 && f.isAlive() && f.getHealth() < f.getMaxHealth() && calm(f)) f.heal(1);
        }
    }
    /** Ten seconds without hitting an enemy or being hit by one, and no boss. */
    private static boolean calm(ServerPlayer p) { return now(p) - FIGHT.getOrDefault(p.getUUID(), -9999) > 200 && (p.getLastHurtByMob() == null || p.tickCount - p.getLastHurtByMobTimestamp() > 200) && Bosses.fightOf(p) == null; }
    private static void boost(LivingEntity e, net.minecraft.core.Holder<Attribute> a, double x) { AttributeInstance i = e.getAttribute(a); if (i != null && !i.hasModifier(MOUNT)) i.addTransientModifier(new AttributeModifier(MOUNT, x, AttributeModifier.Operation.ADD_MULTIPLIED_BASE)); }

    // ---- Creatures Master: a hippogriff comes down on your enemy every 20 s, outdoors
    private static final class Swoop { HippogriffEntity bird; LivingEntity target; ServerPlayer p; V from; int t; }
    private static void companion(ServerPlayer p, ServerLevel l) {
        UUID u = p.getUUID(); if (now(p) - FIGHT.getOrDefault(u, -9999) > 100 || now(p) < SWOOP.getOrDefault(u, 0) || Bosses.fightOf(p) != null || !(l.getEntity(TARGET.get(u)) instanceof LivingEntity t) || !t.isAlive() || t.distanceTo(p) > 24 || !l.canSeeSky(t.blockPosition().above())) return;
        HippogriffEntity h = ModEntities.HIPPOGRIFF.create(l, EntitySpawnReason.EVENT); if (h == null) return; SWOOP.put(u, now(p) + 400);
        Swoop w = new Swoop(); w.bird = h; w.target = t; w.p = p; w.from = Sessions.v(t.position()).add(Sessions.v(p.getLookAngle()).flat().norm().mul(-14)).add(0, 13, 0); h.setNoAi(true); h.setNoGravity(true); h.setPermanentlyInvulnerable(true); ServerArena.mark(h); h.snapTo(w.from.x(), w.from.y(), w.from.z()); l.addFreshEntity(h); SWOOPS.add(w); Sessions.play(l, "mastery.beast_alert", h.position(), 1.4f, 0.8f);
    }
    static void swoops() {
        for (Swoop w : List.copyOf(SWOOPS)) {
            w.t++; V hit = Sessions.v(w.target.position()).add(0, 0.8, 0), out = hit.add(hit.sub(w.from).flat()).add(0, 13, 0); double k = w.t / 24.0; V at = k <= 1 ? w.from.lerp(hit, k * k) : hit.lerp(out, Math.min(1, (k - 1) * 1.2)); V go = at.sub(Sessions.v(w.bird.position())); w.bird.setYRot((float) go.yaw()); w.bird.setYBodyRot((float) go.yaw()); w.bird.setYHeadRot((float) go.yaw()); w.bird.setPos(at.x(), at.y(), at.z());
            if (w.t == 24 && w.target.isAlive() && w.target.level() == w.p.level()) { w.target.hurtServer(w.p.level(), w.p.damageSources().playerAttack(w.p), 6); w.target.push(go.x() * 0.8, 0.45, go.z() * 0.8); Fx.burst(w.p.level(), "feather_light", w.target.position().add(0, 1, 0), 0xFFE8DCC0, 1.5f); }
            if (w.t > 46 || w.bird.isRemoved()) { w.bird.discard(); SWOOPS.remove(w); }
        }
    }
    /** Companion path: the niffler digs up a coin whenever the story moves on; a Master is also shown the nearest secret. */
    static void stage(MinecraftServer s) { for (ServerPlayer p : StoryMode.followers(s)) if (Data.of(p).get(Subject.CREATURES).path == 2) { Rewards.give(p, "knuts*29"); if (Data.of(p).get(Subject.CREATURES).rank >= 4) Teachers.later(p, 200, () -> { if (Saga.inHogwarts(p) && Sessions.of(p) == null) Secrets.point(p); }); } }
}
