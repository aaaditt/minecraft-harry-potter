package dev.saga.creatures;

import dev.saga.core.api.Fx;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Turns its back, glows, and fires. The warning lasts a second: stepping aside is always enough. */
abstract class Blaster extends Creature {
    private int aim, rest; protected ServerPlayer foe;
    protected Blaster(EntityType<? extends Blaster> t, Level l) { super(t, l); }
    protected abstract double range(); protected abstract float burn();
    /** Aims away from the target; the end that burns is behind. */
    protected boolean aiming() { return aim > 0; }
    protected void cancel() { aim = 0; rest = 80; base(""); }
    protected void aimAt(ServerPlayer p, int ticks) { if (aim > 0 || rest > 0) return; foe = p; aim = ticks; getNavigation().stop(); Vec3 d = position().subtract(p.position()); turn(d, 360); base("aim"); sound(CreatureSounds.FUSE, 1, 1); if (level() instanceof ServerLevel l) Fx.burst(l, "tell_step", position().add(d.normalize().scale(-range() * 0.55)), 0xFFE8E4D8, 1);}       // the same ring as in class: step aside
    protected void blastThink(ServerLevel l) {
        if (rest > 0) rest--; if (foe != null && (foe.isRemoved() || !target(foe) || distanceTo(foe) > range() * 3)) foe = null;
        if (aim == 0) return; getNavigation().stop(); Vec3 back = Vec3.directionFromRotation(0, getYRot() + 180), at = position().add(back.scale(getBbWidth() * 0.6)).add(0, getBbHeight() * 0.5, 0);
        if (aim % 4 == 0) l.sendParticles(ParticleTypes.SMALL_FLAME, at.x, at.y, at.z, 2, 0.1, 0.1, 0.1, 0.01); if (--aim > 0) return;
        base(""); act("blast"); rest = 70; sound(CreatureSounds.BLAST, 1.2f, 1); for (int i = 1; i <= 6; i++) { double r = range() * i / 6; Vec3 p = at.add(back.scale(r)); l.sendParticles(ParticleTypes.FLAME, p.x, p.y, p.z, 5 + i, 0.08 * i, 0.08 * i, 0.08 * i, 0.03); }
        for (ServerPlayer p : l.getEntitiesOfClass(ServerPlayer.class, getBoundingBox().inflate(range()), Creature::target)) { Vec3 d = p.position().add(0, 0.9, 0).subtract(at); double n = d.length(); if (n < range() && (n < 0.8 || d.dot(back) / n > 0.86) && hasLineOfSight(p)) { p.hurtServer(l, damageSources().mobAttack(this), burn()); p.igniteForSeconds(2); } }
        setDeltaMovement(getDeltaMovement().add(back.scale(-0.45)).add(0, 0.12, 0));
    }
}
