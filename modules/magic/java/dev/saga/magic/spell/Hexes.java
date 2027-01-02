package dev.saga.magic.spell;

import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Control.Kind;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;

import java.util.*;

import static dev.saga.core.api.Subject.*;

/** What stops, turns, binds or breaks somebody. */
final class Hexes {
    private Hexes() {}
    static final Ours.Bolt SILENCIO = new Ours.Bolt("silencio", CHARMS, SpellStats.of(15).with("duration_seconds", 4), 1.7f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) {
            LivingEntity second = r >= 4 ? next(l, o, t, 5) : null;
            for (LivingEntity e : second == null ? List.of(t) : List.of(t, second)) { int n = r >= 2 ? 100 : 80; Control.stagger(e, 5); if (!Control.give(e, Kind.SILENCE, n)) continue; if (r >= 3) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, Mag.boss(e) ? n / 4 : n, 1)); if (!e.isSilent()) { Control.mark(e, Control.HUSHED, true); e.setSilent(true); Mag.later(n, () -> { e.setSilent(false); e.removeTag(Control.HUSHED); }); } }
        }
    };
    static final Ours.Bolt INCARCEROUS = new Ours.Bolt("incarcerous", DEFENCE, SpellStats.of(18).with("duration_seconds", 4), 1.6f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) {
            LivingEntity second = r >= 4 ? next(l, o, t, 6) : null;
            for (LivingEntity e : second == null ? List.of(t) : List.of(t, second)) { int n = r >= 2 ? 100 : 80; if (Control.give(e, Kind.ROOT, n)) { Fx.burst(l, "rope_wrap", Mag.mid(e), SpellPalette.of(id()).main(), Math.max(0.6f, e.getBbHeight() * 0.6f)); if (r >= 3) Control.give(e, Kind.SILENCE, n); } }
        }
    };
    static final Ours.Bolt LEVICORPUS = new Ours.Bolt("levicorpus", DUELLING, SpellStats.of(14).with("duration_seconds", 2.5), 1.8f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) {
            int n = r >= 2 ? 60 : 50; Control.give(t, Kind.HANG, n); if (t.getMaxHealth() >= 40) Control.give(t, Kind.CHARGED, 160);
            if (r >= 4 && !Mag.boss(t) && !(t instanceof ServerPlayer)) { ItemStack s = t.getMainHandItem(); if (!s.isEmpty()) { t.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY); t.spawnAtLocation(l, s); } }
        }
    };
    static final Ours.Bolt TARANTALLEGRA = new Ours.Bolt("tarantallegra", DUELLING, SpellStats.of(14).with("duration_seconds", 3), 1.6f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) {
            LivingEntity second = r >= 3 ? next(l, o, t, 5) : null; int n = r >= 2 ? 80 : 60;
            for (LivingEntity e : second == null ? List.of(t) : List.of(t, second)) { Control.give(e, Kind.DANCE, n); if (r >= 4) for (int i = 0; i < n; i += 8) { int k = i; Mag.later(i + 1, () -> { if (Control.has(e, Kind.DANCE)) Mag.sound(l, net.minecraft.sounds.SoundEvents.NOTE_BLOCK_FLUTE.value(), e.position(), 0.7f, new float[]{1, 1.26f, 1.5f, 1.26f, 1.68f, 1.5f, 1.12f, 1.33f}[k / 8 % 8]); }); } }
        }
    };
    static final Ours.Bolt REDUCTO = new Ours.Bolt("reducto", DUELLING, SpellStats.of(7).with("damage", 7), 3f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) {
            if (t instanceof ServerPlayer p) ActiveSpells.breakProtego(p); if (t.isBlocking()) t.stopUsingItem(); float d = (float) (r >= 2 ? Math.max(8, stats().value("damage")) : stats().value("damage")); if (t.entityTags().contains(Summons.TAG)) { Summons.dismiss(t); return; }
            Mag.hurt(l, t, o, d); if (r >= 4 && Mag.boss(t)) t.addTag("saga_armour_broken");
            if (r >= 3 && o instanceof ServerPlayer p) Mag.near(l, Mag.mid(t).add(dir.scale(2.5)), 2.5, e -> e != t && Ours.may(this, o, e)).stream().findFirst().ifPresent(e -> { Mag.hurt(l, e, o, d); Ours.land(this, p, e, null, Mag.mid(e)); });
        }
        @Override public void onHitBlock(ServerLevel l, com.magicwizard.entity.SpellProjectileEntity x, Entity o, BlockHitResult h) { TempBlocks.restore(l, h.getBlockPos(), 2, "duro"); }
    };
    static final Ours.Bolt BOMBARDA = new Ours.Bolt("bombarda", TRANSFIGURATION, SpellStats.of(10).with("damage", 5).with("radius", 4), 1.3f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) {}
        @Override public void onImpact(ServerLevel l, com.magicwizard.entity.SpellProjectileEntity x, Entity o, Vec3 at) {
            int r = rank(o); double rad = 4; float d = (float) (r >= 3 ? 7 : r >= 2 ? 6 : 5); BlockPos c = BlockPos.containing(at);
            for (LivingEntity t : Mag.near(l, at, rad, e -> o instanceof ServerPlayer ? Ours.may(this, o, e) : e != o)) { double k = 1 - Math.sqrt(t.distanceToSqr(at)) / rad; Mag.hurt(l, t, o, (float) (d * (0.5 + 0.5 * k))); Mag.push(t, Mag.flat(t.position().subtract(at)).scale(0.6 + k).add(0, 0.45, 0)); if (o instanceof ServerPlayer p) Flung.watch(t, p, 0, 0); }
            if (o instanceof ServerPlayer p) for (BlockPos b : BlockPos.betweenClosed(c.offset(-2, -2, -2), c.offset(2, 2, 2))) if (b.closerToCenterThan(at, 2.3) && (l.getBlockState(b).is(SagaSpells.FRAGILE) || TempBlocks.is(l, b, "duro")) && Mag.mayChange(p, b)) { if (Saga.inHogwarts(p)) { if (!TempBlocks.restore(l, b.immutable())) TempBlocks.put(l, b, Blocks.AIR.defaultBlockState(), 1200, "broken"); } else l.destroyBlock(b.immutable(), true, p); }
            Fx.shake(l, at, 0.35f, 14);
        }
    };
    static final Ours.Bolt VERA_VERTO = new Ours.Bolt("vera_verto", TRANSFIGURATION, SpellStats.of(30).with("duration_seconds", 5), 1.6f) {
        @Override protected void strike(ServerLevel l, Entity o, LivingEntity t, Vec3 dir, int r) { if (Mag.boss(t)) Control.stagger(t, 10); else if (t.getMaxHealth() <= 20 && t instanceof Mob m && o instanceof ServerPlayer p) Turned.turn(l, p, m, pick4(r, 100, 120, 160, 200)); else if (o instanceof ServerPlayer p) Mag.say(p, "too_strong"); }
    };
    private static int pick4(int r, int a, int b, int c, int d) { return r >= 4 ? d : r == 3 ? c : r == 2 ? b : a; }

    static final Ours RELASHIO = new Ours("relashio", DEFENCE, SpellStats.of(8)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity aimed = target(p, 14); Set<LivingEntity> who = new LinkedHashSet<>(); boolean grabber = aimed != null && !Mag.friend(aimed, p) && Mag.hostileTo(aimed, p); if (aimed != null && !grabber) who.add(aimed); else who.add(p);
            if (r >= 4) who.addAll(Mag.near(l, p.position(), 4, e -> Mag.friend(e, p) || e == p));
            for (LivingEntity e : who) {
                boolean held = Control.free(e, Kind.ROOT, Kind.SLOW, Kind.HANG, Kind.STAGGER) | Charms.webs(l, p, e.blockPosition(), 1) | e.removeEffect(MobEffects.SLOWNESS) | e.removeEffect(MobEffects.LEVITATION); if (e.getVehicle() instanceof Enemy) { e.stopRiding(); held = true; }
                if (r >= 3) Control.give(e, Kind.GRIPLESS, 100); if (held && !(e instanceof ServerPlayer)) Skills.note(p, HERBOLOGY, "free_creature");
                for (LivingEntity a : Mag.near(l, e.position(), 3, a -> a != e && Mag.hostileTo(a, p) && foe(p, a))) { Control.stagger(a, 10); if (r >= 2) Mag.push(a, Mag.flat(a.position().subtract(e.position())).scale(0.8).add(0, 0.25, 0)); } landed(p, e, null, Mag.mid(e));
            }
            if (grabber) { Control.stagger(aimed, 10); aimed.ejectPassengers(); landed(p, aimed, null, Mag.mid(aimed)); } else { BlockHitResult h = Mag.aim(p, 14, false); if (h.getType() == HitResult.Type.BLOCK) SagaEvents.SPELL_HIT.invoker().on(p, id(), null, h.getBlockPos()); } return true;
        }
    };
    static final Ours RIDDIKULUS = new Ours("riddikulus", DEFENCE, SpellStats.of(4)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = target(p, 16); if (t == null || !foe(p, t)) { Mag.say(p, "nobody_there"); return false; }
            for (LivingEntity e : r >= 4 ? Mag.near(l, t.position(), 5, e -> e == t || Mag.hostileTo(e, p) && foe(p, e)) : List.of(t)) { Control.give(e, Kind.LAUGH, r >= 3 ? 40 : r >= 2 ? 30 : 20); landed(p, e, null, Mag.mid(e)); } return true;
        }
    };
    static final Ours OBLIVIATE = new Ours("obliviate", CHARMS, SpellStats.of(25)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = target(p, 14); if (t == null || !foe(p, t) || !(t instanceof Mob)) { Mag.say(p, "nobody_there"); return false; } List<LivingEntity> all = new ArrayList<>(List.of(t)); if (r >= 3) { LivingEntity n = Mag.nearest(l, t.position(), 5, e -> e != t && e instanceof Mob && Mag.hostileTo(e, p) && foe(p, e)); if (n != null) all.add(n); }
            for (LivingEntity e : all) { Control.give(e, Kind.CALM, r >= 2 ? 600 : 400); e.setLastHurtByMob(null); if (e instanceof Mob m && r >= 4) { Vec3 away = e.position().add(Mag.flat(e.position().subtract(p.position())).scale(14)); m.getNavigation().moveTo(away.x, away.y, away.z, 0.8); } landed(p, e, null, Mag.mid(e)); } return true;
        }
    };
    static final Ours ENGORGIO = new Ours("engorgio", CHARMS, SpellStats.of(20)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); BlockHitResult h = Mag.aim(p, 8, false); LivingEntity t = target(p, 12); if (t != null && !Mag.friend(t, p) && t instanceof Enemy) { Mag.say(p, "better_not"); return false; }
            if (t == null && h.getType() == HitResult.Type.BLOCK && dev.saga.magic.secret.Secrets.wants(p, h.getBlockPos(), id())) { landed(p, null, h.getBlockPos(), h.getLocation()); return true; }
            LivingEntity who = t == null ? p : t; Control.give(who, Kind.LARGE, r >= 2 ? 240 : 200, r >= 3 ? 1.8f : 1.6f); if (r >= 4) Control.bonusHealth(who, 4); landed(p, who == p ? null : who, null, Mag.mid(who)); return true;
        }
    };
    static final Ours REDUCIO = new Ours("reducio", CHARMS, SpellStats.of(20)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = target(p, 12); if (t != null && !Mag.friend(t, p) && !foe(p, t)) t = null; LivingEntity who = t == null ? p : t; Control.give(who, Kind.SMALL, r >= 4 ? 240 : r >= 2 ? 200 : 160, r >= 3 ? 0.49f : 0.5f); landed(p, who == p ? null : who, null, Mag.mid(who)); return true;
        }
    };

    // ---- Impedimenta: a written line on the ground
    private static final class Line { ServerLevel l; Vec3 at, along; UUID by; int until, left; boolean trips; final Set<UUID> seen = new HashSet<>(); }
    private static final List<Line> LINES = new ArrayList<>();
    static final Ours IMPEDIMENTA = new Ours("impedimenta", DEFENCE, SpellStats.of(10)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = target(p, 16); if (t != null && foe(p, t)) { Control.stagger(t, 12); Control.give(t, Kind.SLOW, 80); landed(p, t, null, Mag.mid(t)); }
            Vec3 at = t != null ? t.position() : Mag.aim(p, 14, false).getLocation(); BlockHitResult g = l.clip(new net.minecraft.world.level.ClipContext(at.add(0, 0.5, 0), at.add(0, -8, 0), net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, p)); if (g.getType() == HitResult.Type.MISS) return t != null; at = g.getLocation();
            Vec3 d = Mag.flat(p.getLookAngle()); Line n = new Line(); n.l = l; n.at = at; n.along = new Vec3(-d.z, 0, d.x); n.by = p.getUUID(); n.until = Mag.now() + 240; n.left = r >= 2 ? 5 : 3; n.trips = r >= 3; List<Line> mine = LINES.stream().filter(x -> x.by.equals(n.by)).toList(); if (mine.size() >= (r >= 4 ? 2 : 1)) LINES.remove(mine.get(0)); LINES.add(n);
            Fx.burst(l, "glyph_line", at.add(0, 0.05, 0), SpellPalette.of(id()).main(), 1.6f); return true;
        }
    };
    static void lines() {
        for (Line n : List.copyOf(LINES)) {
            if (Mag.now() > n.until || n.left <= 0) { LINES.remove(n); continue; } if (Mag.now() % 30 == 0) for (int i = -1; i <= 1; i++) Fx.burst(n.l, "runes", n.at.add(n.along.scale(i * 1.8)).add(0, 0.1, 0), SpellPalette.of("impedimenta").main(), 0.4f);
            ServerPlayer p = n.l.getServer().getPlayerList().getPlayer(n.by); if (p == null) { LINES.remove(n); continue; }
            for (LivingEntity e : Mag.near(n.l, n.at, 3.4, e -> !n.seen.contains(e.getUUID()) && Mag.hostileTo(e, p) && Ours.may(IMPEDIMENTA, p, e))) { Vec3 d = e.position().subtract(n.at); if (Math.abs(d.x * n.along.z - d.z * n.along.x) > 0.7 || Math.abs(d.y) > 1.5) continue; n.seen.add(e.getUUID()); n.left--; Control.give(e, Kind.SLOW, 80); if (n.trips) Control.stagger(e, 12); Ours.land(IMPEDIMENTA, p, e, null, e.position().add(0, 0.2, 0)); if (n.left <= 0) break; }
        }
    }
    static void clear() { LINES.clear(); Turned.clear(); }

    /** Vera Verto: the creature waits unseen inside a small animal. */
    static final class Turned {
        private record One(Mob was, Entity now, int until, boolean ai) {}
        private static final List<One> ALL = new ArrayList<>(); private static final String TAG = "saga_turned";
        static void init() { net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents.ENTITY_LOAD.register((e, l) -> { if (e instanceof Mob m && e.entityTags().contains(TAG) && ALL.stream().noneMatch(o -> o.was == e)) { m.removeTag(TAG); m.setInvisible(false); m.setNoAi(false); m.setPermanentlyInvulnerable(false); m.noPhysics = false; } }); }
        private static final List<EntityType<? extends Mob>> KINDS = List.of(net.minecraft.world.entity.EntityTypes.RABBIT, net.minecraft.world.entity.EntityTypes.CHICKEN, net.minecraft.world.entity.EntityTypes.FROG, net.minecraft.world.entity.EntityTypes.CAT, net.minecraft.world.entity.EntityTypes.PARROT, net.minecraft.world.entity.EntityTypes.ARMADILLO);
        static void turn(ServerLevel l, ServerPlayer p, Mob m, int ticks) {
            if (m.entityTags().contains(TAG)) return; Mob a = KINDS.get(Math.floorMod(m.getUUID().hashCode(), KINDS.size())).create(l, EntitySpawnReason.TRIGGERED); if (a == null) return; a.snapTo(m.position(), m.getYRot(), 0); a.setPermanentlyInvulnerable(true); m.addTag(TAG); m.setInvisible(true); boolean ai = m.isNoAi(); m.setNoAi(true); m.setPermanentlyInvulnerable(true); m.setTarget(null);
            Summons.add(l, a, p, ticks, null); ALL.add(new One(m, a, Mag.now() + ticks, ai)); var set = Mag.sub(Mag.data(p), "turned"); set.putBoolean(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).toString(), true); Mag.dirty(p); if (set.size() >= 5) Skills.note(p, TRANSFIGURATION, "five_creatures");
        }
        static void tick() { for (One o : List.copyOf(ALL)) if (Mag.now() >= o.until || o.now.isRemoved() || o.was.isRemoved()) { ALL.remove(o); back(o); } else o.was.setPos(o.now.position()); }
        private static void back(One o) { if (o.was.isRemoved()) return; o.was.removeTag(TAG); o.was.setInvisible(false); o.was.setNoAi(o.ai); o.was.setPermanentlyInvulnerable(false); if (o.was.level() instanceof ServerLevel l) Fx.burst(l, "cube_turn", Mag.mid(o.was), SpellPalette.of("vera_verto").main(), 1); }
        static void clear() { for (One o : List.copyOf(ALL)) back(o); ALL.clear(); }
    }
}
