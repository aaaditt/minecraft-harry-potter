package dev.saga.mastery;

import com.magicwizard.spell.ActiveSpells;
import com.magicwizard.spell.SpellTargeting;
import dev.saga.core.api.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;

/** A mandrake that screams or a snare seed that sprouts where it lands. */
public class ThrownPlant extends ThrowableItemProjectile {
    public ThrownPlant(EntityType<? extends ThrownPlant> t, Level l) { super(t, l); }
    public ThrownPlant(Level l, LivingEntity owner, ItemStack s) { super(Things.THROWN, owner, l, s); }
    @Override protected Item getDefaultItem() { return Things.MANDRAKE; }

    /** Whom plants act on: enemies, never people, players, pets or lesson figures. */
    static boolean foe(Entity e, Entity owner) { return e != owner && e instanceof LivingEntity l && l.isAlive() && !(e instanceof LessonActor) && (e instanceof Enemy || e instanceof Mob m && m.getTarget() != null) && Npcs.idOf(e) == null; }
    static boolean boss(Entity e) { return e.entityTags().contains("saga_boss") || SpellTargeting.isBoss(e); }

    @Override protected void onHit(HitResult r) {
        super.onHit(r);
        if (!(level() instanceof ServerLevel l)) return;
        boolean snare = getItem().is(Things.SNARE_SEED); ServerPlayer p = getOwner() instanceof ServerPlayer sp ? sp : null;
        int path = p == null ? 0 : Skills.getPath(p, Subject.HERBOLOGY); double reach = snare ? 3 : path == Skills.PATH_B ? 6 : 4; int hit = 0;
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(reach), x -> foe(x, getOwner()) && x.distanceTo(this) <= reach + 0.5)) {
            if (boss(e)) { e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 10, 2), getOwner()); continue; }
            hit++;
            if (snare) { e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 80, 9), getOwner()); e.setDeltaMovement(0, Math.min(0, e.getDeltaMovement().y), 0); if (p != null && path == Skills.PATH_B && Skills.getRank(p, Subject.HERBOLOGY) >= 4) e.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0), getOwner()); }
            else ActiveSpells.freeze(l, e, 40);
        }
        Fx.burst(l, snare ? "rope_wrap" : "note_sparks", position(), snare ? 0xFF4E7A30 : 0xFFF0D060, (float) reach / 2);
        Sessions.play(l, snare ? "mastery.vine_creak" : "mastery.mandrake_cry", position(), 1.2f, 1);
        if (!snare) for (ServerPlayer q : l.players()) if (q.distanceTo(this) < 6 && !q.getItemBySlot(EquipmentSlot.HEAD).is(Things.EARMUFFS)) q.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 20, 0));
        if (p != null && hit > 0 && !snare) Skills.note(p, Subject.HERBOLOGY, "mandrake_stun");
        discard();
    }
}
