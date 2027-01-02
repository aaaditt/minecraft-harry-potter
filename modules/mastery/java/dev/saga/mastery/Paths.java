package dev.saga.mastery;

import com.magicwizard.entity.*;
import com.magicwizard.item.*;
import com.magicwizard.magic.*;
import com.magicwizard.potion.*;
import com.magicwizard.spell.ActiveSpells;
import dev.saga.core.api.*;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** What the two paths of a subject do in play. Everything here works from events and FH's public state, so magic need not know about paths. */
final class Paths {
    private Paths() {}
    static final int COMBO = 60, REWARD = 100;
    private record Cast(String spell, int at) {}
    private record Cloud(ServerLevel l, Vec3 at, int until, ServerPlayer by, PotionRecipe brew) {}
    private static final Map<UUID, ArrayDeque<Cast>> CASTS = new HashMap<>();
    private static final Map<UUID, Integer> LIT = new HashMap<>(), SHIELD = new HashMap<>(), PATRONUS = new HashMap<>(), STEP = new HashMap<>(), STRIKE = new HashMap<>();
    /** Two players who hurt each other: for ten seconds they are rivals, not friends. */
    private static final Map<Set<UUID>, Integer> RIVALS = new HashMap<>();
    private static boolean friends(ServerPlayer p, ServerPlayer q) { return p == q || !q.isSpectator() && RIVALS.getOrDefault(Set.of(p.getUUID(), q.getUUID()), Integer.MIN_VALUE) < now(p); }
    /** What floated a moment ago, and who lifted it. */
    private static final Map<UUID, Object[]> FLOATED = new HashMap<>(); private static final Map<UUID, Vec3> FLOWN = new HashMap<>();
    private static final List<Cloud> CLOUDS = new ArrayList<>(); private static boolean extra;

    private static int now(ServerPlayer p) { return p.level().getServer().getTickCount(); }
    /** 0 without this path, else the rank: 3 or 4. */
    static int on(ServerPlayer p, Subject s, int path) { var x = Data.of(p).get(s); return x.path == path && x.rank >= 3 ? x.rank : 0; }
    private static boolean running(Map<UUID, Integer> m, ServerPlayer p) { return m.getOrDefault(p.getUUID(), Integer.MIN_VALUE) > now(p); }
    private static boolean foe(Entity e, ServerPlayer p) { return ThrownPlant.foe(e, p); }
    private static List<LivingEntity> foes(ServerPlayer p, Vec3 at, double r) { return p.level().getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(at, at).inflate(r), e -> foe(e, p) && e.position().distanceTo(at) <= r + 0.5); }
    private static void push(Entity e, Vec3 dir, double k) { Vec3 d = dir.multiply(1, 0, 1); if (d.lengthSqr() > 1e-4 && !ThrownPlant.boss(e)) { d = d.normalize().scale(k); e.push(d.x, 0.3, d.z); } }
    private static void hurt(ServerPlayer p, LivingEntity t, float n) { if (n <= 0 || !t.isAlive()) return; extra = true; try { t.setInvulnerableTime(0); t.hurtServer(p.level(), p.damageSources().indirectMagic(p, p), n); } finally { extra = false; } }

    static void cast(ServerPlayer p, String spell) {
        remember(p, spell); UUID u = p.getUUID();
        switch (spell) {
            case "lumos" -> { int s = LIT.getOrDefault(u, 0); if (s == 0) LIT.put(u, 1); else if (s == 1 && Skills.getRank(p, Subject.CHARMS) >= 4) LIT.put(u, 2); else LIT.remove(u); }     // a Master sends the light ahead first
            case "wingardium_leviosa" -> { if (on(p, Subject.CHARMS, 2) > 0) ready(p, "depulso"); }
            case "depulso" -> { if (on(p, Subject.CHARMS, 2) > 0) ready(p, "wingardium_leviosa"); }
            case "protego" -> { if (on(p, Subject.DEFENCE, 1) > 0) SHIELD.put(u, now(p) + (int) (160 * Skills.statFactor(p, "protego", "duration_seconds"))); }
            case "patronus" -> { if (on(p, Subject.DEFENCE, 2) >= 4) PATRONUS.put(u, now(p) + 160); }
            case "reparo" -> { int r = on(p, Subject.TRANSFIGURATION, 1); if (r > 0) for (ServerPlayer q : p.level().players()) if (friends(p, q) && q.distanceTo(p) < 6 && q.isAlive()) mend(q, r >= 4 ? 0.2 : 0.1); }
            case "duro" -> { int r = on(p, Subject.TRANSFIGURATION, 2); if (r > 0) { Vec3 at = p.position().add(p.getLookAngle().multiply(1, 0, 1).normalize().scale(3.2)); for (LivingEntity e : foes(p, at, 3)) { push(e, e.position().subtract(p.position()), 1.1); if (r >= 4) { hurt(p, e, 4); e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), p); } } Fx.burst(p.level(), "rubble", at.add(0, 0.6, 0), 0xFFA9A49A, 1.4f); } }
            default -> {}
        }
    }
    private static void remember(ServerPlayer p, String spell) { var q = CASTS.computeIfAbsent(p.getUUID(), u -> new ArrayDeque<>()); q.addLast(new Cast(spell, now(p))); while (q.size() > 4) q.removeFirst(); }
    private static void ready(ServerPlayer p, String spell) { MagicData d = p.getAttached(ModAttachments.MAGIC); long t = p.level().getGameTime(); if (d != null && d.cooldownLeft(spell, t) > 0) p.setAttached(ModAttachments.MAGIC, d.withCooldown(spell, t)); }
    private static void mend(ServerPlayer q, double share) {
        boolean any = false; for (EquipmentSlot x : EquipmentSlot.values()) { ItemStack s = q.getItemBySlot(x); if (s.isDamaged()) { s.setDamageValue(Math.max(0, s.getDamageValue() - Math.max(1, (int) (s.getMaxDamage() * share)))); any = true; } }
        if (any) Fx.burst(q.level(), "cube_turn", q.position().add(0, 1, 0), 0xFFE8D9A8, 0.8f);
    }

    static void hit(ServerPlayer p, String spell, LivingEntity t) {
        if ("bolt".equals(spell)) remember(p, spell); if (t == null) return;
        if (spell.equals("wingardium_leviosa")) FLOATED.put(t.getUUID(), new Object[]{p.getUUID(), now(p) + 300});
        else if (spell.equals("depulso") && on(p, Subject.CHARMS, 2) >= 4) { Object[] f = FLOATED.remove(t.getUUID()); if (f != null && f[0].equals(p.getUUID()) && (int) f[1] > now(p) && foe(t, p) && !ThrownPlant.boss(t)) Teachers.later(p, 12, () -> { if (t.isAlive() && t.level() == p.level()) ActiveSpells.freeze(p.level(), t, 20); }); }      // first it flies, then it lies still
    }
    /** After any damage: a share comes back, or a little more follows. */
    static void damaged(LivingEntity e, DamageSource src, float taken) {
        if (extra || taken <= 0) return; if (e instanceof ServerPlayer a && src.getEntity() instanceof ServerPlayer b && a != b) RIVALS.put(Set.of(a.getUUID(), b.getUUID()), now(a) + 200);
        if (e instanceof ServerPlayer p && p.isAlive()) { double back = 0; for (ServerPlayer q : p.level().players()) { int r = on(q, Subject.CHARMS, 1); if (r > 0 && friends(p, q) && LIT.containsKey(q.getUUID()) && q.distanceTo(p) < 8) back = Math.max(back, r >= 4 ? 0.2 : 0.1); } if (back > 0) p.heal((float) (taken * back)); }
        if (src.getEntity() instanceof ServerPlayer p && e != p && !(e instanceof LessonActor) && running(STRIKE, p)) { STRIKE.remove(p.getUUID()); hurt(p, e, taken * 0.25f); Fx.burst(p.level(), "clang", e.position().add(0, 1.2, 0), Subject.DUELLING.color, 1); }
    }
    static void happened(ServerPlayer p, String what) {
        if (!what.equals("ward.perfect")) return; int r = on(p, Subject.DUELLING, 1); if (r > 0) STEP.put(p.getUUID(), now(p) + REWARD); if (r >= 4) STRIKE.put(p.getUUID(), now(p) + REWARD);
    }
    /** Asked by the sidestep at the moment it is used. */
    static boolean freeStep(ServerPlayer p) { boolean b = running(STEP, p); STEP.remove(p.getUUID()); return b; }
    /** Tactician: full after a friend's spell, half after two different ones of your own. Read before the spell itself is remembered. */
    static double combo(ServerPlayer p) {
        int r = on(p, Subject.DUELLING, 2); if (r == 0) return 1; double full = r >= 4 ? 0.35 : 0.2; int t = now(p);
        for (ServerPlayer f : p.level().players()) if (f != p && friends(p, f) && f.distanceTo(p) < 32) { var q = CASTS.get(f.getUUID()); if (q != null && !q.isEmpty() && t - q.getLast().at <= COMBO) return 1 + full; }
        Set<String> own = new HashSet<>(); for (Cast c : CASTS.getOrDefault(p.getUUID(), new ArrayDeque<>())) if (t - c.at <= COMBO) own.add(c.spell); return own.size() >= 2 ? 1 + full / 2 : 1;
    }
    /** Rider and Stormrider: spells rest a little less in the saddle. */
    static double saddle(ServerPlayer p) { Entity v = p.getVehicle(); return v instanceof BroomEntity && on(p, Subject.FLYING, 2) > 0 || v instanceof HippogriffEntity && on(p, Subject.CREATURES, 1) > 0 ? 0.85 : 1; }

    // ---- bottles
    /** Every ten ticks: a Healer's bottles carry the healer's mark, whoever drinks them; an Adept's are quick to drink. */
    static void bottles(ServerPlayer p) {
        int healer = on(p, Subject.POTIONS, 1); boolean quick = Skills.getRank(p, Subject.POTIONS) >= 2; if (!quick || p.isUsingItem()) return; var inv = p.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i); if (s.isEmpty() || !s.has(ModComponents.POTION_ID)) continue; PotionRecipe r = PotionRecipes.of(s); if (r == null || r.thrown()) continue;
            if (healer > s.getOrDefault(Things.HEALER, 0)) s.set(Things.HEALER, healer);
            var c = s.get(DataComponents.CONSUMABLE); if (c != null && c.consumeSeconds() > 0.9f) s.set(DataComponents.CONSUMABLE, Consumables.defaultDrink().consumeSeconds(c.consumeSeconds() / 2).build());
        }
    }
    /** Last listener of ALLOW_DRINK, so the bottle really is drunk. */
    static boolean drink(ServerPlayer p, ItemStack s) {
        int r = s.getOrDefault(Things.HEALER, 0); PotionRecipe brew = r == 0 ? null : PotionRecipes.of(s); if (brew == null) return true;
        for (MobEffectInstance e : List.copyOf(p.getActiveEffects())) if (e.getEffect().value().getCategory() == MobEffectCategory.HARMFUL) { p.removeEffect(e.getEffect()); break; }
        if (r >= 4) for (ServerPlayer f : p.level().players()) if (f != p && friends(p, f) && f.isAlive() && f.distanceTo(p) <= 3.5) { if (brew.heal() > 0) f.heal(brew.heal() / 2); for (var x : brew.effects()) if (x.effect().is(MobEffects.REGENERATION)) f.addEffect(new MobEffectInstance(x.effect(), x.duration() / 2, x.amplifier())); Fx.burst(p.level(), "heal", f.position().add(0, 1, 0), brew.color() | 0xFF000000, 0.8f); }
        return true;
    }
    /** A thrown flask broke. */
    static void gone(Entity e, ServerLevel l) {
        if (!(e instanceof PotionFlaskEntity f) || e.getRemovalReason() != Entity.RemovalReason.DISCARDED || !(f.getOwner() instanceof ServerPlayer p) || p.level() != l) return; int r = on(p, Subject.POTIONS, 2); PotionRecipe brew = PotionRecipes.of(f.getItem());
        if (brew != null && Skills.getRank(p, Subject.POTIONS) >= 4) for (LivingEntity t : foes(p, f.position(), 5.2)) if (t.position().distanceTo(f.position()) > 4) { if (brew.explosion() > 0) hurt(p, t, 3); for (var x : brew.effects()) t.addEffect(new MobEffectInstance(x.effect(), x.duration(), x.amplifier()), p); }      // a Master's flask reaches further than FH's four blocks
        if (r > 0 && brew != null) CLOUDS.add(new Cloud(l, f.position(), now(p) + (r >= 4 ? 120 : 60), p, brew));
    }

    // ---- every tick
    static void tick(MinecraftServer s) {
        int t = s.getTickCount();
        if (!CLOUDS.isEmpty() && t % 10 == 0) for (Cloud c : List.copyOf(CLOUDS)) {
            if (t > c.until || c.by.isRemoved() || c.by.level() != c.l) { CLOUDS.remove(c); continue; } Fx.burst(c.l, "mist_ring", c.at.add(0, 0.4, 0), c.brew.color() | 0xFF000000, 1.8f); Sessions.sparkle(c.l, Sessions.v(c.at).add(0, 0.5, 0), "cloud", c.brew.color());
            for (LivingEntity e : foes(c.by, c.at, 3)) { hurt(c.by, e, 1); for (var x : c.brew.effects()) if (x.effect().value().getCategory() == MobEffectCategory.HARMFUL) e.addEffect(new MobEffectInstance(x.effect(), Math.min(60, x.duration()), x.amplifier()), c.by); }
        }
        for (ServerPlayer p : s.getPlayerList().getPlayers()) {
            UUID u = p.getUUID(); if (LIT.containsKey(u) && (!p.isAlive() || !ModItems.isWand(p.getMainHandItem()))) LIT.remove(u);
            if (SHIELD.containsKey(u)) { if (running(SHIELD, p) && p.isAlive()) guard(p); else SHIELD.remove(u); }
            if (PATRONUS.containsKey(u)) { if (!running(PATRONUS, p)) PATRONUS.remove(u); else if (t % 20 == 0) hunt(p); }
            if (p.getVehicle() instanceof BroomEntity b && on(p, Subject.FLYING, 2) >= 4) { Vec3 at = b.position(), last = FLOWN.put(u, at); if (last != null && t % 3 == 0) { Vec3 v = at.subtract(last); double n = v.length(); if (n > b.broomType().maxSpeed() * 1.3 && n < 6) { boolean any = false; for (LivingEntity e : foes(p, last, 4)) { push(e, e.position().subtract(at).add(v.normalize()), 1); any = true; } if (any) Fx.burst(p.level(), "shockring", last, 0xFFCFE8F5, 1); } } } else FLOWN.remove(u);
        }
        if (t % 200 == 0) { FLOATED.values().removeIf(x -> (int) x[1] < t); RIVALS.values().removeIf(x -> x < t); }
    }
    /** Guardian: FH turns things back at three blocks; here they turn back earlier. The bosses' own missiles keep their rules. */
    private static void guard(ServerPlayer p) {
        double r = on(p, Subject.DEFENCE, 1) >= 4 ? 5 : 4; Vec3 mid = p.position().add(0, 1, 0);
        for (Projectile x : p.level().getEntitiesOfClass(Projectile.class, p.getBoundingBox().inflate(r), x -> x.getOwner() != p && !(x.getOwner() instanceof Player) && !EntityType.getKey(x.getType()).getNamespace().equals(Saga.MOD_ID))) {
            Vec3 v = x.getDeltaMovement(); if (x.position().distanceTo(mid) > r || v.lengthSqr() < 1e-4 || v.dot(mid.subtract(x.position())) <= 0) continue;
            x.setDeltaMovement(v.scale(-1)); x.setOwner(p); x.needsSync = true; Fx.burst(p.level(), "ward_return", x.position(), 0xFF9CCBFF, 0.8f); SagaEvents.happened(p, "ward.return"); Skills.note(p, Subject.DEFENCE, "reflect");
        }
    }
    /** Hunter master: the silver animal bites. */
    private static void hunt(ServerPlayer p) {
        PatronusEntity best = null; for (PatronusEntity x : p.level().getEntitiesOfClass(PatronusEntity.class, p.getBoundingBox().inflate(48), x -> true)) if (best == null || x.distanceTo(p) < best.distanceTo(p)) best = x; if (best == null) return;
        for (DementorEntity d : p.level().getEntitiesOfClass(DementorEntity.class, best.getBoundingBox().inflate(8), d -> d.isAlive() && !ThrownPlant.boss(d))) hurt(p, d, 2);
    }
    static void forget(ServerPlayer p) { UUID u = p.getUUID(); CASTS.remove(u); FLOWN.remove(u); for (var m : List.of(LIT, SHIELD, PATRONUS, STEP, STRIKE)) m.remove(u); CLOUDS.removeIf(c -> c.by == p); }
    static void clear() { CASTS.clear(); FLOWN.clear(); FLOATED.clear(); RIVALS.clear(); CLOUDS.clear(); for (var m : List.of(LIT, SHIELD, PATRONUS, STEP, STRIKE)) m.clear(); }
}
