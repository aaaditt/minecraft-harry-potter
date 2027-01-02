package dev.saga.magic.spell;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.*;

import java.util.*;

/** Wingardium Leviosa: things that hang on a wand. */
public final class Lift {
    private Lift() {}
    private static final class Held { Entity e; double dist; int until; boolean gravity; double from; }
    private static final Map<ServerPlayer, List<Held>> ALL = new HashMap<>();
    public static boolean carrying(ServerPlayer p) { return ALL.containsKey(p); }
    static List<Entity> held(ServerPlayer p) { return ALL.getOrDefault(p, List.of()).stream().map(h -> h.e).toList(); }

    static Entity find(ServerPlayer p, double range) {
        Vec3 a = p.getEyePosition(), b = Mag.aim(p, range, false).getLocation(); Entity best = null; double d = 1e9;
        for (Entity e : p.level().getEntities(p, new AABB(a, b).inflate(1), e -> can(p, e))) { var hit = e.getBoundingBox().inflate(0.35).clip(a, b); if (hit.isPresent() && hit.get().distanceToSqr(a) < d) { d = hit.get().distanceToSqr(a); best = e; } }
        return best;
    }
    private static boolean can(ServerPlayer p, Entity e) {
        if (e.isSpectator() || e.isPassenger() || e.isVehicle() || held(p).contains(e)) return false;
        if (e instanceof ItemEntity || e.entityTags().contains("saga_prop")) return true;
        return e instanceof LivingEntity t && t.isAlive() && (e.getBbWidth() <= 2.6 || Mag.boss(e)) && (Mag.friend(e, p) || !Mag.person(e)) && !com.magicwizard.spell.SpellTargeting.isProtectedNpc(e);
    }
    /** True if something was lifted. */
    static boolean start(ServerPlayer p, Entity e, int ticks) {
        if (e instanceof LivingEntity t && Mag.boss(e)) { SagaEvents.SPELL_HIT.invoker().on(p, "wingardium_leviosa", t, null); return Control.stagger(t, 10); }
        if (e instanceof LivingEntity t) { if (!Control.give(t, Control.Kind.FLOAT, ticks + 5)) return false; } else Fx.attach(e, "levitate", ticks);
        Held h = new Held(); h.e = e; h.dist = Math.clamp(Mag.mid(e).distanceTo(p.getEyePosition()), 2.5, 10); h.until = Mag.now() + ticks; h.gravity = e.isNoGravity(); h.from = e.getY(); Control.mark(e, Control.FLOATS, !h.gravity); e.setNoGravity(true);
        ALL.computeIfAbsent(p, x -> new ArrayList<>()).add(h); tell(p, true); return true;
    }
    /** While something hangs on the wand the mouse wheel moves it instead of the hotbar. */
    private static void tell(ServerPlayer p, boolean on) { if (p.isRemoved()) return; var t = new net.minecraft.nbt.CompoundTag(); t.putBoolean("on", on); Net.send(p, "carry", t); }
    /** Client scrolls while carrying. */
    static void nearer(ServerPlayer p, double by) { for (Held h : ALL.getOrDefault(p, List.of())) h.dist = Math.clamp(h.dist + Math.clamp(by, -1, 1), 2, 10); }
    static List<Entity> release(ServerPlayer p) {
        List<Held> l = ALL.remove(p); if (l == null) return List.of(); tell(p, false); List<Entity> out = new ArrayList<>();
        for (Held h : l) { drop(p, h); if (!h.e.isRemoved()) out.add(h.e); } return out;
    }
    private static void drop(ServerPlayer p, Held h) {
        h.e.setNoGravity(h.gravity); h.e.removeTag(Control.FLOATS); h.e.resetFallDistance(); if (h.e instanceof LivingEntity t) { Control.end(t, Control.Kind.FLOAT); if (h.e instanceof Player || Mag.friend(h.e, p)) Guards.softLanding(t); } else Fx.detach(h.e, "levitate");
        if (h.e instanceof LivingEntity t && Mag.friend(t, p) && h.e.getY() - h.from >= 1) Skills.note(p, Subject.CHARMS, "lift_friend");
    }
    static void tick() {
        for (ServerPlayer p : List.copyOf(ALL.keySet())) {
            List<Held> l = ALL.get(p); if (p.isRemoved() || !p.isAlive() || !Mag.wand(p)) { release(p); continue; }
            int n = 0;
            for (Held h : List.copyOf(l)) {
                Entity e = h.e; if (e.isRemoved() || !e.isAlive() || e.level() != p.level() || Mag.now() > h.until || e.distanceTo(p) > 16) { l.remove(h); drop(p, h); continue; }
                Vec3 look = p.getLookAngle(), side = look.cross(new Vec3(0, 1, 0)); Vec3 to = p.getEyePosition().add(look.scale(h.dist)).add(n == 0 ? Vec3.ZERO : side.normalize().scale(1.8)).add(0, -e.getBbHeight() / 2, 0);
                Vec3 v = to.subtract(e.position()).scale(0.25); if (v.length() > 0.7) v = v.normalize().scale(0.7);
                Mag.setMotion(e, v.add(0, Math.sin(Mag.now() * 0.15) * 0.01, 0)); e.resetFallDistance(); if (e instanceof Mob m) { m.getNavigation().stop(); m.setTarget(null); }
                if (Mag.now() % 4 == 0) Fx.beam(p.level(), "thread", Mag.tip(p), Mag.mid(e), SpellPalette.of("wingardium_leviosa").main(), 5); n++;
            }
            if (l.isEmpty()) { ALL.remove(p); tell(p, false); }
        }
    }
    static void clear() { for (ServerPlayer p : List.copyOf(ALL.keySet())) release(p); }
}
