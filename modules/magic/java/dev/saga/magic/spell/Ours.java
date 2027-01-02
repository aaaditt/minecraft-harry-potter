package dev.saga.magic.spell;

import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.*;

import java.util.*;

/** Base of our spells: names and icons in our namespace, rank of the subject that improves it, and one way to report a hit. */
public abstract class Ours extends Spell {
    public static final Map<String, Subject> SUBJECT = new LinkedHashMap<>();
    protected Ours(String id, Subject s, SpellStats stats) { super(id, stats); SUBJECT.put(id, s); }
    @Override public Component displayName() { return name(id()); }
    @Override public Identifier icon() { return iconOf(id()); }
    static Component name(String id) { return Component.translatable("spell.hogwarts_saga." + id); }
    static Identifier iconOf(String id) { return Saga.id("textures/gui/spell/" + id + ".png"); }
    protected int rank(Entity p) { return Mag.rank(p, SUBJECT.get(id())); }
    protected static int pick(int rank, int novice, int adept, int expert, int master) { return rank >= 4 ? master : rank == 3 ? expert : rank == 2 ? adept : novice; }
    protected static double pick(int rank, double novice, double adept, double expert, double master) { return rank >= 4 ? master : rank == 3 ? expert : rank == 2 ? adept : novice; }
    /** Shows and reports the hit; target or block may be null. */
    protected void landed(ServerPlayer p, LivingEntity target, BlockPos block, Vec3 at) { land(this, p, target, block, at); }
    static void land(Spell s, ServerPlayer p, LivingEntity target, BlockPos block, Vec3 at) { Fx.burst(p.level(), "hit." + s.id(), at, SpellPalette.of(s.id()).main(), 1); SagaEvents.SPELL_HIT.invoker().on(p, s.id(), target, block); }
    /** May this spell do harm to the target? Saga people, other players outside a duel and creative players are spared. */
    protected boolean foe(ServerPlayer p, LivingEntity t) { return may(this, p, t); }
    static boolean may(Spell s, Entity caster, LivingEntity t) { return t != caster && t.isAlive() && !Mag.person(t) && !(caster instanceof ServerPlayer p && t instanceof TamableAnimal a && a.isOwnedBy(p)) && !Summons.sameSide(caster, t) && SpellRules.canAffect(caster, t, s); }
    /** The creature or player looked at, or null. */
    /** Never somebody whom the caster cannot see: people of the story of other players. */
    protected static LivingEntity target(ServerPlayer p, double range) { LivingEntity t = SpellTargeting.ray(p.level(), p, range).target(); return t != null && t.broadcastToPlayer(p) ? t : null; }
    /** Foes in a cone before the caster, nearest first. */
    protected List<LivingEntity> cone(ServerPlayer p, double range, double cos) {
        Vec3 eye = p.getEyePosition(), look = p.getLookAngle();
        return Mag.near(p.level(), eye, range, e -> foe(p, e) && Mag.mid(e).subtract(eye).normalize().dot(look) >= cos && p.hasLineOfSight(e)).stream().sorted(Comparator.comparingDouble(e -> e.distanceToSqr(p))).toList();
    }

    /** A flying spell of ours. */
    public abstract static class Bolt extends ProjectileSpell {
        protected Bolt(String id, Subject s, SpellStats stats, float speed) { super(id, stats, speed); SUBJECT.put(id, s); }
        @Override public Component displayName() { return name(id()); }
        @Override public Identifier icon() { return iconOf(id()); }
        protected int rank(Entity p) { return Mag.rank(p, SUBJECT.get(id())); }
        /** The target passed all checks. owner may be a creature. */
        protected abstract void strike(ServerLevel l, Entity owner, LivingEntity t, Vec3 dir, int rank);
        @Override public void onHitEntity(ServerLevel l, SpellProjectileEntity x, Entity owner, LivingEntity t) { if (owner == null || owner instanceof ServerPlayer && may(this, owner, t) || !(owner instanceof ServerPlayer) && t != owner) strike(l, owner, t, x.getDeltaMovement().normalize(), rank(owner)); }
        /** Another victim close to the first. */
        protected LivingEntity next(ServerLevel l, Entity owner, LivingEntity first, double r) { return owner instanceof ServerPlayer ? Mag.nearest(l, Mag.mid(first), r, e -> e != first && may(this, owner, e) && Mag.hostileTo(e, (ServerPlayer) owner)) : null; }
    }
}
