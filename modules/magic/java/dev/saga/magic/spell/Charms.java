package dev.saga.magic.spell;

import com.magicwizard.block.*;
import com.magicwizard.entity.*;
import com.magicwizard.item.WandItem;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.secret.Secrets;
import dev.saga.magic.spell.Control.Kind;
import net.minecraft.core.*;
import net.minecraft.nbt.*;
import net.minecraft.server.level.*;
import net.minecraft.tags.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.world.phys.*;

import java.util.*;

import static dev.saga.core.api.Subject.*;

/** Light, movement, doors and water: the everyday charms. */
final class Charms {
    private Charms() {}
    static final DamageHelper D = new DamageHelper();
    static final class DamageHelper { void hit(ServerPlayer p, LivingEntity t, double dmg) { Mag.hurt(p.level(), t, p, (float) dmg * Combos.power(p)); } }

    // ---- Lumos
    private static final Map<UUID, Integer> LIT = new HashMap<>();   // 1 lit, 2 sent ahead
    static boolean lit(ServerPlayer p) { return LIT.containsKey(p.getUUID()); }
    static void dark(ServerPlayer p) { if (LIT.remove(p.getUUID()) != null) Fx.detach(p, "lumos"); }
    static final Ours LUMOS = new Ours("lumos", CHARMS, SpellStats.of(1)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int s = LIT.getOrDefault(p.getUUID(), 0);
            if (s == 1 && rank(p) >= 4) {
                BlockHitResult h = Mag.aim(p, 24, false); BlockPos at = BlockPos.containing(h.getLocation().subtract(p.getLookAngle().scale(0.6)));
                if (l.getBlockState(at).isAir() && TempBlocks.put(l, at, Blocks.LIGHT.defaultBlockState(), 600, "lumos")) { LIT.put(p.getUUID(), 2); Fx.beam(l, "spell", Mag.tip(p), Vec3.atCenterOf(at), SpellPalette.of("lumos").main(), 10); for (int i = 0; i < 15; i++) Mag.later(i * 40 + 1, () -> { if (TempBlocks.is(l, at, "lumos")) Fx.burst(l, "sparkle", Vec3.atCenterOf(at), 0xFFFFE9B0, 0.8f); }); return true; }
            }
            if (s != 0) { dark(p); return true; }
            LIT.put(p.getUUID(), 1); Fx.attach(p, "lumos", 130); return true;
        }
    };
    static void light(ServerPlayer p) {
        if (!lit(p)) return; ServerLevel l = p.level(); if (!Mag.wand(p)) { dark(p); return; }
        if (p.tickCount % 100 == 0) Fx.attach(p, "lumos", 130);
        int r = Mag.rank(p, CHARMS);
        if (p.tickCount % 20 == 0) Secrets.shine(p, r >= 2 ? 8 : 3);
        if (r >= 3 && p.tickCount % 10 == 0) for (LivingEntity e : Mag.near(l, p.position(), 5, e -> (e instanceof AcromantulaEntity || e instanceof net.minecraft.world.entity.monster.spider.Spider) && !Mag.boss(e))) { if (e instanceof AcromantulaEntity a) a.scare(p.position(), 20); else Mag.push(e, Mag.flat(e.position().subtract(p.position())).scale(0.35)); }
    }

    static final Ours WINGARDIUM = new Ours("wingardium_leviosa", CHARMS, SpellStats.of(3)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); boolean had = Lift.carrying(p); Entity e = Lift.find(p, 10);
            if (had && (r < 4 || e == null || Lift.held(p).size() > 1)) { Lift.release(p); return false; }
            if (e == null || !Lift.start(p, e, pick(r, 200, 260, 260, 260))) { Mag.say(p, "nothing_to_lift"); return false; }
            landed(p, e instanceof LivingEntity t ? t : null, null, Mag.mid(e)); return true;
        }
    };
    static final Ours DEPULSO = new Ours("depulso", CHARMS, SpellStats.of(3).with("push", 1.5).with("throw_damage", 4)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); Vec3 look = p.getLookAngle(); List<Entity> held = Lift.release(p);
            if (!held.isEmpty()) { for (Entity e : held) { Mag.setMotion(e, look.scale(Mag.boss(e) ? 0.3 : 1.7).add(0, 0.15, 0)); Flung.watch(e, p, 0, (float) stats().value("throw_damage")); landed(p, e instanceof LivingEntity t ? t : null, null, Mag.mid(e)); } return true; }
            boolean fire = Combos.afterCast(p, "depulso"); List<LivingEntity> hit = cone(p, fire ? 7 : 12, fire || r >= 4 ? 0.82 : 0.985); if (!fire) hit = hit.stream().limit(r >= 4 ? 3 : 1).toList();
            if (fire) for (int i = 0; i < 5; i++) Fx.burst(l, "web_burn", p.getEyePosition().add(look.scale(1.5 + i * 1.2)), 0xFFFF7A1F, 0.7f + i * 0.3f);
            BlockHitResult b = Mag.aim(p, 6, false); boolean block = b.getType() == HitResult.Type.BLOCK;
            if (hit.isEmpty()) { for (Entity x : l.getEntities(p, p.getBoundingBox().expandTowards(look.scale(5)).inflate(1), x -> x instanceof ItemEntity || x.entityTags().contains("saga_prop"))) { Mag.setMotion(x, look.scale(1.2).add(0, 0.2, 0)); block = true; } if (!block && !fire) return false; if (b.getType() == HitResult.Type.BLOCK) landed(p, null, b.getBlockPos(), b.getLocation()); return true; }
            for (LivingEntity t : hit) { double k = stats().value("push") * (1 - t.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE)); Mag.push(t, Mag.flat(look).scale(k).add(0, 0.38, 0)); Flung.watch(t, p, r >= 3 ? 3 : 0, 0); if (fire) { t.igniteForSeconds(5); D.hit(p, t, 3); } landed(p, t, null, Mag.mid(t)); }
            if (hit.size() >= 2) Skills.note(p, CHARMS, "push_two"); return true;
        }
    };
    static final Ours ACCIO = new Ours("accio", CHARMS, SpellStats.of(3).with("reach", 12)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); double range = r >= 2 ? 18 : 12; Vec3 eye = p.getEyePosition(), look = p.getLookAngle(); boolean any = false;
            for (Entity e : l.getEntities(p, AABB.ofSize(eye, range * 2, range * 2, range * 2), e -> e instanceof ItemEntity || e.entityTags().contains("saga_prop"))) {
                Vec3 d = Mag.mid(e).subtract(eye); if (d.length() > range || d.normalize().dot(look) < 0.8) continue;
                if (e instanceof ItemEntity i) { if (!(i.getItem().getItem() instanceof WandItem) || r >= 3) i.setNoPickUpDelay(); }
                fly(p, e); any = true; landed(p, null, e.blockPosition(), Mag.mid(e));
            }
            int n = 0;
            for (LivingEntity t : cone(p, range, 0.97)) if (n < (r >= 4 ? 3 : 1) && t.getBbWidth() <= 0.9 && t.getMaxHealth() <= 24 && !Mag.boss(t)) { fly(p, t); landed(p, t, null, Mag.mid(t)); n++; any = true; }
            if (!any) any = Brooms.call(p, true); if (!any) Mag.say(p, "nothing_comes"); return any;
        }
        void fly(ServerPlayer p, Entity e) { Vec3 d = p.getEyePosition().subtract(Mag.mid(e)); double n = d.length(); Mag.setMotion(e, d.normalize().scale(Math.min(1.6, 0.35 + n * 0.11)).add(0, 0.12 + n * 0.012, 0)); Fx.beam(p.level(), "thread", Mag.mid(e), Mag.tip(p), SpellPalette.of(id()).main(), 8); if (e instanceof LivingEntity t) Guards.softLanding(t); }
    };
    static final Ours REVELIO = new Ours("revelio", CHARMS, SpellStats.of(8).with("mark_seconds", 5)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); double range = r >= 2 ? 24 : 16; int ticks = r >= 4 ? 200 : 100;
            for (Entity e : l.getEntities(p, AABB.ofSize(p.position(), range * 2, range * 2, range * 2), e -> e instanceof LivingEntity || e.entityTags().contains("saga_prop"))) {
                if (e.distanceTo(p) > range) continue;
                if (e instanceof LivingEntity t) { if (r >= 3 && !(t instanceof net.minecraft.world.entity.player.Player) && t.hasEffect(MobEffects.INVISIBILITY) && !Mag.person(t)) t.removeEffect(MobEffects.INVISIBILITY); if (!t.isInvisible()) t.addEffect(new MobEffectInstance(MobEffects.GLOWING, ticks, 0, false, false)); }
                else { e.setGlowingTag(true); Mag.later(ticks, () -> e.setGlowingTag(false)); }
            }
            Secrets.reveal(p, range, ticks, r >= 4); return true;
        }
    };

    // ---- doors
    private record Door(ServerLevel l, BlockPos pos, int until, UUID by, boolean pushes) {}
    private static final List<Door> SHUT = new ArrayList<>();
    static boolean shut(net.minecraft.world.level.Level l, BlockPos pos, UUID who) { for (Door d : SHUT) if (d.l == l && !d.by.equals(who) && (d.pos.equals(pos) || d.pos.above().equals(pos) || d.pos.below().equals(pos))) return true; return false; }
    private static boolean door(BlockState s) { return s.getBlock() instanceof DoorBlock || s.getBlock() instanceof TrapDoorBlock || s.getBlock() instanceof FenceGateBlock; }
    private static boolean open(ServerLevel l, BlockPos pos, boolean open) {
        BlockState s = l.getBlockState(pos); if (!door(s) || s.getValue(BlockStateProperties.OPEN) == open) return false;
        Protection.bypass(() -> { if (s.getBlock() instanceof DoorBlock d) d.setOpen(null, l, s, pos, open); else { l.setBlock(pos, s.setValue(BlockStateProperties.OPEN, open), 10); l.playSound(null, pos, open ? net.minecraft.sounds.SoundEvents.IRON_TRAPDOOR_OPEN : net.minecraft.sounds.SoundEvents.IRON_TRAPDOOR_CLOSE, net.minecraft.sounds.SoundSource.BLOCKS, 1, 1); } }); return true;
    }
    private static boolean unlockable(BlockState s) { return s.is(Blocks.IRON_DOOR) || s.is(Blocks.IRON_TRAPDOOR) || door(s); }
    static final Ours ALOHOMORA = new Ours("alohomora", CHARMS, SpellStats.of(2)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            BlockHitResult h = Mag.aim(p, 8, false); if (h.getType() != HitResult.Type.BLOCK) return false; BlockPos pos = h.getBlockPos(); int r = rank(p);
            boolean charmed = SHUT.removeIf(d -> d.l == l && d.pos.closerThan(pos, 1.5)); boolean secret = Secrets.unlock(p, pos, Math.clamp(r, 1, 3));
            BlockState s = l.getBlockState(pos); boolean did = charmed || secret;
            if (unlockable(s) && Mag.mayChange(p, pos)) {
                List<BlockPos> all = new ArrayList<>(List.of(pos)); if (r >= 4) for (BlockPos b : BlockPos.betweenClosed(pos.offset(-8, -3, -8), pos.offset(8, 3, 8))) { BlockState x = l.getBlockState(b); if ((x.is(Blocks.IRON_DOOR) && x.getValue(DoorBlock.HALF) == DoubleBlockHalf.LOWER) || x.is(Blocks.IRON_TRAPDOOR)) all.add(b.immutable()); }
                for (BlockPos b : all) if (open(l, b, true)) { did = true; if (l.getBlockState(b).is(Blocks.IRON_DOOR) || l.getBlockState(b).is(Blocks.IRON_TRAPDOOR)) Mag.later(120, () -> open(l, b, false)); }
            }
            landed(p, null, pos, h.getLocation()); if (!did && !unlockable(s)) Mag.say(p, "no_lock"); return did;
        }
    };
    static final Ours COLLOPORTUS = new Ours("colloportus", CHARMS, SpellStats.of(12).with("hold_seconds", 20)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            BlockHitResult h = Mag.aim(p, 10, false); BlockPos pos = h.getBlockPos(); if (h.getType() != HitResult.Type.BLOCK || !door(l.getBlockState(pos)) || !Mag.mayChange(p, pos)) { Mag.say(p, "no_door"); return false; } int r = rank(p);
            if (l.getBlockState(pos).getBlock() instanceof DoorBlock && l.getBlockState(pos).getValue(DoorBlock.HALF) == DoubleBlockHalf.UPPER) pos = pos.below();
            List<Door> mine = SHUT.stream().filter(d -> d.by.equals(p.getUUID())).toList(); if (mine.size() >= (r >= 4 ? 2 : 1)) SHUT.remove(mine.get(0));
            open(l, pos, false); SHUT.add(new Door(l, pos.immutable(), Mag.now() + (r >= 2 ? 600 : 400), p.getUUID(), r >= 3)); landed(p, null, pos, Vec3.atCenterOf(pos)); return true;
        }
    };
    static void doors() {
        for (Door d : List.copyOf(SHUT)) {
            if (Mag.now() > d.until || !d.l.isLoaded(d.pos) || !door(d.l.getBlockState(d.pos))) { SHUT.remove(d); continue; } open(d.l, d.pos, false);
            if (Mag.now() % 20 == 0) Fx.burst(d.l, "dust", Vec3.atCenterOf(d.pos).add(0, 0.5, 0), SpellPalette.of("colloportus").main(), 0.5f);
            if (d.pushes) for (LivingEntity e : Mag.near(d.l, Vec3.atCenterOf(d.pos), 1.6, e -> e instanceof net.minecraft.world.entity.monster.Enemy)) Mag.push(e, Mag.flat(e.position().subtract(Vec3.atCenterOf(d.pos))).scale(0.5).add(0, 0.15, 0));
        }
    }

    static final Ours FINITE = new Ours("finite_incantatem", CHARMS, SpellStats.of(6)) {
        private static final Kind[] ALL = {Kind.ROOT, Kind.SLOW, Kind.SILENCE, Kind.LAUGH, Kind.DANCE, Kind.HANG, Kind.SMALL, Kind.LARGE, Kind.BLIND, Kind.BRITTLE};
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = target(p, 16); BlockHitResult h = Mag.aim(p, 12, false); boolean any = false; Vec3 at = p.position().add(0, 1, 0);
            Set<LivingEntity> who = new LinkedHashSet<>(); if (t != null) { who.add(t); at = Mag.mid(t); } else who.add(p); if (r >= 4) who.addAll(Mag.near(l, t == null ? p.position() : t.position(), 4, e -> Mag.friend(e, p) || e == p));
            for (LivingEntity e : who) {
                any |= Control.free(e, ALL); for (var fx : r >= 3 ? List.of(MobEffects.SLOWNESS, MobEffects.LEVITATION, MobEffects.POISON, MobEffects.WEAKNESS) : r >= 2 ? List.of(MobEffects.SLOWNESS, MobEffects.LEVITATION, MobEffects.POISON) : List.of(MobEffects.SLOWNESS, MobEffects.LEVITATION)) any |= e.removeEffect(fx);
                any |= webs(l, p, e.blockPosition(), 2);
                if (e != p && !Mag.friend(e, p)) { any |= e.isInvisible() && !Mag.person(e) && e.removeEffect(MobEffects.INVISIBILITY); for (LivingEntity x : Mag.near(l, e.position(), 16, x -> x.entityTags().contains("saga_helper"))) { Fx.burst(l, "smoke_apparate", Mag.mid(x), 0xFF9C9A86, 1); x.discard(); any = true; } }
                if (e.entityTags().contains(Summons.TAG)) any |= Summons.dismiss(e);
            }
            if (t == null && h.getType() == HitResult.Type.BLOCK) { any |= TempBlocks.restore(l, h.getBlockPos(), 3, null) > 0; if (Secrets.wants(p, h.getBlockPos(), id())) any = true; }
            if (any || h.getType() == HitResult.Type.BLOCK) landed(p, t, t == null && h.getType() == HitResult.Type.BLOCK ? h.getBlockPos() : null, t == null && h.getType() == HitResult.Type.BLOCK && !any ? h.getLocation() : at);
            if (!any) Mag.say(p, "nothing_to_end"); return any;
        }
    };
    /** Cobwebs in a cube: gone, at school only for two minutes. */
    static boolean webs(ServerLevel l, ServerPlayer p, BlockPos at, int r) {
        boolean any = false;
        for (BlockPos b : BlockPos.betweenClosed(at.offset(-r, -r, -r), at.offset(r, r, r))) if (l.getBlockState(b).is(Blocks.COBWEB) && Mag.mayChange(p, b)) { if (Saga.inHogwarts(p)) any |= TempBlocks.put(l, b, Blocks.AIR.defaultBlockState(), 2400, "web"); else any |= l.destroyBlock(b.immutable(), false); }
        return any;
    }

    // ---- Aguamenti
    private static final Map<ServerPlayer, Integer> JETS = new HashMap<>();
    static final Ours AGUAMENTI = new Ours("aguamenti", CHARMS, SpellStats.of(4).with("jet_seconds", 1.5)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) { JETS.put(p, Mag.now() + (rank(p) >= 2 ? 50 : 30)); return true; }
    };
    static void jets() {
        for (ServerPlayer p : List.copyOf(JETS.keySet())) {
            if (p.isRemoved() || !p.isAlive() || Mag.now() > JETS.get(p) || !Mag.wand(p)) { JETS.remove(p); continue; }
            ServerLevel l = p.level(); BlockHitResult h = Mag.aim(p, 9, false); Vec3 look = p.getLookAngle(), end = h.getLocation(); int n = 0, now = Mag.now(); if (now % 3 == 0) Fx.beam(l, "spell", Mag.tip(p), end, SpellPalette.of("aguamenti").main(), 4); if (now % 6 == 0) Fx.burst(l, "water", end, SpellPalette.of("aguamenti").main(), 0.6f);
            for (LivingEntity t : ((Ours) AGUAMENTI).cone(p, 9, 0.97)) {
                if (n++ >= (Mag.rank(p, CHARMS) >= 3 ? 2 : 1)) break; if (t.isOnFire()) { t.clearFire(); t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1)); }
                if (!Control.has(t, Kind.SOAKED)) { Ours.land(AGUAMENTI, p, t, null, Mag.mid(t)); Combos.hit(p, "aguamenti", t); } Control.give(t, Kind.SOAKED, 80); Mag.push(t, Mag.flat(look).scale(0.09)); if (now % 10 == 0) Flung.watch(t, p, 0, 0);
            }
            for (LivingEntity f : Mag.near(l, end, 2, e -> Mag.friend(e, p))) f.clearFire(); if (look.y < -0.5) p.clearFire();
            if (h.getType() != HitResult.Type.BLOCK) continue; BlockPos b = h.getBlockPos(); if (now % 10 == 0) SagaEvents.SPELL_HIT.invoker().on(p, "aguamenti", null, b);
            for (BlockPos f : BlockPos.betweenClosed(b.offset(-1, -1, -1), b.offset(1, 1, 1))) { BlockState s = l.getBlockState(f); if (s.is(BlockTags.FIRE)) { BlockPos g = f.immutable(); Protection.bypass(() -> l.removeBlock(g, false)); } else if (s.getBlock() instanceof CampfireBlock && s.getValue(CampfireBlock.LIT) && Mag.mayChange(p, f) && !Saga.inHogwarts(p)) l.setBlockAndUpdate(f.immutable(), s.setValue(CampfireBlock.LIT, false)); }
            if (now % 8 != 0 || !Mag.mayChange(p, b)) continue; BlockState s = l.getBlockState(b);
            if (s.is(ModBlocks.CAULDRON) && s.getValue(com.magicwizard.block.CauldronBlock.LEVEL) < 3 && l.getBlockEntity(b) instanceof CauldronBlockEntity c && c.potion() == null) l.setBlockAndUpdate(b, s.setValue(com.magicwizard.block.CauldronBlock.LEVEL, 3));
            else if (s.is(Blocks.CAULDRON)) l.setBlockAndUpdate(b, Blocks.WATER_CAULDRON.defaultBlockState().setValue(LayeredCauldronBlock.LEVEL, 1)); else if (s.is(Blocks.WATER_CAULDRON) && s.getValue(LayeredCauldronBlock.LEVEL) < 3) l.setBlockAndUpdate(b, s.setValue(LayeredCauldronBlock.LEVEL, s.getValue(LayeredCauldronBlock.LEVEL) + 1));
        }
    }
    static final Ours GLACIUS = new Ours("glacius", CHARMS, SpellStats.of(8).with("damage", 2).with("slow_seconds", 3)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), ticks = pick(r, 60, 80, 100, 100); boolean solid = false; Vec3 look = p.getLookAngle();
            for (LivingEntity t : cone(p, 7, 0.75)) {
                boolean wet = Control.has(t, Kind.SOAKED); if (Combos.afterHit(p, id(), t) || wet || r >= 4 && !solid) { solid = true; if (!Mag.boss(t)) ActiveSpells.freeze(l, t, wet ? 60 : 40); else Control.stagger(t, 10); }
                t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, Mag.boss(t) ? ticks / 4 : ticks, 2)); t.setTicksFrozen(Math.min(200, t.getTicksFrozen() + 120)); D.hit(p, t, stats().value("damage") + (wet && r >= 4 ? 2 : 0)); if (r >= 3) Control.give(t, Kind.BRITTLE, 100); landed(p, t, null, Mag.mid(t));
            }
            BlockHitResult h = Mag.aim(p, 12, true); boolean ice = false; Vec3 dir = Mag.flat(look), side = new Vec3(-dir.z, 0, dir.x);
            if (l.getFluidState(h.getBlockPos()).is(FluidTags.WATER)) for (int i = 0; i < 10; i++) for (int w = -1; w <= 1; w++) { BlockPos b = BlockPos.containing(Vec3.atCenterOf(h.getBlockPos()).add(dir.scale(i)).add(side.scale(w))); if (l.getBlockState(b).is(Blocks.WATER) && l.getFluidState(b).isSource() && l.getBlockState(b.above()).isAir() && Mag.mayChange(p, b)) ice |= TempBlocks.put(l, b, Blocks.PACKED_ICE.defaultBlockState(), 400 + i * 8, "ice"); }
            for (int i = 1; i < 4; i++) Fx.burst(l, "frost", p.getEyePosition().add(look.scale(i * 1.8)), SpellPalette.of(id()).main(), 0.5f + i * 0.3f); if (h.getType() == HitResult.Type.BLOCK) landed(p, null, h.getBlockPos(), h.getLocation()); return true;
        }
    };
    static final Ours SCOURGIFY = new Ours("scourgify", CHARMS, SpellStats.of(6)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), n = pick(r, 3, 4, 5, 5); BlockHitResult h = Mag.aim(p, 6, false); BlockPos at = BlockPos.containing(h.getLocation()); webs(l, p, at, n); webs(l, p, p.blockPosition(), 1); Conjured.air(l, h.getLocation(), n);
            for (LivingEntity e : Mag.near(l, p.position(), n + 1, e -> e == p || Mag.friend(e, p))) { e.removeEffect(MobEffects.NAUSEA); e.removeEffect(MobEffects.OOZING); e.removeEffect(MobEffects.WEAVING); if (r >= 4) Mend.gear(e, 0.02); }
            landed(p, null, h.getType() == HitResult.Type.BLOCK ? h.getBlockPos() : null, h.getLocation()); return true;
        }
    };
    static final Ours MUFFLIATO = new Ours("muffliato", CHARMS, SpellStats.of(25).with("duration_seconds", 15)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) { int r = rank(p), t = pick(r, 300, 400, 400, 500); Control.give(p, Kind.QUIET, t); if (r >= 3) for (LivingEntity f : Mag.near(l, p.position(), 6, e -> e instanceof ServerPlayer && e != p)) Control.give(f, Kind.QUIET, t); return true; }
    };
    static final Ours DISILLUSIONMENT = new Ours("disillusionment", CHARMS, SpellStats.of(40).with("duration_seconds", 10)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) { int r = rank(p), t = pick(r, 200, 240, 300, 300); List<ServerPlayer> who = new ArrayList<>(List.of(p)); if (r >= 4) for (LivingEntity f : Mag.near(l, p.position(), 6, e -> e instanceof ServerPlayer && e != p)) who.add((ServerPlayer) f); for (ServerPlayer w : who) Control.give(w, Kind.SHIMMER, t); return true; }
    };
    /** Every ten ticks: creatures lose sight of quiet or shimmering players. */
    static void unseen(ServerPlayer p) {
        boolean shimmer = Control.has(p, Kind.SHIMMER); if (!shimmer && !Control.has(p, Kind.QUIET)) return;
        for (LivingEntity e : Mag.near(p.level(), p.position(), 32, e -> e instanceof Mob m && m.getTarget() == p && !Mag.boss(e))) if ((shimmer || e.distanceTo(p) > 3) && e.getLastHurtByMob() != p) ((Mob) e).setTarget(null);
    }

    // ---- Arresto Momentum: a zone in which things slow down
    private record Zone(ServerLevel l, Vec3 at, double r, int until, boolean drops, UUID by) {}
    private static final List<Zone> SLOW = new ArrayList<>();
    static final Ours ARRESTO = new Ours("arresto_momentum", CHARMS, SpellStats.of(12).with("duration_seconds", 3)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) { int r = rank(p); SLOW.add(new Zone(l, p.position(), r >= 3 ? 8 : 6, Mag.now() + (r >= 2 ? 80 : 60), r >= 4, p.getUUID())); Fx.burst(l, "dial", p.position().add(0, 0.1, 0), SpellPalette.of(id()).main(), 2); return true; }
    };
    static void zones() {
        for (Zone z : List.copyOf(SLOW)) {
            if (Mag.now() > z.until) { SLOW.remove(z); continue; } ServerPlayer by = z.l.getServer().getPlayerList().getPlayer(z.by); Vec3 at = by != null && by.level() == z.l ? by.position() : z.at;
            for (Entity e : z.l.getEntities((Entity) null, AABB.ofSize(at, z.r * 2, z.r * 2 + 12, z.r * 2), e -> e instanceof LivingEntity || e instanceof Projectile)) {
                if (e.distanceToSqr(at) > z.r * z.r + 36) continue;
                if (e instanceof LivingEntity t) { if (t.getDeltaMovement().y < -0.1 && (Mag.friend(t, null) || t instanceof ServerPlayer)) { t.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 40, 0, false, false)); t.resetFallDistance(); Guards.softLanding(t); } }
                else if (e instanceof Projectile x && x.getOwner() != by) { if (z.drops) x.discard(); else if (x.getDeltaMovement().length() > 0.12) { x.setDeltaMovement(x.getDeltaMovement().normalize().scale(0.1)); x.needsSync = true; } }
            }
        }
    }

    // ---- movement
    static final Ours ASCENDIO = new Ours("ascendio", CHARMS, SpellStats.of(8)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            if (p.isPassenger()) return false; int r = rank(p); boolean water = p.isInWater(); double v = water ? 1.75 : r >= 2 ? 1.5 : 1.33; List<Entity> who = new ArrayList<>(List.of(p)); if (r >= 4) who.addAll(Mag.near(l, p.position(), 3, e -> e instanceof ServerPlayer && e != p));
            for (Entity e : who) { if (water) e.setPos(e.getX(), e.getY() + 0.4, e.getZ()); Mag.setMotion(e, new Vec3(e.getDeltaMovement().x, v, e.getDeltaMovement().z)); Guards.softLanding((LivingEntity) e); }
            if (r >= 3) for (int i = 2; i < 22; i += 2) Mag.later(i, () -> { if (!p.onGround() && p.getDeltaMovement().y > 0) Mag.push(p, Mag.flat(p.getLookAngle()).scale(0.09)); }); return true;
        }
    };
    static final Ours CARPE = new Ours("carpe_retractum", CHARMS, SpellStats.of(6)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); double range = pick(r, 16, 20, 24, 24); LivingEntity t = target(p, range);
            if (t != null && (foe(p, t) || Mag.friend(t, p)) && !Mag.boss(t) && t.getBbWidth() <= 1.4) { Vec3 d = p.position().subtract(t.position()); Mag.setMotion(t, d.normalize().scale(Math.min(1.7, 0.4 + d.length() * 0.09)).add(0, 0.3, 0)); Guards.softLanding(t); Fx.beam(l, "rope", Mag.tip(p), Mag.mid(t), SpellPalette.of(id()).main(), 12); landed(p, t, null, Mag.mid(t)); return true; }
            BlockHitResult h = Mag.aim(p, range, false); if (h.getType() != HitResult.Type.BLOCK || p.isPassenger()) { Mag.say(p, "no_hold"); return false; } Vec3 to = h.getLocation(); int ticks = r >= 4 ? 40 : 20; Guards.softLanding(p); Fx.beam(l, "rope", Mag.tip(p), to, SpellPalette.of(id()).main(), ticks); landed(p, null, h.getBlockPos(), to);
            for (int i = 0; i < ticks; i++) { int at = i; Mag.later(i + 1, () -> { Vec3 d = to.subtract(p.getEyePosition()); double n = d.length(); if (p.isRemoved() || n < 1.8 || p.isShiftKeyDown() && at > 4) return; if (r >= 4) { Vec3 v = p.getDeltaMovement(), u = d.normalize(); double out = v.dot(u); Mag.setMotion(p, v.add(u.scale(Math.max(0, 0.16 - out * 0.1))).add(Mag.flat(p.getLookAngle()).scale(0.05))); } else Mag.setMotion(p, d.normalize().scale(Math.min(1.1, 0.35 + n * 0.07)).add(0, 0.06, 0)); }); } return true;
        }
    };
    static final Ours APPARATE = new Ours("apparate", CHARMS, SpellStats.of(20).with("reach", 24)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            if (p.entityTags().contains("saga_closed_gate") || p.isPassenger()) { Mag.say(p, "closed_gate"); return false; } int r = rank(p); double range = r >= 2 ? 32 : 24;
            Vec3 to = landing(l, p, range); if (to == null) { Mag.say(p, "no_place"); return false; } List<ServerPlayer> who = new ArrayList<>(List.of(p)); if (r >= 4) for (LivingEntity f : Mag.near(l, p.position(), 3, e -> e instanceof ServerPlayer && e != p)) who.add((ServerPlayer) f);
            for (ServerPlayer w : who) { Fx.burst(l, "smoke_apparate", w.position().add(0, 1, 0), SpellPalette.of(id()).main(), 1.2f); w.teleportTo(l, to.x, to.y, to.z, Set.of(), w.getYRot(), w.getXRot(), true); w.resetFallDistance(); } Fx.burst(l, "smoke_apparate", to.add(0, 1, 0), SpellPalette.of(id()).main(), 1.2f); return true;
        }
    };
    /** Where you look, in sight, with room to stand. */
    static Vec3 landing(ServerLevel l, ServerPlayer p, double range) {
        BlockHitResult h = Mag.aim(p, range, false); Vec3 at = h.getLocation(), back = p.getLookAngle().scale(-0.5);
        for (int i = 0; i < 24; i++, at = at.add(back)) {
            if (at.distanceTo(p.getEyePosition()) < 2) return null; BlockPos b = BlockPos.containing(at.add(0, 0.1, 0)); if (h.getType() == HitResult.Type.BLOCK && i == 0 && h.getDirection() == Direction.UP) b = h.getBlockPos().above();
            for (int d = 0; d < 6; d++) { BlockPos f = b.below(d); Vec3 v = Vec3.atBottomCenterOf(f); if (!l.noCollision(p, p.getDimensions(net.minecraft.world.entity.Pose.STANDING).makeBoundingBox(v))) break; if (!l.noCollision(p, p.getDimensions(net.minecraft.world.entity.Pose.STANDING).makeBoundingBox(v.add(0, -0.6, 0)))) return v; }
        } return null;
    }

    static void clear() { LIT.clear(); SHUT.clear(); JETS.clear(); SLOW.clear(); }
    static void forget(ServerPlayer p) { LIT.remove(p.getUUID()); JETS.remove(p); }
}
