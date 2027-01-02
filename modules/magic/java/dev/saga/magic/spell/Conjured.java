package dev.saga.magic.spell;

import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.*;
import dev.saga.magic.spell.Control.Kind;
import net.minecraft.core.*;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ResolvableProfile;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;

import java.util.*;

import static dev.saga.core.api.Subject.*;

/** Things out of nothing, and nothing out of things. */
final class Conjured {
    private Conjured() {}
    static final Ours DURO = new Ours("duro", TRANSFIGURATION, SpellStats.of(15).with("duration_seconds", 6)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), half = r >= 3 ? 2 : 1, h = r >= 3 ? 3 : 2, n = 0; Vec3 d = Mag.flat(p.getLookAngle()), side = new Vec3(-d.z, 0, d.x), c = p.position().add(d.scale(2.2)); Set<BlockPos> done = new HashSet<>();
            for (double w = -half; w <= (r >= 3 ? half - 1 : half) + 0.01; w += 0.5) for (int y = 0; y < h; y++) { BlockPos b = BlockPos.containing(c.add(side.scale(w)).add(0, y + 0.1, 0)); if (!done.add(b) || !l.getBlockState(b).canBeReplaced() || !l.getFluidState(b).isEmpty() || !Mag.mayChange(p, b) || !l.getEntitiesOfClass(LivingEntity.class, new AABB(b)).isEmpty()) continue; if (TempBlocks.put(l, b, (y == h - 1 ? Blocks.CHISELED_STONE_BRICKS : Blocks.STONE_BRICKS).defaultBlockState(), r >= 2 ? 160 : 120, "duro")) n++; }
            if (n == 0) { Mag.say(p, "no_place"); return false; } WALLS.put(p.getUUID(), new Object[]{c, Mag.now() + (r >= 2 ? 160 : 120)}); landed(p, null, BlockPos.containing(c), c.add(0, 1, 0)); return true;
        }
    };
    private static final Map<UUID, Object[]> WALLS = new HashMap<>();
    /** Someone's spell broke on a conjured screen. */
    static void covered(ServerLevel l, BlockPos b, Entity shooter) { if (!TempBlocks.is(l, b, "duro")) return; WALLS.forEach((u, w) -> { if (Mag.now() < (int) w[1] && ((Vec3) w[0]).closerThan(Vec3.atCenterOf(b), 4) && l.getPlayerByUUID(u) instanceof ServerPlayer p && p != shooter) Skills.note(p, TRANSFIGURATION, "stone_cover"); }); }

    static final Ours GEMINIO = new Ours("geminio", TRANSFIGURATION, SpellStats.of(30).with("duration_seconds", 6)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), ticks = r >= 2 ? 160 : 120; Vec3 d = Mag.flat(p.getLookAngle()), side = new Vec3(-d.z, 0, d.x); boolean any = false;
            for (int i = 0; i < (r >= 4 ? 2 : 1); i++) {
                Entity e = net.minecraft.world.entity.EntityTypes.MANNEQUIN.create(l, EntitySpawnReason.TRIGGERED); if (!(e instanceof LivingEntity copy)) continue; copy.setComponent(DataComponents.PROFILE, ResolvableProfile.createResolved(p.getGameProfile())); copy.snapTo(p.position().add(side.scale(i == 0 ? 1.4 : -1.4)), p.getYRot(), p.getXRot()); copy.setYHeadRot(p.getYHeadRot()); copy.setYBodyRot(p.getYRot());
                for (EquipmentSlot s : EquipmentSlot.values()) if (s != EquipmentSlot.BODY && s != EquipmentSlot.SADDLE) copy.setItemSlot(s, Summons.only(p.getItemBySlot(s).copy())); copy.setSilent(true); copy.addTag(Summons.DOUBLE); boolean burst = r >= 3;
                Summons.add(l, copy, p, ticks, () -> { if (burst) for (LivingEntity t : Mag.near(l, copy.position(), 3, x -> x != copy && Ours.may(this, p, x) && Mag.hostileTo(x, p))) { Mag.hurt(l, t, p, 3); Mag.push(t, Mag.flat(t.position().subtract(copy.position())).scale(0.6).add(0, 0.2, 0)); } });
                for (LivingEntity m : Mag.near(l, p.position(), 20, x -> x instanceof Mob b && b.getTarget() == p && !Mag.boss(x))) ((Mob) m).setTarget(copy); any = true;
            } if (any) Fx.burst(l, "glass_ripple", p.position().add(0, 1, 0), SpellPalette.of(id()).main(), 1); return any;
        }
    };

    // ---- Avis: birds that take arrows, then attack
    private static final class Flock { int birds, until; boolean attack; LivingEntity target; int next; }
    private static final Map<ServerPlayer, Flock> FLOCKS = new HashMap<>();
    static final Ours AVIS = new Ours("avis", CHARMS, SpellStats.of(16)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) { int r = rank(p); Flock f = new Flock(); f.birds = pick(r, 6, 7, 7, 9); f.until = Mag.now() + 600; FLOCKS.put(p, f); Fx.attach(p, "birds", 600); return true; }
    };
    /** Cast again while they circle: Oppugno. True if the cast was used for that. */
    static boolean oppugno(ServerPlayer p) {
        Flock f = FLOCKS.get(p); if (f == null || f.attack) return false; LivingEntity t = Ours.target(p, 24); if (t == null || !Ours.may(AVIS, p, t)) t = Mag.nearest(p.level(), p.position(), 16, e -> Mag.hostileTo(e, p) && Ours.may(AVIS, p, e)); if (t == null) { Mag.say(p, "nobody_there"); return true; } f.attack = true; f.target = t; return true;
    }
    static void flocks() {
        for (ServerPlayer p : List.copyOf(FLOCKS.keySet())) {
            Flock f = FLOCKS.get(p); if (p.isRemoved() || !p.isAlive() || Mag.now() > f.until || f.birds <= 0) { FLOCKS.remove(p); Fx.detach(p, "birds"); continue; } ServerLevel l = p.level();
            if (f.attack) { if (f.target == null || !f.target.isAlive()) f.target = Mag.nearest(l, p.position(), 16, e -> Mag.hostileTo(e, p) && Ours.may(AVIS, p, e)); if (f.target == null) { f.attack = false; continue; } if (Mag.now() >= f.next) { f.next = Mag.now() + 5; f.birds--; Fx.beam(l, "thread", p.getEyePosition().add(0, 0.8, 0), Mag.mid(f.target), SpellPalette.of("avis").main(), 5); Mag.hurt(l, f.target, p, 1); if (Mag.rank(p, CHARMS) >= 3) Control.give(f.target, Kind.BLIND, 20); Ours.land(AVIS, p, f.target, null, Mag.mid(f.target)); } continue; }
            for (Entity e : l.getEntities(p, p.getBoundingBox().inflate(2.6), x -> x instanceof Projectile q && q.getOwner() != p && !(q.getOwner() instanceof ServerPlayer))) if (f.birds > 0 && e.getDeltaMovement().dot(Mag.mid(p).subtract(e.position())) > 0) { f.birds--; Fx.burst(l, "feather_light", e.position(), SpellPalette.of("avis").main(), 0.7f); e.discard(); }
        }
    }
    static final Ours SERPENSORTIA = new Ours("serpensortia", DUELLING, SpellStats.of(30).with("duration_seconds", 15)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); Vec3 at = p.position().add(Mag.flat(p.getLookAngle()).scale(1.6)); LivingEntity t = target(p, 20);
            for (int i = 0; i < (r >= 4 ? 2 : 1); i++) { ConjuredSerpent s = new ConjuredSerpent(MagicEntities.SERPENT, l); s.snapTo(at.add(i * 0.8, 0.2, 0), p.getYRot(), 0); s.serve(p, r >= 3); if (t != null && foe(p, t)) s.setTarget(t); Summons.add(l, s, p, r >= 2 ? 400 : 300, null); } landed(p, null, null, at.add(0, 0.4, 0)); return true;
        }
    };
    static final Ours PIERTOTUM = new Ours("piertotum_locomotor", TRANSFIGURATION, SpellStats.of(90).with("duration_seconds", 30)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), n = r >= 3 ? 3 : 2; Vec3 d = Mag.flat(p.getLookAngle()), side = new Vec3(-d.z, 0, d.x);
            for (int i = 0; i < n; i++) { KnightStatue k = new KnightStatue(MagicEntities.KNIGHT, l); Vec3 at = p.position().add(d.scale(1.4)).add(side.scale((i - (n - 1) / 2.0) * 1.8)); if (!l.noCollision(k, k.getDimensions(Pose.STANDING).makeBoundingBox(at))) at = p.position(); k.snapTo(at, p.getYRot(), 0); k.serve(p); Summons.add(l, k, p, r >= 2 ? 800 : 600, null); Fx.burst(l, "rubble", at.add(0, 0.6, 0), SpellPalette.of(id()).main(), 1); }
            if (r >= 4) for (LivingEntity f : Mag.near(l, p.position(), 10, e -> e == p || Mag.friend(e, p))) { f.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.ABSORPTION, 600, 0)); Fx.attach(f, "shield", 40); } return true;
        }
    };

    // ---- Protego Maxima
    private record Ward(ServerLevel l, Vec3 at, double r, int until, UUID by, boolean slows) {}
    private static final List<Ward> WARDS = new ArrayList<>();
    static final Ours PROTEGO_MAXIMA = new Ours("protego_maxima", DEFENCE, SpellStats.of(60).with("duration_seconds", 12)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) { int r = rank(p); WARDS.add(new Ward(l, p.position(), r >= 3 ? 6 : 5, Mag.now() + (r >= 2 ? 280 : 240), p.getUUID(), r >= 4)); return true; }
    };
    static void wards() {
        for (Ward w : List.copyOf(WARDS)) {
            if (Mag.now() > w.until) { WARDS.remove(w); continue; } if (Mag.now() % 30 == 0) Fx.burst(w.l, "hex_flash", w.at.add(0, w.r * 0.6, 0), SpellPalette.of("protego_maxima").main(), (float) w.r * 0.8f);
            for (Entity e : w.l.getEntities((Entity) null, AABB.ofSize(w.at, w.r * 2 + 2, w.r * 2 + 2, w.r * 2 + 2), e -> e instanceof Projectile q && !(q.getOwner() instanceof ServerPlayer) && !(Summons.owner(q.getOwner()) != null))) { double d = e.position().distanceTo(w.at); if (d < w.r + 0.6 && e.getDeltaMovement().dot(w.at.subtract(e.position())) > 0) { Fx.burst(w.l, "hex_flash", e.position(), SpellPalette.of("protego_maxima").main(), 0.7f); if (w.l.getPlayerByUUID(w.by) instanceof ServerPlayer p) Hooks.reflected(w.l, p, (Projectile) e, true); e.discard(); } }
            if (w.slows && Mag.now() % 10 == 0) for (LivingEntity e : Mag.near(w.l, w.at, w.r + 1, x -> x instanceof net.minecraft.world.entity.monster.Enemy)) Control.give(e, Kind.SLOW, 20);
        }
    }
    static final Ours IMMOBULUS = new Ours("immobulus", CHARMS, SpellStats.of(14).with("duration_seconds", 5)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), ticks = r >= 2 ? 120 : 100; double rad = r >= 3 ? 10 : 8; Vec3 at = p.position().add(0, 1, 0);
            for (Entity e : l.getEntities(p, AABB.ofSize(at, rad * 2, rad * 2, rad * 2), x -> x.distanceToSqr(at) <= rad * rad)) {
                if (e instanceof Mob m && m.getBbWidth() <= 1 && (!m.onGround() || m.isNoGravity()) && foe(p, m)) { boolean g = m.isNoGravity(); if (Control.give(m, Kind.ROOT, ticks)) { Control.mark(m, Control.FLOATS, !g); m.setNoGravity(true); m.setDeltaMovement(Vec3.ZERO); Mag.later(ticks, () -> { m.setNoGravity(g); m.removeTag(Control.FLOATS); }); landed(p, m, null, Mag.mid(m)); } }
                else if (e instanceof Projectile q && q.getOwner() != p) hold(q, q instanceof SpellProjectileEntity ? (r >= 4 ? 20 : 0) : ticks);
            } return true;
        }
        void hold(Projectile q, int ticks) { if (ticks <= 0) return; Vec3 v = q.getDeltaMovement(); boolean g = q.isNoGravity(); q.setNoGravity(true); for (int i = 0; i < ticks; i += 2) Mag.later(i + 1, () -> { if (!q.isRemoved()) { q.setDeltaMovement(Vec3.ZERO); q.needsSync = true; } }); Mag.later(ticks + 1, () -> { q.setNoGravity(g); if (!(q instanceof SpellProjectileEntity)) q.setDeltaMovement(0, -0.1, 0); else q.setDeltaMovement(v.scale(0.4)); q.needsSync = true; }); }
    };
    static final Ours ORCHIDEOUS = new Ours("orchideous", HERBOLOGY, SpellStats.of(10)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); ItemStack b = new ItemStack(MagicItems.BOUQUET); b.set(MagicItems.VARIANT, l.getRandom().nextInt(r >= 2 ? 6 : 2)); if (r < 4) b.set(MagicItems.WILTS, l.getServer().overworld().getGameTime() + 12000);
            if (p.getOffhandItem().isEmpty()) p.setItemInHand(InteractionHand.OFF_HAND, b); else Rewards.deliver(p, b);
            if (r >= 3) for (int i = 0; i < 3; i++) if (net.minecraft.world.entity.EntityTypes.BEE.create(l, EntitySpawnReason.TRIGGERED) instanceof Mob bee) { bee.snapTo(p.position().add(l.getRandom().nextDouble() - 0.5, 1.6, l.getRandom().nextDouble() - 0.5), 0, 0); bee.setPermanentlyInvulnerable(true); Summons.add(l, bee, p, 200, null); for (int k = 0; k < 200; k += 20) Mag.later(k + 1, () -> { if (!bee.isRemoved()) { bee.setTarget(null); bee.getNavigation().moveTo(p, 1.2); } }); } return true;
        }
    };
    /** Clouds in the air: dungbombs, spilled potions. */
    static boolean air(ServerLevel l, Vec3 at, double r) { boolean any = false; for (Entity e : l.getEntities((Entity) null, AABB.ofSize(at, r * 2, r * 2, r * 2), x -> x instanceof AreaEffectCloud || x.entityTags().contains("saga_cloud"))) { e.discard(); any = true; } return any; }
    static final Ours EVANESCO = new Ours("evanesco", TRANSFIGURATION, SpellStats.of(10).with("reach", 8)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); double range = r >= 2 ? 12 : 8; LivingEntity t = target(p, range); BlockHitResult h = Mag.aim(p, range, false); Vec3 at = t != null ? Mag.mid(t) : h.getLocation(); boolean any = air(l, at, r >= 4 ? 4 : 1.5);
            if (t != null && (t.entityTags().contains(Summons.TAG) || r >= 3 && t.entityTags().contains("saga_helper"))) { if (!Summons.dismiss(t)) t.discard(); any = true; }
            if (r >= 4) for (LivingEntity e : Mag.near(l, at, 4, x -> x.entityTags().contains("saga_helper"))) { e.discard(); any = true; }
            for (Entity e : l.getEntities(p, AABB.ofSize(at, 2, 2, 2), x -> x.entityTags().contains("saga_vanishable"))) { e.discard(); any = true; }
            if (h.getType() == HitResult.Type.BLOCK) { any |= TempBlocks.restore(l, h.getBlockPos(), r >= 4 ? 4 : 1, "duro") > 0; if (t == null) { landed(p, null, h.getBlockPos(), at); any |= dev.saga.magic.secret.Secrets.wants(p, h.getBlockPos(), id()); } } if (t != null && any) landed(p, null, null, at); if (!any) Mag.say(p, "nothing_to_end"); return any;
        }
    };

    // ---- Flagrate: signs for a friend. Kept in the world's data, sent to everybody at school
    static final Ours FLAGRATE = new Ours("flagrate", CHARMS, SpellStats.of(3)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); BlockHitResult h = Mag.aim(p, 8, false); if (h.getType() != HitResult.Type.BLOCK) { Mag.say(p, "no_wall"); return false; } CompoundTag t = new CompoundTag(); t.putString("by", p.getStringUUID()); t.putString("level", l.dimension().identifier().toString()); Vec3 at = h.getLocation(); t.putDouble("x", at.x); t.putDouble("y", at.y); t.putDouble("z", at.z); t.putInt("face", h.getDirection().get3DDataValue()); t.putLong("until", l.getServer().overworld().getGameTime() + (r >= 2 ? 12000 : 6000)); var house = SagaState.get(p).player(p).house(); t.putInt("color", r >= 4 && house != null ? house.color : SpellPalette.of(id()).main());
            t.putInt("shape", Mag.sub(Mag.data(p), "signs").getIntOr("next", 0)); Mag.sub(Mag.data(p), "signs").putInt("next", (t.getIntOr("shape", 0) + 1) % 4);
            var list = Mag.world(l.getServer()).getListOrEmpty("signs"); long now = l.getServer().overworld().getGameTime(); var keep = new net.minecraft.nbt.ListTag(); int mine = 0; for (int i = list.size() - 1; i >= 0; i--) { CompoundTag o = list.getCompoundOrEmpty(i); if (o.getLongOr("until", 0) < now) continue; if (o.getStringOr("by", "").equals(p.getStringUUID()) && ++mine >= (r >= 3 ? 3 : 1)) continue; keep.add(0, o); } keep.add(t); Mag.world(l.getServer()).put("signs", keep); SagaState.get(p).setDirty(); signs(l.getServer()); landed(p, null, h.getBlockPos(), at); return true;
        }
    };
    static void signs(net.minecraft.server.MinecraftServer s) { for (ServerPlayer p : s.getPlayerList().getPlayers()) signs(p); }
    static void signs(ServerPlayer p) { CompoundTag t = new CompoundTag(); t.put("signs", Mag.world(p.level().getServer()).getListOrEmpty("signs").copy()); t.putLong("now", p.level().getServer().overworld().getGameTime()); Net.send(p, "signs", t); }

    // ---- Sonorus
    private static final Map<UUID, Integer> LOUD = new HashMap<>();
    static final Ours SONORUS = new Ours("sonorus", CHARMS, SpellStats.of(30)) { @Override public boolean cast(ServerLevel l, ServerPlayer p) { LOUD.put(p.getUUID(), Mag.now() + 600); Mag.say(p, "speak_now"); return true; } };
    static void initChat() {
        net.fabricmc.fabric.api.message.v1.ServerMessageEvents.CHAT_MESSAGE.register((m, p, type) -> {
            Integer until = LOUD.remove(p.getUUID()); if (until == null || until < Mag.now()) return; int r = Mag.rank(p, CHARMS); double range = r >= 4 ? 1000 : r >= 2 ? 150 : 100; List<ServerPlayer> to = p.level().players().stream().filter(x -> x.distanceTo(p) <= range).toList(); Component text = Component.literal(m.signedContent());
            Dialogue.card(to, p.getDisplayName(), text); Fx.burst(p.level(), "note_sparks", p.getEyePosition(), SpellPalette.of("sonorus").main(), 1.5f); for (ServerPlayer x : to) if (x.isSleeping()) x.stopSleeping(); for (LivingEntity e : Mag.near(p.level(), p.position(), Math.min(range, 48), LivingEntity::isSleeping)) e.stopSleeping(); if (r >= 3) Mag.later(50, () -> Dialogue.subtitle(to, new Dialogue.Line(p.getDisplayName(), text, "neutral"), 40));
        });
    }
    static void clear() { FLOCKS.clear(); WARDS.clear(); LOUD.clear(); WALLS.clear(); }
    static void forget(ServerPlayer p) { FLOCKS.remove(p); }
}
