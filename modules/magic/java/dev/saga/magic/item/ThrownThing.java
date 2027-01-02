package dev.saga.magic.item;

import dev.saga.magic.*;
import dev.saga.core.api.*;
import net.minecraft.core.particles.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.world.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.*;

import java.util.List;

/** A dungbomb in the air, and what it leaves. */
public final class ThrownThing extends ThrowableItemProjectile {
    public ThrownThing(EntityType<? extends ThrownThing> t, Level l) { super(t, l); }
    @Override protected Item getDefaultItem() { return MagicItems.DUNGBOMB; }
    @Override protected void onHit(HitResult r) { super.onHit(r); if (level() instanceof ServerLevel l) { stink(l, r.getLocation(), getOwner()); discard(); } }
    /** Lures and distracts whatever hunts by nose, and annoys everybody else. */
    static void stink(ServerLevel l, Vec3 at, Entity owner) {
        Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.dungbomb")), at, 1, 1); l.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, net.minecraft.world.item.ItemStackTemplate.fromNonEmptyStack(new ItemStack(MagicItems.DUNGBOMB))), at.x, at.y + 0.2, at.z, 18, 0.15, 0.1, 0.15, 0.14); AreaEffectCloud c = new AreaEffectCloud(l, at.x, at.y, at.z); c.setRadius(3); c.setDuration(200); c.setRadiusPerTick(-0.004f); c.setCustomParticle(new DustParticleOptions(0x7A7A30, 1.6f)); c.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 100)); c.addTag("saga_cloud"); if (owner instanceof LivingEntity o) c.setOwner(o); l.addFreshEntity(c);
        for (int i = 0; i < 10; i++) Mag.later(i * 20 + 1, () -> { if (c.isRemoved()) return; l.sendParticles(new DustColorTransitionOptions(0x8A8436, 0x3A2E16, 3.2f), at.x, at.y + 0.6, at.z, 14, 1.3, 0.5, 1.3, 0.01); l.sendParticles(new DustParticleOptions(0x14120C, 0.45f), at.x, at.y + 1.1, at.z, 7, 1.1, 0.5, 1.1, 0); for (LivingEntity e : Mag.near(l, at, 16, e -> e instanceof Mob && !Mag.boss(e) && !Mag.person(e))) { Mob m = (Mob) e; m.setTarget(null); m.getNavigation().moveTo(at.x, at.y, at.z, 1.1); } });
        LivingEntity who = Mag.nearest(l, at, 8, e -> Npcs.idOf(e) != null); if (who != null) Dialogue.subtitle(l.players().stream().filter(p -> p.distanceToSqr(at) < 400).toList(), new Dialogue.Line(who.getDisplayName(), Component.translatable("magic.hogwarts_saga.stink." + l.getRandom().nextInt(4)), "stern"), 60);
    }
    static final class Thrown extends MagicItems.Noted {
        Thrown(Properties p) { super(p); }
        @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
            if (!(l instanceof ServerLevel sl)) return InteractionResult.SUCCESS; ItemStack s = p.getItemInHand(h); ThrownThing t = new ThrownThing(MagicEntities.THROWN, l); t.setPos(p.getX(), p.getEyeY() - 0.1, p.getZ()); t.setOwner(p); t.setItem(s.copyWithCount(1)); t.shootFromRotation(p, p.getXRot(), p.getYRot(), 0, 1.1f, 1); sl.addFreshEntity(t);
            Mag.sound(sl, SoundEvents.SNOWBALL_THROW, p.position(), 0.6f, 0.7f); p.getCooldowns().addCooldown(s, 20); if (p instanceof ServerPlayer sp) Mag.spend(sp, s); return InteractionResult.SUCCESS_SERVER;
        }
    }
}
