package dev.saga.magic.spell;

import dev.saga.magic.Mag;
import net.minecraft.server.level.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.level.Level;

/** A conjured fighter: follows its caster, attacks what threatens or is attacked by them, needs nothing and drops nothing. */
public abstract class Helper extends PathfinderMob {
    private ServerPlayer owner;
    protected Helper(EntityType<? extends Helper> t, Level l) { super(t, l); xpReward = 0; }
    void serve(ServerPlayer p) { owner = p; }
    public ServerPlayer owner() { return owner; }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.15, true)); goalSelector.addGoal(3, new LookAtPlayerGoal(this, net.minecraft.world.entity.player.Player.class, 8)); }
    @Override protected void customServerAiStep(ServerLevel l) {
        super.customServerAiStep(l); if (owner == null || tickCount % 10 != 0) return;
        LivingEntity t = getTarget(); if (t != null && (!t.isAlive() || t == owner || Summons.sameSide(owner, t))) { setTarget(null); t = null; }
        if (t == null) { LivingEntity x = owner.getLastHurtMob(); if (x == null || !x.isAlive() || x.distanceTo(owner) > 24 || !Ours.may(Conjured.PIERTOTUM, owner, x)) x = Mag.nearest(l, owner.position(), 14, e -> Mag.hostileTo(e, owner) && Ours.may(Conjured.PIERTOTUM, owner, e) && hasLineOfSight(e)); if (x != null) setTarget(x); }
        if (getTarget() == null && distanceTo(owner) > 5) getNavigation().moveTo(owner, 1.1); if (distanceTo(owner) > 30 && owner.level() == l) snapTo(owner.position(), getYRot(), 0);
    }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return !(s.getEntity() instanceof net.minecraft.world.entity.player.Player) && super.hurtServer(l, s, a); }
    @Override protected boolean shouldDropLoot(ServerLevel l) { return false; }
    @Override public boolean removeWhenFarAway(double d) { return false; }
}
