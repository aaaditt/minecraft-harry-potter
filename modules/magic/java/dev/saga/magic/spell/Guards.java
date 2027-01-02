package dev.saga.magic.spell;

import com.magicwizard.entity.SpellProjectileEntity;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Control.Kind;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.server.level.*;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** The one place where this module changes damage: wards, sidestep, soft landings, reductions and bonus hits. */
public final class Guards {
    private Guards() {}
    public static final int WARD = 12, PERFECT = 5, WARD_COOLDOWN = 60;
    private static final Map<UUID, Integer> WARDS = new HashMap<>(), READY = new HashMap<>(), IMMUNE = new HashMap<>(), SOFT = new HashMap<>();
    /** Reductions asked in order: factor on the damage, 0 to cancel. */
    public interface Shield { float factor(ServerPlayer p, DamageSource s, float amount); }
    private static final List<Shield> SHIELDS = new ArrayList<>();
    public static void shield(Shield s) { SHIELDS.add(s); }
    private static boolean again;

    /** Raises the ward; false while it recovers. */
    public static boolean ward(ServerPlayer p) {
        UUID u = p.getUUID(); if (Mag.now() < READY.getOrDefault(u, 0) || Control.has(p, Kind.SILENCE)) return false;
        WARDS.put(u, Mag.now()); RAISED.put(u, Mag.now()); READY.put(u, Mag.now() + WARD_COOLDOWN); Fx.attach(p, "ward", WARD); return true;
    }
    public static boolean warded(ServerPlayer p) { return Mag.now() - WARDS.getOrDefault(p.getUUID(), -999) <= WARD; }
    private static boolean front(ServerPlayer p, Vec3 from) { return Mag.flat(from.subtract(p.position())).dot(Mag.flat(p.getLookAngle())) > 0.1; }
    public static boolean immune(ServerPlayer p) { return Mag.now() < IMMUNE.getOrDefault(p.getUUID(), 0); }
    public static void immune(ServerPlayer p, int ticks) { IMMUNE.put(p.getUUID(), Mag.now() + ticks); }
    /** No fall damage until the ground is reached, at most 20 s. */
    public static void softLanding(LivingEntity e) { SOFT.put(e.getUUID(), Mag.now() + 400); }

    /** A spell reaches a warded player. True if it went no further. */
    public static boolean meets(ServerPlayer p, Projectile x, Vec3 at) {
        if (!warded(p) || x.getOwner() == p || !front(p, at.subtract(x.getDeltaMovement().scale(2)))) return false;
        WARDS.remove(p.getUUID()); ServerLevel l = p.level();
        if (perfect(p)) {
            Entity from = x.getOwner(); Vec3 v = x.getDeltaMovement(); double speed = Math.max(0.8, v.length()); Vec3 back = from != null ? Mag.mid(from).subtract(x.position()).normalize().scale(speed) : v.scale(-1);
            x.setPos(p.getEyePosition().add(back.normalize().scale(0.8))); x.setDeltaMovement(back); x.setOwner(p); x.needsSync = true; Fx.burst(l, "ward_return", at, 0xFFFFE9B0, 1); returned(p);
        } else { Fx.burst(l, "hex_flash", at, 0xFF9CCBFF, 1); x.discard(); }
        return true;
    }
    /** The curse that kills reaches a player who looks at the caster behind a ward or Protego. True if it stops there. */
    public static boolean stopsCurse(ServerPlayer p, LivingEntity by) {
        if (!front(p, by.position()) || !warded(p) && !p.hasEffect(net.minecraft.world.effect.MobEffects.RESISTANCE)) return false;
        WARDS.remove(p.getUUID()); Fx.burst(p.level(), "ward_return", p.getEyePosition().add(p.getLookAngle()), 0xFF38E05A, 2); Skills.note(p, Subject.DEFENCE, "block_curse"); return true;
    }
    private static final Map<UUID, Integer> RAISED = new HashMap<>();
    private static boolean perfect(ServerPlayer p) { return Mag.now() - RAISED.getOrDefault(p.getUUID(), -999) <= PERFECT; }
    private static void returned(ServerPlayer p) {
        SagaEvents.happened(p, "ward.perfect"); SagaEvents.happened(p, "ward.return"); Skills.note(p, Subject.DEFENCE, "reflect");
        if (Mag.rank(p, Subject.DEFENCE) >= 3) Hooks.refund(p, "protego", 0.5);   // Expert: half of Protego comes back
    }

    static void init() {
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, src, amount) -> {
            if (again || src.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return true;
            if (src.is(DamageTypeTags.IS_FALL) && Mag.now() < SOFT.getOrDefault(e.getUUID(), 0)) { SOFT.remove(e.getUUID()); return false; }
            if (!(e instanceof ServerPlayer p)) return true;
            if (Mag.now() < IMMUNE.getOrDefault(p.getUUID(), 0)) return false;
            Entity from = src.getDirectEntity();
            if (from != null && from != p && !(from instanceof SpellProjectileEntity) && warded(p) && front(p, from.position())) {
                WARDS.remove(p.getUUID()); ServerLevel l = p.level(); boolean good = perfect(p); Fx.burst(l, good ? "ward_return" : "hex_flash", p.getEyePosition().add(p.getLookAngle()), 0xFF9CCBFF, 1);
                if (good) { if (from instanceof LivingEntity a) { Control.stagger(a, 20); Mag.push(a, Mag.flat(a.position().subtract(p.position())).scale(0.7).add(0, 0.2, 0)); SagaEvents.happened(p, "ward.perfect"); } else if (from instanceof Projectile x) { x.setDeltaMovement(x.getDeltaMovement().scale(-1)); x.setOwner(p); x.needsSync = true; returned(p); } }
                return false;
            }
            float f = 1; for (Shield s : SHIELDS) f *= s.factor(p, src, amount * f);
            if (f >= 0.999f) return true;
            if (f > 0.01f) { again = true; try { p.hurtServer(p.level(), src, amount * f); } finally { again = false; } }
            return false;
        });
        ServerLivingEntityEvents.AFTER_DAMAGE.register((e, src, base, taken, blocked) -> {
            if (again || !(e.level() instanceof ServerLevel l) || !(src.getEntity() instanceof ServerPlayer p) || taken <= 0) return;
            float more = 0;
            if (Control.has(e, Kind.FLOAT) && Mag.rank(p, Subject.CHARMS) >= 3) more += taken * 0.25f;
            if (Control.has(e, Kind.HANG) && Mag.rank(p, Subject.DUELLING) >= 3) more += taken * 0.25f;
            if (Control.end(e, Kind.CHARGED)) more += 4;
            if (Control.end(e, Kind.BRITTLE)) { more += 2; Fx.burst(l, "frost", Mag.mid(e), 0xFFBFEFFF, 1); }
            if (more > 0 && e.isAlive()) { again = true; try { Mag.hurt(l, e, p, more); } finally { again = false; } }
        });
    }
    static void tick(ServerPlayer p) { if (SOFT.containsKey(p.getUUID()) && p.onGround() && p.tickCount % 5 == 0) { SOFT.remove(p.getUUID()); } }
    static void forget(ServerPlayer p) { UUID u = p.getUUID(); for (var m : List.of(WARDS, READY, IMMUNE, SOFT, RAISED)) m.remove(u); }
    static void clear() { for (var m : List.of(WARDS, READY, IMMUNE, SOFT, RAISED)) m.clear(); }
    public static int wardLeft(ServerPlayer p) { return Math.max(0, READY.getOrDefault(p.getUUID(), 0) - Mag.now()); }
}
