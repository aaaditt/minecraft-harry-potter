package dev.saga.magic.spell;

import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Control.Kind;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.Vec3;

import java.util.*;

import static dev.saga.core.api.Subject.*;

/** What Adept, Expert and Master add to FH's own spells, and the pairs in which they are the second half. */
final class FhRanks {
    private FhRanks() {}
    private static final Map<LivingEntity, Object[]> STATUES = new HashMap<>();   // petrified: caster, half time, end, rank
    private record Seed(SpellProjectileEntity x, ConfringoSpell spell, ServerPlayer p, Vec3 at, int until) {}
    private static final List<Seed> SEEDS = new ArrayList<>();
    private static boolean running;

    static void init() {
        SagaEvents.SPELL_HIT.register(SagaEvents.REWARD, (p, id, t, b) -> { if (running) return; running = true; try { if (t != null) hit(p, id, t); else block(p, id, b); } finally { running = false; } });
        SagaEvents.SPELL_CAST.register(SagaEvents.REWARD, (p, id) -> { if (id.equals("protego")) protego(p); });
    }
    private static void hit(ServerPlayer p, String id, LivingEntity t) {
        ServerLevel l = p.level(); int d = Mag.rank(p, DEFENCE), u = Mag.rank(p, DUELLING), c = Mag.rank(p, CHARMS), tr = Mag.rank(p, TRANSFIGURATION); Spell s = Mag.spell(id);
        Object[] st = STATUES.get(t); if (st != null && !id.equals("petrificus_totalus")) { float more = (int) st[3] >= 3 ? 4 : 0; if (id.equals("diffindo") && Combos.afterHit(p, id, t)) { more += 5; Fx.burst(l, "rubble", Mag.mid(t), 0xFFA9D8F2, 1.2f); } if (more > 0) { STATUES.remove(t); Mag.hurt(l, t, p, more); } }
        switch (id) {
            case "flipendo" -> { Flung.watch(t, p, d >= 2 ? 2 : 0, 0); if (d >= 3) Control.stagger(t, 10); if (d >= 4) for (LivingEntity e : Mag.near(l, Mag.mid(t), 3, e -> e != t && Mag.hostileTo(e, p) && Ours.may(s, p, e))) Mag.push(e, Mag.flat(e.position().subtract(p.position())).scale(0.9).add(0, 0.3, 0)); }
            case "diffindo" -> {
                if (tr >= 2) { LivingEntity e = Mag.nearest(l, Mag.mid(t), 4, x -> x != t && Mag.hostileTo(x, p) && Ours.may(s, p, x)); if (e != null) { Mag.hurt(l, e, p, 4); Fx.burst(l, "cut_strokes", Mag.mid(e), 0xFFF4F6FF, 1); } }
                if (tr >= 3 && t.isBlocking()) { t.stopUsingItem(); Mag.hurt(l, t, p, 4); } if (tr >= 4) Mag.later(12, () -> { if (t.isAlive()) { Mag.hurt(l, t, p, 2); Fx.burst(l, "cut_strokes", Mag.mid(t), 0xFFF4F6FF, 0.7f); } });
            }
            case "expelliarmus" -> { for (ItemEntity i : l.getEntitiesOfClass(ItemEntity.class, t.getBoundingBox().inflate(1.5), i -> i.getAge() < 3)) { if (u >= 4) i.setPickUpDelay(100); if (u >= 2) { Vec3 v = p.getEyePosition().subtract(i.position()); Mag.setMotion(i, v.normalize().scale(Math.min(1.3, 0.3 + v.length() * 0.09)).add(0, 0.25, 0)); if (u < 4) i.setPickUpDelay(12); } } if (u >= 3 && t.getMainHandItem().isEmpty()) Control.stagger(t, 20); }
            case "desmaius" -> { if (d >= 2 && t.isUsingItem()) t.stopUsingItem(); if (d >= 3) Control.stagger(t, 12); if (d >= 4) { LivingEntity e = Mag.nearest(l, Mag.mid(t).add(p.getLookAngle().scale(2.5)), 3, x -> x != t && Mag.hostileTo(x, p) && Ours.may(s, p, x)); if (e != null) { Mag.hurt(l, e, p, 0.5f); e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 100, 3)); Mag.push(e, Mag.flat(p.getLookAngle()).scale(1.1).add(0, 0.35, 0)); Fx.burst(l, "impact", Mag.mid(e), 0xFFF23B2E, 1); } } Flung.watch(t, p, 0, 0); }
            case "petrificus_totalus" -> { if (t.hasEffect(MobEffects.SLOWNESS)) { STATUES.put(t, new Object[]{p, Mag.now() + 70, Mag.now() + 140, u}); if (t.entityTags().contains("saga_casting") || t.isUsingItem()) Skills.note(p, DUELLING, "petrify_cast"); } }
            case "incendio" -> { if (c >= 2) t.addEffect(new MobEffectInstance(MobEffects.GLOWING, 100, 0, false, false)); if (c >= 3) for (int i = 10; i <= 60; i += 10) Mag.later(i, () -> Fx.burst(l, "web_burn", t.position().add(0, 0.2, 0), 0xFFFF7A1F, 0.4f)); if (c >= 4) { LivingEntity e = Mag.nearest(l, Mag.mid(t), 4, x -> x != t && Mag.hostileTo(x, p) && Ours.may(s, p, x)); if (e != null) { e.igniteForSeconds(4); Mag.hurt(l, e, p, 3); Fx.beam(l, "thread", Mag.mid(t), Mag.mid(e), 0xFFFF7A1F, 8); } } }
            default -> {}
        }
    }
    /** Diffindo on a chain: what hangs at its end falls down and hurts whoever stands there. Both are back after a minute. */
    private static void cut(ServerPlayer p, BlockPos b) {
        ServerLevel l = p.level(); if (!l.getBlockState(b).is(net.minecraft.tags.BlockTags.CHAINS) || !Mag.mayChange(p, b)) return; BlockPos end = b; for (int i = 0; i < 12 && l.getBlockState(end).is(net.minecraft.tags.BlockTags.CHAINS); i++) end = end.below();
        var s = l.getBlockState(end); if (s.isAir() || s.hasBlockEntity() || s.isCollisionShapeFullBlock(l, end) && !l.getBlockState(end.below()).isAir()) return; var air = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
        if (!TempBlocks.put(l, end, air, 1200, "cut")) return; TempBlocks.put(l, b, air, 1200, "cut"); int floor = 0; while (floor < 40 && l.getBlockState(end.below(floor + 1)).getCollisionShape(l, end.below(floor + 1)).isEmpty()) floor++; final BlockPos from = end, down = end.below(floor);
        Fx.burst(l, "cut_strokes", Vec3.atCenterOf(b), 0xFFF4F6FF, 1); for (int i = 0; i <= floor; i += 2) { final BlockPos at = from.below(i); Mag.later(1 + (int) Math.sqrt(i * 25), () -> l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK, s), at.getX() + 0.5, at.getY() + 0.5, at.getZ() + 0.5, 8, 0.2, 0.3, 0.2, 0)); }
        Mag.later(3 + (int) Math.sqrt(floor * 25), () -> { Vec3 at = Vec3.atBottomCenterOf(down); Fx.burst(l, "rubble", at, 0xFF8A8F98, 1); Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.chandelier")), at, 1.2f, 1); for (LivingEntity e : Mag.near(l, at, 1.8, e -> Mag.hostileTo(e, p))) Mag.hurt(l, e, p, 6); }); Skills.note(p, TRANSFIGURATION, "cut_rope");
    }
    private static void block(ServerPlayer p, String id, BlockPos b) {
        if (b != null && id.equals("diffindo")) cut(p, b); if (b == null || !id.equals("incendio")) return; var s = p.level().getBlockState(b);
        if ((s.getBlock() instanceof net.minecraft.world.level.block.AbstractCandleBlock || s.getBlock() instanceof net.minecraft.world.level.block.CampfireBlock) && s.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.LIT) && s.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.LIT)) { var set = Mag.sub(Mag.data(p), "candles"); if (set.size() < 10) { set.putBoolean(Long.toString(b.asLong()), true); Mag.dirty(p); if (set.size() >= 10) Skills.note(p, CHARMS, "candles"); } }
        // burning a web that holds somebody
        for (LivingEntity e : Mag.near(p.level(), Vec3.atCenterOf(b), 2.5, e -> Mag.friend(e, p) && Control.has(e, Kind.ROOT))) { Control.end(e, Kind.ROOT); Skills.note(p, HERBOLOGY, "save_web"); }
    }
    /** At Adept Confringo waits on a wall for a foe, at most a second and a half. True if it waits. */
    static boolean waits(SpellProjectileEntity x, ConfringoSpell spell, Vec3 at) {
        if (!(x.getOwner() instanceof ServerPlayer p) || Mag.rank(p, DUELLING) < 2 || foe(p, spell, at)) return false;
        SEEDS.add(new Seed(x, spell, p, at, Mag.now() + 30)); x.setDeltaMovement(Vec3.ZERO); return true;
    }
    private static boolean foe(ServerPlayer p, Spell s, Vec3 at) { return Mag.nearest(p.level(), at, 3, e -> Mag.hostileTo(e, p) && Ours.may(s, p, e)) != null; }
    /** After Confringo went off: the pair with Leviosa, and a Master's smoke. */
    static void blast(ServerPlayer p, Vec3 at) {
        ServerLevel l = p.level(); for (LivingEntity e : Mag.near(l, at, 3.5, e -> e != p && !Mag.friend(e, p) && !Mag.person(e))) { if (Combos.afterHit(p, "confringo", e) || Control.has(e, Kind.FLOAT)) { Mag.hurt(l, e, p, 4 * Combos.power(p)); Mag.push(e, e.position().subtract(at).normalize().scale(0.8).add(0, 0.2, 0)); } if (Mag.rank(p, DUELLING) >= 4) Control.give(e, Kind.BLIND, 40); }
        if (Mag.rank(p, DUELLING) >= 4) Fx.burst(l, "smoke_apparate", at, 0xFF5A5A5A, 2);
    }
    private static void protego(ServerPlayer p) { if (Mag.rank(p, DEFENCE) >= 4) for (LivingEntity f : Mag.near(p.level(), p.position(), 5, e -> e instanceof ServerPlayer && e != p)) ActiveSpells.startProtego(p.level(), (ServerPlayer) f, 160); }
    static void tick() {
        for (Seed s : List.copyOf(SEEDS)) { ServerLevel l = s.p.level(); if (s.x.level() != l) { SEEDS.remove(s); continue; } if (Mag.now() < s.until && !foe(s.p, s.spell, s.at)) { if (Mag.now() % 5 == 0) Fx.burst(l, "sparkle", s.at, 0xFFFFB020, 0.4f); continue; } SEEDS.remove(s); CastContext.with(s.p, () -> { s.spell.explode(l, s.x, s.p, s.at); }); Fx.burst(l, "hit.confringo", s.at, 0xFFFFB020, 1); blast(s.p, s.at); for (LivingEntity e : Mag.near(l, s.at, 3, e -> Mag.hostileTo(e, s.p))) SagaEvents.SPELL_HIT.invoker().on(s.p, "confringo", e, null); }
        for (var it = STATUES.entrySet().iterator(); it.hasNext(); ) { var e = it.next(); Object[] v = e.getValue(); LivingEntity t = e.getKey(); if (t.isRemoved() || !t.isAlive() || Mag.now() >= (int) v[2]) { it.remove(); continue; } if (Mag.now() == (int) v[1] && (int) v[3] >= 4) { ServerPlayer p = (ServerPlayer) v[0]; LivingEntity n = Mag.nearest(p.level(), t.position(), 5, x -> x != t && Mag.hostileTo(x, p) && !Mag.boss(x) && !Mag.person(x)); if (n != null) { ActiveSpells.freeze(p.level(), n, 70); Fx.beam(p.level(), "thread", Mag.mid(t), Mag.mid(n), 0xFFA9D8F2, 10); } } }
    }
    static void clear() { SEEDS.clear(); STATUES.clear(); }
}
