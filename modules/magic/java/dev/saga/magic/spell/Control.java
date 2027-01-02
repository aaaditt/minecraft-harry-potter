package dev.saga.magic.spell;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.core.Holder;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * What a spell does to a body for a while. Each running effect is also an entity tag "saga_&lt;name&gt;", so that bosses and creatures can ask without
 * knowing this class. Tags left by a crash are removed when the entity loads again.
 */
public final class Control {
    private Control() {}
    public enum Kind { ROOT, SLOW, SILENCE, LAUGH, DANCE, HANG, CALM, SOAKED, BRITTLE, STAGGER, GRIPLESS, BLIND, SMALL, LARGE, MARKED, QUIET, SHIMMER, FLOAT, CHARGED;
        public String tag() { return "saga_" + name().toLowerCase(Locale.ROOT); } }
    private static final class State { final EnumMap<Kind, Integer> until = new EnumMap<>(Kind.class); double y; int nextStagger; float amount = 1; }
    private static final Map<LivingEntity, State> ALL = new LinkedHashMap<>();
    private static final Identifier SPEED = Saga.id("spell_speed"), SCALE = Saga.id("spell_scale"), POWER = Saga.id("spell_power"), HEALTH = Saga.id("spell_health"), STEP = Saga.id("spell_step");

    /** An effect that changed a saved property of a creature says so on the creature: one that was unloaded, or whose server fell, is put right when it comes back. */
    static final String FLOATS = "saga_floats", HUSHED = "saga_hushed";
    static void mark(Entity e, String tag, boolean ours) { if (ours) e.addTag(tag); }
    static void init() {
        ServerEntityEvents.ENTITY_LOAD.register((e, l) -> { if (e.entityTags().contains(Kind.HANG.tag()) || e.entityTags().contains(FLOATS)) { e.setNoGravity(false); e.removeTag(FLOATS); } if (e.entityTags().contains(HUSHED)) { e.setSilent(false); e.removeTag(HUSHED); } });
        ServerEntityEvents.ENTITY_LOAD.register((e, l) -> { if (e instanceof LivingEntity) for (Kind k : Kind.values()) if (e.entityTags().contains(k.tag()) && !(ALL.containsKey(e))) e.removeTag(k.tag()); });
    }
    public static boolean has(Entity e, Kind k) { return e != null && e.entityTags().contains(k.tag()); }
    public static int left(LivingEntity e, Kind k) { State s = ALL.get(e); return s == null ? 0 : Math.max(0, s.until.getOrDefault(k, 0) - Mag.now()); }

    /** Starts or prolongs an effect. Bosses take a quarter; what would hang, shrink or turn them only staggers them, at most every five seconds. False if nothing happened. */
    public static boolean give(LivingEntity e, Kind k, int ticks) { return give(e, k, ticks, 1); }
    public static boolean give(LivingEntity e, Kind k, int ticks, float amount) {
        if (!e.isAlive() || ticks <= 0) return false;
        if (has(e, Kind.GRIPLESS) && (k == Kind.ROOT || k == Kind.SLOW)) return false;
        if (Mag.boss(e)) switch (k) {
            case HANG, SMALL, LARGE, DANCE, FLOAT, CALM, BLIND -> { return stagger(e, 10); }
            case ROOT, SLOW, SILENCE, LAUGH -> ticks = Math.max(5, ticks / 4);
            default -> {}
        }
        State s = ALL.computeIfAbsent(e, x -> new State()); boolean fresh = !s.until.containsKey(k);
        s.until.merge(k, Mag.now() + ticks, Math::max); e.addTag(k.tag()); if (k == Kind.SMALL || k == Kind.LARGE) s.amount = amount;
        if (fresh) begin(e, k, s, amount);
        switch (k) {
            case SILENCE -> Fx.attach(e, "silence", ticks); case DANCE -> Fx.attach(e, "dance", ticks); case HANG, FLOAT -> Fx.attach(e, "levitate", ticks); case SHIMMER -> Fx.attach(e, "shimmer", ticks);
            case STAGGER -> { if (Mag.boss(e)) Fx.attach(e, "boss_stagger", ticks); } default -> {}
        }
        return true;
    }
    /** A short stop. Bosses at most every five seconds. */
    public static boolean stagger(LivingEntity e, int ticks) {
        State s = ALL.computeIfAbsent(e, x -> new State());
        if (Mag.boss(e)) { if (Mag.now() < s.nextStagger) return false; s.nextStagger = Mag.now() + 100; ticks = Math.min(ticks, 10); }
        s.until.merge(Kind.STAGGER, Mag.now() + ticks, Math::max); e.addTag(Kind.STAGGER.tag()); begin(e, Kind.STAGGER, s, 1); if (Mag.boss(e)) Fx.attach(e, "boss_stagger", ticks); return true;
    }
    private static void begin(LivingEntity e, Kind k, State s, float amount) {
        switch (k) {
            case ROOT, STAGGER -> { mod(e, Attributes.MOVEMENT_SPEED, SPEED, -1); if (e instanceof Mob m) m.getNavigation().stop(); }
            case SLOW -> { if (!has(e, Kind.ROOT)) mod(e, Attributes.MOVEMENT_SPEED, SPEED, -0.7); }
            case HANG -> { s.y = e.getY() + 1.3; e.setNoGravity(true); mod(e, Attributes.MOVEMENT_SPEED, SPEED, -1); hang(e, true); }
            case SMALL, LARGE -> { boolean big = k == Kind.LARGE; end(e, big ? Kind.SMALL : Kind.LARGE); mod(e, Attributes.SCALE, SCALE, amount - 1); mod(e, Attributes.ATTACK_DAMAGE, POWER, big ? 0.2 : amount < 0.5 ? -0.4 : -0.3); if (!big) mod(e, Attributes.STEP_HEIGHT, STEP, 0.2); }
            case SILENCE -> { if (e.isUsingItem()) e.stopUsingItem(); }
            case CALM, LAUGH, DANCE -> { if (e instanceof Mob m) { m.setTarget(null); m.getNavigation().stop(); } }
            default -> {}
        }
    }
    public static void bonusHealth(LivingEntity e, double hp) { AttributeInstance a = e.getAttribute(Attributes.MAX_HEALTH); if (a != null) { a.removeModifier(HEALTH); a.addTransientModifier(new AttributeModifier(HEALTH, hp, AttributeModifier.Operation.ADD_VALUE)); e.heal((float) hp); } }
    private static void hang(LivingEntity e, boolean on) { CompoundTag t = new CompoundTag(); t.putInt("id", e.getId()); t.putBoolean("on", on); for (ServerPlayer p : net.fabricmc.fabric.api.networking.v1.PlayerLookup.tracking(e)) Net.send(p, "hang", t); if (e instanceof ServerPlayer p) Net.send(p, "hang", t); }
    private static void mod(LivingEntity e, Holder<Attribute> a, Identifier id, double x) { AttributeInstance i = e.getAttribute(a); if (i != null) { i.removeModifier(id); i.addTransientModifier(new AttributeModifier(id, x, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL)); } }
    private static void unmod(LivingEntity e, Holder<Attribute> a, Identifier id) { AttributeInstance i = e.getAttribute(a); if (i != null) i.removeModifier(id); }

    /** Ends one effect early. */
    public static boolean end(LivingEntity e, Kind k) {
        State s = ALL.get(e); if (s == null || s.until.remove(k) == null) return false; e.removeTag(k.tag());
        switch (k) {
            case ROOT, STAGGER, SLOW, HANG -> { unmod(e, Attributes.MOVEMENT_SPEED, SPEED); if (k == Kind.HANG) { e.setNoGravity(false); hang(e, false); Fx.detach(e, "levitate"); }
                for (Kind o : new Kind[]{Kind.ROOT, Kind.STAGGER, Kind.HANG}) if (s.until.containsKey(o)) mod(e, Attributes.MOVEMENT_SPEED, SPEED, -1); if (!e.getAttributes().hasModifier(Attributes.MOVEMENT_SPEED, SPEED) && s.until.containsKey(Kind.SLOW)) mod(e, Attributes.MOVEMENT_SPEED, SPEED, -0.7); }
            case SMALL, LARGE -> { unmod(e, Attributes.SCALE, SCALE); unmod(e, Attributes.ATTACK_DAMAGE, POWER); unmod(e, Attributes.STEP_HEIGHT, STEP); unmod(e, Attributes.MAX_HEALTH, HEALTH); if (e.getHealth() > e.getMaxHealth()) e.setHealth(e.getMaxHealth()); }
            case SILENCE -> Fx.detach(e, "silence"); case DANCE -> Fx.detach(e, "dance"); case FLOAT -> Fx.detach(e, "levitate"); case SHIMMER -> Fx.detach(e, "shimmer"); default -> {}
        }
        return true;
    }
    /** Everything unpleasant, for Finite and Relashio. */
    public static boolean free(LivingEntity e, Kind... kinds) { boolean any = false; for (Kind k : kinds) any |= end(e, k); return any; }

    static void tick() {
        if (ALL.isEmpty()) return; int now = Mag.now();
        for (LivingEntity e : List.copyOf(ALL.keySet())) {
            State s = ALL.get(e); if (s == null) continue;
            if (e.isRemoved() || !e.isAlive()) { if (e instanceof Player || e.isAlive()) for (Kind k : List.copyOf(s.until.keySet())) end(e, k); ALL.remove(e); continue; }
            for (Kind k : List.copyOf(s.until.keySet())) if (s.until.get(k) <= now) end(e, k);
            if (s.until.isEmpty() && now >= s.nextStagger) { ALL.remove(e); continue; }
            var u = s.until; Vec3 v = e.getDeltaMovement();
            if (u.containsKey(Kind.HANG)) { e.setDeltaMovement(0, Math.clamp((s.y - e.getY()) * 0.3, -0.3, 0.3), 0); e.needsSync = true; if (e instanceof Mob m) m.setTarget(null); }
            else if (u.containsKey(Kind.ROOT) || u.containsKey(Kind.STAGGER)) { if (e instanceof Mob m) { m.getNavigation().stop(); m.setDeltaMovement(0, Math.min(v.y, 0), 0); } }
            else if (u.containsKey(Kind.DANCE)) { if (e instanceof Mob m) { m.setTarget(null); m.getNavigation().stop(); } e.setYRot(e.getYRot() + 24); e.setYBodyRot(e.getYRot()); if (now % 8 == 0 && e.onGround()) { e.setDeltaMovement(v.x, 0.32, v.z); e.needsSync = true; } }
            else if (u.containsKey(Kind.LAUGH) || u.containsKey(Kind.CALM)) { if (e instanceof Mob m && m.getTarget() != null) m.setTarget(null); if (u.containsKey(Kind.LAUGH) && e instanceof Mob m) m.getNavigation().stop(); }
            if (u.containsKey(Kind.BLIND) && e instanceof Mob m) m.setTarget(null);
            if (u.containsKey(Kind.SILENCE) && e instanceof Creeper c) c.setSwellDir(-1);
        }
    }
    static void clear() { for (LivingEntity e : List.copyOf(ALL.keySet())) { State s = ALL.get(e); for (Kind k : List.copyOf(s.until.keySet())) end(e, k); } ALL.clear(); }
    /** Logging out or dying ends every effect, so nothing is saved with the player. */
    public static void release(LivingEntity e) { State s = ALL.get(e); if (s != null) { for (Kind k : List.copyOf(s.until.keySet())) end(e, k); ALL.remove(e); } }
}
