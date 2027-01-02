package dev.saga.creatures;

import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Subject;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Looking at a creature counts as having seen it. With the sketchbook in hand five quiet seconds make a drawing. */
final class Sightings {
    private Sightings() {}
    /** FH's animals and ours, except people. */
    private static final Set<String> THEIRS = Set.of("hippogriff", "niffler", "acromantula", "troll", "dementor"), NOT = Set.of("student");
    static final int NEED = 10;
    private record Watch(int entity, int steps) {}
    private static final Map<UUID, Watch> WATCH = new HashMap<>();
    /** How far the drawing in hand has come: 1 to 3, or 0 when nobody is being drawn. */
    static int drawn(ServerPlayer p) { Watch w = WATCH.get(p.getUUID()); return w == null ? 0 : Math.min(3, 1 + w.steps() * 3 / NEED); }
    static String kind(Entity e) {
        var id = BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()); String n = id.getPath(); if (e.isInvisible()) return null;
        if (e instanceof Creature) return NOT.contains(n) || e instanceof Boggart b && b.tickCount < 10 ? null : n; return id.getNamespace().equals("four_houses") && THEIRS.contains(n) ? n : null;
    }
    static void init() { SagaTick.every("creatures", "sightings", 10, Sightings::look); }
    private static void look(MinecraftServer s) {
        WATCH.keySet().removeIf(u -> s.getPlayerList().getPlayer(u) == null);
        for (ServerPlayer p : s.getPlayerList().getPlayers()) {
            if (!Saga.inHogwarts(p) || p.isSpectator() || !p.isAlive()) { WATCH.remove(p.getUUID()); continue; }
            boolean book = p.getMainHandItem().is(CreatureItems.SKETCHBOOK) || p.getOffhandItem().is(CreatureItems.SKETCHBOOK); LivingEntity best = null; double most = 0.96; Vec3 eye = p.getEyePosition(), view = p.getLookAngle();
            for (LivingEntity e : p.level().getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(18), x -> x != p && kind(x) != null)) {
                if (e instanceof Thestral && !Thestral.sees(p)) continue; if (e instanceof Creature c && c.carrier() == p) continue;
                Vec3 d = e.getBoundingBox().getCenter().subtract(eye); double n = d.length(), a = n < 0.1 ? 1 : d.dot(view) / n + Math.min(0.06, e.getBbWidth() / n * 0.12); if (a > most && p.hasLineOfSight(e)) { most = a; best = e; }
            }
            if (best == null) { WATCH.remove(p.getUUID()); continue; } String kind = kind(best); Bonds.seen(p, kind);
            if (!book || Bonds.has(p, "sketch:" + kind) || Skills.getRank(p, Subject.CREATURES) < 1) { WATCH.remove(p.getUUID()); continue; }
            Watch w = WATCH.get(p.getUUID()); int n = w != null && w.entity() == best.getId() ? w.steps() + 1 : 1; WATCH.put(p.getUUID(), new Watch(best.getId(), n));
            if (n % 3 == 1) p.level().playSound(null, p.blockPosition(), CreatureSounds.SKETCH, p.getSoundSource(), 0.5f, 1); if (n == 1) Bonds.note(p, "sketchbook", "sketching", NEED * 10, best.getType().getDescription());
            if (n >= NEED) { WATCH.remove(p.getUUID()); Bonds.sketched(p, kind); }
        }
    }
}
